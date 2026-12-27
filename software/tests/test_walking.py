"""Phase 2 walking safety and gait reference tests."""

import time
import unittest

from ovis import dashboard, protocol, sim
from ovis.controller_model import (
    ControllerModel,
    WALK_HIP_MOVE_MS,
    WALK_STAGGER_MS,
    WalkSequencer,
)

TOKEN = "0123456789abcdef"


class WalkHarness:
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

    def cmd(self, seq=0, mode="manual", walk="none", hb=True):
        self.model.apply_network_command(
            protocol.build_command_json(seq, TOKEN, mode, hb=hb, walk=walk)
        )

    def arm_ready(self, mode="manual"):
        self.step(arm=False)
        self.step(arm=True)
        self.cmd(seq=0, mode=mode, walk="none")
        self.step()
        assert self.model.tick(self.now, arm_switch=True).armed

    def run_until(self, predicate, max_ms=3000, dt=10, **kw):
        out = None
        for _ in range(max_ms // dt):
            out = self.step(dt=dt, **kw)
            if predicate(out):
                return out
        raise AssertionError("condition not reached")


class WalkModelTests(unittest.TestCase):
    def test_walk_requires_manual_mode_and_arm(self):
        h = WalkHarness()
        h.step(arm=False)
        h.step(arm=True)
        # In track/stow mode direction requests are ignored.
        h.cmd(mode="track", walk="forward")
        out = h.step()
        self.assertEqual(out.walk_state, "idle")
        # Manual but disarmed: request is discarded.
        h.step(arm=False)
        h.cmd(seq=1, mode="manual", walk="forward")
        out = h.step(arm=False)
        self.assertEqual(out.walk_state, "idle")
        self.assertEqual(out.walk_step_count, 0)

    def test_walk_requires_fresh_heartbeat(self):
        h = WalkHarness()
        h.step(arm=False)
        h.step(arm=True)
        h.cmd(seq=0, mode="manual", walk="none")
        h.step()
        h.hb = False
        h.cmd(seq=1, mode="manual", walk="forward")
        out = h.step(dt=400)
        self.assertEqual(out.walk_state, "idle")
        self.assertEqual(out.walk_step_count, 0)

    def test_full_forward_step_and_phase_order(self):
        h = WalkHarness()
        h.arm_ready()
        h.cmd(seq=1, mode="manual", walk="none")
        h.cmd(seq=2, mode="manual", walk="forward")
        phases = []
        # Return walk to none so the next edge can be detected later.
        h.cmd(seq=3, mode="manual", walk="none")

        def record(out):
            key = (out.walk_state, out.walk_disc_down)
            if not phases or phases[-1] != key:
                phases.append(key)
            return out.walk_step_count == 1

        out = h.run_until(lambda o: (record(o), o.walk_step_count == 1)[1])
        # Exact phase order: disc_down -> swing_air -> disc_up -> push -> idle.
        collapsed = []
        for s, _ in phases:
            if not collapsed or collapsed[-1] != s:
                collapsed.append(s)
        self.assertEqual(collapsed, ["disc_down", "swing_air", "disc_up", "push", "idle"])
        # Disc down during first three phases, up during push/idle.
        disc_by_state = {}
        for s, d in phases:
            disc_by_state.setdefault(s, set()).add(d)
        self.assertEqual(disc_by_state["disc_down"], {True})
        self.assertEqual(disc_by_state["swing_air"], {True})
        self.assertEqual(disc_by_state["disc_up"], {False})
        self.assertEqual(disc_by_state["push"], {False})
        self.assertEqual(disc_by_state["idle"], {False})
        # Forward uses the two front hips in opposite directions at +35/-35.
        targets = dict(out.walk_hip_targets)
        self.assertEqual(targets, {"front_right": 0.0, "front_left": 0.0, "rear": 0.0})

    def test_hip_targets_and_stagger(self):
        h = WalkHarness()
        h.arm_ready()
        h.cmd(seq=1, mode="manual", walk="forward")
        h.cmd(seq=2, mode="manual", walk="none")
        # Advance to swing_air start.
        out = h.run_until(lambda o: o.walk_state == "swing_air")
        targets = dict(out.walk_hip_targets)
        self.assertEqual(targets["front_right"], 35.0)
        self.assertEqual(targets["front_left"], -35.0)
        self.assertEqual(targets["rear"], 0.0)
        # At elapsed 0 only first front hip moves; rear never moves.
        self.assertEqual(out.walk_moving_hips, ("front_right",))
        seen = set(out.walk_moving_hips)
        for _ in range(40):
            out = h.step(dt=10)
            if out.walk_state == "swing_air":
                self.assertNotIn("rear", out.walk_moving_hips)
                seen.update(out.walk_moving_hips)
            if "front_left" in seen:
                break
        self.assertIn("front_left", seen)

    def test_turn_moves_all_three_hips_staggered(self):
        h = WalkHarness()
        h.arm_ready()
        h.cmd(seq=1, mode="manual", walk="turn_left")
        h.cmd(seq=2, mode="manual", walk="none")
        out = h.run_until(lambda o: o.walk_state == "swing_air")
        targets = dict(out.walk_hip_targets)
        self.assertEqual(targets, {
            "front_right": 35.0, "front_left": 35.0, "rear": 35.0,
        })
        moved = set(out.walk_moving_hips)
        for _ in range(20):
            out = h.step(dt=10)
            moving = out.walk_moving_hips
            if moving:
                # At most one additional hip starts per stagger interval.
                moved.update(moving)
            if len(moved) == 3:
                break
        self.assertEqual(moved, {"front_right", "front_left", "rear"})
        # Continue through whole step and back to idle.
        out = h.run_until(lambda o: o.walk_step_count == 1)
        self.assertEqual(out.walk_state, "idle")

    def test_one_press_is_one_step_and_queued_request_adds_one(self):
        h = WalkHarness()
        h.arm_ready()
        h.cmd(seq=1, mode="manual", walk="forward")
        h.cmd(seq=2, mode="manual", walk="none")
        h.run_until(lambda o: o.walk_state == "swing_air")
        # Repeat same direction while none->dir edge triggers queue of one.
        h.cmd(seq=3, mode="manual", walk="forward")
        h.cmd(seq=4, mode="manual", walk="none")
        out = h.run_until(lambda o: o.walk_step_count == 1)
        self.assertEqual(out.walk_state, "idle")
        # Queued second step starts on the following tick, not a third.
        out = h.step()
        self.assertIn(out.walk_state, ("disc_down", "idle"))
        out = h.run_until(lambda o: o.walk_step_count == 2)
        for _ in range(5):
            out = h.step(dt=50)
        self.assertEqual(out.walk_step_count, 2)
        self.assertEqual(out.walk_state, "idle")

    def test_halt_freezes_and_settles_on_disc(self):
        h = WalkHarness()
        h.arm_ready()
        h.cmd(seq=1, mode="manual", walk="forward")
        h.cmd(seq=2, mode="manual", walk="none")
        h.run_until(lambda o: o.walk_state == "swing_air")
        h.cmd(seq=3, mode="manual", walk="halt")
        h.cmd(seq=4, mode="manual", walk="none")
        out = h.step()
        self.assertEqual(out.walk_state, "settled")
        self.assertTrue(out.walk_disc_down)
        self.assertEqual(out.walk_moving_hips, ())
        frozen = out.walk_hip_targets
        for _ in range(10):
            out = h.step(dt=50)
        self.assertEqual(out.walk_state, "settled")
        self.assertEqual(out.walk_hip_targets, frozen)
        self.assertEqual(out.walk_disc_down, True)
        self.assertEqual(out.walk_step_count, 0)
        # New direction request triggers recover_home -> recover_up -> idle,
        # then operator presses again for a step.
        h.cmd(seq=5, mode="manual", walk="forward")
        h.cmd(seq=6, mode="manual", walk="none")
        out = h.step()
        self.assertEqual(out.walk_state, "recover_home")
        out = h.run_until(lambda o: o.walk_state == "recover_up")
        self.assertFalse(out.walk_disc_down)
        out = h.run_until(lambda o: o.walk_state == "idle")
        self.assertEqual(out.walk_step_count, 0)

    def test_link_loss_mid_step_settles_and_needs_cycle_and_recovery(self):
        h = WalkHarness()
        h.arm_ready()
        h.cmd(seq=1, mode="manual", walk="forward")
        h.cmd(seq=2, mode="manual", walk="none")
        h.run_until(lambda o: o.walk_state == "swing_air")
        h.hb = False
        out = h.step(dt=350)
        self.assertEqual(out.walk_state, "settled")
        self.assertTrue(out.walk_disc_down)
        self.assertFalse(out.armed)
        self.assertTrue(out.heartbeat_fault)
        self.assertEqual(out.walk_step_count, 0)
        # Heartbeat returns while ARM stays high and request arrives: ignored.
        h.hb = True
        h.cmd(seq=3, mode="manual", walk="forward")
        h.cmd(seq=4, mode="manual", walk="none")
        out = h.step()
        self.assertEqual(out.walk_state, "settled")
        self.assertFalse(out.armed)
        # ARM off -> on cycle restores enabled walking but remains settled.
        h.step(arm=False)
        out = h.step(arm=True)
        self.assertEqual(out.walk_state, "settled")
        self.assertTrue(out.armed)
        # New request recovers; no new step is run from recovery.
        h.cmd(seq=5, mode="manual", walk="forward")
        h.cmd(seq=6, mode="manual", walk="none")
        out = h.step()
        self.assertEqual(out.walk_state, "recover_home")
        out = h.run_until(lambda o: o.walk_state == "idle")
        self.assertEqual(out.walk_step_count, 0)
        self.assertEqual(out.walk_disc_down, False)
        # Now a fresh request walks one step.
        h.cmd(seq=7, mode="manual", walk="forward")
        h.cmd(seq=8, mode="manual", walk="none")
        out = h.step()
        self.assertEqual(out.walk_state, "disc_down")
        out = h.run_until(lambda o: o.walk_step_count == 1)
        self.assertEqual(out.walk_step_count, 1)

    def test_arm_off_or_estop_mid_step_settles(self):
        h = WalkHarness()
        h.arm_ready()
        h.cmd(seq=1, mode="manual", walk="forward")
        h.cmd(seq=2, mode="manual", walk="none")
        h.run_until(lambda o: o.walk_state == "swing_air")
        out = h.step(arm=False)
        self.assertEqual(out.walk_state, "settled")
        self.assertTrue(out.walk_disc_down)
        self.assertFalse(out.armed)
        # Re-arm then E-stop mid-recovery keeps safe settle.
        h.step(arm=False)
        h.step(arm=True)
        h.cmd(seq=3, mode="manual", walk="forward")
        h.cmd(seq=4, mode="manual", walk="none")
        out = h.step()
        self.assertEqual(out.walk_state, "recover_home")
        out = h.step(estop=True)
        self.assertEqual(out.walk_state, "settled")
        self.assertTrue(out.walk_disc_down)
        self.assertTrue(out.estop_latched)
        self.assertFalse(out.armed)

    def test_switching_to_track_or_stow_aborts_walk(self):
        for mode in ("track", "stow"):
            h = WalkHarness()
            h.arm_ready()
            h.cmd(seq=1, mode="manual", walk="forward")
            h.cmd(seq=2, mode="manual", walk="none")
            h.run_until(lambda o: o.walk_state == "swing_air")
            h.cmd(seq=3, mode=mode, walk="none")
            out = h.step()
            self.assertEqual(out.walk_state, "settled")
            self.assertTrue(out.walk_disc_down)

    def test_fire_during_walk_allowed_and_walk_continues(self):
        h = WalkHarness()
        h.arm_ready()
        h.cmd(seq=1, mode="manual", walk="forward")
        h.cmd(seq=2, mode="manual", walk="none")
        out = h.run_until(lambda o: o.walk_state == "swing_air")
        self.assertEqual(out.shots_fired, 0)
        h.step(dt=10, fire=True)  # raw press, debounce
        out = h.step(dt=40, fire=True)  # debounced press starts spin-up
        self.assertEqual(out.launch_phase, "spinup")
        self.assertTrue(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.shots_fired, 0)
        self.assertIn(out.walk_state, ("swing_air", "disc_up", "push"))
        # Keep firing button held: launch completes once, walk finishes normally.
        out = h.run_until(lambda o: o.walk_step_count == 1, fire=True)
        self.assertEqual(out.shots_fired, 1)
        self.assertEqual(out.walk_state, "idle")
        self.assertFalse(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.launch_phase, "idle")

    def test_network_walk_field_has_no_arm_or_fire_effect(self):
        h = WalkHarness()
        # ARM switch high at boot: no off->on edge ever occurs.
        out = h.step(arm=True, fire=True)
        self.assertFalse(out.armed)
        for i, walk in enumerate(protocol.WALK_STATES):
            h.cmd(seq=i, mode="manual", walk=walk)
            out = h.step()
            self.assertFalse(out.armed)
            self.assertEqual(out.shots_fired, 0)

    def test_stagger_constant_is_100ms(self):
        self.assertEqual(WALK_STAGGER_MS, 100)
        self.assertGreaterEqual(WALK_HIP_MOVE_MS, 250)

    def test_sequencer_direct_recover_idle(self):
        seq = WalkSequencer()
        seq.tick(0, active=True, estop_pressed=False, pending="forward")
        self.assertEqual(seq.state, "disc_down")
        seq.tick(250, active=True, estop_pressed=False, pending=None)
        self.assertEqual(seq.state, "swing_air")
        seq.tick(400, active=True, estop_pressed=False, pending="halt")
        self.assertEqual(seq.state, "settled")
        self.assertTrue(seq.disc_down)
        seq.tick(500, active=True, estop_pressed=False, pending="turn_right")
        self.assertEqual(seq.state, "recover_home")
        seq.tick(1100, active=True, estop_pressed=False, pending=None)
        self.assertEqual(seq.state, "recover_up")
        seq.tick(1400, active=True, estop_pressed=False, pending=None)
        self.assertEqual(seq.state, "idle")


class WalkDashboardSimTests(unittest.TestCase):
    def test_dashboard_walk_requires_manual_and_is_one_shot(self):
        core = dashboard.DashboardCore(TOKEN)
        with self.assertRaises(ValueError):
            core.request_walk("forward")
        core.set_manual(0, 0)
        core.request_walk("turn_right")
        first = protocol.parse_command(core.next_command())["walk"]
        second = protocol.parse_command(core.next_command())["walk"]
        self.assertEqual(first, "turn_right")
        self.assertEqual(second, "none")
        core.request_walk("forward")
        core.set_tracking(True)
        self.assertEqual(protocol.parse_command(core.next_command())["walk"], "none")
        core.set_manual(0, 0)
        core.halt_walk()
        self.assertEqual(protocol.parse_command(core.next_command())["walk"], "halt")
        self.assertEqual(protocol.parse_command(core.next_command())["walk"], "none")

    def test_fake_robot_link_telemetry_has_walk_fields(self):
        link = sim.FakeRobotLink(TOKEN)
        # Arm via physical switches and request manual mode / step.
        link.physical_arm = False
        link.receive_command(
            protocol.build_command(0, TOKEN, "manual", hb=True), 0
        )
        link.physical_arm = True
        out = link.receive_command(
            protocol.build_command(1, TOKEN, "manual", hb=True), 10
        )
        self.assertTrue(out.armed)
        out = link.receive_command(
            protocol.build_command(2, TOKEN, "manual", hb=True, walk="forward"), 20
        )
        self.assertEqual(out.walk_state, "disc_down")
        telemetry = protocol.parse_telemetry(link.build_telemetry(20, out))
        for key in (
            "walk_state", "walk_kind", "walk_steps", "walk_disc_down",
            "walk_hip_targets", "walk_moving_hips", "walk_stagger_ms",
            "walk_manual_only", "disc_down", "walk_hip_deg",
        ):
            self.assertIn(key, telemetry)
        self.assertEqual(telemetry["disc_down"], telemetry["walk_disc_down"])
        self.assertEqual(telemetry["walk_hip_deg"], telemetry["walk_hip_targets"])
        self.assertEqual(telemetry["walk_state"], "disc_down")
        self.assertEqual(telemetry["walk_stagger_ms"], 100)
        self.assertTrue(telemetry["walk_manual_only"])
        self.assertEqual(
            telemetry["walk_hip_targets"],
            {"front_right": 0.0, "front_left": 0.0, "rear": 0.0},
        )

    def test_dashboard_records_walk_telemetry(self):
        core = dashboard.DashboardCore(TOKEN)
        frame = protocol.build_telemetry({
            "state": "ARMED", "walk_state": "swing_air",
            "walk_steps": 3, "walk_disc_down": True,
            "walk_hip_targets": {"front_right": 35, "front_left": -35, "rear": 0},
            "walk_moving_hips": ["front_right"],
        })
        core.handle_telemetry(frame, now_ms=1000)
        snap = core.snapshot()
        self.assertEqual(snap["walk_state"], "swing_air")
        self.assertEqual(snap["walk_steps"], 3)
        self.assertTrue(snap["walk_disc_down"])
        self.assertEqual(snap["walk_moving_hips"], ["front_right"])
        self.assertTrue(any("walk swing_air" in e for e in snap["events"]))
        self.assertTrue(any("walk steps 0->3" in e for e in snap["events"]))

    def test_tracking_module_has_no_walking_api(self):
        import inspect
        from ovis import tracking
        self.assertNotIn("ControllerModel", inspect.getsource(tracking))
        self.assertNotIn("walk", inspect.getsource(tracking).lower())


if __name__ == "__main__":
    unittest.main()
