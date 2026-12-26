"""Safety and physical-FIRE state machine tests."""

import unittest

from ovis import protocol
from ovis.controller_model import (
    FIRE_DEBOUNCE_MS,
    FIRE_PULL_MS,
    HEARTBEAT_TIMEOUT_MS,
    ControllerModel,
)

TOKEN = "0123456789abcdef"


class Harness:
    def __init__(self):
        self.model = ControllerModel()
        self.now = 0
        self.arm = False
        self.fire = False
        self.estop = False
        self.hb = True

    def step(self, dt=10, **kw):
        self.now += dt
        self.arm = kw.pop("arm", self.arm)
        self.fire = kw.pop("fire", self.fire)
        self.estop = kw.pop("estop", self.estop)
        hb = kw.pop("hb", self.hb)
        if hb:
            self.model.receive_heartbeat(self.now)
        return self.model.tick(
            self.now, arm_switch=self.arm, fire_raw=self.fire,
            estop_pressed=self.estop,
        )

    def command(self, seq=0, mode="manual", pan=0.0, tilt=0.0,
                flaps="open", hb=True, walk="none"):
        self.model.apply_network_command(
            protocol.build_command_json(
                seq, TOKEN, mode, pan=pan, tilt=tilt, flaps=flaps,
                hb=hb, walk=walk,
            )
        )

    def arm_now(self):
        # Ensure an off tick then an on edge with fresh heartbeat.
        self.step(arm=False)
        self.model.receive_heartbeat(self.now)
        self.arm = True
        return self.model.tick(self.now, arm_switch=True)


class SafetyTests(unittest.TestCase):
    def test_boot_disarmed_even_with_arm_switch_high(self):
        h = Harness()
        out = h.step(arm=True, hb=False)
        self.assertFalse(out.armed)
        self.assertEqual(out.state, "DISARMED")
        self.assertTrue(out.heartbeat_fault)
        self.assertTrue(out.freeze_aim)

    def test_arm_requires_edge_fresh_heartbeat_and_no_estop(self):
        h = Harness()
        h.step(arm=False)
        h.step(arm=True)  # edge with heartbeat
        out = h.step(arm=False)
        out = h.step(arm=True)
        self.assertTrue(out.armed)
        self.assertEqual(out.state, "ARMED")
        self.assertFalse(out.freeze_aim)
        # E-stop pressed blocks arming edge.
        h2 = Harness()
        h2.step(arm=False)
        h2.step(arm=True, estop=True)
        self.assertFalse(h2.model.tick(h2.now + 10, arm_switch=True, estop_pressed=True).armed)
        # No heartbeat (>300 ms stale) blocks arming edge.
        h3 = Harness()
        h3.step(arm=False)
        h3.hb = False
        h3.step(dt=HEARTBEAT_TIMEOUT_MS + 5, arm=False)
        h3.step(arm=True)
        self.assertFalse(h3.model.tick(h3.now + 10, arm_switch=True).armed)

    def test_network_command_cannot_arm_or_fire(self):
        h = Harness()
        h.command(mode="manual")
        out = h.step()
        self.assertFalse(out.armed)
        cmd = protocol.build_command_json(1, TOKEN, "manual")
        cmd["fire"] = True
        with self.assertRaises(protocol.ForbiddenKeyError):
            h.model.apply_network_command(cmd)
        self.assertFalse(h.model.tick(h.now, arm_switch=False).armed)

    def test_estop_latches_disarms_and_cycle_required(self):
        h = Harness()
        h.step(arm=False)
        out = h.step(arm=True)
        self.assertTrue(out.armed)
        out = h.step(estop=True)
        self.assertFalse(out.armed)
        self.assertTrue(out.estop_latched)
        self.assertEqual(out.state, "ESTOP")
        # Release without ARM cycle stays disarmed.
        out = h.step(estop=False)
        self.assertFalse(out.armed)
        self.assertTrue(out.estop_latched)
        # Cycle ARM off then on clears latch and arms.
        out = h.step(estop=False, arm=False)
        out = h.step(estop=False, arm=True)
        self.assertTrue(out.armed)
        self.assertEqual(out.state, "ARMED")

    def test_heartbeat_loss_freezes_and_requires_cycle(self):
        h = Harness()
        h.step(arm=False)
        out = h.step(arm=True)
        self.assertTrue(out.armed)
        out = h.step(hb=True)
        self.assertTrue(out.link_fresh)
        # Stale beyond 300 ms.
        h.hb = False
        out = h.step(HEARTBEAT_TIMEOUT_MS + 1)
        self.assertFalse(out.link_fresh)
        self.assertFalse(out.armed)
        self.assertTrue(out.freeze_aim)
        self.assertTrue(out.heartbeat_fault)
        # Heartbeat returns while ARM stays high: no re-arm without cycle.
        out = h.step(hb=True)
        self.assertTrue(out.link_fresh)
        self.assertFalse(out.armed)
        # Cycle off->on with fresh hb arms.
        out = h.step(arm=False)
        self.assertFalse(out.armed)
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True)
        self.assertTrue(out.armed)

    def test_network_aim_clamped_and_stow_resets(self):
        h = Harness()
        h.step(arm=False)
        h.command(mode="manual", pan=80, tilt=-10, flaps="open")
        out = h.step()
        self.assertEqual((out.pan_target, out.tilt_target), (80.0, -10.0))
        self.assertTrue(out.flaps_open)
        h.command(seq=1, mode="track", pan=25, tilt=8)
        out = h.step()
        self.assertEqual(out.mode, "track")
        h.command(seq=2, mode="stow", pan=30, tilt=10)
        out = h.step()
        self.assertEqual(out.mode, "stow")
        self.assertEqual((out.pan_target, out.tilt_target), (0.0, 0.0))
        self.assertFalse(out.flaps_open)


class FireTests(unittest.TestCase):
    def armed_harness(self):
        h = Harness()
        h.step(arm=False)
        h.step(arm=True)
        self.assertTrue(h.model.tick(h.now, arm_switch=True).armed)
        return h

    @staticmethod
    def press(h):
        # First tick sees raw transition; after debounce window the press is
        # stable and the 250 ms pull starts on this tick.
        h.step(dt=10, fire=True)
        return h.step(dt=FIRE_DEBOUNCE_MS, fire=True)

    @staticmethod
    def release(h):
        h.step(dt=10, fire=False)
        h.step(dt=FIRE_DEBOUNCE_MS, fire=False)

    def test_one_press_one_250ms_pull(self):
        h = self.armed_harness()
        shots = h.model.tick(h.now, arm_switch=True).shots_fired
        out = self.press(h)
        self.assertTrue(out.trigger_pulled)
        self.assertEqual(out.shots_fired, shots + 1)
        self.assertEqual(out.trigger_remaining_ms, FIRE_PULL_MS)
        # Hold through the full pull: no repeat.
        for _ in range(40):
            out = h.step(dt=10, fire=True)
        self.assertEqual(out.shots_fired, shots + 1)
        self.assertFalse(out.trigger_pulled)
        # Release and press again -> new shot.
        self.release(h)
        out = self.press(h)
        self.assertEqual(out.shots_fired, shots + 2)
        self.assertTrue(out.trigger_pulled)

    def test_press_during_pull_does_not_stack(self):
        h = self.armed_harness()
        out1 = self.press(h)
        base = out1.shots_fired
        # Release and re-press before 250 ms window ends (40+40 ms).
        self.release(h)
        out = self.press(h)
        self.assertTrue(out.trigger_pulled)
        self.assertEqual(out.shots_fired, base)
        self.assertEqual(out.trigger_remaining_ms, FIRE_PULL_MS - 80)

    def test_pull_ends_exactly_at_250ms(self):
        h = self.armed_harness()
        self.press(h)
        out = h.step(dt=200, fire=True)
        self.assertTrue(out.trigger_pulled)
        self.assertEqual(out.trigger_remaining_ms, 50)
        out = h.step(dt=50, fire=True)
        self.assertFalse(out.trigger_pulled)

    def test_debounce_ignores_short_glitch(self):
        h = self.armed_harness()
        base = h.model.tick(h.now, arm_switch=True).shots_fired
        h.fire = True
        h.now += 5
        h.model.receive_heartbeat(h.now)
        self.assertFalse(
            h.model.tick(h.now, arm_switch=True, fire_raw=True).trigger_pulled
        )
        h.fire = False
        h.now += 10
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=False)
        self.assertFalse(out.trigger_pulled)
        self.assertEqual(out.shots_fired, base)

    def test_fire_dropped_by_estop_and_heartbeat_loss(self):
        h = self.armed_harness()
        self.assertTrue(self.press(h).trigger_pulled)
        out = h.step(dt=10, fire=True, estop=True)
        self.assertFalse(out.trigger_pulled)
        self.assertFalse(out.armed)
        h2 = self.armed_harness()
        self.assertTrue(self.press(h2).trigger_pulled)
        h2.hb = False
        out = h2.step(dt=HEARTBEAT_TIMEOUT_MS + 1, fire=True)
        self.assertFalse(out.trigger_pulled)
        self.assertFalse(out.armed)

    def test_disarmed_fire_never_shoots(self):
        h = Harness()
        out = h.step(fire=True, arm=False)
        self.assertFalse(out.trigger_pulled)
        self.assertEqual(out.shots_fired, 0)

    def test_fire_held_through_arm_requires_release(self):
        h = Harness()
        h.step(arm=False)
        h.step(dt=10, fire=True, arm=False)
        h.step(dt=FIRE_DEBOUNCE_MS, fire=True, arm=False)
        # Hold fire and raise arm edge.
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now + 5, arm_switch=True, fire_raw=True)
        self.assertTrue(out.armed)
        self.assertTrue(out.fire_release_required)
        self.assertFalse(out.trigger_pulled)
        # Release (debounced), then press (debounced) -> fires.
        h.now += 10
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=False)
        self.assertTrue(out.fire_release_required)  # release not yet debounced
        h.now += FIRE_DEBOUNCE_MS
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=False)
        self.assertFalse(out.fire_release_required)
        h.now += 10
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=True)
        self.assertFalse(out.trigger_pulled)
        h.now += FIRE_DEBOUNCE_MS
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=True)
        self.assertTrue(out.trigger_pulled)
        self.assertEqual(out.shots_fired, 1)


if __name__ == "__main__":
    unittest.main()
