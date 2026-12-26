# OVIS-1 mass, balance and CAD verification report

> **Scope:** generated from `cad/checks.py` / `cad/build.py` using CAD volumes and planning factors. **No printed part, servo, bearing or power measurement has been made on physical hardware.** Print factors are planning assumptions (shell/display 0.32; structural 0.48; TPU pads 0.90), not slicer-generated masses. Weigh every printed part and all purchased hardware before bench/walking tests.

**CAD/source status:** `PASS_CAD_SOURCE_VERIFIED` — `0` CAD check failures.

## Geometry summary

- Stationary overall bbox: `[-114.29, 114.29, -127.0, 72.56, 0.0, 300.0]` mm; height `300.0` mm (target 300 ± 10 mm).
- Foot centres: Ø`220.0` mm at angles `{'front_right': 30.0, 'front_left': 150.0, 'rear': 270.0}`; foot pads extend beyond the centre circle (rear tip at y=-127.0 mm).
- Shell nominal `[150.0, 140.0, 170.0]` mm (W×D×H); finished loft bbox `[-75.44, 74.68, -70.44, 60.3, 130.0, 300.0]` mm → width `150.12` mm, depth `130.74` mm (front service/eye aperture opens the front, so depth is less than nominal), height `170.0` mm.
- Wings closed bbox `[-81.14, 81.14, -51.7, 30.0, 156.0, 278.0]` mm; open at `23.8`° gives width `209.95` mm (target ≈210 mm).
- Walking stowed height `300.0` mm; lifted on belly disc height `310.0` mm (target ≈310 mm = 300 + 10 mm body lift).
- Belly disc: Ø`90.0` mm hidden under Ø`130.0` mm base; stowed Z `[8.0, 32.0]`; extended Z relative body `[-10.0, 14.0]`; world min Z when lifted `-0.0` mm; feet lift to Z `10.0` mm.
- Guide rods: Ø6 mm × 104 mm, Z `[8.0, 112.0]` stowed, `[-10.0, 94.0]` extended relative body; engagement in fixed bushings (Z `[59.0, 82.0]`) = `23.0` mm stowed / `23.0` mm extended.
- Base steel ballast plate: Ø121 × 3.0 mm, CAD mass `200.6` g (bbox `[-60.07, 60.07, -60.09, 60.5, 64.0, 67.0]` walking Z64–67); 200 g requirement is in the **base drum**. No trim ballast is needed in the cradle.

## Printed parts (one STL per unique body; qty included in estimated mass)

| STL | Material | Qty | Volume (cm³) | Est. mass (g) | Sorted dims (mm) | Bed 220×220×250 | Watertight (STL) |
|---|---|---:|---:|---:|---|---|---|
| `shell_left` | PLA+ | 1 | 64.15 | 25.5 | [75.24, 130.74, 170.0] | yes | yes |
| `shell_right` | PLA+ | 1 | 61.82 | 24.5 | [74.48, 130.74, 170.0] | yes | yes |
| `wing_left` | PLA+ | 1 | 22.64 | 9.0 | [24.84, 81.7, 122.0] | yes | yes |
| `wing_right` | PLA+ | 1 | 22.64 | 9.0 | [24.84, 81.7, 122.0] | yes | yes |
| `turntable` | PETG | 1 | 41.86 | 25.5 | [10.0, 100.0, 100.0] | yes | yes |
| `tilt_yoke` | PETG | 1 | 41.72 | 25.4 | [80.0, 87.0, 89.0] | yes | yes |
| `cradle` | PETG | 1 | 169.37 | 103.3 | [71.0, 102.0, 129.7] | yes | yes |
| `camera_mount` | PLA+ | 1 | 5.83 | 2.3 | [5.5, 44.0, 58.0] | yes | yes |
| `front_apron` | PLA+ | 1 | 20.13 | 8.0 | [3.0, 77.0, 107.0] | yes | yes |
| `base_drum` | PETG | 1 | 162.76 | 99.2 | [60.0, 130.0, 130.0] | yes | yes |
| `leg_stationary` | PETG | 3 | 20.85 | 38.1 | [26.0, 60.0, 78.0] | yes | yes |
| `foot_pad_stationary_optional` | TPU | 3 | 1.26 | 4.1 | [2.0, 22.0, 30.0] | yes | yes |
| `fit_coupon` | PETG | 1 | 37.93 | 23.1 | [8.0, 70.0, 90.0] | yes | yes |
| `base_drum_walk` | PETG | 1 | 160.39 | 97.8 | [80.0, 130.0, 130.0] | yes | yes |
| `walking_leg` | PETG | 3 | 16.27 | 29.7 | [26.0, 38.0, 90.0] | yes | yes |
| `foot_pad_walking` | TPU | 3 | 1.24 | 4.1 | [2.0, 22.0, 30.0] | yes | yes |
| `belly_disc` | PETG | 1 | 59.88 | 36.5 | [24.0, 90.0, 90.0] | yes | yes |
| `guide_bushing` | PETG | 2 | 1.31 | 1.6 | [14.0, 14.0, 23.0] | yes | yes |
| `disc_crank` | PETG | 1 | 1.05 | 0.6 | [4.0, 16.0, 34.0] | yes | yes |
| `disc_link` | PETG | 1 | 0.91 | 0.6 | [4.0, 8.0, 43.0] | yes | yes |
| `hip_shaft` | PETG | 3 | 1.26 | 2.3 | [7.8, 7.8, 36.0] | yes | yes |
| `walk_test_rig` | PETG | 1 | 242.59 | 129.4 | [28.0, 190.0, 190.0] | yes | yes |
| `dummy_weight_tray` | PETG | 1 | 99.91 | 53.3 | [30.0, 120.0, 160.0] | yes | yes |
| `leash_pendant` | PETG | 1 | 62.61 | 33.4 | [32.0, 54.0, 82.0] | yes | yes |

Note: `foot_pad_stationary_optional` is an optional TPU pad STL; the stationary leg already includes an integrated printed foot so the optional pad is not placed in the stationary assembly floor plane. Walking pads are separate TPU parts placed under the walking leg feet (leg foot bottom Z2, pad Z0–2). `walk_test_rig`, `dummy_weight_tray`, `disc_crank`, `disc_link` and `leash_pendant` are Phase-2/rig parts and are not part of the stationary baseline robot.

## Robot mass and static balance (CAD estimate)

| Configuration | Printed total (g) | Reference/hardware (g) | Total (g) | COM XYZ (mm) | Support-triangle margin (mm) | Disc-support margin (mm) |
|---|---:|---:|---:|---|---:|---:|
| stationary | 369.8 | 661.6 | 1031.4 | `[2.6, 0.36, 145.64]` | 52.92 | 42.37 |
| walking | 405.64 | 999.6 | 1405.25 | `[1.94, 1.24, 124.67]` | 53.76 | 42.7 |
| rough rig | 258.1 | 1638.0 | 1896.1 | `[0.02, 0.73, 111.36]` | 54.27 | 44.27 |

- Support triangle inradius = `55.0` mm. Positive margin = COM projected inside the triangle of the three foot centres; walking-on-disc margin = 45 mm minus COM radial offset.
- Stationary/walking masses include the 200 g-class base steel plate (actual CAD mass in geometry section), servos, bearings, camera/LED, electronics board envelopes, guide rods and the 200 g **blaster bookkeeping envelope**. They exclude external wall adapters, USB charger, relay/fuse/E-stop packaging and the 1.5 m leash (not carried by the robot).
- Rough rig mass includes the three hip servos + disc servo, six 608ZZ bearings, guide rods, printed rig/tray/legs and the 1.3 kg dummy block; it excludes the external supply/leash.

### Material split (placed robot parts)

- **stationary**: PLA+ 78.2 g, PETG 291.5 g
- **walking**: PLA+ 78.2 g, PETG 323.3 g, TPU 4.1 g
- **rough rig**: PETG 254.0 g, TPU 4.1 g

### Tilt cradle group (cradle + camera mount + trigger servo + camera/LED refs + blaster ref)

- Mass `377.56` g; COM (Y,Z) = `[6.56, 208.73]` mm; tilt axis at `[0.0, 205.0]` mm; distance `7.55` mm (target ≤ 15 mm) → `within target`; trim ballast used `0.0` g.
- The 200 g base plate is intentionally not part of the cradle group; the cradle counterweight pocket is only for optional small trim ballast if the assembled blaster/trigger/camera COM moves outside 15 mm.

## Reference component masses used (bookkeeping values)

| Reference | Category | Mass (g) | Note |
|---|---|---:|---|
| `pan_mg996r` | servo | 55.0 | vertical; case Z80-116, spline/horn into turntable pocket |
| `tilt_mg996r` | servo | 55.0 | direct coaxial on right yoke arm; case inside right wing; spline through arm into cradle pivot |
| `trigger_mg996r` | servo | 55.0 | on cradle bridge Z248; horn/pushrod to blaster trigger |
| `tilt_608zz_left` | bearing | 12.0 |  |
| `wing_sg90_right` | servo | 9.0 | vertical at hinge, below wing; horn/coupler reaches wing barrel bottom |
| `wing_sg90_left` | servo | 9.0 | vertical at hinge, below wing; horn/coupler reaches wing barrel bottom |
| `wing_hinge_pin_right` | hinge_pin | 3.0 |  |
| `wing_hinge_pin_left` | hinge_pin | 3.0 |  |
| `pca9685` | electronics | 12.0 | base lower layer, above ballast plate, below servos |
| `esp32_s3_cam_board` | electronics | 18.0 | envelope 50x25x8; camera head on FPC to cradle |
| `74ahct125_level_shifter` | electronics | 5.0 | LED ring data level shifter; ≤25% brightness in firmware |
| `buck_5v_3v3` | electronics | 8.0 | stack/module envelope assumption; verify against purchased board |
| `ballast_200g_stationary` | ballast | 200.6 | same 200 g plate on stationary base floor (Z63.5-66.5) |
| `camera_module_ov2640` | camera | 10.0 | behind right eye slit; FPC tail to ESP32 board in base |
| `camera_lens_tube` | camera | 2.0 | front element ~20 mm behind inner shell at Z282 |
| `ws2812_ring` | led | 5.0 | behind left eye slit on camera-mount bar; 74AHCT125 level shifted |
| `blaster_envelope_140x45x90` | blaster | 200.0 | bookkeeping envelope only; physical blaster must be weighed and fit-checked |
| `hip_mg996r_front_right` | servo | 55.0 | vertical inside walking base; spline down to hip coupler |
| `hip_mg996r_front_left` | servo | 55.0 | vertical inside walking base; spline down to hip coupler |
| `hip_mg996r_rear` | servo | 55.0 | vertical inside walking base; spline down to hip coupler |
| `disc_mg996r` | servo | 55.0 | under-slung below base floor; case Z39.3-59.0, shaft +X to crank |
| `hip_608zz_front_right_1` | bearing | 12.0 |  |
| `hip_608zz_front_right_2` | bearing | 12.0 |  |
| `hip_608zz_front_left_1` | bearing | 12.0 |  |
| `hip_608zz_front_left_2` | bearing | 12.0 |  |
| `hip_608zz_rear_1` | bearing | 12.0 |  |
| `hip_608zz_rear_2` | bearing | 12.0 |  |
| `guide_rod_0` | guide | 23.0 |  |
| `guide_rod_1` | guide | 23.0 |  |
| `ballast_200g_walking` | ballast | 200.6 | Ø121 x 3.0 steel plate with hip-coupler holes and side-arm notches; ~200 g |
| `rig_dummy_1p3kg` | rig_dummy | 1300.0 | placed in dummy_weight_tray sitting at Z116 above four walking servos |

## Reference counts

- Stationary: 5 servos (3× MG996R + 2× SG90) plus pan/tilt/trigger; categories `{'servo': 5, 'bearing': 1, 'hinge_pin': 2, 'electronics': 4, 'ballast': 1, 'camera': 2, 'led': 1, 'blaster': 1}`.
- Walking: 9 servos = 7× MG996R + 2× SG90; categories `{'servo': 9, 'bearing': 7, 'hinge_pin': 2, 'electronics': 4, 'guide': 2, 'ballast': 1, 'camera': 2, 'led': 1, 'blaster': 1}`.

## Checks included in `cad/verification.json`

- BRep validity/single-solid/bed-fit for every printable STL; STL watertightness/winding/volume.
- Static part-part, reference-part and reference-reference clearances for stationary, walking and rough rig.
- Tilt sweep −10°/0°/+20° (cradle, camera mount, trigger servo, camera/LED refs, blaster envelope) vs shell/yoke/turntable/base/apron/wings.
- Pan sweep ±80° of upper assembly vs base/legs/apron.
- Wing closed/open vs shell, tilt servo and wing-servo refs; walking hip leg ±35° swing vs base/other legs/rods.
- Belly-disc stowed/extended and crank/link kinematic collision checks; guide-rod engagement and lifted-height calculation.
- Static COM/support-triangle and disc-support calculations; cradle tilt-axis COM; target checks.

## Explicitly NOT verified by these CAD checks

- No STL has been printed; dimensional fit, warping and layer strength are unverified
- No servo, bearing, shaft, magnet, switch, fuse, relay, PCA9685 or ESP32 hardware was measured or powered
- Firmware was not compiled or flashed here (PlatformIO/toolchain unavailable)
- Stationary bench, FIRE linkage, E-stop/ARM hardware cut, current/thermal and walking speed/turn/1.3 kg rig tests are unrun
- External inline fuse/E-stop/relay/5 V 5 A adapter packaging is not modelled inside the base
- Camera lens sits behind the narrow eye slit; FOV/vignette and cable routing through the pan/tilt joints need bench validation

