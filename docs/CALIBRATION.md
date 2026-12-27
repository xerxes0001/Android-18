# OVIS-1 mechanical, launcher, servo and camera calibration

> **All calibration procedures below are UNRUN on physical hardware.** Pulse defaults and launch
> timings in `firmware/ovis_sentry/include/config.h` are conservative planning values, not measured
> endpoints. Calibrate with **servo horns/linkages and flywheels removed** and current-limited
> supplies first; attach horns/flywheels only after verifying direction, endpoints, limits and
> mechanical release/retention.

## 1. Fit coupon, printed parts and purchased-part verification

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
feed/wing/hip/disc servo cases in their printed pockets; 608ZZ in hip bosses; hinge pins; apron
magnets; **`launcher_mount`** (PETG) against the cradle floor/bulkhead: two Ø21.2 mm motor bores
must accept the selected Ø20×22 mm planning-envelope motors without forcing, the center dart slot
must be clear, the 55 mm-wide foot must align with the 4× M3 pilot holes at X±23.5/Y30,46, and the
U-channel guide (inner rails ±6.8 mm, outer ±8.3 mm, floor Z197.5–198.5, Y0–63) must be smooth and
snag-free for a 12.7 mm foam dart. Verify flywheel hub/collet/set-screw retention on the actual
motor shafts and that the wheels (Ø26 × 9 mm) clear the mount/front aperture over full tilt range
(CAD planning dry gap 11.6 mm at X±18.8, Y63.5–72.5, Z205). The CAD clearance checks assume nominal
envelopes; purchased parts vary. Do not force bearings/motors into cracked pockets — ream/scale
slightly and reprint if needed.

## 2. Electrical pre-check (before any servo or motor power)

1. With all loads disconnected, verify adapter voltages, fuse continuity (5 A servo, 6 A motor),
   **2-pole E-stop** NC continuity on **both** poles (both open when pressed/latched), **2-pole
   ARM relay** coil/contact behavior, and all 0 V grounds at the single star point.
2. Verify GPIO38 and GPIO39 divider outputs ≤3.3 V at maximum adapter voltage with a meter
   (10 kΩ top / 15 kΩ bottom each; 3.0 V at 5.0 V, ~3.15 V at 5.25 V). Verify GPIO42 pulls up
   to ≤3.3 V through the internal pull-up and goes LOW when FIRE is pressed; verify the 100 nF
   debounce cap is fitted. Verify GPIO47/driver PWM input is held LOW by the 100 kΩ pulldown when
   the ESP32 is unpowered/reset and that the driver accepts 3.3 V PWM.
3. Connect logic-only USB charger; confirm 3.3 V at PCA9685 VCC (and driver logic VCC per board),
   I2C address 0x40 responds (e.g. scan/read), and all PCA9685 channels are at safe pulses. Keep
   servo and motor rails off/E-stopped.
4. Confirm E-stop press cuts **both** the servo +5 V rail (pole A) and motor +5 V rail (pole B)
   while ESP32/PCA logic stays up; ARM off cuts **both** feed MG996R +5 V (relay pole A NO) and
   motor driver VM (relay pole B NO) while pan/tilt/wings/hips/disc remain powered from the
   E-stop servo rail; ARM on restores both only with E-stop released. Verify GPIO38 senses the
   relay-switched feed +5 V rail and GPIO39 senses the E-stop-switched servo rail. Note the motor
   fuse/E-stop pole B loss is **not** separately sensed. See `hardware/wiring/wiring.md`.
5. Verify motor driver rating/heat sink/flyback protection and polarities before connecting motors;
   check 1500 µF motor bulk cap and 100 nF across each motor terminal, 2200 µF servo bulk cap.
   Never connect more than 5.25 V to any 5 V rail; confirm adapter voltage under load.

## 3. Twin-flywheel launcher bench calibration (all UNRUN)

Use a current-limited 5 V bench supply (or verified motor adapter with current meter), **wheels
removed first**, non-lethal foam darts only, eye protection and a physical wheel guard for any
spinning test. Keep hands/hair/cables clear of the nip at X=0, Z205.

1. **Motor direction and current, wheels removed:** verify GPIO47 PWM=0 (driver off) at boot/reset,
   then command 255/100% only during the launch sequence. Verify both motors run freely at 5 V,
   measure each and pair start/run current, driver temperature after short runs, and confirm one
   channel/motor is reversed so the two rims will counter-rotate and drive a foam dart along +Y.
   Check 6 A motor fuse holds normal spin-up; do not exceed driver/fuse/wire ratings.
2. **Wheel fit, retention and guard:** fit flywheels with verified hubs/set screws/collets, verify
   concentricity/balance/no rub at the 11.6 mm dry gap and Y63.5–72.5/Z205 position, fit the wheel
   guard/containment, then re-check motor current/noise at low duty if possible. Never run loose,
   cracked, warped or unbalanced wheels; stop immediately on vibration/rubbing.
3. **Feed/pusher linkage:** with **motors unpowered/disconnected** and dart unloaded, verify feed
   MG996R on PCA ch2 moves from rest (`1500 µs`) to push (`1050 µs`) and back, that the pushrod
   advances a single foam dart smoothly along the U-channel into the nip region and retracts
   clear, and that the linkage returns fully to rest when ARM is off/E-stop/boot (feed +5 V
   removed). Adjust pushrod/end stops for no binding/stall; measure peak feed current.
4. **Sequence timing (motors off first, then guarded wheels):** with a foam dart staged only after
   dry checks, issue one physical FIRE press while ARMED/fresh/no-E-stop (or observe telemetry
   `launch_phase`, `flywheel_on`, `feed_active`, `launch_remaining_ms` with logic bench test).
   Verify source sequence: **spinup 350 ms (motors on, feed rest) → feed 250 ms (motors on, pusher
   push) → coast 150 ms (motors on, pusher rest) → idle (motors off)**, total 750 ms; shots
   increments at feed-phase start; holding FIRE does not repeat; new press during active sequence
   is ignored; release during spinup still completes latched launch; E-stop/heartbeat loss/ARM
   loss aborts immediately. Tune timings only after logging real spin-up RPM/current, feed travel
   and dart speed; document changed constants in `config.h` and Python model.
5. **Live foam-dart test only after all bench checks:** guarded, backstopped, eye protection,
   apron removed, one standard 12.7×72 mm foam dart at a time. Measure dart speed/consistency,
   feed reliability, wheel/motor/driver temperature, current and containment. **No metal, hard or
   damaged projectiles; no firing at people/animals/eyes/property.** If wheels bog/stall, dart
   jams or anything overheats, stop and investigate — do not raise fuse ratings or bypass guards.

## 4. PCA9685 / servo pulse calibration

Firmware uses a PCA9685 at **0x40**, 50 Hz, 12-bit PWM (`ticks ≈ round(us / 20000 × 4096)`), with
PCA9685 VCC = 3.3 V. Pulse limits in firmware are 500–2500 µs. Starting values:

| PCA ch | Servo | Function | Start pulse(s) | Mapping / limits | Bench check |
|---:|---|---|---:|---|---|
| 0 | MG996R | Pan | 1500 center | 8.0 µs/deg, clamp ±80° → 860…2140 µs | Center horn, witness mark; verify pan left/right direction; CAD limit ±80° clears shell/base/apron |
| 1 | MG996R | Tilt | 1500 center | 8.0 µs/deg, clamp −10…+20° → 1420…1660 µs | Center horn; tilt down/up direction; verify clearance at −10/0/+20°; camera/cradle/launcher service loops |
| 2 | MG996R | **Feed/pusher** | 1500 rest, 1050 push | **250 ms push only during feed phase** | **Horns/linkage off first**; verify rest releases pusher fully with feed +5 V off; attach pushrod; verify dart feed/retract, no binding, ≥2× torque margin; padded stops |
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
5. Feed/pusher-only, dart **unloaded**, motors disabled: with power off (ARM off / E-stop / boot)
   verify the pusher returns to full rest. Then with physical FIRE while armed/fresh verify the
   latched 350/250/150 ms sequence commands feed push only during the middle 250 ms phase and
   returns to rest; holding FIRE does not repeat; release required after arming. Do not load a dart
   until all safety checks pass.

## 5. Boot and neutral setup (no homing switches)

Firmware does **not** auto-home/hot-move legs or wrist on boot. Before power-up:
- Place all three walking legs on their neutral witness marks (hips 0°) and confirm the belly
  disc is retracted by hand (bottom ≈8 mm above floor) with crank at stowed stop.
- Set pan/tilt near 0°/0° mechanically, wings closed, feed/pusher rest, flywheel motors off,
  launcher U-channel empty and clear; confirm wheel guard fitted if any powered run will occur.
- Place on flat marked floor/table (walking only on marked floor); keep 1.5 m leash slack.
- On boot, verify status DISARMED, wings closed, feed unpowered/rest, motor PWM off, disc retracted;
  no servo or motor should jump. If a leg/disc is not at neutral, power down and reposition by hand.

## 6. Camera / eye FOV and camera-to-launcher aim calibration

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
`camera_to_blaster_tilt_deg`, `notes`. **Legacy naming note:** the JSON field names
`camera_to_blaster_*` are retained in the calibration tool/tests for compatibility, but in the
twin-flywheel design they mean the **camera-to-launcher-axis angular correction** (aim offset to
the foam-dart launch axis at X=0, Z205, +Y). Angle convention: pan positive = right, tilt positive
= up; image y grows down. Offsets are corrections added to camera-derived angles to get launcher
aim, clamped to pan ±80°, tilt −10…+20°; offsets limited to ±45° pan / ±30° tilt by validator.

4. **Launcher aim offset:** with launcher **unloaded and motors off**, aim camera at a target,
   note commanded pan/tilt, then use a bore-sight/paper target aligned with the U-channel/launch
   axis to find where the launcher points; adjust `camera_to_blaster_pan_deg` /
   `camera_to_blaster_tilt_deg` and re-check. Only load a standard foam dart and launch at a safe
   guarded/backstopped range after the feed/flywheel/safety checks pass. Record actual dart
   grouping vs aim; foam-dart spread, flywheel speed and launcher repeatability may dominate.

## 7. Tracking software parameters (host model; not physically validated)

`software/ovis/tracking.py`: PD tracker with **3% frame deadband**, pan rate limit 60°/s, tilt
rate limit 45°/s, optional acceleration limits 180°/135°/s², target-lost hold 2 s, then slow
scan (12°/s over ±35°). Default frame/FOV values are placeholders until measured. Tune gains
with the simulated synthetic detections and log data first, then on the physical pan/tilt with
the camera and launcher installed; never allow tracking to send walk commands (software tests
prove there is no tracking→walk path).

## 8. Open calibration items (all UNRUN)

- Printed fit coupon dimensions/coupon clearance vs real parts; `launcher_mount` motor-bore/dart
  slot/U-channel fit; flywheel hub retention/concentricity/balance and guard/containment.
- Motor model/RPM/current/inrush, driver current/thermal/3.3 V PWM/GPIO47 boot state, counter-
  rotation direction, flywheel spin-up time/nip compression, feed pushrod linkage/travel/release
  and foam-dart speed/accuracy/grouping; 350/250/150 ms timings are planning assumptions only.
- Servo endpoint pulses/current, mechanical stop clearances, wing open width with real horns.
- Feed/pusher mechanical release with power off, pushrod geometry, force/torque margin, padded
  stops; captive trim ballast mass/retention and actual cradle COM after weighing parts.
- Disc stowed gap ≈8 mm, extended lift ≈10 mm, over-centre hold with 1.3 kg; hip neutral marks
  and ±35° swings without collision; speed/turn targets; second 18 AWG motor-pair leash rating if
  launching while walking.
- Camera FOV/vignette through slit, camera-to-launcher offset, tracking gains and firing accuracy.
