# OVIS-1 — design inputs, reference photo and originality

## Supplied design inputs

This repository was built from three user-supplied inputs:

1. **Full brief** — a 520 mm, three-board, stepper-driven sentry-pod concept with a tripod, pan/tilt cradle, sliding wings, camera/eye, audio and a laptop tracker (12 V architecture).
2. **Compact brief** — a 300 mm, single ESP32-S3-WROOM CAM, servo-driven tabletop pod with an ₹8,000 cap, no handheld controller, physical FIRE button on a cable, latching emergency stop and laptop dashboard.
3. **Reference photo** — one JPEG of a white egg-shaped pod on three legs, with twin vertical dark eye slits, large white side shield wings opened on dark hinge arms, and a white front petal fairing reaching toward the floor.

The photo is stored at [`reference/reference_photo.jpg`](reference/reference_photo.jpg) exactly as received, for design reference only. It is **not** a photograph of OVIS-1 and no claim is made about the object in it, its maker or its provenance.

## How the inputs were resolved

The two briefs disagree on size, budget, architecture and drive train. OVIS-1 uses the **compact brief as the baseline** (height 300 mm, one camera board, servos, ₹8,000 target, tabletop) and borrows the **full brief's engineering rigour** wherever it does not conflict: explicit safety state machine, hardware power cuts, heartbeat timeout, protocol validation, camera calibration, PD tracking with target-lost behaviour, webcam-only simulation, CSV logging, fit coupons, automated checks, assembly/printing/safety/judging documentation.

The user later added a **walking and waist-turn subsystem** (three MG996R hip axes on 608 bearings, hidden belly disc with crank and two guide rods driven by a fourth MG996R, manual dashboard walking, heartbeat-loss settle, 1.5 m 18 AWG/FIRE/E-stop leash, 1.3 kg rough-frame test before final legs). This addendum is recorded in `BRIEF.md` and implemented as a Phase 2 extension after the stationary turret package. It raises the walking servo count to seven MG996R + two SG90 and likely overruns the original ₹8,000 budget target; see `BOM.csv`, `docs/BUDGET.md` and `docs/OPEN_ISSUES.md`. The final design uses the PCA9685 for all nine servos, and the stationary baseline also uses it (in the stationary BOM/cap) rather than direct GPIO PWM.

### Conflict table

| Topic | Full brief | Compact brief | OVIS-1 decision |
|---|---|---|---|
| Height / footprint | 520 mm / Ø360 feet | 300 mm / Ø220 feet | Compact: 300 ± 10 mm / Ø220 feet |
| Boards | 3 boards + handheld | 1 ESP32-S3-WROOM CAM | One ESP32-S3-WROOM CAM; PCA9685 PWM expander for all 9 servos (stationary baseline also uses it, stationary BOM/cap) |
| Pan / tilt drive | NEMA 17 + A4988 | MG996R servos | MG996R servos |
| Pan/tilt limits | ±90° / −15…+25° | ±80° / −10…+20° | Compact limits |
| Wings | Sliding racks | SG90-hinged flaps | Hinged white shield panels, one SG90 each; open width ≈210 mm |
| Firing | ARM + held FIRE on controller/dashboard | Physical FIRE on cable, nothing over Wi-Fi | Physical-only FIRE, one new press starts one latched twin-flywheel launch sequence: spin-up 350 ms → feed pulse 250 ms → coast 150 ms (total 750 ms); dashboard/network has no fire/arm fields |
| E-stop / ARM | E-stop cuts all motor/servo power; separate key cuts servo power | Latching E-stop cuts all servo power; ARM cuts launcher/feed power | Latching **2-pole** NC E-stop cuts both 5 V servo and 5 V motor rails; physical ARM key feeds a **2-pole/DPST-NO** relay coil from the E-stop rail, gating feed MG996R +5 V and motor driver VM; logic stays powered on USB charger; motor rail/fuse not separately sensed |
| Heartbeat loss | 300 ms stops motion and disarms | 300 ms freezes aim and blocks fire until ARM cycled | 300 ms freeze + disarm; reconnection never re-arms; walking settles on disc |
| Camera / eye | OV5640 + LED ring, single front slot | OV2640/OV5640, camera in ring behind front slot | Twin-slit face from reference photo: right slit camera lens, left slit WS2812 ring (documented adaptation) |
| Launcher / projectile | Blaster up to 200×55×120, 450 g | Blaster up to 140×45×90, 200 g, single-shot stock | User-requested redesign: twin counter-rotating 5 V brushed-motor flywheel launcher + feed/pusher in printed PETG `launcher_mount`; foam darts only; motor/RPM/flywheel/feed assumptions documented; no metal projectiles |
| Audio | Onboard I2S MAX98357A | Laptop speaker | Laptop speaker; original WAVs generated for dashboard |
| Walking | Not present | Not present | Phase 2 addendum: 3 hip MG996R + 1 disc MG996R, hidden belly disc, 1.5 m leash, 1.3 kg rough-frame gate |

## Originality boundaries

- All CAD geometry, source code, documentation and rendered images were created for OVIS-1 in this repository. No Valve/Aperture 3D model, texture, branding, logo, game audio, voice lines or paid STL is included or traced.
- OVIS-1 does not use the wordmark, face plate, reticle logo or two-tone colour scheme of any game turret. Its identity is the white ovoid pod, twin vertical slit "face", side shield wings and petal apron seen in the supplied reference, with an original name and original sound files.
- The external reference project mentioned in the briefs was used as **architecture context only** (one ESP32-S3 camera board, MJPEG over a private WPA2 AP, laptop-side MediaPipe tracking). No code, assets or CAD from it were copied. Its MIT notice is not reproduced because no portion was reused.
- Other projects/repositories are not part of OVIS-1; no CAD geometry, code, textures, audio or assets from them are included.

## Visual identity extracted from the photo

| Photo feature | OVIS-1 implementation |
|---|---|
| White egg/ovoid pod | Nominal 150 W × 140 D × 170 H mm white PLA+ shell, 2 mm wall with inner ribs, split into left/right printed halves for the bed; seam joining/retention is a build-time detail not fully modelled in CAD |
| Twin dark vertical eye slits | Two rounded vertical front slots high on the shell; right slit carries the OV2640/OV5640 camera lens window, left slit the WS2812 eye ring — both on the tilting cradle |
| Large white side shield wings, dark hinges | Two egg-slice shield panels on vertical hinges, SG90 driven; closed bbox width 162.3 mm, opening 23.8° gives ≈209.95 mm overall width |
| White front petal reaching toward the floor | Removable `front_apron` petal fairing from the lower shell to about Z=25 mm; **display only — remove before live firing** so the front service aperture and foam-dart launch path are clear (wheel guard/eye protection still required) |
| Three legs | Three printed PETG legs on a Ø220 mm circle, 120° apart, one foot toward −Y; Phase 2 turns them into walking legs on vertical hip axes with 608ZZ bearings |
| Tabletop scale | 300 mm height; feet, apron and belly disc all inside the table footprint envelope; intended for a marked tabletop/floor area with a backstop |
| Black inner mechanics | Dark printed hinge arms, camera bezel, dark eye baffles and leg pads against the white shell; no exposed bright internals in display pose |

No logo or brand wordmark is printed on the shell; OVIS-1 is laser-etched or labelled only on the underside base if desired.
