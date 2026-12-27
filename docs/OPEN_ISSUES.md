# OVIS-1 open issues and unverified items

This is the tracked list of what is **not** done/verified. Nothing here is a claim of physical
success. The repository build host had no PlatformIO/ESP32 toolchain, no GUI/browser, limited
RAM/disk, and no physical OVIS-1 hardware. See `README.md` for what *is* verified.

## 1. Firmware/toolchain (highest priority before power-up)

- [ ] **Firmware UNCOMPILED/UNFLASHED/UNBENCHED:** PlatformIO and ESP32-S3 Arduino framework were
      unavailable. `firmware/ovis_sentry/` is reference source reviewed statically; compile
      errors/API drift are possible. First action on a dev host: install PlatformIO, run
      `pio run -d firmware/ovis_sentry`, fix errors, then bench-test with servo horns/linkages and
      **flywheels removed** on current-limited supplies.
- [ ] Confirm exact **Freenove ESP32-S3-WROOM CAM FNK0085** board revision, PSRAM config
      (`qio_opi`), camera connector/pin map (assumed DVP GPIO4–18) and PCA9685 I2C pins GPIO1/2.
      Board/camera pin map was not physically inspected. Verify **GPIO47 boot/reset state** and
      that the 100 kΩ pulldown holds the motor driver PWM/EN input safely LOW before firmware runs;
      confirm the chosen driver accepts 3.3 V PWM and that PWM=0 really stops both motors.
- [ ] Verify `platformio.ini` library version pins resolve (`Adafruit PWM Servo Driver Library`,
      `ArduinoJson`, `Adafruit NeoPixel`) and compile with the installed ESP32 platform.
- [ ] Verify ArduinoJson v7 duplicate-key/trailing-input/numeric-coercion behavior and
      `Adafruit_PWMServoDriver` v3 `begin()`/Wire/`setOscillatorFrequency` API on the real
      toolchain; source re-asserts GPIO1/2 after `pwm_.begin()` but is uncompiled. Python reference
      parser rejects duplicates/trailing data explicitly; firmware source is not proven equivalent
      until the packet-corpus bench test passes. Check telemetry frame length stays ≤1024 bytes and
      that the MJPEG handler does not disturb 300 ms heartbeat timing or the 750 ms launch sequence
      under load (no watchdog or async stream server is implemented).
- [ ] Verify AP WPA2 single-client behavior, MJPEG `/stream` bandwidth/latency, UDP 4210 command
      parsing and 4211 telemetry at ~20 Hz on hardware. No network timing/throughput tests run.
- [ ] Verify PCA9685 outputs acceptably drive purchased MG996R/SG90 at 3.3 V logic/PWM high and
      50 Hz timing; measure servo jitter/endpoints. PCA9685 VCC=3.3 V, V+=E-stop rail; **feed MG996R
      (ch2) +5 V via ARM relay pole A NO only**. If 3.3 V PWM is marginal for a purchased servo,
      choose a verified level-shifter/servo solution without weakening safety interlocks.
- [ ] Verify firmware source launch sequence on hardware: GPIO47 driver on during spin-up 350 ms →
      feed pulse 250 ms (ch2) → coast 150 ms → idle off (total 750 ms); shots increment at feed
      start; one new debounced FIRE edge only when armed/fresh/no E-stop; hold never repeats; new
      presses during active sequence ignored; release during spin-up still completes latched
      launch; E-stop/heartbeat loss/ARM loss aborts immediately. Compare telemetry fields
      (`flywheel_on`, `feed_active`, `launch_phase`, `launch_remaining_ms`, `shots`,
      `fire_release_required`) against the Python reference model.
- [ ] Consider adding an ESP32 task watchdog / brown-out handling during bench bring-up; current
      source relies on loop timing/non-blocking structure and is not hardware-tested. Verify no
      blocking camera/UDP/motor-control path exceeds 300 ms heartbeat timing under load.
- [ ] Cross-check firmware protocol implementation against tested Python reference
      (`software/ovis/protocol.py`) using a packet corpus on real UDP; parser behavior/forbidden-key
      rejection/receive errors are source-reviewed only.

## 2. Wiring, power and safety hardware (all UNRUN)

- [ ] **Build/wire the external three-supply power pack** (all mains/USB adapters outside printed
      base; single star ground):
      - **Logic:** USB charger 5 V ≥2 A → ESP32-S3 CAM, PCA9685 VCC (3.3 V), motor-driver logic
        (verify board voltage), 74AHCT125, LED ring.
      - **Servo rail:** 5 V 5 A adapter → **5 A fuse** → **2-pole latching NC E-stop pole A** → 5 V
        servo rail (+2200 µF) → PCA servo V+ (pan/tilt/wings/hips/disc) and ARM relay coil via
        physical ARM switch.
      - **Motor rail:** separate 5 V **≥6 A** adapter → **6 A fuse** → **E-stop pole B** → 5 V motor
        rail (+1500 µF low-ESR bulk + 100 nF across each motor) → **2-pole/DPST-NO ARM relay pole B
        NO** → motor driver VM → two brushed motors (one output/lead reversed for counter-rotation).
      Packaging of 5 A/6 A fuses, 2-pole E-stop, 2-pole relay, three adapters and leash is not
      modelled inside the printed base; design strain-relieved enclosures/connectors and label
      E-STOP/ARM/FIRE clearly.
- [ ] Confirm relay wiring ensures the **physical ARM switch** directly feeds/breaks the 5 V
      **2-pole/DPST-NO relay coil** path from the E-stop-switched servo rail and **no ESP32 GPIO can
      energize the relay**; verify coil/contacts/flyback diode, contact current ratings, that
      **pole A NO switches only feed MG996R +5 V** and **pole B NO switches only motor driver VM**,
      and that both poles open on ARM off, E-stop or logic loss. Many hobby relay boards have an
      `IN` driver—verify/configure or use a bare DPST-NO/dual relay module accordingly.
- [ ] Measure and verify **GPIO38 ARM-sense** divider from relay-switched **feed MG996R +5 V** and
      **GPIO39 E-stop-sense** divider from E-stop-switched **servo +5 V** (10 kΩ/15 kΩ 1%) never
      exceed 3.3 V at maximum adapter voltage; verify fail-safe LOW on E-stop/blown servo fuse/
      broken sense wire; verify GPIO42 FIRE button pulls up ≤3.3 V and reads LOW when pressed with
      100 nF debounce.
- [ ] **Open issue — motor fuse/E-stop pole B/motor rail is not separately sensed:** a blown 6 A
      motor fuse or open E-stop pole B disables both flywheels while GPIO39 still sees the
      E-stop-servo rail, logic stays up and the feed servo may still pulse if armed/fired. Verify
      this failure mode is understood; optional future improvement is a divider from the motor
      rail to spare GPIO14 plus a firmware fault check. Do not rely on telemetry to detect a
      motor-fuse/rail fault.
- [ ] E-stop under load must cut **both** high-current rails — all servo +5 V (servo rail) via pole A
      and motor +5 V/driver VM via pole B — while ESP32/PCA logic/LED stay powered and report
      `ESTOP`; verify no brownout/reset and no auto re-arm. ARM off must cut feed +5 V (pole A) and
      motor driver VM (pole B) only; pan/tilt/wings/hips/disc stay powered from E-stop servo rail.
      Verify both relay poles and both E-stop poles with a meter under no-load and current-limited
      load, then at rated currents.
- [ ] Confirm **motor driver selection/rating/wiring**: planning assumption is a dual H-bridge/
      MOSFET board rated **≥2.5 A continuous/channel, ≥5 A peak total** (verify; many TB6612FNG-class
      boards are marginal), 3.3 V PWM-compatible, flyback-protected, with `PWM=0 = off`; verify
      one motor/lead is reversed for counter-rotation so rims launch the dart +Y. Test with wheels
      removed/current-limited supply first; measure start/inrush/run current, driver temperature
      and 6 A fuse margin; verify 100 kΩ pulldown holds PWM low at boot/reset.
- [ ] Bench-measure current/voltage/thermal with current clamp/meter: logic peak (ESP32+camera+
      WiFi+LED at ≤25%), each servo free/working/stall, disc lift, hips/turns, **feed MG996R push**
      and **twin flywheel motor start/run/inrush** (separate rails); physical FIRE launch during
      walking if fitted. Worst-case simultaneous servo stall estimated >15–18 A vs 5 A servo fuse;
      verify normal steps/launches don't blow either fuse or brown out either rail. Verify motor
      rail 1500 µF/100 nF placement and servo rail 2200 µF. Verify 1.5 m 18 AWG leash voltage drop/
      connector temperature; **existing 18 AWG servo pair is insufficient for motor current** — add
      a **second 18 AWG motor-supply pair** or keep the motor adapter disconnected/launcher-disabled
      while walking until re-rated/tested; if servo sag requires larger supply, add verified 5 V
      supply (W09) rather than exceeding fuse/component limits.
- [ ] Verify all nine PCA9685 channels/wiring (including **ch2 feed/pusher rest 1500 µs, push
      1050 µs**) and microSD slot physically **EMPTY** (GPIO38/39 are SD_CMD/SD_CLK). Confirm no
      card is inserted.
- [ ] Verify 74AHCT125 LED ring level shifter/330 Ω/unused-input handling and actual LED current/
      heat at firmware cap 63/255 (24.7%); verify status colors/visibility through left slit.
- [ ] Verify physical **FIRE/launch**: exactly one latched 750 ms sequence (spin-up 350 ms →
      feed 250 ms → coast 150 ms) per new press while armed/fresh/no E-stop; holding never repeats;
      FIRE held at boot/arm requires release first; new press during active sequence ignored;
      release during spin-up completes latched launch; E-stop/heartbeat/ARM loss aborts; gain/
      timing tunable only after bench measurement. Verify **feed linkage/pusher returns fully to
      rest when unpowered**, advances one foam dart smoothly into spinning nip, no binding/stall
      and ≥2× torque margin; wheels/driver/guards/linkage safe. Launcher **unloaded** for all
      initial tests; **foam darts only; no metal/hard projectiles**; wheel guard, backstop and eye
      protection required for any spinning/live test. Network packets can never arm/spin/feed/launch
      (bench packet tests still required).
- [ ] Verify camera FPC and harness service loops through full pan ±80° and tilt −10…+20° without
      pinching/pulling; verify wires clear base mechanics/hip shafts/rods/crank/launcher through
      walking stow/extend and tilt sweeps.

## 3. Mechanical packaging / launcher / CAD features not fully detailed

- [ ] **Pan-servo, electronics and motor-driver mounts inside stationary base** are reference
      envelopes only; the `base_drum` STL has no detailed pan-servo bracket or PCA/ESP/shifter/
      driver mounts. Design and print rigid removable brackets/perfboard; verify clearances with
      turntable, ballast, wiring and walking hip. The planning motor-driver envelope is at
      X26–50, Y−32…−14, Z67.5–75.5 (right-rear base quadrant, CAD-checked clear of walking rear hip/
      ESP32/base wall); verify the actual board/connectors fit and get airflow.
- [ ] **Ballast retention:** 200 g steel plate Ø121×3.0 has hip-coupler holes/side-arm notches but
      no modelled screw-retention features; add straps/clips/silicone pads and verify captive.
      **Cradle trim ballast:** ~24.9 g steel (BOM S26) in the captive rear pocket
      `TRIM_BALLAST_ZONE=(-22,22,-52,-44,197,206)` brings CAD cradle-group mass to 265.01 g and COM
      to 11.52 mm from the tilt axis (target ≤15 mm); add a positive retainer/cover so it cannot
      shift or become a projectile, and weigh/verify the real cradle COM after fitting motors,
      flywheels, feed servo, camera/LED and wiring.
- [ ] **Shell-half joining and shell-to-turntable retention:** no screw bosses/magnets modelled in
      shell seam/lower rim; add hidden magnets/tape/printed clips/discrete brackets and service
      attachment; ensure no interference with apron/wings/tilt/launcher.
- [ ] **Build-time mechanical details:** wing horn-to-wing linkage, apron mating magnets/clips,
      tilt-servo case mounting bracket, cradle pivot retention, **feed/pusher pushrod-bellcrank/
      spring-return geometry and padded end stops**, **flywheel hub/collet/set-screw retention and
      motor clamps**, **physical wheel guard/containment**, **launcher U-channel smoothness/dart
      retention**, servo couplers/horn fasteners and shell cable pass are not fully modelled; only
      mating holes/envelopes in CAD are checked. Feed/pusher must release fully when unpowered.
- [ ] **Launcher fit/dry-run:** `launcher_mount` (PETG, 20.66 cm³/12.6 g est., 61×63×72 mm bbox)
      has Ø21.2 mm motor bores for planning Ø20×22 mm motors, Y38–42 bulkhead, foot with 4× M3
      pilots at X±23.5/Y30,46, U-channel Y0–63 (inner ±6.8/outer ±8.3, floor Z197.5–198.5). Verify
      actual motor fit, bore roundness/alignment, dart slot/guide smoothness and flywheel envelope
      at X±18.8, Y63.5–72.5, Z205; **11.6 mm dry gap / planned 1.1 mm compression on 12.7×72 mm foam
      dart** are planning values. Verify wheel retention/balance/concentricity, no rub, counter-
      rotation direction (one lead/output reversed), **motor RPM/current/inrush/thermal**, **driver
      rating**, **feed MG996R force/travel/torque margin (~9.4 kg·cm class target at 4.8 V, verify
      actual servo)**, nip grip/compression, dart speed/consistency/accuracy and wheel guard/
      containment. All **UNRUN**; no metal/hard projectiles or real firearm parts.
- [ ] **Flywheels are not included as an STL in the 25 printed STLs**: BOM S22 allows verified
      purchased wheels or printing in PETG/TPU, but the CAD treats Ø26×9 mm wheels as reference
      envelopes. If printing, design/verify hub fit, balance, retention and material strength
      separately before spinning; do not spin damaged/loose wheels.
- [ ] **Disc servo mounting bracket** in walking base and crank-to-servo coupling/set-screw are
      not fully detailed; verify under 1.3 kg load on rough rig before final assembly.
- [ ] Optional `buck_5v_3v3` CAD reference is not required by final wiring (PCA VCC from ESP32
      3.3 V pin); if used, add to build/BOM, verify grounding/current and clearances.
- [ ] Printed-part strength/creep/fatigue, especially cradle/arms/wings/legs/bushings/crank/link/
      `launcher_mount`/feed pushrod, is not structurally analysed or physically tested. FDM
      anisotropy/support marks matter; spinning flywheel loads are especially unverified.
- [ ] Shell/lens geometry: camera lens front is ~20 mm behind the inner shell at the right eye
      slit (slit 10×28 mm, X=+22, Z282). Effective FOV/vignette through the recess is **unmeasured**;
      if too narrow, rework slit/lens mount and re-run tilt/pan clearance checks.
- [ ] Remove the front petal apron for live firing; fit a separate physical **wheel guard/
      containment** (not modelled) and eye protection/backstop. Verify physical launch path clears
      the aperture/guard across tilt and pan range and that the apron interlock/removal rule is
      respected. Never operate without guard/backstop.
- [ ] Fit coupon/printed fits vs actual purchased 608ZZ, lazy Susan, servo bodies, motor bores,
      M2/M3 screws, magnets and camera module are **UNRUN**; printed masses are planning estimates,
      not slicer/scale measurements. Actual printed total must be weighed; target <600 g printed is
      estimate-only so far (**382.34 g stationary / 418.19 g walking** CAD planning estimates; total
      stationary ~930.85 g / walking ~1304.69 g including reference envelopes; COM changes after
      final motor-driver reference move are in `cad/verification.json`/`docs/MASS_REPORT.md`).
- [ ] External `electronics_refs` base envelopes assume approximate board/module sizes; confirm
      actual Freenove board/headers/camera FPC/connectors and motor driver fit inside base envelope
      with wiring/service loops. Base drum has a rear cable grommet hole; check harness size
      (including second 18 AWG motor pair if used on leash).

## 4. Software/tracking/calibration (host-tested only)

- [ ] Host Python tests and the `ovis.showcase` deterministic safety/fire/walking simulation
      cover protocol/controller/tracking/calibration/sim/dashboard logic in simulation (**95 host
      unit tests**; 15/15 showcase checks; `docs/SIMULATION.md`); no webcam/browser/mediapipe/world
      tests were run on hardware. Optional packages (mediapipe/OpenCV/pytest/PySide6 etc.) were
      absent on the build host. See `software/README.md` for optional installs and headless
      simulation commands.
- [ ] Physical camera FOV/vignette through right slit, **camera-to-launcher-axis** pan/tilt offsets
      (legacy JSON field names `camera_to_blaster_pan_deg`/`camera_to_blaster_tilt_deg` retained in
      code/tests), PD gains/deadband/rate limits, target hold/scan and foam-dart firing accuracy
      are **UNRUN**. Record measured FOV/offsets with `ovis.calibrate` before tracking; do not
      trust placeholder 62°/48° FOV or zero offsets on hardware.
- [ ] Servo pulse endpoints/mechanical stop clearances/currents per `docs/CALIBRATION.md` are
      starting values only (pan/tilt/**ch2 feed**/wings/hips/disc), plus **motor PWM/driver/launch
      timing 350/250/150 ms** and **feed push 1050 µs/rest 1500 µs** planning values. Calibrate
      horns/linkages/flywheels off first on current-limited supplies.
- [ ] Dashboard/manual UI has no fire/arm/launch controls by design; verify physical AP single
      client and that no hidden control path exists in deployment (network firewall/AP password via
      secrets.h). Verify no tracking→walk or tracking→launch path on hardware.

## 5. Walking subsystem (Phase 2 — design/CAD/software only)

- [ ] **Rough four-servo test rig with secured 1.3 kg dummy weight has not been built or run.**
      This is the mandatory gate before printing/fitting final walking legs. Verify lift, rail
      sag/current, over-centre/hard-stop carrying weight **with servo power removed**, no slip of
      crank/link/horn/couplers, guide rods/bushings smooth engagement, bearing alignment, no flex/
      binding. If testing launcher during walking, use the separate 6 A fused/E-stopped motor rail
      and second 18 AWG motor pair (or keep launcher disabled/motor adapter disconnected); guard
      wheels/eyes/backstop and measure simultaneous load/thermal behavior.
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
      off/E-stop/link loss/leaving manual → settled/disc support, queue clear/no auto-resume;
      physical FIRE during walk launches the latched 350/250/150 ms sequence if armed/fresh/no
      E-stop (test unloaded/guarded first; include load/current). Tracking never moves legs
      (software tests only).
- [ ] Verify mechanical **over-centre/hard-stop** actually carries pod weight when disc power is
      cut (E-stop/servo unpowered) and pod remains supported on disc or all three feet, never two
      legs. CAD shows geometry/target; physical hold is unrun. Tune disc servo pulses/hard stops;
      verify no reliance on servo stall current.
- [ ] Verify **2-pole E-stop** and **2-pole ARM relay** wiring carried into walking/leash: E-stop
      cuts both servo and motor rails, ARM relay pole A gates feed +5 V and pole B gates motor VM,
      logic stays on USB. Verify 1.5 m leash unplug/drop behavior: if leash/FIRE/E-stop/power
      separates, pod must not be pulled off support; E-stop/power loss should drop disc to
      over-centre hold; mark 1.5 m floor area; test only on flat floor, never tabletop. Build/verify
      leash strain relief/pendant and second 18 AWG motor pair (or launcher-disabled walking).
- [ ] Walking budget: likely exceeds original ₹8,000 cap; walking delta prices are unverified/blank
      by design — collect actual quotes and decide scope (`docs/BUDGET.md`).

## 6. Pricing/BOM/docs

- [ ] All `BOM.csv` actual prices/supplier links are blank/TBD with `UNVERIFIED_PRICE`; planning
      caps are internal budget allocations, not quotes. Stationary BOM S01–S26 caps total
      **₹7,750 + ₹200 reserve = ₹7,950 ≤ ₹8,000** (₹50 headroom; arithmetic only); real quotes must
      be entered with date/link and total re-checked. Walking delta W01–W09 has no prices and
      likely exceeds ₹8,000 explicitly; walking+launcher also adds second motor-pair hardware if
      applicable.
- [ ] Any deviation discovered during physical build (parts, prices, materials, servo model, motor/
      flywheel/driver/relay/fuse selection, wiring changes) must be recorded and safety/budget docs
      updated; never invent links/prices or claim unrun checks.

## 7. What *is* verified in this repository (for contrast)

- **CAD/source:** `cad/verification.json` = `PASS_CAD_SOURCE_VERIFIED`, failures 0 (see final
  rebuild after the motor-driver reference move): all **18 target booleans true**; **25 STLs**
  watertight/winding/bed fit; **25 per-part STEP + 4 assembly STEPs**; pan ±80° and tilt −10/0/+20°
  sweeps including `launcher_mount`, motors, flywheels, feed servo and trim ballast; stationary/
  walking/rig clearances; launcher pinch/channel/aperture checks (11.6 mm dry gap, 1.1 mm planned
  compression, 14 printed/20 reference dart-channel pair overlaps = 0, wheel outer ±31.8 mm inside
  ±39 mm aperture); COM/support/disc margins; guide rod engagement; disc stroke/world heights;
  wing open width; base ballast mass 200.6 g; cradle group 265.01 g, COM 11.52 mm from tilt axis,
  trim ballast 24.9 g CAD.
- **Host software:** stdlib unit tests (**95 tests**, all passing) for protocol framing/CRC/token/
  seq/forbidden keys, controller safety/fire launch sequence (spinup 350 ms → feed 250 ms → coast
  150 ms)/heartbeat/E-stop/ARM/walking, tracking/calibration/dashboard/simulation logic, plus
  `ovis.showcase` (15/15 deterministic host simulation checks; 1 simulated physical-FIRE shot,
  3 model walking steps, 0 telemetry errors; `docs/SIMULATION.md` / `docs/simulation_report.json`).
  Exact test command/result is in `README.md` / `software/README.md`; rerun to confirm. This does
  **not** prove firmware/network/physical behavior.
- **Docs/artifacts:** wiring table (69 rows/nets), vector schematic PDF+SVG, three-supply power
  budget estimation, BOM stationary cap arithmetic ₹7,950 ≤ ₹8,000, gallery renders from actual
  CAD/STL (11 images, including `launcher_fit.png`), uncompiled firmware source with bench
  checklist. Firmware compile/flash and all physical, firing, current, thermal, printing and
  walking tests remain **UNRUN**.
