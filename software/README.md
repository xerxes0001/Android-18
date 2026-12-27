# OVIS-1 host software, simulator and dashboard

This directory contains the **standard-library-only** reference implementation of
the OVIS-1 protocol, safety/launch controller model and walking sequencer, plus a
headless simulator, webcam person-tracking helper, calibration/logger tools and a
small local web dashboard.

> **Verification status:** the Python unit tests in `software/tests/` are
> host-side source tests only. They prove the protocol/state-machine model; they
> do **not** compile or flash the ESP32-S3 firmware and do not prove any physical
> servo, sensor, radio or camera behaviour.

## Run the tests

```bash
cd software
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

## Full deterministic showcase simulation

```bash
cd software
PYTHONPATH=. python3 -m ovis.showcase
```

This runs the reference safety/launch/walking model through boot-disarmed,
physical ARM off→on, forbidden network keys, one physical FIRE latched launch
sequence (spin-up 350 ms → feed 250 ms → coast 150 ms → idle), forward/turn
steps, heartbeat-loss launch abort/settle, E-stop latch and recovery, plus a
short synthetic-person tracking run. It is deterministic, standard-library
only, and prints a JSON report (passes **15/15** host simulation checks). The
committed report is `docs/SIMULATION.md` with raw JSON in
`docs/simulation_report.json`; regenerate both from the repo root with:

```bash
PYTHONPATH=software python3 -m ovis.showcase \
  --json-out docs/simulation_report.json --markdown-out docs/SIMULATION.md
```

Host simulation only — it does **not** compile/flash firmware or verify real
servos, flywheel motors/flywheels/feed mechanism, sensors, radio, camera,
current, thermal, firing or walking behaviour. **Non-lethal foam darts only.**

## Headless tracking simulation

```bash
cd software
PYTHONPATH=. python3 -m ovis.sim --headless --seconds 10
```

The simulator drives a synthetic person source through the tracking controller
into a fake robot link that uses the same protocol receiver and
`ControllerModel` as the reference firmware. Network commands can only change
mode/aim/flaps/manual walking request; they can never arm, spin the flywheel
motors, move the feed/pusher or launch. Use
`--demo-physical-fire` only when you deliberately want to script the fake
**physical** FIRE input for a demo (e.g. `--headless --seconds 10
--demo-physical-fire`).

## Dashboard

```bash
cd software
PYTHONPATH=. python3 -m ovis.dashboard --host 127.0.0.1 --port 8080
```

Bind to `127.0.0.1` (the default) on the phone/desktop. The dashboard shows
telemetry, walking requests, mode/aim/flaps controls and a video preview if a
webcam is available. It cannot arm, spin/feed or launch; those controls represent
physical hardware inputs only.

## Files

- `ovis/protocol.py` — `OVIS1|<crc32hex>|<compact-json>\n` framing, CRC32,
  validation, forbidden keys, command/telemetry helpers.
- `ovis/controller_model.py` — boot-disarmed, ARM hardware gate for feed/motor
  loads, E-stop latch, 300 ms heartbeat fail-safe (aborts active launch),
  latched one-shot physical FIRE launch sequence (spin-up 350 ms → feed 250 ms →
  coast 150 ms → idle; shots increment at feed start; hold/press-during-active
  rules; E-stop/heartbeat/ARM abort) and Phase-2 `WalkSequencer` (manual-only,
  edge-triggered).
- `ovis/sim.py` — fake robot link, UDP link, synthetic/webcam simulation and
  CLI.
- `ovis/showcase.py` — deterministic full safety/launch/walking/recovery
  simulation and Markdown/JSON report generator (`python3 -m ovis.showcase`).
- `ovis/dashboard.py` — local web UI + telemetry simulator.
- `ovis/detector.py`, `ovis/tracking.py` — optional person detection / tracking.
- `ovis/calibration.py`, `ovis/calibrate.py` — camera FOV and camera-to-launcher-axis aim-offset calibration helpers (legacy JSON/API field names `camera_to_blaster_*` retained for compatibility; not servo pulse calibration — see `docs/CALIBRATION.md`).
- `ovis/logger.py` — JSONL telemetry logging.
- `ovis/sounds.py`, `tools/generate_audio.py`, `audio/*.wav` — small generated
  UI cue sounds (no stock audio).
- `tests/` — stdlib `unittest` suite covering protocol, safety, walking,
  tracking, calibration/logger, showcase and dashboard/simulator integration
  (95 tests on the build host:
  `PYTHONPATH=software python3 -m unittest discover -s software/tests -v` from repo root).

## Walking telemetry aliases

Telemetry includes both descriptive Phase-2 fields and convenience aliases:

- `walk_state`, `walk_kind`, `walk_steps`, `walk_step_count`
- `walk_hip_targets` and `walk_hip_deg` (degrees per hip)
- `walk_disc_down` and `disc_down`
- `walk_moving_hips`, `walk_stagger_ms`, `walk_manual_only`

All firmware/telemetry values are reference values until bench-tested on the
real PCA9685/servo hardware.
