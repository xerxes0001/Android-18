#include "safety.h"
#include <math.h>

const char* hipName(uint8_t index) {
  switch (index) {
    case 0: return "front_right";
    case 1: return "front_left";
    default: return "rear";
  }
}

const char* safetyStateName(SafetyState s) {
  switch (s) {
    case SafetyState::Armed: return "ARMED";
    case SafetyState::Estop: return "ESTOP";
    default: return "DISARMED";
  }
}

static bool isDirection(WalkRequest w) {
  return w == WalkRequest::Forward || w == WalkRequest::Back ||
         w == WalkRequest::TurnLeft || w == WalkRequest::TurnRight;
}

// ---------------- FIRE button debouncer ----------------
FireButtonDebouncer::FireButtonDebouncer(uint32_t debounceMs) : debounceMs_(debounceMs) {}

bool FireButtonDebouncer::update(uint32_t nowMs, bool rawPressed) {
  bool raw = rawPressed;
  if (!initialized_) {
    initialized_ = true;
    raw_ = raw;
    rawSince_ = nowMs;
    stable_ = raw;
    return stable_;
  }
  if (raw != raw_) {
    raw_ = raw;
    rawSince_ = nowMs;
  } else if (raw != stable_ && (uint32_t)(nowMs - rawSince_) >= debounceMs_) {
    stable_ = raw;
  }
  return stable_;
}

// ---------------- Walk sequencer ----------------
WalkSequencer::WalkSequencer() {
  for (uint8_t i = 0; i < 3; ++i) { hipTargets_[i] = 0; swingTargets_[i] = 0; }
}

uint8_t WalkSequencer::dirIndex(WalkRequest w) {
  if (w == WalkRequest::Forward) return 1;
  if (w == WalkRequest::Back) return 2;
  if (w == WalkRequest::TurnLeft) return 3;
  if (w == WalkRequest::TurnRight) return 4;
  return 0;
}

bool WalkSequencer::isActiveState() const {
  return phase_ == DiscDown || phase_ == SwingAir || phase_ == DiscUp ||
         phase_ == Push || phase_ == RecoverHome || phase_ == RecoverUp;
}

void WalkSequencer::setState(Phase p, const char* name, uint32_t nowMs) {
  phase_ = p;
  state_ = name;
  phaseStart_ = nowMs;
}

void WalkSequencer::plan(WalkRequest w) {
  for (uint8_t i = 0; i < 3; ++i) {
    swingTargets_[i] = 0.0f;
    delays_[i] = 0;
    activeHips_[i] = false;
  }
  if (w == WalkRequest::Forward) {
    swingTargets_[0] = +WALK_HIP_DEG;
    swingTargets_[1] = -WALK_HIP_DEG;
    delays_[0] = 0; delays_[1] = WALK_STAGGER_MS; delays_[2] = 0;
    activeHips_[0] = true; activeHips_[1] = true; activeHips_[2] = false;
  } else if (w == WalkRequest::Back) {
    swingTargets_[0] = -WALK_HIP_DEG;
    swingTargets_[1] = +WALK_HIP_DEG;
    delays_[0] = 0; delays_[1] = WALK_STAGGER_MS; delays_[2] = 0;
    activeHips_[0] = true; activeHips_[1] = true; activeHips_[2] = false;
  } else if (w == WalkRequest::TurnLeft) {
    for (uint8_t i = 0; i < 3; ++i) {
      swingTargets_[i] = +WALK_TURN_DEG;
      delays_[i] = i * WALK_STAGGER_MS;
      activeHips_[i] = true;
    }
  } else if (w == WalkRequest::TurnRight) {
    for (uint8_t i = 0; i < 3; ++i) {
      swingTargets_[i] = -WALK_TURN_DEG;
      delays_[i] = i * WALK_STAGGER_MS;
      activeHips_[i] = true;
    }
  }
}

void WalkSequencer::refreshMoving(uint32_t elapsed) {
  for (uint8_t i = 0; i < 3; ++i) {
    moving_[i] = activeHips_[i] && elapsed >= delays_[i] &&
                 elapsed < delays_[i] + WALK_HIP_MOVE_MS;
  }
}

void WalkSequencer::settle() {
  phase_ = Settled;
  state_ = "settled";
  kind_ = "none";
  discDown_ = true;
  for (uint8_t i = 0; i < 3; ++i) moving_[i] = false;
}

void WalkSequencer::finishToIdle() {
  phase_ = Idle;
  state_ = "idle";
  kind_ = "none";
  discDown_ = false;
  for (uint8_t i = 0; i < 3; ++i) { hipTargets_[i] = 0.0f; moving_[i] = false; }
}

void WalkSequencer::tick(uint32_t nowMs, bool active, bool estopPressed,
                         WalkRequest pending, bool hasPending, bool forceAbort) {
  if (forceAbortNext_) { forceAbort = true; forceAbortNext_ = false; }
  bool abortReq = estopPressed || !active || forceAbort ||
                  (hasPending && pending == WalkRequest::Halt);

  if (isActiveState() && abortReq) {
    settle();
    return;
  }
  if (phase_ == Idle) {
    for (uint8_t i = 0; i < 3; ++i) moving_[i] = false;
    if (hasPending && isDirection(pending) && active && !estopPressed && !forceAbort) {
      kind_ = walkRequestName(pending);
      setState(DiscDown, "disc_down", nowMs);
      discDown_ = true;
      for (uint8_t i = 0; i < 3; ++i) { hipTargets_[i] = 0.0f; moving_[i] = false; }
    }
    return;
  }
  if (phase_ == Settled) {
    discDown_ = true;
    for (uint8_t i = 0; i < 3; ++i) moving_[i] = false;
    if (hasPending && isDirection(pending) && active && !estopPressed && !forceAbort) {
      kind_ = walkRequestName(pending);
      setState(RecoverHome, "recover_home", nowMs);
      for (uint8_t i = 0; i < 3; ++i) {
        delays_[i] = i * WALK_STAGGER_MS;
        activeHips_[i] = true;
        hipTargets_[i] = 0.0f;
        moving_[i] = false;
      }
    }
    return;
  }

  uint32_t elapsed = nowMs - phaseStart_;
  if (phase_ == DiscDown) {
    discDown_ = true;
    if (elapsed >= WALK_DISC_MS) {
      // Find direction from kind string.
      WalkRequest w = WalkRequest::None;
      if (kind_ == "forward") w = WalkRequest::Forward;
      else if (kind_ == "back") w = WalkRequest::Back;
      else if (kind_ == "turn_left") w = WalkRequest::TurnLeft;
      else if (kind_ == "turn_right") w = WalkRequest::TurnRight;
      plan(w);
      setState(SwingAir, "swing_air", nowMs);
      elapsed = 0;
    }
  }
  if (phase_ == SwingAir) {
    discDown_ = true;
    for (uint8_t i = 0; i < 3; ++i) hipTargets_[i] = swingTargets_[i];
    refreshMoving(elapsed);
    uint32_t total = max(delays_[0], max(delays_[1], delays_[2])) + WALK_HIP_MOVE_MS;
    if (elapsed >= total) {
      setState(DiscUp, "disc_up", nowMs);
      discDown_ = false;
      for (uint8_t i = 0; i < 3; ++i) moving_[i] = false;
    }
    return;
  }
  if (phase_ == DiscUp) {
    discDown_ = false;
    for (uint8_t i = 0; i < 3; ++i) moving_[i] = false;
    if (elapsed >= WALK_DISC_MS) {
      setState(Push, "push", nowMs);
      elapsed = 0;
    }
  }
  if (phase_ == Push) {
    discDown_ = false;
    for (uint8_t i = 0; i < 3; ++i) hipTargets_[i] = 0.0f;
    refreshMoving(elapsed);
    uint32_t total = max(delays_[0], max(delays_[1], delays_[2])) + WALK_HIP_MOVE_MS;
    if (elapsed >= total) {
      finishToIdle();
      stepCount_++;
    }
    return;
  }
  if (phase_ == RecoverHome) {
    discDown_ = true;
    for (uint8_t i = 0; i < 3; ++i) hipTargets_[i] = 0.0f;
    refreshMoving(elapsed);
    uint32_t total = 2 * WALK_STAGGER_MS + WALK_HIP_MOVE_MS;
    if (!active || estopPressed || forceAbort) {
      settle();
    } else if (elapsed >= total) {
      setState(RecoverUp, "recover_up", nowMs);
      discDown_ = false;
      for (uint8_t i = 0; i < 3; ++i) moving_[i] = false;
    }
    return;
  }
  if (phase_ == RecoverUp) {
    discDown_ = false;
    for (uint8_t i = 0; i < 3; ++i) moving_[i] = false;
    if (!active || estopPressed || forceAbort) {
      settle();
    } else if (elapsed >= WALK_DISC_MS) {
      finishToIdle();
    }
    return;
  }
}

// ---------------- Safety controller ----------------
SafetyController::SafetyController() : fireDebouncer_(FIRE_DEBOUNCE_MS) {}

void SafetyController::receiveHeartbeat(uint32_t nowMs) {
  haveHeartbeat_ = true;
  lastHeartbeatMs_ = nowMs;
}

void SafetyController::applyNetworkCommand(const OvisCommand& cmd) {
  if (cmd.mode == "stow") {
    mode_ = "stow";
    pan_ = 0.0f;
    tilt_ = 0.0f;
    flapsOpen_ = false;
  } else {
    mode_ = cmd.mode;
    pan_ = cmd.pan;
    tilt_ = cmd.tilt;
    flapsOpen_ = (cmd.mode == "manual" || cmd.mode == "track") ? cmd.flapsOpen : false;
  }
  if (cmd.mode != "manual") {
    prevWalk_ = WalkRequest::None;
    hasPendingWalk_ = false;
    hasQueuedWalk_ = false;
    if (walk_.isActiveState() || walk_.state() == "settled") {
      walk_.forceAbortNext();
    }
    return;
  }
  if (isDirection(cmd.walk) && prevWalk_ != cmd.walk) {
    pendingWalk_ = cmd.walk;
    hasPendingWalk_ = true;
  } else if (cmd.walk == WalkRequest::Halt && prevWalk_ != WalkRequest::Halt) {
    pendingWalk_ = WalkRequest::Halt;
    hasPendingWalk_ = true;
  }
  prevWalk_ = cmd.walk;
}

ControllerOutput SafetyController::tick(uint32_t nowMs, bool armSense, bool fireRaw, bool estopPressed) {
  bool linkFresh = haveHeartbeat_ && (uint32_t)(nowMs - lastHeartbeatMs_) <= HEARTBEAT_TIMEOUT_MS;
  bool heartbeatFault = !linkFresh;

  if (estopPressed) {
    estopLatched_ = true;
    armed_ = false;
    launchActive_ = false;
    launchShotCounted_ = false;
    fireReleaseRequired_ = false;
    armCycleReady_ = false;
  }
  if (hadLinkFresh_ && !linkFresh) {
    // Heartbeat loss blocks arming until a fresh link AND ARM off->on cycle.
    armCycleReady_ = false;
  }
  hadLinkFresh_ = linkFresh;

  // A low ARM-sense reading while E-stop is released proves the physical ARM
  // path was cycled off; this is required before a new high can arm.
  if (!estopPressed && !armSense) {
    armCycleReady_ = true;
  }

  bool fireDebounced = fireDebouncer_.update(nowMs, fireRaw);

  bool armRising = armInitialized_ && !armPrevSense_ && armSense;
  armInitialized_ = true;
  armPrevSense_ = armSense;
  if (armRising) {
    if (!estopPressed && linkFresh && armCycleReady_) {
      armed_ = true;
      estopLatched_ = false;
      if (fireDebounced) fireReleaseRequired_ = true;
    } else {
      armed_ = false;
    }
  } else if (!armSense) {
    armed_ = false;
  }

  if (estopPressed || !linkFresh) {
    armed_ = false;
  }
  // Any loss of ARM, heartbeat or E-stop aborts an active launch immediately.
  if (estopPressed || !linkFresh || !armed_) {
    launchActive_ = false;
    launchShotCounted_ = false;
  }

  if (!armed_) {
    fireReleaseRequired_ = false;
  } else {
    if (!fireDebounced) {
      fireReleaseRequired_ = false;
    } else if (fireReleaseRequired_) {
      // held from arming/boot: wait for release
    } else if (fireDebounced && !firePrevStable_) {
      // One debounced physical FIRE edge starts one latched launch sequence.
      // A new edge while active is ignored (never stacked/extended).
      if (!launchActive_) {
        launchActive_ = true;
        launchStartMs_ = nowMs;
        launchShotCounted_ = false;
      }
    }
  }
  firePrevStable_ = fireDebounced;

  bool flywheelOn = false;
  bool feedActive = false;
  String launchPhase = "idle";
  uint32_t launchRemaining = 0;
  if (launchActive_) {
    if (estopPressed || !linkFresh || !armed_) {
      launchActive_ = false;
      launchShotCounted_ = false;
    } else {
      uint32_t elapsed = nowMs - launchStartMs_;
      if (elapsed >= FLYWHEEL_SPINUP_MS && !launchShotCounted_) {
        launchShotCounted_ = true;
        shotsFired_++;
      }
      if (elapsed >= LAUNCH_TOTAL_MS) {
        launchActive_ = false;
        launchShotCounted_ = false;
      } else {
        if (elapsed < FLYWHEEL_SPINUP_MS) launchPhase = "spinup";
        else if (elapsed < FLYWHEEL_SPINUP_MS + FEED_PULSE_MS) launchPhase = "feed";
        else launchPhase = "coast";
        flywheelOn = true;
        feedActive = (launchPhase == "feed");
        launchRemaining = LAUNCH_TOTAL_MS - elapsed;
      }
    }
  }

  SafetyState state = estopPressed ? SafetyState::Estop
                      : (armed_ ? SafetyState::Armed : SafetyState::Disarmed);
  bool freezeAim = !linkFresh || estopPressed;

  bool walkActive = (mode_ == "manual") && armed_ && linkFresh && !estopPressed;
  WalkRequest pending = pendingWalk_;
  bool hasPending = hasPendingWalk_;
  hasPendingWalk_ = false;
  if (hasPending && isDirection(pending) && walk_.isActiveState()) {
    if (walkActive) {
      queuedWalk_ = pending;
      hasQueuedWalk_ = true;
    }
    hasPending = false;
  }
  walk_.tick(nowMs, walkActive, estopPressed, pending, hasPending, false);
  if (!walkActive) {
    hasQueuedWalk_ = false;
  } else if (walk_.state() == "idle" && hasQueuedWalk_) {
    pendingWalk_ = queuedWalk_;
    hasPendingWalk_ = true;
    hasQueuedWalk_ = false;
  }

  ControllerOutput out;
  out.nowMs = nowMs;
  out.state = state;
  out.armed = armed_;
  out.flywheelOn = flywheelOn;
  out.feedActive = feedActive;
  out.launchPhase = launchPhase;
  out.launchRemainingMs = launchRemaining;
  out.shotsFired = shotsFired_;
  out.mode = mode_;
  out.linkFresh = linkFresh;
  out.heartbeatFault = heartbeatFault;
  out.estopPressed = estopPressed;
  out.estopLatched = estopLatched_;
  out.freezeAim = freezeAim;
  out.fireReleaseRequired = fireReleaseRequired_;
  out.flapsOpen = freezeAim ? false : flapsOpen_;
  if (!freezeAim) {
    out.hasAimTarget = true;
    out.panTarget = pan_;
    out.tiltTarget = tilt_;
  } else {
    out.hasAimTarget = false;
  }
  out.walkState = walk_.state();
  out.walkKind = walk_.kind();
  out.walkStepCount = walk_.stepCount();
  out.walkDiscDown = walk_.discDown();
  for (uint8_t i = 0; i < 3; ++i) {
    out.hipTargets[i] = walk_.hipTarget(i);
    out.movingHips[i] = walk_.hipMoving(i);
  }
  return out;
}
