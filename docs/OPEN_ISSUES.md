# OVIS-1 open issues and unverified items

This is the tracked list of what is **not** done/verified. Nothing here is a claim of physical
success. The repository build host had no PlatformIO/ESP32 toolchain, no GUI/browser, limited
RAM/disk, and no physical OVIS-1 hardware. See `README.md` for what *is* verified.

## 1. Firmware/toolchain (highest priority before power-up)

- [ ] **Firmware UNCOMPILED/UNFLASHED/UNBENCHED:** PlatformIO and ESP32-S3 Arduino framework were
      unavailable. `firmware/ovis_sentry/` is reference source reviewed statically; compile
      errors/API drift are possible. First action on a dev host: install PlatformIO, run
      `pio run -d firmware/ovis_sentry`, fix errors, then bench-test with horns removed.
- [ ] Confirm exact **Freenove ESP32-S3-WROOM CAM FNK0085** board revision, PSRAM config
      (`qio_opi`), camera connector/pin map (assumed DVP GPIO4–18) and PCA9685 I2C pins GPIO1/2.
      Board/camera pin map was not physically inspected.
- [ ] Verify `platformio.ini` library version pins resolve (`Adafruit PWM Servo Driver Library`,
      `ArduinoJson`, `Adafruit NeoPixel`) and compile with the installed ESP32 platform.
- [ ] Verify ArduinoJson v7 duplicate-key/trailing-input/numeric-coercion behavior and
      `Adafruit_PWMServoDriver` v3 `begin()`/Wire/`setOscillatorFrequency` API on the real
      toolchain; source re-asserts GPIO1/2 after `pwm_.begin()` but is uncompiled. Python reference
      parser rejects duplicates/trailing data explicitly; firmware source is not proven equivalent
      until the packet-corpus bench test passes. Check telemetry frame length stays ≤1024 bytes
      and that the MJPEG handler does not disturb 300 ms heartbeat timing under load (no watchdog
      or async stream server is implemented).
- [ ] Verify AP WPA2 single-client behavior, MJPEG `/stream` bandwidth/latency, UDP 4210 command
      parsing and 4211 telemetry at ~20 Hz on hardware. No network timing/throughput tests run.
- [ ] Verify PCA9685 outputs acceptably drive purchased MG996R/SG90 at 3.3 V logic/PWM high and
      50 Hz timing; measure servo jitter/endpoints. PCA9685 VCC=3.3 V, V+=E-stop rail; trigger +5 V
      via ARM relay NO only. If 3.3 V PWM is marginal for a purchased servo, choose a verified
      level-shifter/servo solution without weakening safety interlocks.
- [ ] Consider adding an ESP32 task watchdog / brown-out handling during bench bring-up; current
      source relies on loop timing/non-blocking structure and is not hardware-tested. Verify no
      blocking camera/UDP path exceeds 300 ms heartbeat timing under load.
- [ ] Cross-check firmware protocol implementation against tested Python reference
      (`software/ovis/protocol.py`) using a packet corpus on real UDP; parser behavior/forbidden-key
      rejection/receive errors are source-reviewed only.

## 2. Wiring, power and safety hardware (all UNRUN)

- [ ] **Build/wire the external power pack** (5 V 5 A adapter → 5 A fuse → latching NC E-stop →
      5 V servo rail + 2200 µF; separate USB charger for logic; ARM switch → 5 V relay coil; relay
      NO → trigger MG996R +5 V). Packaging of fuse/E-stop/relay/adapters and leash is not modelled
      inside the printed base; design strain-relieved enclosures/connectors.
- [ ] Confirm relay module wiring ensures the **physical ARM switch** directly breaks/energizes
      the 5 V coil path and **no ESP32 GPIO can energize the relay**; verify coil/contacts/flyback
      diode and trigger current. Many hobby relay boards have an `IN` driver—verify/configure
      accordingly.
- [ ] Measure and verify **GPIO38 ARM-sense** and **GPIO39 E-stop-sense** dividers (10 kΩ/15 kΩ
      1%) never exceed 3.3 V at max adapter voltage; verify fail-safe LOW on E-stop/blown
      fuse/broken sense wire; verify GPIO42 FIRE button pulls up ≤3.3 V and reads LOW when pressed
      with 100 nF debounce.
- [ ] E-stop under load must cut **all** servo +5 V (including trigger via relay) while ESP32/PCA
      logic/LED stay powered and report `ESTOP`; verify no brownout/reset and no auto re-arm.
      ARM off must cut trigger +5 V only; pan/tilt/wings/hips/disc stay powered from E-stop rail.
- [ ] Bench-measure current/voltage/thermal with current clamp/meter: logic peak (ESP32+camera+
      WiFi+LED at ≤25%), each servo free/working/stall, disc lift, hips/turns, physical FIRE
      during walking. Worst-case simultaneous stall estimated >15–18 A vs 5 A fuse/adapters; verify
      normal steps don't blow fuse or brown out. Verify 1.5 m 18 AWG leash voltage drop/connector
      temperature; if sag requires larger adapter, add verified 5 V supply (W09) rather than
      exceeding 5 A fuse.
- [ ] Verify all nine PCA9685 channels/wiring and microSD slot physically **EMPTY** (GPIO38/39
      SD_CMD/SD_CLK conflict). Confirm no card is inserted.
- [ ] Verify 74AHCT125 LED ring level shifter/330 Ω/unused-input handling and actual LED current/
      heat at firmware cap 63/255 (24.7%); verify status colors/visibility through left slit.
- [ ] Verify physical FIRE/trigger: exactly one ~250 ms pull per new press while armed with fresh
      link; holding never repeats; FIRE held at boot/arm requires release first; trigger linkage
      returns fully when unpowered; blaster unloaded for all initial tests. Network packets can
      never arm/fire (bench packet tests still required).
- [ ] Verify camera FPC and harness service loops through full pan ±80° and tilt −10…+20° without
      pinching/pulling; verify wires clear base mechanics/hip shafts/rods/crank through walking
      stow/extend.

## 3. Mechanical packaging / CAD features not fully detailed

- [ ] **Pan-servo and electronics mounts inside stationary base** are reference envelopes only;
      the `base_drum` STL has no detailed pan-servo bracket or PCA/ESP/shifter mounts. Design and
      print rigid removable brackets/perfboard; verify clearances with turntable, ballast, wiring.
- [ ] **Ballast retention:** 200 g steel plate Ø121×3.0 has hip-coupler holes/side-arm notches but
      no modelled screw-retention features; add straps/clips/silicone pads and verify captive.
- [ ] **Shell-half joining and shell-to-turntable retention:** no screw bosses/magnets modelled in
      shell seam/lower rim; add hidden magnets/tape/printed clips/discrete brackets and service
      attachment; ensure no interference with apron/wings/tilt.
- [ ] **Wing horn-to-wing linkage, apron mating magnets/clips, tilt-servo case mounting bracket,
      cradle pivot retention, trigger pushrod/bellcrank geometry, ballast tray retention, blaster
      retention in cradle, servo couplers/horn fasteners** are build-time details; only mating holes/
      envelopes in CAD are checked. Trigger mechanical release with power off must be proven.
- [ ] **Disc servo mounting bracket** in walking base and crank-to-servo coupling/set-screw are
      not fully detailed; verify under 1.3 kg load on rough rig before final assembly.
- [ ] Optional `buck_5v_3v3` CAD reference is not required by final wiring (PCA VCC from ESP32
      3.3 V pin); if used, add to build/BOM, verify grounding/current and clearances.
- [ ] Printed-part strength/creep/fatigue, especially cradle/arms/wings/legs/bushings/crank/link,
      is not structurally analysed or physically tested. FDM anisotropy/support marks matter.
- [ ] Shell/lens geometry: camera lens front is ~20 mm behind the inner shell at the right eye
      slit (slit 10×28 mm, X=+22, Z282). Effective FOV/vignette through the recess is **unmeasured**;
      if too narrow, rework slit/lens mount and re-run tilt/pan clearance checks.
- [ ] Verify actual stock blaster fits ≤140×45×90 mm and weighs ≤200 g (CAD envelope is bookkeeping
      only); confirm trigger force/pull travel/horn torque margin ≥2× and muzzle clears apron
      opening when apron removed; verify dart path/backstop at safe target. Remove apron for live
      firing; stock blaster/foam darts only.
- [ ] Fit coupon/printed fits vs actual purchased 608ZZ, lazy Susan, servo bodies, M2/M3 screws,
      magnets and camera module are **UNRUN**; printed masses are planning estimates, not slicer/
      scale measurements. Actual printed total must be weighed; target <600 g printed is estimate-
      only so far (estimated 369.8 g stationary / 405.64 g walking).
- [ ] External `electronics_refs` base envelopes assume approximate board/module sizes; confirm
      actual Freenove board/headers/camera FPC/connectors fit inside base envelope with wiring and
      service loops. Base drum has a rear cable grommet hole; check harness size.

## 4. Software/tracking/calibration (host-tested only)

- [ ] Host Python tests and the `ovis.showcase` deterministic safety/fire/walking simulation
      cover protocol/controller/tracking/calibration/sim/dashboard logic in simulation (15/15
      showcase checks; see `docs/SIMULATION.md`); no webcam/browser/mediapipe/world tests were
      run on hardware. Optional packages (mediapipe/OpenCV/pytest/PySide6 etc.) were absent on
      the build host. See `software/README.md` for optional installs and headless simulation
      commands.
- [ ] Physical camera FOV/vignette through right slit, camera-to-blaster pan/tilt offsets, PD
      gains/deadband/rate limits, target hold/scan and firing accuracy are **UNRUN**. Record measured
      FOV/offsets with `ovis.calibrate` before tracking; do not trust placeholder 62°/48° FOV or
      zero blaster offsets on hardware.
- [ ] Servo pulse endpoints/mechanical stop clearances/currents per `docs/CALIBRATION.md` are
      starting values only (pan/tilt/wings/trigger/hips/disc). Calibrate horns removed first.
- [ ] Dashboard/manual UI has no fire/arm controls by design; verify physical AP single client and
      that no hidden control path exists in deployment (network firewall/AP password via secrets.h).

## 5. Walking subsystem (Phase 2 — design/CAD/software only)

- [ ] **Rough four-servo test rig with secured 1.3 kg dummy weight has not been built or run.**
      This is the mandatory gate before printing/fitting final walking legs. Verify lift, rail
      sag/current, over-centre/hard-stop carrying weight **with servo power removed**, no slip of
      crank/link/horn/couplers, guide rods/bushings smooth engagement, bearing alignment, no flex/
      binding.
- [ ] Verify belly disc stowed gap ~8 mm above floor and extended travel 18 mm (8 mm contact +
      10 mm body lift; top ≈310 mm at +10 mm boundary) on physical parts; confirm disc remains
      hidden within Ø130 footprint through stroke/rotation; confirm feet pads grip (front rubber
      TPU) and rear smooth skid drags as intended. CAD checks are envelope/geometry only.
- [ ] Verify hip ±35° sweeps, leg clearance, 608ZZ two-bearing support, shaft/coupler clamp
      retention; boot neutral witness marks/disc retracted-by-hand procedure (no homing switches);
      ensure no auto-home/hot-move at boot.
- [ ] Measure walking targets: forward/back **2–3 cm/s**, turns **≈20°/step**, cycle **~1–1.5 s**
      (theoretical CAD/kinematics ≈25 mm step, ≈19.8° turn at 35°); measure slip and actual speed/
      angle. Target values are unverified goals, not results.
- [ ] Verify gait phases/timing and safety aborts on hardware: manual-only edge-triggered walk,
      100 ms hip stagger, disc moves alone before/after hips, ~350 ms hip move at ~100°/s, halt/ARM
      off/E-stop/link loss/leaving manual → settled/disc support, queue clear/no auto-resume.
      Tracking never moves legs (software tests only).
- [ ] Verify mechanical **over-centre/hard-stop** actually carries pod weight when disc power is
      cut (E-stop/servo unpowered) and pod remains supported on disc or all three feet, never two
      legs. CAD shows geometry/target; physical hold is unrun. Tune disc servo pulses/hard stops;
      verify no reliance on servo stall current.
- [ ] Verify 1.5 m leash unplug/drop behavior: if leash/FIRE/E-stop/power separates, pod must not
      be pulled off support; E-stop/power loss should drop disc to over-centre hold; mark 1.5 m
      floor area; test only on flat floor, never tabletop. Build/verify leash strain relief/pendant.
- [ ] Walking budget: likely exceeds original ₹8,000 cap; walking delta prices are unverified/blank
      by design — collect actual quotes and decide scope (`docs/BUDGET.md`).

## 6. Pricing/BOM/docs

- [ ] All `BOM.csv` actual prices/supplier links are blank/TBD with `UNVERIFIED_PRICE`; planning
      caps are internal budget allocations, not quotes. Stationary caps total ₹6,650 + ₹1,200
      reserve = ₹7,850 ≤ ₹8,000 (arithmetic only); real quotes must be entered with date/link and
      total re-checked. Walking delta W01–W09 has no prices and likely exceeds ₹8,000 explicitly.
- [ ] Any deviation discovered during physical build (parts, prices, materials, servo model,
      wiring changes) must be recorded and safety/budget docs updated; never invent links/prices or
      claim unrun checks.

## 7. What *is* verified in this repository (for contrast)

- **CAD/source:** `cad/verification.json` = `PASS_CAD_SOURCE_VERIFIED`, failures 0: all 16 target
  booleans true; 24 STLs watertight/winding/bed fit; 24 per-part STEP + 4 assembly STEPs; pan ±80°
  and tilt −10/0/+20° sweeps; stationary/walking/rig clearances; COM/support/disc margins; guide
  rod engagement; disc stroke/world heights; wing open width; ballast mass 200.6 g CAD.
- **Host software:** stdlib unit tests (94 tests) for protocol framing/CRC/token/seq/forbidden
  keys, controller safety/fire/heartbeat/E-stop/ARM/walking, tracking/calibration/dashboard/
  simulation logic, plus `ovis.showcase` (15/15 deterministic host simulation checks; 1 simulated
  physical-FIRE shot, 3 model walking steps, 0 telemetry errors; `docs/SIMULATION.md` /
  `docs/simulation_report.json`). Exact test command/result is in `README.md` /
  `software/README.md`; rerun to confirm. This does **not** prove firmware/network/physical
  behavior.
- **Docs/artifacts:** wiring table/schematic vector PDF+SVG, power budget estimation, gallery
  renders from actual CAD/STL, BOM cap arithmetic, uncompiled firmware source with bench checklist.
