"""Reference OVIS-1 safety / fire state machine.

This pure-Python model mirrors the planned ESP32-S3 firmware logic and is the
executable proof of the safety rules:

* Boot disarmed; an ARM switch that is already high at boot does not arm.
  Arming requires a physical ARM off->on transition while the E-stop is
  released and the link heartbeat is fresh.
* E-stop press latches ESTOP, disarms and drops the trigger immediately.
  After release the controller stays disarmed until ARM is cycled off->on.
* Heartbeat loss (>300 ms without a valid heartbeat) freezes aim, drops the
  trigger and blocks arming/firing until a heartbeat returns *and* ARM is
  cycled off->on.
* The trigger MG996R is driven only by the physical FIRE button: a debounced
  released->pressed edge while ARMED with a fresh heartbeat, no E-stop/fault.
  One press produces exactly one 250 ms pull; holding never repeats.  If ARM
  rises while FIRE is held (or FIRE is pressed on the arming tick), FIRE must
  be released before a new press can fire.
* Network commands can only set mode/aim/flaps.  There is no network arm or
  fire path: forbidden keys are rejected and the controller methods that
  consume network data cannot touch armed/trigger/shots state.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .protocol import (
    ForbiddenKeyError,
    FieldValidationError,
    reject_forbidden_keys,
    validate_command_fields,
)

HEARTBEAT_TIMEOUT_MS = 300
FIRE_PULL_MS = 250
FIRE_DEBOUNCE_MS = 30

# --- Phase 2 walking reference model --------------------------------------
WALK_DIRECTIONS = ("forward", "back", "turn_left", "turn_right")
WALK_HIPS = ("front_right", "front_left", "rear")
WALK_STAGGER_MS = 100
WALK_DISC_MS = 250
WALK_HIP_MOVE_MS = 350
WALK_HIP_DEG = 35.0
WALK_TURN_DEG = 35.0
WALK_ACTIVE_STATES = (
    "disc_down",
    "swing_air",
    "disc_up",
    "push",
    "recover_home",
    "recover_up",
)

STATE_DISARMED = "DISARMED"
STATE_ARMED = "ARMED"
STATE_ESTOP = "ESTOP"

FIRE_TRIGGER_SOURCE = "physical_button_only"


@dataclass(frozen=True)
class ControllerOutput:
    """Immutable result of one controller tick."""

    now_ms: int
    state: str
    armed: bool
    trigger_pulled: bool
    trigger_remaining_ms: int
    shots_fired: int
    mode: str
    pan_target: float | None
    tilt_target: float | None
    flaps_open: bool
    link_fresh: bool
    heartbeat_fault: bool
    estop_pressed: bool
    estop_latched: bool
    freeze_aim: bool
    fire_release_required: bool
    # Phase 2 walking telemetry (defaults keep stationary callers working).
    walk_state: str = "idle"
    walk_kind: str = "none"
    walk_step_count: int = 0
    walk_disc_down: bool = False
    walk_hip_targets: tuple[tuple[str, float], ...] = (
        ("front_right", 0.0),
        ("front_left", 0.0),
        ("rear", 0.0),
    )
    walk_moving_hips: tuple[str, ...] = ()


class FireButtonDebouncer:
    """30 ms debouncer for the physical FIRE button (pressed=True input abstraction)."""

    def __init__(self, debounce_ms: int = FIRE_DEBOUNCE_MS):
        if debounce_ms < 0:
            raise ValueError("debounce_ms must be >= 0")
        self.debounce_ms = debounce_ms
        self._raw: bool | None = None
        self._raw_since_ms = 0
        self._stable = False

    def update(self, now_ms: int, raw_pressed: bool) -> bool:
        raw = bool(raw_pressed)
        if self._raw is None:
            # Boot: adopt the initial level without inventing a press edge.
            self._raw = raw
            self._raw_since_ms = now_ms
            self._stable = raw
            return self._stable
        if raw != self._raw:
            self._raw = raw
            self._raw_since_ms = now_ms
        elif raw != self._stable and (now_ms - self._raw_since_ms) >= self.debounce_ms:
            self._stable = raw
        return self._stable


class WalkSequencer:
    """Non-blocking walking gait reference model (Phase 2 addendum).

    It *only* moves when called with ``active=True`` (manual mode, armed,
    fresh heartbeat, no E-stop).  A walk direction request is one step:
    disc down -> swing hips in air (staggered) -> disc up -> push hips
    (staggered) -> idle.  Loss of any enabling condition, E-stop, mode change
    or halt freezes the hips and lowers/holds the belly disc ("settled").
    From settled, a new direction request after conditions return runs
    recover_home (hips to neutral on the disc) then recover_up (disc up),
    returning to idle; the operator must request the step again.
    """

    def __init__(self) -> None:
        self.state = "idle"
        self.kind = "none"
        self.step_count = 0
        self.disc_down = False
        self.hip_targets = {h: 0.0 for h in WALK_HIPS}
        self.moving_hips: tuple[str, ...] = ()
        self._phase_start = 0
        self._swing_targets = {h: 0.0 for h in WALK_HIPS}
        self._start_targets = {h: 0.0 for h in WALK_HIPS}
        self._delays = {h: 0 for h in WALK_HIPS}
        self._active_hips: tuple[str, ...] = ()
        self._frozen = {h: 0.0 for h in WALK_HIPS}

    @staticmethod
    def _plan(kind: str) -> tuple[dict[str, float], dict[str, int]]:
        if kind == "forward":
            return (
                {"front_right": +WALK_HIP_DEG, "front_left": -WALK_HIP_DEG, "rear": 0.0},
                {"front_right": 0, "front_left": WALK_STAGGER_MS, "rear": 0},
            )
        if kind == "back":
            return (
                {"front_right": -WALK_HIP_DEG, "front_left": +WALK_HIP_DEG, "rear": 0.0},
                {"front_right": 0, "front_left": WALK_STAGGER_MS, "rear": 0},
            )
        if kind == "turn_left":
            return (
                {"front_right": +WALK_TURN_DEG, "front_left": +WALK_TURN_DEG, "rear": +WALK_TURN_DEG},
                {"front_right": 0, "front_left": WALK_STAGGER_MS, "rear": 2 * WALK_STAGGER_MS},
            )
        if kind == "turn_right":
            return (
                {"front_right": -WALK_TURN_DEG, "front_left": -WALK_TURN_DEG, "rear": -WALK_TURN_DEG},
                {"front_right": 0, "front_left": WALK_STAGGER_MS, "rear": 2 * WALK_STAGGER_MS},
            )
        raise ValueError(f"unknown walk direction {kind!r}")

    def _moving(self, delays: dict[str, int], elapsed: int) -> tuple[str, ...]:
        return tuple(
            h
            for h in self._active_hips
            if delays.get(h, 0) <= elapsed < delays.get(h, 0) + WALK_HIP_MOVE_MS
        )

    def _settle(self) -> None:
        if self.state in WALK_ACTIVE_STATES:
            self._frozen = dict(self.hip_targets)
        else:
            self._frozen = dict(self.hip_targets)
        self.state = "settled"
        self.kind = "none"
        self.disc_down = True
        self.moving_hips = ()
        self.hip_targets = dict(self._frozen)

    def tick(
        self,
        now_ms: int,
        *,
        active: bool,
        estop_pressed: bool,
        pending: str | None,
        force_abort: bool = False,
    ) -> None:
        # Halt or fail-safe abort takes priority over all scheduled motion.
        if self.state in WALK_ACTIVE_STATES and (
            estop_pressed or not active or force_abort or pending == "halt"
        ):
            self._settle()
            return

        if self.state == "idle":
            self.moving_hips = ()
            if pending in WALK_DIRECTIONS and active and not estop_pressed and not force_abort:
                self.kind = pending
                self.state = "disc_down"
                self._phase_start = now_ms
                self.disc_down = True
                self.hip_targets = {h: 0.0 for h in WALK_HIPS}
                self._start_targets = dict(self.hip_targets)
                self.moving_hips = ()
            return

        if self.state == "settled":
            self.disc_down = True
            self.moving_hips = ()
            if pending in WALK_DIRECTIONS and active and not estop_pressed and not force_abort:
                self.kind = pending
                self.state = "recover_home"
                self._phase_start = now_ms
                self._start_targets = dict(self.hip_targets)
                self._delays = {"front_right": 0, "front_left": WALK_STAGGER_MS, "rear": 2 * WALK_STAGGER_MS}
                self._active_hips = WALK_HIPS
                self.moving_hips = ()
            return

        elapsed = now_ms - self._phase_start
        if self.state == "disc_down":
            self.disc_down = True
            if elapsed >= WALK_DISC_MS:
                self._swing_targets, self._delays = self._plan(self.kind)
                self._active_hips = (
                    ("front_right", "front_left")
                    if self.kind in ("forward", "back")
                    else WALK_HIPS
                )
                self._start_targets = dict(self.hip_targets)
                self.state = "swing_air"
                self._phase_start = now_ms
                elapsed = 0
        if self.state == "swing_air":
            self.disc_down = True
            self.hip_targets = dict(self._swing_targets)
            self.moving_hips = self._moving(self._delays, elapsed)
            total = max(self._delays.values()) + WALK_HIP_MOVE_MS
            if elapsed >= total:
                self.state = "disc_up"
                self._phase_start = now_ms
                self.disc_down = False
                self.moving_hips = ()
            return
        if self.state == "disc_up":
            self.disc_down = False
            self.moving_hips = ()
            if elapsed >= WALK_DISC_MS:
                self._start_targets = dict(self.hip_targets)
                self.state = "push"
                self._phase_start = now_ms
                elapsed = 0
        if self.state == "push":
            self.disc_down = False
            self.hip_targets = {h: 0.0 for h in WALK_HIPS}
            self.moving_hips = self._moving(self._delays, elapsed)
            total = max(self._delays.values()) + WALK_HIP_MOVE_MS
            if elapsed >= total:
                self.state = "idle"
                self.kind = "none"
                self.disc_down = False
                self.step_count += 1
                self.hip_targets = {h: 0.0 for h in WALK_HIPS}
                self.moving_hips = ()
            return
        if self.state == "recover_home":
            self.disc_down = True
            self.hip_targets = {h: 0.0 for h in WALK_HIPS}
            self.moving_hips = self._moving(self._delays, elapsed)
            total = max(self._delays.values()) + WALK_HIP_MOVE_MS
            if not active or estop_pressed or force_abort:
                self._settle()
            elif elapsed >= total:
                self.state = "recover_up"
                self._phase_start = now_ms
                self.disc_down = False
                self.moving_hips = ()
            return
        if self.state == "recover_up":
            self.disc_down = False
            self.moving_hips = ()
            if not active or estop_pressed or force_abort:
                self._settle()
            elif elapsed >= WALK_DISC_MS:
                self.state = "idle"
                self.kind = "none"
                self.hip_targets = {h: 0.0 for h in WALK_HIPS}
                self.moving_hips = ()
            return


class ControllerModel:
    """Reference controller; feed physical switch/button inputs into tick()."""

    def __init__(
        self,
        *,
        heartbeat_timeout_ms: int = HEARTBEAT_TIMEOUT_MS,
        fire_pull_ms: int = FIRE_PULL_MS,
        debounce_ms: int = FIRE_DEBOUNCE_MS,
    ):
        if heartbeat_timeout_ms <= 0 or fire_pull_ms <= 0:
            raise ValueError("timeouts must be positive")
        self.heartbeat_timeout_ms = heartbeat_timeout_ms
        self.fire_pull_ms = fire_pull_ms
        self.fire_debouncer = FireButtonDebouncer(debounce_ms)

        self._last_now_ms: int | None = None
        self._last_hb_ms: int | None = None
        self._had_heartbeat = False
        self._heartbeat_fault = True  # boot: no heartbeat yet -> frozen
        self._arm_prev: bool | None = None
        self._armed = False
        self._estop_latched = False
        self._trigger_until_ms: int | None = None
        self._shots_fired = 0
        self._fire_prev_stable = False
        self._fire_release_required = False

        # Network-requested aim/flaps (defaults: stowed, 0/0, flaps closed).
        self._mode = "stow"
        self._pan = 0.0
        self._tilt = 0.0
        self._flaps_open = False

        # Phase 2 walking request edge state (manual mode only).
        self._walk = WalkSequencer()
        self._prev_walk = "none"
        self._pending_walk: str | None = None
        self._queued_walk: str | None = None
        self._walk_force_abort = False

    # -- inputs ------------------------------------------------------------

    def receive_heartbeat(self, now_ms: int) -> None:
        """Record arrival of a valid heartbeat (link layer has verified CRC)."""
        self._last_hb_ms = now_ms
        self._had_heartbeat = True

    def apply_network_command(self, command: Mapping[str, Any]) -> None:
        """Apply a validated command's mode/aim/flaps and manual walk request.

        This is the *only* consumer of network command data.  It rejects
        forbidden keys before touching any state and never changes arm,
        E-stop, trigger, heartbeat or shot state.  Walking requests are
        accepted only in manual mode and are edge-triggered (none->direction).
        """
        reject_forbidden_keys(command)
        if not isinstance(command, Mapping):
            raise FieldValidationError("command must be a mapping")
        cmd = validate_command_fields(command)
        walk = cmd["walk"]
        if cmd["mode"] == "stow":
            self._mode = "stow"
            self._pan = 0.0
            self._tilt = 0.0
            self._flaps_open = False
        else:
            self._mode = cmd["mode"]
            self._pan = float(cmd["pan"])
            self._tilt = float(cmd["tilt"])
            self._flaps_open = cmd["flaps"] == "open"

        if cmd["mode"] != "manual":
            self._prev_walk = "none"
            self._pending_walk = None
            self._queued_walk = None
            if self._walk.state != "idle":
                self._walk_force_abort = True
            return
        if walk in WALK_DIRECTIONS and self._prev_walk != walk:
            self._pending_walk = walk
        elif walk == "halt" and self._prev_walk != "halt":
            self._pending_walk = "halt"
        self._prev_walk = walk

    def tick(
        self,
        now_ms: int,
        *,
        arm_switch: bool = False,
        fire_raw: bool = False,
        estop_pressed: bool = False,
    ) -> ControllerOutput:
        """Advance the safety state machine to *now_ms*.

        All inputs are physical: ARM switch level, raw FIRE button level,
        and E-stop switch level.  Network data never reaches this method.
        """
        if isinstance(now_ms, bool) or not isinstance(now_ms, (int, float)):
            raise TypeError("now_ms must be a number")
        now_ms = int(now_ms)
        if self._last_now_ms is not None and now_ms < self._last_now_ms:
            raise ValueError("now_ms must be non-decreasing")
        self._last_now_ms = now_ms

        estop_pressed = bool(estop_pressed)
        arm_now = bool(arm_switch)

        link_fresh = (
            self._last_hb_ms is not None
            and (now_ms - self._last_hb_ms) <= self.heartbeat_timeout_ms
        )
        self._heartbeat_fault = not link_fresh

        # 1. E-stop latches and immediately forces safe state.
        if estop_pressed:
            self._estop_latched = True
            self._armed = False
            self._trigger_until_ms = None
            self._fire_release_required = False

        # 2. Debounce physical FIRE button.
        fire_debounced = self.fire_debouncer.update(now_ms, fire_raw)

        # 3. ARM: only a physical off->on edge with E-stop released and a
        #    fresh heartbeat arms.  Boot-high switch is not an edge.
        arm_rising = self._arm_prev is False and arm_now is True
        self._arm_prev = arm_now
        if arm_rising:
            if (not estop_pressed) and link_fresh:
                self._armed = True
                self._estop_latched = False
                # Holding FIRE through ARM rising requires release first.
                if fire_debounced:
                    self._fire_release_required = True
            else:
                self._armed = False
        elif not arm_now:
            self._armed = False

        # 4. Heartbeat loss / E-stop force disarmed and drop trigger now.
        if estop_pressed or not link_fresh:
            self._armed = False
            self._trigger_until_ms = None

        # 5. Trigger pull timeout (exact 250 ms window).
        if self._trigger_until_ms is not None and now_ms >= self._trigger_until_ms:
            self._trigger_until_ms = None

        # 6. Physical FIRE handling (only when armed + fresh + no E-stop).
        if not self._armed:
            self._fire_release_required = False
        else:
            if not fire_debounced:
                self._fire_release_required = False
            elif self._fire_release_required:
                pass  # held from before/during arming: wait for a release
            elif fire_debounced and not self._fire_prev_stable:
                # New debounced press edge.  Ignore if a pull is still active
                # so one press can never extend/stack a pull.
                if self._trigger_until_ms is None:
                    self._trigger_until_ms = now_ms + self.fire_pull_ms
                    self._shots_fired += 1
        self._fire_prev_stable = fire_debounced

        trigger_pulled = (
            self._trigger_until_ms is not None and now_ms < self._trigger_until_ms
        )
        trigger_remaining_ms = (
            max(0, self._trigger_until_ms - now_ms)
            if self._trigger_until_ms is not None
            else 0
        )

        if estop_pressed:
            state = STATE_ESTOP
        elif self._armed:
            state = STATE_ARMED
        else:
            state = STATE_DISARMED

        freeze_aim = (not link_fresh) or estop_pressed
        if freeze_aim:
            pan_target: float | None = None
            tilt_target: float | None = None
            flaps_open = False
        else:
            pan_target = self._pan
            tilt_target = self._tilt
            flaps_open = self._flaps_open

        # 7. Phase 2 walking: manual only, requires ARM + fresh link + no E-stop.
        walk_active = (
            self._mode == "manual"
            and self._armed
            and link_fresh
            and not estop_pressed
        )
        pending_walk = self._pending_walk
        self._pending_walk = None
        # A direction requested while a phase/recovery is still moving is
        # queued as the next single step (at most one).  Safety aborts clear it.
        if pending_walk in WALK_DIRECTIONS and self._walk.state in WALK_ACTIVE_STATES:
            if walk_active:
                self._queued_walk = pending_walk
            pending_walk = None
        force_abort = self._walk_force_abort
        self._walk_force_abort = False
        self._walk.tick(
            now_ms,
            active=walk_active,
            estop_pressed=estop_pressed,
            pending=pending_walk,
            force_abort=force_abort,
        )
        if not walk_active:
            self._queued_walk = None
        elif self._walk.state == "idle" and self._queued_walk is not None:
            self._pending_walk = self._queued_walk
            self._queued_walk = None
        walk_targets = tuple((h, float(self._walk.hip_targets[h])) for h in WALK_HIPS)

        return ControllerOutput(
            now_ms=now_ms,
            state=state,
            armed=self._armed,
            trigger_pulled=trigger_pulled,
            trigger_remaining_ms=trigger_remaining_ms,
            shots_fired=self._shots_fired,
            mode=self._mode,
            pan_target=pan_target,
            tilt_target=tilt_target,
            flaps_open=flaps_open,
            link_fresh=link_fresh,
            heartbeat_fault=self._heartbeat_fault,
            estop_pressed=estop_pressed,
            estop_latched=self._estop_latched,
            freeze_aim=freeze_aim,
            fire_release_required=self._fire_release_required,
            walk_state=self._walk.state,
            walk_kind=self._walk.kind,
            walk_step_count=self._walk.step_count,
            walk_disc_down=self._walk.disc_down,
            walk_hip_targets=walk_targets,
            walk_moving_hips=tuple(self._walk.moving_hips),
        )

    # -- read-only introspection ------------------------------------------

    @property
    def shots_fired(self) -> int:
        return self._shots_fired

    @property
    def armed(self) -> bool:
        return self._armed

    @property
    def estop_latched(self) -> bool:
        return self._estop_latched

    @property
    def walk_state(self) -> str:
        return self._walk.state

    @property
    def walk_step_count(self) -> int:
        return self._walk.step_count
