# Android-18 — compact sentry pod (OVIS-1 design; stationary + Phase-2 walking CAD/source build)

**Repository:** `Android-18` (GitHub: `xerxes0001/Android-18`). **Engineering/design designation:** OVIS-1.

**Start here:** OVIS-1 is an original compact exhibit sentry turret for YantraUtsav '27,
inspired by the supplied reference photo of a white egg-shaped pod with twin vertical eye slits,
side shield wings and three legs. **The compact ~300 mm stationary baseline comes first**, with
an integrated **Phase-2 walking/waist-turn subsystem** in the same package. Face adaptation:
right slit = OV2640/OV5640 camera, left slit = WS2812 ring; side shield wings on vertical hinges;
removable front petal apron; three printed PETG legs.

**What is in this repository:** a complete engineering package for the design — parametric CAD
with printable STL/STEP exports and rendered gallery views, wiring/power/safety/BOM/assembly
docs, ESP32-S3 firmware **source** (uncompiled), and a standard-library Python reference
implementation of the wire protocol, safety/fire controller, walking sequencer, tracking helper
and demo simulator.

**Try it without hardware (host simulation, standard library only):**

```bash
cd software
PYTHONPATH=. python3 -m ovis.showcase
```

This deterministic showcase runs the Python reference model through boot-disarmed, physical
ARM/FIRE, forbidden network keys, forward/turn walking, heartbeat-loss settle, E-stop latch and
recovery, and prints a JSON report. It passes **15/15 host simulation checks**; the committed
output is [`docs/SIMULATION.md`](docs/SIMULATION.md) and
[`docs/simulation_report.json`](docs/simulation_report.json). It is a **host simulation only**,
not firmware or hardware proof. See
[`Quick start`](#quick-start-host-python-only) for the tests, tracking simulator, dashboard and
calibration tool.

> **No Valve/Aperture assets, textures, logos, game audio, paid STLs or other-project code are
> used.** See `LICENSE` and `docs/DESIGN.md`.

## Verification status (read first)

| Area | Status | Evidence |
|---|---|---|
| **CAD geometry / sweeps / clearances / balance** | **PASS — CAD/source verified** | `cad/verification.json`: `PASS_CAD_SOURCE_VERIFIED`, **0 failures**, **16/16 targets true**; 24 watertight/bed-fit STLs; 24 part STEP + 4 assembly STEP; detailed numbers in `docs/MASS_REPORT.md` |
| **Host Python reference software** | **PASS — host unit tests** | `PYTHONPATH=software python3 -m unittest discover -s software/tests -v`: **Ran 94 tests in 0.624 s — OK** (protocol/fire/safety/walking/tracking/sim/showcase/dashboard model only) |
| **Full host showcase simulation** | **PASS — reference model only** | `PYTHONPATH=software python3 -m ovis.showcase`: **15/15 checks**, 1 simulated physical-FIRE shot, 3 model walking steps, 0 telemetry errors; committed in `docs/SIMULATION.md` / `docs/simulation_report.json`; **not** firmware or hardware proof |
| **Gallery images** | Rendered from actual CAD/STL | 11 PNGs in `docs/gallery/`, see `docs/GALLERY.md`; software renders, **not physical photos** |
| **BOM / budget** | Planning caps only; **prices UNVERIFIED** | Stationary caps ₹6,650 + ₹1,200 reserve = **₹7,850 ≤ ₹8,000** (arithmetic only); **walking delta likely over ₹8,000**; no prices/links invented — `BOM.csv`, `docs/BUDGET.md` |
| **Wiring / power / schematic** | Source design only | `hardware/wiring/wiring.md`, `wiring_table.csv`, vector `ovis1_schematic.svg/.pdf`, `hardware/power/power_budget.md`; **unbuilt/unmeasured** |
| **ESP32-S3 firmware** | **UNCOMPILED / UNFLASHED / UNBENCHED** | `firmware/ovis_sentry/` source + `firmware/README.md` bench checklist; PlatformIO/ESP32 toolchain unavailable here |
| **Physical build, printing, bench safety, firing, walking** | **UNRUN / UNVERIFIED** | All physical checks tracked in `docs/OPEN_ISSUES.md`: fit, current/thermal, E-stop/ARM cuts, FIRE release/linkage, 1.3 kg rough-rig gate, over-centre hold, speed/turn, camera FOV |

**Honesty rule used throughout:** CAD/source checks, host Python tests and physical verification
are kept strictly separate. No printed fit, compile, flash, current measurement, safety test,
walking test or supplier price is claimed. Firmware was not compiled; physical hardware was not
built/tested.

## Key specifications (from CAD/design)

- **Height:** 300 ±10 mm stationary/walking stowed (CAD 300.0); lifted on belly disc ≈310 mm.
- **Feet centres:** Ø220 mm, 3 legs at 120°, rear at −Y (270°); foot pads extend outside circle.
- **Base turntable:** base drum Ø130 Z60–120; lazy Susan 80×55×8 Z120–130; shell Z130–300.
- **Shell:** white PLA+ ovoid nominal 150 W × 140 D × 170 H mm, 2 mm wall + ribs; finished loft
  width **150.12 mm**, depth **130.74 mm** (front aperture opens front), height 170.0 mm.
- **Face:** twin vertical slits 10×28 mm at X=±22, Z268–296; right = camera lens, left = WS2812
  ring; camera/lens module sits ~20 mm behind inner shell (FOV/vignette unmeasured); front apron
  Z25–132, remove for live firing.
- **Wings:** vertical hinges (±59.5, −48.5); open 23.8° gives width **209.95 mm** (≈210).
- **Tilt:** axis Z=205 mm, range −10…+20°; cradle outer width 71 mm; right direct-coaxial MG996R,
  left 608ZZ; cradle group COM 7.55 mm from axis (≤15 mm); blaster envelope ≤140×45×90 mm / ≤200 g
  (bookkeeping only; real stock blaster must be weighed/fit-checked).
- **Ballast:** removable steel plate Ø121×3.0 mm, CAD mass **200.6 g**, in base drum.
- **Printed mass estimates (planning factors, not slicer):** stationary **369.8 g** (total
  1031.4 g), walking **405.64 g** (total 1405.25 g); target printed <600 g estimate-only.
  Print bed 220×220×250.
- **Electronics:** one Freenove ESP32-S3-WROOM CAM FNK0085; WPA2 AP single client + MJPEG; UDP
  cmd 4210 + telemetry 4211; PCA9685 16-ch I2C 0x40 on GPIO1 SDA/GPIO2 SCL drives all 9 servos
  (ch0 pan, 1 tilt, 2 trigger, 3 left wing, 4 right wing, 5 FL hip, 6 FR hip, 7 rear hip, 8 disc);
  direct GPIO41 LED ring (via 74AHCT125, ≤25% brightness), GPIO42 FIRE (GPIO42–GND pull-up),
  GPIO38 ARM sense, GPIO39 E-stop sense; GPIO14/21/47 spare; **microSD slot EMPTY** (GPIO38/39 are
  SD_CMD/SD_CLK). Separate 5 V 5 A servo supply → 5 A fuse → latching NC E-stop → servo rail;
  separate USB charger logic; star ground. **Firmware source is uncompiled.**
- **Protocol:** `OVIS1|<crc32hex>|<compact-json>\n`; command `v,seq,token,mode,pan,tilt,flaps,hb`
  + optional `walk` (`none/forward/back/turn_left/turn_right/halt`); reject keys `arm`, `fire`,
  `trigger`, `shoot` at any depth; network can never arm/fire; physical-only one-press = one
  250 ms pull while ARMED; boot disarmed; latching E-stop; heartbeat loss >300 ms freezes/blocks
  until fresh link + ARM off→on cycle; pan ±80°, tilt −10…+20°.
- **Walking:** manual-only edge-triggered; 3 hip MG996R on vertical shafts in 2×608ZZ each + 1
  under-slung disc MG996R via crank r22/link 35 mm + 2 guide rods fixed to Ø90 belly disc; disc
  stowed bottom ~8 mm above floor, extends 18 mm (8 contact +10 lift); always supported on disc
  or all three feet (never two legs); front rubber pads, rear smooth skid; 1.5 m leash with
  18 AWG servo power + physical FIRE + E-stop; targets 2–3 cm/s, ≈20°/step, ~1–1.5 s cycle
  (**theoretical/unmeasured**); rough four-servo rig with secured 1.3 kg dummy before final legs.
  **Walking budget likely exceeds ₹8,000 — see `docs/BUDGET.md`.**

## Repository map

```
BRIEF.md                  supplied build brief (authoritative; not edited)
BOM.csv                   stationary lines S01–S20 + walking delta W01–W09; no invented prices/links
docs/
  DESIGN.md               system/geometry/face adaptation/walking/electronics design + deviations
  PROBLEM_STATEMENT.md    original problem framing
  REFERENCE.md            reference photo notes / originality
  MASS_REPORT.md          generated CAD masses/geometry/balance/verification (est. print factors)
  SAFETY.md               safety case, truth table, interlocks, operating sequence, unrun matrix
  PROTOCOL.md             OVIS1 framing, JSON schema, examples, validation, telemetry
  CALIBRATION.md          fit coupon, servo/disc/trigger/camera calibration procedure
  WALKING.md              Phase-2 walking subsystem, gait, rough rig gate, leash
  SIMULATION.md           deterministic host showcase report (15/15 checks; simulation only)
  simulation_report.json  machine-readable showcase output (events and reference-model values)
  ASSEMBLY.md             printing→stationary→walking assembly instructions & open build details
  PRINTING.md             materials/profiles/STL orientations/slicer checks
  GALLERY.md              gallery image index (actual CAD renders)
  BUDGET.md               cap arithmetic, walking overage warning, cost options
  WIRING.md               pin summary + links to hardware wiring/schematic
  DEMO_SCRIPT.md, JUDGING.md, TROUBLESHOOTING.md, OPEN_ISSUES.md, GITHUB.md
  gallery/*.png           11 rendered images (hero/front/blaster_fit/side/rear/top/walking/under/rig/exploded/parts)
  reference/              supplied reference photo (not used as copied asset)
cad/
  build.py, checks.py, params.py, parts_stationary.py, parts_walking.py, assembly.py, refs.py
  gallery.py, verification.json, README.md
  export -> exports (symlink); exports/stl/*.stl; exports/step/parts/*.step; exports/step/ovis1_*.step
firmware/
  README.md               pin map, conflicts, safety semantics, build/flash steps, UNRUN bench checklist
  ovis_sentry/            platformio.ini; include/config.h, protocol.h, safety.h, servos.h, secrets.h.example;
                          src/protocol.cpp, safety.cpp, servos.cpp, main.cpp  (UNCOMPILED)
hardware/
  wiring/wiring.md, wiring_table.csv (55 nets), generate_schematic.py,
         ovis1_schematic.svg, ovis1_schematic.pdf
  power/power_budget.md   current/stall estimates, fuse/leash/supply analysis
software/
  README.md, requirements.txt
  ovis/                   stdlib core: protocol.py, controller_model.py, tracking.py, detector.py,
                          calibration.py, calibrate.py, dashboard.py, sim.py, showcase.py,
                          logger.py, sounds.py
  tests/                  stdlib unittest suite (94 tests)
  tools/generate_audio.py, audio/*.wav (generated original cues)
tools/render_lib.py       CPU renderer helper for gallery (no external assets)
```

## Quick start (host Python only)

Run these from the repository root:

```bash
cd Android-18

# 1) Host reference tests (stdlib only; passed 94 tests in 0.624 s on build host):
PYTHONPATH=software python3 -m unittest discover -s software/tests -v

# 2) Full deterministic host showcase (safety/fire/walking/link-loss/E-stop; no hardware):
PYTHONPATH=software python3 -m ovis.showcase

# 3) Headless tracking simulation (synthetic person + fake robot link; add --demo-physical-fire):
PYTHONPATH=software python3 -m ovis.sim --headless --seconds 10
PYTHONPATH=software python3 -m ovis.sim --headless --seconds 10 --demo-physical-fire

# 4) Local dashboard (bind 127.0.0.1; no fire/arm controls):
PYTHONPATH=software python3 -m ovis.dashboard --host 127.0.0.1 --port 8080
# On this phone, open http://127.0.0.1:8080 in the phone browser.

# 5) Camera calibration tool example:
PYTHONPATH=software python3 -m ovis.calibrate --help
```

Optional webcam/detection/dashboard packages are listed in `software/requirements.txt`; the build
host lacked mediapipe/OpenCV/PySide6/pytest etc., so only headless/stdlib paths and unit tests were
run. There is no visible browser here; the dashboard was exercised via `DashboardCore` tests, not
in a live browser.

## CAD, gallery and schematic commands

```bash
# Full CAD export + verification (~389 s recorded; one heavy job at a time on this phone):
PYTHONPATH=cad python3 cad/build.py

# Gallery from actual CAD/STL (~70 s):
PYTHONPATH=cad:tools python3 cad/gallery.py

# System/safety schematic SVG + PDF:
python3 hardware/wiring/generate_schematic.py
```

Firmware build/flash (not performed here; requires PlatformIO/ESP32 toolchain):

```bash
cd firmware/ovis_sentry
cp include/secrets.h.example include/secrets.h   # edit WPA2 password
pio run                                         # UNRUN in this build host
pio run -t upload                               # UNRUN
pio device monitor -b 115200
```

## Safety and scope limits (short form)

Stock blaster + stock foam darts only; physical FIRE button only (no network arm/fire); remove
front apron for live firing; never aim at people/eyes; walking only on flat marked floor within
1.5 m leash. E-stop cuts all servo +5 V in hardware while logic stays powered; ARM relay cuts
trigger +5 V only; boot disarmed; heartbeat >300 ms freezes aim/blocks fire/walk until fresh link
and ARM off→on cycle. Worst-case simultaneous servo stall is estimated >5 A. See `docs/SAFETY.md`
and `docs/OPEN_ISSUES.md` before any physical bring-up.

## License

MIT — see `LICENSE`; original OVIS-1 design/documentation; supplied `BRIEF.md` and reference photo
belong to their author and are not relicensed as third-party assets.
