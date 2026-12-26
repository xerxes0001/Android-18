# OVIS-1 design description

> OVIS-1 is an original compact sentry-pod exhibit inspired by the supplied reference photo
> (white egg-shaped pod, twin vertical eye slits, side shield wings, three legs, front petal
> fairing). **No Valve/Aperture assets, textures, logos, game audio, paid STLs or code from other
> projects are used.** The face adaptation, CAD geometry and documentation are original.

## 1. System concept and build phases

- **Phase 1 — stationary baseline (delivered first):** one Freenove ESP32-S3-WROOM CAM board,
  five servos on the PCA9685 (pan, tilt, trigger MG996R + two SG90 wings), white PLA+ ovoid shell
  with twin eye slits and removable front petal apron, PETG base/turntable/yoke/cradle/legs,
  200 g base ballast, fixed three-point stance on Ø220 mm foot centres.
- **Phase 2 — integrated walking subsystem (additive design):** the same pod on a walking base
  drum: three MG996R hip servos on vertical shafts in two 608ZZ bearings each, a hidden Ø90 mm
  belly disc driven by a fourth MG996R through a crank/connecting rod and two guide rods, manual
  edge-triggered gait, 1.5 m leash, and a rough four-servo test rig with a 1.3 kg dummy weight
  to pass before printing final legs. Total walking servo count: **7× MG996R + 2× SG90 = 9**.
  This likely exceeds the original ₹8,000 cap; see `docs/BUDGET.md` for the explicit overage.

The Python reference stack (`software/`), firmware source (`firmware/ovis_sentry/`), BOM,
wiring/power docs, CAD export and verification are all present in this repository. Verification
status is strictly separated: CAD/source checks pass; host Python tests pass; firmware is
**uncompiled/unflashed**; all physical tests are **UNRUN**.

## 2. Coordinate system and overall envelope

- Front = **+Y**, robot right = **+X**, up = **+Z**; origin on the floor at the pan axis.
- Stationary overall bbox `[−114.29, 114.29, −127.0, 72.56, 0, 300]` mm; height **300.0 mm**
  (target 300 ± 10 mm). The overall footprint extends beyond the Ø220 foot-centre circle because
  the printed foot pads extend outward (rear pad tip y≈−127 mm); the **foot centres** are on a
  Ø220 mm circle at 120°: front-right 30°, front-left 150°, rear 270° (−Y).
- Stationary printed parts estimate **369.8 g** (PLA+ 78.25 g + PETG 291.54 g, using planning
  factors 0.32 shell/display, 0.48 structural, 0.90 TPU — **not slicer results**).
- Walking stowed height **300.0 mm**; lifted on the belly disc **310.0 mm** (+10 mm body lift,
  at the +10 mm tolerance boundary; physical check required). Walking printed estimate
  **405.64 g** (PLA+ 78.25 + PETG 323.33 + TPU 4.06), still under the 600 g printed target by
  estimate.
- All 24 unique printable STLs fit the assumed 220×220×250 mm bed as single valid solids; see
  `docs/MASS_REPORT.md` and `cad/verification.json`.

## 3. Stationary pod geometry

### 3.1 Base, pan bearing and turntable

- **Base drum:** Ø130 mm, Z60–120 mm, PETG, wall 3.5 mm/floor 3.5/top 4.0, holds removable ballast
  plate, pan MG996R, PCA9685/electronics envelopes and wire routing. In walking configuration
  **hip bearing bosses extend locally below Z60** (boss Z40–60 at hip radius; bearing pockets
  Z42–49 and Z52–59) to carry two 608ZZ bearings per hip; this is an explicit local boss below
  the nominal base floor, documented per addendum.
- **Pan bearing:** generic lazy-Susan **80 mm OD × 55 mm ID × 8 mm H** at Z120–130 envelope.
- **Turntable:** Ø100 mm PETG at Z120–130 with skirt and pan-horn pocket; pan MG996R stands
  vertically in base (case Z80–116) with spline/horn driving turntable; bearing carries load.
  Pan limit **±80°**.
- **200 g ballast:** a removable **steel plate Ø121 × 3.0 mm** with clearance holes/notches for
  hip couplers and side arms; CAD volume×7.85 g/cm³ gives **200.6 g**. It sits in the **base**
  (walking Z64–67; stationary Z63.5–66.5), matching the brief’s 200 g in the base drum. A cradle
  counterweight pocket is only for optional small trim ballast if real hardware shifts cradle
  COM; CAD cradle group COM is **7.55 mm** from tilt axis (target ≤15 mm), trim used 0 g.

### 3.2 Shell, face adaptation and front apron

- **Shell:** white PLA+ ovoid, nominal **150 W × 140 D × 170 H mm**, Z130–300, 2 mm wall with
  internal ribs, split into left/right halves for printing/assembly. It is lofted through 11
  levels:
  `(130,48,44), (142,62,57), (160,71,66), (180,74.5,69.5), (195,75,70), (225,75,70),
  (250,69,64), (270,62,57), (288,48,44), (296,38,35), (300,28,25)` (z, x-radius, y-radius).
  **Finished CAD bbox:** `[−75.44, 74.68, −70.44, 60.30, 130, 300]` mm → width **150.12 mm**,
  depth **130.74 mm** (the large front service aperture opens/removes front material, so actual
  depth is less than the nominal 140 mm), height **170.0 mm**. Report both nominal and finished.
- **Face adaptation (explicit compact-profile decision):** the reference photo has twin vertical
  dark eye slits. OVIS-1 implements them high on the front bridge at **X = ±22 mm**, each
  **10 × 28 mm**, Z268–296 (centre Z=282):
  - **Right slit (+X, robot’s right):** OV2640/OV5640 camera lens on the tilting cradle; camera
    module + lens tube mounted on `camera_mount` front face **Y=5.5 mm**.
  - **Left slit (−X, robot’s left):** WS2812 16-LED ring (reference OD28/ID18) behind the slit,
    driven through 74AHCT125 level shifter with firmware brightness capped at 63/255 = 24.7%.
  - Both sit on the tilting eye module at Z≈282, so they move with the cradle. **Caveat:** the
    camera/lens front sits ~20 mm behind the inner shell front at the slit; this narrow FOV tunnel
    and any vignette are **unmeasured** and listed in OPEN_ISSUES. The camera is on the cradle,
    not the base, matching the tilting eye module; FPC/service loops are documented but unrun.
- **Front service aperture:** X ±39, Z134–265, corner radius 16 mm, giving the tilting cradle/
  blaster envelope a clear front path when the apron is removed.
- **Removable front petal apron:** white PLA+, Z25–132, side profile
  `(25,7),(30,18),(42,29),(62,35),(88,38.5),(106,36.5),(120,32.5),(132,23)`, width up to 78 mm,
  held by magnets at Z122; display identity from the reference photo. **Remove for live firing**;
  CAD clearance checked against cradle/blaster sweep. APRON_Z0=25 matches “down to about Z25”.

### 3.3 Side shield wings

- White PLA+ egg-slice shield panels on vertical hinges, one SG90 each side. Wing geometry
  Z156–278, hinge at **(X=±59.5, Y=−48.5)**, thickness 2.5 mm, radial offsets inner 3.2 mm/outer
  5.7 mm to clear the shell and the right-side tilt servo.
- Closed bbox `[−81.14, 81.14, −51.7, 30, 156, 278]` mm. Open angle **23.8°** gives measured open
  width **209.95 mm** (target ≈210 mm). SG90 bodies sit below wings (Z125.5–148.0 with spline to
  ~155.8 and horn ~157.8), clearing shell and meeting wing underside.
- Target flap opening 0.5 s and closed on boot/freeze/E-stop; pulses tune on bench.

### 3.4 Tilt yoke, cradle, blaster envelope and tilt servo

- **Tilt axis:** **Z=205 mm**, 75 mm above shell bottom. Limits **−10°…+20°**; CAD tilt sweep
  at −10/0/+20° shows **zero collision** after the camera mount was set back to Y=5.5 front face.
- **Cradle:** PETG, outer structural width **71 mm**, holds stock blaster envelope
  **X −22.5…+22.5, Y −50…+90, Z150…240** (≤140×45×90 mm, ≤200 g), camera/LED eye module,
  trigger MG996R and optional counterweight pocket. CAD cradle group mass 377.56 g, COM
  YZ `[6.56, 208.73]` mm vs tilt axis `[0,205]` → **7.55 mm** (within 15 mm; optional trim 0 g).
- **Tilt drive:** **MG996R on the right side** of the fixed PETG yoke, direct coaxial with the
  tilt axis through the right yoke arm (case X40–76, Y±9.85, Z184.65–225.35, spline X33.1–40
  radius 3.0 at Y0/Z205). Shell right-side service relief `box(52,120,−12,12,183,227)` is
  covered by the closed right wing. **608ZZ bearing on the left** tilt axis (ring X−43…−36,
  Y0/Z205) carries the left side. The trigger MG996R sits on the cradle bridge.
- Tilt servo is inside the fixed yoke/shell side relation: CAD sweeps confirm cradle/camera/
  trigger/blaster references clear shell/yoke/base/apron/wings over the full tilt range and pan
  ±80°.
- **Blaster envelope caveat:** it is a bookkeeping 200 g box, not a measured stock blaster.
  Fit/weight/trigger geometry must be checked with the actual blaster; remove apron before live
  firing; stock blaster and foam darts only.

### 3.5 Stationary legs and feet

- Three printed **PETG legs**, root near base at radius 58 mm/Z60, arm to foot centre radius
  110 mm; foot Z0–60 nominal; integrated printed foot pads, optional TPU pads (not required in
  stationary assembly). Legs rotate about origin then translate to root/hip in CAD (fixed placement
  bug). Front feet at 30°/150°; rear at 270° (−Y). Foot pads extend outside Ø220 centre circle;
  support triangle inradius = 110/2 = **55 mm**; stationary COM at `[2.6, 0.36, 145.64]` mm,
  inside triangle margin **52.92 mm** (CAD static estimate).

## 4. Walking subsystem design (Phase 2)

### 4.1 Hips, legs and support rule

- Same three visible leg directions/foot centres (**Ø220**, 120°, rear −Y). **Always supported
  by belly disc or all three feet, never two legs.**
- Three **hip MG996R** mounted vertically inside walking base at hip radius 48 mm, arranged
  tangentially. Each drives a vertical hip shaft supported by **two 608ZZ bearings** in printed
  bosses (Z42–49, Z52–59) so the servo spline only transmits torque; radial/vertical loads go
  through bearings. Servo cases Z80–116; spline down to hip coupler/horn Z64–73.1; printed hip
  shaft optional (or 8 mm steel rod) spans Z28–74; leg hub Z28–40; walking leg printed PETG with
  separate TPU/custom foot pad Z0–2 under leg foot bottom Z2 (leg itself Z2–40; hub/foot geometry
  gives standing height 300 via base/upper shell unchanged). Front feet rubber pads; rear foot
  smooth skid because it mostly drags. Foot swing ±35° CAD sweep shows zero collision.
- Plan leg length = foot radius 110 − hip radius 48 = **62 mm**. Forward step β=35° gives
  theoretical front-foot travel ~**25 mm/step**; turn with all three hips same local ±35° gives
  theoretical body turn `atan2(62 sin35°, 48 + 62 cos35°)` ≈ **19.8°/step**. Targets **2–3 cm/s**
  and **≈20°/step**, 1–1.5 s cycle, are **physical goals unmeasured**; slip will vary.

### 4.2 Hidden belly disc, guide rods, crank/link and servo

- **Belly disc:** Ø**90 mm**, PETG, centered under Ø130 base shadow. Stowed Z relative body
  **8…32 mm** (bottom 8 mm above floor while feet at Z0); extends **18 mm** down: first 8 mm to
  floor, then **10 mm past feet**, lifting feet to world Z≈10 mm and pod top to **310 mm**.
  World min Z when lifted = 0; hidden within Ø130 footprint (nominal; verify printed swing).
- **Guide rods:** two Ø**6 × 104 mm** rods **fixed to belly-disc lugs** (corrected design—not
  fixed to body), sliding in two printed bushings fixed in the base bridge at Z59–82 (23 mm
  engagement stowed and extended). Rods carry side load/anti-rotation so the disc does not spin.
  Stowed rod Z8–112; extended relative body Z−10–94.
- **Drive:** one **under-slung MG996R** beneath base floor: horizontal case X±18, Y3.65–44.35,
  Z39.3–59.0, shaft +X at (Y24, Z49.15), **20.7 mm below base bottom Z60** (documented deviation
  from keeping all servos above Z60; still hidden within Ø130 footprint in plan). Crank radius
  **22 mm**, crank hub bore Ø6.3 + radial M3 set screw, pin stowed (Y24,Z25)/extended (Y24,Z7);
  crank angle ~**98.54° stowed → 56.05° extended** (~42.5° stroke). Connecting rod pin-centre
  length **35.0 mm** (corrected from infeasible 55 mm), crank x19.5–23.5, link x23.6–27.6. CAD
  disc stroke and crank/link collision checks pass at both poses.
- **Over-centre/hard-stop:** design intent is that at full extension the crank passes over-centre
  onto a printed hard stop so the ~1.3 kg pod weight is carried by the stop, not continuously by
  the disc servo; if power/E-stop occurs while on the disc, pod stays safely supported on disc;
  on all three feet it stays on three feet. **This mechanical hold, disc servo torque/current and
  the 1.3 kg lift are NOT physically tested.** Tune disc endpoint pulses (start 1650/1400 µs) and
  stop on the rough rig before final legs.

### 4.3 Gait and firmware behavior

- Manual-only edge-triggered requests from dashboard; tracking never moves legs (tested no path).
  Phases in reference model/firmware: `idle → disc_down (250 ms) → swing_air (hips ±35°,
  100 ms stagger, 350 ms hip move at ~100°/s) → disc_up (250 ms) → push (hips back) → idle`.
  Forward/back use opposite signs on front-right/front-left hips, rear neutral; turns all three
  hips same local sign staggered 0/100/200 ms (0-based 0/100/200 ms). One direction request per
  edge; at most one queued while active; halt aborts.
- Safety: walking only manual + ARMED + fresh heartbeat + no E-stop; ARM off/E-stop/link loss/
  leaving manual aborts → `settled` (disc support, hips frozen, queue cleared); reconnect needs
  fresh link + ARM off→on + new walk request. Physical FIRE is still evaluated during walking
  under normal rules (one press = 250 ms pull, network never fires). Manual pan/tilt aim updates
  remain accepted/applied during a walk step (not held); tracking never requests walking.
- Boot: no homing switches; place legs on neutral witness marks and disc retracted by hand before
  power-up; firmware never auto-homes/hot-moves legs at boot.

### 4.4 1.5 m leash and power/control

- Walking replaces separate FIRE cable with a **1.5 m leash**: 18 AWG flexible servo +5 V/0 V
  pair, physical FIRE button wiring, latching E-stop wiring, strain-relief gland/connectors;
  optional printed `leash_pendant` STL. Separate USB charger still powers ESP32/PCA logic/LED;
  common star ground; 5 A fuse; ARM relay cuts trigger +5 V only; E-stop NC cuts all servo +5 V.
  Full details: `hardware/wiring/wiring.md`, `hardware/power/power_budget.md`.

### 4.5 Rough walking test rig gate

- Before printing final legs, build/test `walk_test_rig` STL (190×190×8 mm plate with servo/hip
  clearance holes and elevated dummy tray at Z116) or equivalent scrap-wood frame carrying the
  four walking servos (3 hips + disc), 6×608ZZ, crank/link, two guide rods, belly disc and a
  **secured 1.3 kg dummy weight**; run lift/current/over-centre/forward/turn/link-loss/E-stop/
  thermal tests per `docs/WALKING.md`. **All unrun.**

## 5. Electronics and control architecture

- **Board:** one Freenove ESP32-S3-WROOM CAM (FNK0085, ESP32-S3-WROOM-1, 8 MB PSRAM, OV2640/
  OV5640 camera). WPA2 AP single client, MJPEG `/stream`, UDP command 4210/telemetry 4211,
  physical-only FIRE, boot-disarmed safety controller.
- **PWM:** one **PCA9685** at I2C 0x40 on **GPIO1 SDA / GPIO2 SCL** drives all 9 servos:
  ch0 pan, ch1 tilt, ch2 trigger, ch3 left wing, ch4 right wing, ch5 front-left hip, ch6
  front-right hip, ch7 rear hip, ch8 belly disc. PCA VCC=3.3 V; PCA V+ from E-stopped 5 V rail;
  trigger +5 V separately switched by ARM relay NO.
- **Direct pins unchanged:** GPIO41 LED ring data via 74AHCT125 (brightness cap 24.7%); GPIO42
  physical FIRE button to GND (pull-up, 30 ms/100 nF debounce); GPIO38 ARM sense divider from
  relay-switched trigger rail; GPIO39 E-stop sense divider from E-stop-switched servo rail;
  GPIO14/21/47 spare/test pads; microSD slot **EMPTY** because GPIO38/39 are SD_CMD/SD_CLK.
- **Deviation from original direct-PWM pin map:** the original compact brief assigned pan/tilt/etc.
  direct GPIO PWM; adding the walking addendum forced a PCA9685, and the **final stationary
  baseline also uses the PCA9685 for all 5 servos** (not just walking), because adding 4 walking
  servos exhausts free GPIOs and direct LEDC would conflict with camera XCLK timing. The PCA9685
  is therefore in the stationary BOM/cap; see `firmware/README.md` and `docs/PROTOCOL.md`.
- **Power:** 5 V 5 A adapter → 5 A fuse → latching NC E-stop → 5 V servo rail (+2200 µF); separate
  USB charger 5 V ≥2 A for logic/LED; all grounds at one star; worst-case simultaneous servo
  stall >5 A explicitly warned. External wall adapters/fuse/E-stop/relay packaging are not modelled
  inside the base and need physical packaging/wiring; see OPEN_ISSUES.

## 6. Software architecture (host)

`software/ovis/` standard-library core: `protocol.py` (CRC framing/commands/telemetry),
`controller_model.py` (safety/fire/walking reference state machine mirroring firmware intent),
`tracking.py` (PD, 3% deadband, rate limits, hold 2 s/scan), `detector.py` (lazy mediapipe
person detector), `calibration.py`/`calibrate.py` (FOV/camera-blaster offsets), `dashboard.py`
(local web UI, manual aim/deploy/stow/tracking toggle/walk controls—no fire/arm), `sim.py`
(headless synthetic/webcam simulation + fake link + UDP), `logger.py` (JSONL telemetry, no
images/faces), `sounds.py` + generated original WAV cues. See `software/README.md`.

## 7. Key deviations, assumptions and open items (summary)

| Item | Status / honest note |
|---|---|
| Shell finished depth 130.74 mm vs nominal 140 | Front service aperture removes front ovoid; both values reported in CAD/report |
| Overall footprint bbox wider than Ø220 centres | Printed foot pads extend outward; foot centres exactly Ø220 |
| Disc servo under-slung 20.7 mm below base bottom | Packing solution to fit 3 hips + pan + ballast in Ø130; hidden in plan under base; deviation documented |
| Guide rods fixed to disc (not body) | Corrected design; engagement 23 mm at both ends verified in CAD |
| Camera lens ~20 mm behind slit | Narrow eye slit/FOV/vignette risk; unmeasured; tracking calibration and possible rework open |
| Over-centre/hard-stop carry of 1.3 kg | Design/geometry intent only; physical power-off hold and lift **UNRUN** |
| Walking targets 2–3 cm/s, ~20°/step, 1–1.5 s cycle | Theoretical/calculated only; **UNRUN** measurement |
| External power pack packaging | Fuse/E-stop/relay/adapters not modelled inside base; inline/leash packaging must be bench-built |
| Wire harness through pan/tilt joints | No wire geometry in CAD; service loop/fit check required |
| Firmware compile/flash | **NOT compiled/flashed** here; PlatformIO unavailable; source review only |
| All printed fit/mass/strength/current/thermal | **UNRUN**; masses are CAD planning estimates; fit coupon verifies critical fits |
| Walking budget overage | Likely exceeds ₹8,000; explicit warning in `docs/BUDGET.md`; no prices/links invented |
