# OVIS-1 mechanical, servo and camera calibration

> **All calibration procedures below are UNRUN on physical hardware.** Pulse defaults in
> `firmware/ovis_sentry/include/config.h` are conservative starting values, not measured
> endpoints. Calibrate with **servo horns/linkages removed** and a current-limited supply first;
> attach horns only after verifying direction, endpoints and mechanical release.

## 1. Fit coupon and purchased-part verification

Print `cad/export/stl/fit_coupon.stl` (90×70×8 mm) in the same PETG profile as the structural
parts, using 4 walls/30% infill or the chosen structural profile. Check:

| Feature in `fit_coupon` | Design size | Check against purchased part |
|---|---|---|
| 608ZZ blind pocket + push-out hole | Ø22.15 mm × 7.1 mm deep | Bearing should press/slip-fit without cracking; measure bearing OD |
| 8 mm shaft clearance | Ø8.2 mm | Hip shaft / 8 mm rod clears; printed hip shaft or steel rod option |
| M3 clearance / pilot | Ø3.4 / Ø2.6 mm | M3 screw clearance and self-tapping fit in PETG |
| M2 clearance | Ø2.4 mm | Camera/LED mounts and servo horn screws |
| MG996R body gauge | 41.2×20.2 mm pass-through | Measure actual MG996R body; adjust pockets if oversized |
| SG90 body gauge | 23.0×12.4 mm pass-through | Measure actual SG90 body; verify spline/horn fit |

Also dry-fit (no power): lazy Susan 80 OD × 55 ID × 8 mm in `turntable`/base pockets; pan/tilt/
trigger/wing/hip/disc servo cases in their printed pockets; 608ZZ in hip bosses; hinge pins;
apron magnets; blaster fit in the cradle envelope. The CAD clearance checks assume nominal
envelopes; purchased parts vary. Do not force bearings into cracked pockets — ream/scale slightly
and reprint if needed.

## 2. Electrical pre-check (before any servo power)

1. With servo power disconnected, verify adapter voltage, fuse continuity, E-stop NC continuity
   (open when pressed/latched), relay coil/contact behaviour, and all 0 V grounds at the star point.
2. Verify GPIO38 and GPIO39 divider outputs ≤3.3 V at maximum adapter voltage with a meter
   (10 kΩ top / 15 kΩ bottom each; 3.0 V at 5.0 V, ~3.15 V at 5.25 V). Verify GPIO42 pulls up
   to ≤3.3 V through the internal pull-up and goes LOW when FIRE is pressed.
3. Connect logic-only USB charger; confirm 3.3 V at PCA9685 VCC, I2C address 0x40 responds
   (e.g. scan/read), and all PCA9685 channels are at safe pulses. Keep servo rail off/E-stopped.
4. Confirm E-stop press cuts servo rail while ESP32 stays up; ARM off cuts trigger +5 V only;
   ARM on restores trigger +5 V only with E-stop released. See `hardware/wiring/wiring.md`.

## 3. PCA9685 / servo pulse calibration

Firmware uses a PCA9685 at **0x40**, 50 Hz, 12-bit PWM (`ticks ≈ round(us / 20000 × 4096)`), with
PCA9685 VCC = 3.3 V. Pulse limits in firmware are 500–2500 µs. Starting values:

| PCA ch | Servo | Function | Start pulse(s) | Mapping / limits | Bench check |
|---:|---|---|---:|---|---|
| 0 | MG996R | Pan | 1500 center | 8.0 µs/deg, clamp ±80° → 860…2140 µs | Center horn, witness mark; verify pan left/right direction; CAD limit ±80° clears shell/base/apron |
| 1 | MG996R | Tilt | 1500 center | 8.0 µs/deg, clamp −10…+20° → 1420…1660 µs | Center horn; tilt down/up direction; verify clearance at −10/0/+20°; camera/cradle service loop |
| 2 | MG996R | Trigger | 1500 rest, 1050 pull | 250 ms pull only | **Horns off first**; attach pushrod; verify rest releases trigger fully with power off; verify pull force/torque ≥2× margin; padded stops |
| 3 | SG90 | Left wing | 1450 closed, 1650 open | endpoints tune | Closed clears shell/tilt servo; open width target ≈210 mm (CAD 209.95 mm at 23.8°); 0.5 s open target |
| 4 | SG90 | Right wing | 1450 closed, 1650 open | endpoints tune | Same as left; verify mirror direction; hinge pins secure |
| 5 | MG996R | Front-left hip | 1500 neutral | 6.0 µs/deg, ±35° → 1290…1710 µs | On rough rig first; witness mark; leg swings freely without hitting base/other legs/rods |
| 6 | MG996R | Front-right hip | 1500 neutral | same | Verify channel order (ch5 FL, ch6 FR, ch7 rear) matches firmware mapping |
| 7 | MG996R | Rear hip | 1500 neutral | same | Rear smooth skid foot; verify neutral marks |
| 8 | MG996R | Belly disc | 1650 stowed, 1400 extended | ~42.5° crank stroke (stowed 98.5° → extended 56.1°) | **Rough rig with 1.3 kg dummy first**; tune endpoints so stowed disc bottom ≈8 mm above floor and extended lifts feet ≈10 mm without binding; verify over-centre/hard-stop holds with power removed |

Procedure for each channel:
1. Remove horn/linkage; power PCA logic only or current-limited servo rail; command center/rest
   and verify servo twitch-free at rest.
2. Command min/max endpoints from a small test sketch/telemetry; measure horn angles with a
   protractor or mark witness lines; adjust endpoint pulses in `config.h` **before** attaching
   horns. Never rely on firmware limit if mechanical stop is reached sooner.
3. Attach horn at mechanical neutral, verify direction corresponds to commanded sign. If reversed,
   fix mechanically/horn placement or documented calibration constant, not by sending huge pulses.
4. Attach linkage, re-test at low current limited supply, listen/feel for stall/binding; measure
   current; adjust pushrod length/end stops.
5. Trigger-only: with power off (ARM off / E-stop / boot) verify the blaster trigger returns to
   full rest. Then with blaster **unloaded**, test one physical FIRE press while armed/fresh:
   exactly one ~250 ms pull and release; holding FIRE does not repeat; release required after
   arming. Do not load a dart until all safety checks pass.

## 4. Boot and neutral setup (no homing switches)

Firmware does **not** auto-home/hot-move legs or wrist on boot. Before power-up:
- Place all three walking legs on their neutral witness marks (hips 0°) and confirm the belly
  disc is retracted by hand (bottom ≈8 mm above floor) with crank at stowed stop.
- Set pan/tilt near 0°/0° mechanically, wings closed, trigger rest.
- Place on flat marked floor/table (walking only on marked floor); keep 1.5 m leash slack.
- On boot, verify status DISARMED, wings closed, trigger unpowered, disc retracted; no servo
  should jump. If a leg/disc is not at neutral, power down and reposition by hand.

## 5. Camera / eye FOV and camera-to-blaster calibration

The camera module sits behind the right vertical eye slit; in CAD the lens front element is
~20 mm behind the inner shell face at Z282. That recess can act as a tunnel, narrowing the
effective FOV and causing vignette/occlusion. **FOV through the real slit has not been measured.**
Before tracking:
1. Mount the camera/ring on `camera_mount` (front face Y=5.5 mm in CAD), route FPC with tilt/
   pan service loops, and check the slit does not occlude the desired view at pan 0/tilt 0.
   If the slit crops too much, document/rework the right slit or lens mount (do not run tracking
   with an assumed FOV).
2. Measure horizontal/vertical FOV using a checkerboard/known-angle targets or by rotating the
   pan/tilt between two identifiable targets and comparing pixel positions.
3. Record values in a calibration JSON file (schema `ovis1-calibration`, version 1) using the
   tested CLI:

```bash
cd software
PYTHONPATH=. python3 -m ovis.calibrate init --file cal.json --hfov 62 --vfov 48 --width 640 --height 480
PYTHONPATH=. python3 -m ovis.calibrate set  --file cal.json --pan-offset 0.0 --tilt-offset 0.0
PYTHONPATH=. python3 -m ovis.calibrate show --file cal.json
PYTHONPATH=. python3 -m ovis.calibrate map  --file cal.json --pixel 400 200
PYTHONPATH=. python3 -m ovis.calibrate map  --file cal.json --angles 5 -2
```

Fields: `frame_width`, `frame_height`, `hfov_deg`, `vfov_deg`, `camera_to_blaster_pan_deg`,
`camera_to_blaster_tilt_deg`, `notes`. Angle convention: pan positive = right, tilt positive =
up; image y grows down. Offsets are corrections added to camera-derived angles to get blaster
aim, clamped to pan ±80°, tilt −10…+20°; offsets limited to ±45° pan / ±30° tilt by validator.

4. **Blaster aim offset:** with blaster **unloaded**, aim camera at a target, note commanded
   pan/tilt, then use a bore-sight/laser/paper target to find where the blaster points; adjust
   `camera_to_blaster_pan_deg` / `camera_to_blaster_tilt_deg` and re-check. Only load a stock
   foam dart and fire at a safe backstop after the trigger/fire safety checks pass. Record
   actual dart grouping vs aim; foam-dart spread and blaster repeatability may dominate.

## 6. Tracking software parameters (host model; not physically validated)

`software/ovis/tracking.py`: PD tracker with **3% frame deadband**, pan rate limit 60°/s, tilt
rate limit 45°/s, optional acceleration limits 180°/135°/s², target-lost hold 2 s, then slow
scan (12°/s over ±35°). Default frame/FOV values are placeholders until measured. Tune gains
with the simulated synthetic detections and log data first, then on the physical pan/tilt with
the camera and blaster installed; never allow tracking to send walk commands (software tests
prove there is no tracking→walk path).

## 7. Open calibration items (all UNRUN)

- Printed fit coupon dimensions/coupon clearance vs real parts.
- Servo endpoint pulses/current, mechanical stop clearances, wing open width with real horns.
- Trigger mechanical release, pushrod geometry, pull force/torque margin, padded stops.
- Disc stowed gap ≈8 mm, extended lift ≈10 mm, over-centre hold with 1.3 kg; hip neutral marks
  and ±35° swings without collision; speed/turn targets.
- Camera FOV/vignette through slit, camera-to-blaster offset, tracking gains and firing accuracy.
