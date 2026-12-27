# OVIS-1 design description

> OVIS-1 is an original compact sentry-pod exhibit inspired by the supplied reference photo
> (white egg-shaped pod, twin vertical eye slits, side shield wings, three legs, front petal
> fairing). **No Valve/Aperture assets, textures, logos, game audio, paid STLs or code from other
> projects are used.** The face adaptation, CAD geometry and documentation are original.

## 1. System concept and build phases

- **Phase 1 — stationary baseline (delivered first):** one Freenove ESP32-S3-WROOM CAM board,
  five servos on the PCA9685 (pan, tilt, feed/pusher MG996R + two SG90 wings), a **twin
  counter-rotating 5 V brushed-motor flywheel launcher** driven through GPIO47 and a dual
  H-bridge/MOSFET driver with printed PETG `launcher_mount`, two Ø26 × 9 mm flywheels and a
  single-foam-dart U-channel guide, white PLA+ ovoid shell with twin eye slits and removable front
  petal apron, PETG base/turntable/yoke/cradle/legs, 200 g base ballast + captive ~25 g cradle
  trim ballast, fixed three-point stance on Ø220 mm foot centres. Non-lethal foam darts only.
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
- Stationary printed parts estimate **382.34 g** (PLA+ 78.25 g + PETG 304.09 g, using planning
  factors 0.32 shell/display, 0.48 structural, 0.90 TPU — **not slicer results**).
- Walking stowed height **300.0 mm**; lifted on the belly disc **310.0 mm** (+10 mm body lift,
  at the +10 mm tolerance boundary; physical check required). Walking printed estimate
  **418.19 g** (PLA+ 78.25 + PETG 335.87 + TPU 4.06), still under the 600 g printed target by
  estimate.
- All 25 unique printable STLs fit the assumed 220×220×250 mm bed as single valid solids; see
  `docs/MASS_REPORT.md` and `cad/verification.json`. The twin flywheels/motors/feed linkage are
  reference/purchased envelopes (plus printed `launcher_mount`); see §3.4.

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
  (walking Z64–67; stationary Z63.5–66.5), matching the brief’s 200 g in the base drum. The
  redesigned twin-flywheel launcher is lighter than the former stock-blaster bookkeeping envelope,
  so a **captive ~24.9 g steel trim ballast** is included in the rear cradle pocket
  (`TRIM_BALLAST_ZONE=(-22,22,-52,-44,197,206)`); CAD cradle-group mass is **265.01 g**, COM YZ
  **[1.96, 216.35] mm**, **11.52 mm** from the tilt axis (target ≤15 mm). Retain the trim ballast
  positively so it cannot shift or become a projectile; weigh and verify the real cradle COM.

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
  `launcher_mount`/flywheel envelope (±31.8 mm wheel outer half-width, 7.2 mm side margin) a clear
  front dart path when the apron is removed.
- **Removable front petal apron:** white PLA+, Z25–132, side profile
  `(25,7),(30,18),(42,29),(62,35),(88,38.5),(106,36.5),(120,32.5),(132,23)`, width up to 78 mm,
  held by magnets at Z122; display identity from the reference photo. **Remove for live firing**;
  CAD clearance checked against cradle/launcher sweep. APRON_Z0=25 matches “down to about Z25”.
  A separate physical wheel guard/containment is still required and is not modelled.

### 3.3 Side shield wings

- White PLA+ egg-slice shield panels on vertical hinges, one SG90 each side. Wing geometry
  Z156–278, hinge at **(X=±59.5, Y=−48.5)**, thickness 2.5 mm, radial offsets inner 3.2 mm/outer
  5.7 mm to clear the shell and the right-side tilt servo.
- Closed bbox `[−81.14, 81.14, −51.7, 30, 156, 278]` mm. Open angle **23.8°** gives measured open
  width **209.95 mm** (target ≈210 mm). SG90 bodies sit below wings (Z125.5–148.0 with spline to
  ~155.8 and horn ~157.8), clearing shell and meeting wing underside.
- Target flap opening 0.5 s and closed on boot/freeze/E-stop; pulses tune on bench.

### 3.4 Tilt yoke, cradle, twin-flywheel launcher and tilt servo

- **Tilt axis:** **Z=205 mm**, 75 mm above shell bottom. Limits **−10°…+20°**; CAD tilt sweep
  at −10/0/+20° shows **zero collision** after the camera mount was set back to Y=5.5 front face.
  The launcher firing axis lies along +Y at X=0, Z=205 (on the tilt axis).
- **Cradle:** PETG, outer structural width **71 mm**, carries the printed PETG `launcher_mount`,
  camera/LED eye module, feed/pusher MG996R on the bridge, captive rear trim-ballast pocket and
  launcher motor/flywheel envelopes. CAD cradle-group mass **265.01 g**, COM YZ `[1.96, 216.35]`
  mm vs tilt axis `[0,205]` → **11.52 mm** (within 15 mm with **24.9 g** trim ballast).
- **Launcher geometry (planning assumptions; non-lethal foam only):** standard foam dart envelope
  **Ø12.7 × 72 mm**. Two Ø26 × 9 mm flywheels at **X±18.8 mm**, Y63.5–72.5 mm, Z205 mm
  (axis Y68 mm), giving an **11.6 mm dry gap** between rims and **1.1 mm planned foam-dart
  compression**. Two 5 V brushed DC motor envelopes (130/180-class, planning Ø20 × 22 mm) sit at
  X±18.8, Y41–63, Z205. `launcher_mount` (61×63×72 mm bbox, PETG, 20.66 cm³/12.6 g est.) has a
  bulkhead Y38–42 with Ø21.2 mm motor bores and center dart slot, a ±27.5 mm foot on the cradle
  floor with 4× M3 holes/pilots at X±23.5/Y30,46, and a single-dart U-channel guide Y0–63
  (inner rails ±6.8 mm, outer ±8.3 mm, floor Z197.5–198.5). Dart channel bbox
  X±6.35, Y0–100, Z198.65–211.35 is checked clear of printed parts and non-flywheel references
  (14 printed pairs, 20 ref pairs, zero overlap). Wheel outer width ±31.8 mm fits inside the
  ±39 mm front aperture (7.2 mm side margin) and wheel Z192–218 fits aperture Z134–265.
  **RPM, motor model/current, flywheel material/retention/balance, wheel guard, nip force, feed
  linkage, dart compression/speed and actual launch behaviour are UNRUN and unverified.**
- **Feed/pusher:** the cradle-bridge MG996R is no longer a trigger pull; it is the **feed/pusher**
  on PCA9685 ch2. Its +5 V is switched only by ARM relay pole A NO; rest pulse `1500 µs`, push
  pulse `1050 µs` for the 250 ms feed phase, then rest. Mechanical stops/linkage must advance one
  dart into the spinning nip and retract fully when unpowered; geometry is **not fully modelled**.
- **Tilt drive:** **MG996R on the right side** of the fixed PETG yoke, direct coaxial with the
  tilt axis through the right yoke arm (case X40–76, Y±9.85, Z184.65–225.35, spline X33.1–40
  radius 3.0 at Y0/Z205). Shell right-side service relief `box(52,120,−12,12,183,227)` is
  covered by the closed right wing. **608ZZ bearing on the left** tilt axis (ring X−43…−36,
  Y0/Z205) carries the left side.
- Tilt servo is inside the fixed yoke/shell side relation: CAD sweeps confirm cradle, launcher
  mount, motors, flywheels, feed servo, camera/LED references and trim ballast clear shell/yoke/
  base/apron/wings over the full tilt range and pan ±80°.
- **Launcher safety caveat:** `launcher_mount` is a structural mount/guide, **not** a wheel guard
  or containment. Before any powered spinning/firing test, fit a physical guard, use eye
  protection and a backstop, verify wheel retention/balance, remove the front apron, and test
  with wheels removed/current-limited supply first. No metal/hard projectiles or firearm parts.

### 3.5 Stationary legs and feet

- Three printed **PETG legs**, root near base at radius 58 mm/Z60, arm to foot centre radius
  110 mm; foot Z0–60 nominal; integrated printed foot pads, optional TPU pads (not required in
  stationary assembly). Legs rotate about origin then translate to root/hip in CAD (fixed placement
  bug). Front feet at 30°/150°; rear at 270° (−Y). Foot pads extend outside Ø220 centre circle;
  support triangle inradius = 110/2 = **55 mm**. Stationary/walking static COM and margins are
  recomputed in `cad/verification.json` and `docs/MASS_REPORT.md` after the launcher redesign (COM
  stays inside the support triangle; physical balance still requires weighing the real build).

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
  under normal rules (one press starts the latched 350 ms spin-up → 250 ms feed → 150 ms coast
  launch sequence; network never fires). Manual pan/tilt aim updates remain accepted/applied
  during a walk step (not held); tracking never requests walking.
- Boot: no homing switches; place legs on neutral witness marks and disc retracted by hand before
  power-up; firmware never auto-homes/hot-moves legs at boot.

### 4.4 1.5 m leash and power/control

- Walking replaces the separate FIRE cable with a **1.5 m leash**: 18 AWG flexible servo +5 V/0 V
  pair, physical FIRE button wiring, latching 2-pole E-stop wiring, strain-relief gland/
  connectors; optional printed `leash_pendant` STL. Separate USB charger still powers ESP32/PCA
  logic/LED/motor-driver logic; common star ground; 5 A servo fuse and 6 A motor fuse; **2-pole
  E-stop cuts both servo and motor +5 V rails**; **2-pole/DPST-NO ARM relay** gates feed MG996R
  +5 V (pole A) and motor driver VM (pole B). If launching while walking, the leash needs a
  **second 18 AWG motor-supply pair** (or keep the motor adapter disconnected/launcher-disabled)
  until the harness is re-rated/tested — the existing single 18 AWG pair is insufficient for
  motor current. Motor fuse/E-stop pole B/rail is not separately sensed. Full details:
  `hardware/wiring/wiring.md`, `hardware/power/power_budget.md`.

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
  ch0 pan, ch1 tilt, **ch2 feed/pusher**, ch3 left wing, ch4 right wing, ch5 front-left hip, ch6
  front-right hip, ch7 rear hip, ch8 belly disc. PCA VCC=3.3 V; PCA V+ from E-stopped 5 V rail;
  feed MG996R +5 V separately switched by ARM relay pole A NO.
- **Direct pins:** GPIO41 LED ring data via 74AHCT125 (brightness cap 24.7%); GPIO42 physical FIRE
  button to GND (pull-up, 30 ms/100 nF debounce); GPIO38 ARM sense divider from relay-switched
  feed +5 V rail; GPIO39 E-stop sense divider from E-stop-switched servo rail; **GPIO47 motor
  driver PWM/EN** (3.3 V logic, 100 kΩ pulldown; verify boot state and driver compatibility);
  GPIO14/21 spare/test pads (GPIO14 candidate future motor-rail sense); microSD slot **EMPTY**
  because GPIO38/39 are SD_CMD/SD_CLK.
- **Deviation from original direct-PWM pin map:** the original compact brief assigned pan/tilt/etc.
  direct GPIO PWM; adding the walking addendum forced a PCA9685, and the **final stationary
  baseline also uses the PCA9685 for all 5 servos** (not just walking), because adding 4 walking
  servos exhausts free GPIOs and direct LEDC would conflict with camera XCLK timing. The PCA9685
  is therefore in the stationary BOM/cap; see `firmware/README.md` and `docs/PROTOCOL.md`.
- **Power:** three external supplies, all mains/USB adapters outside the printed enclosure, single
  star ground: (1) 5 V 5 A servo adapter → 5 A fuse → **2-pole latching NC E-stop pole A** → 5 V
  servo rail (+2200 µF); (2) 5 V ≥6 A motor adapter → 6 A fuse → **E-stop pole B** → 5 V motor
  rail (+1500 µF + 100 nF/motor) → **2-pole/DPST-NO ARM relay pole B NO** → motor driver VM →
  two brushed motors; feedback relay pole A NO → feed MG996R +5 V; (3) separate USB charger
  5 V ≥2 A for ESP32/PCA logic/driver logic/LED. Worst-case simultaneous servo stall >5 A and
  motor inrush/fuse/driver ratings are explicitly warned and require bench measurement. External
  adapters/fuses/E-stop/relay packaging are not modelled inside the base; see OPEN_ISSUES.

## 6. Software architecture (host)

`software/ovis/` standard-library core: `protocol.py` (CRC framing/commands/telemetry),
`controller_model.py` (safety/fire/walking reference state machine mirroring firmware intent),
`tracking.py` (PD, 3% deadband, rate limits, hold 2 s/scan), `detector.py` (lazy mediapipe
person detector), `calibration.py`/`calibrate.py` (FOV/camera-to-launcher offsets; legacy JSON field names
`camera_to_blaster_*` retained for compatibility), `dashboard.py`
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
| External power pack packaging | 5 A/6 A fuses, 2-pole E-stop, 2-pole ARM relay and three adapters not modelled inside base; inline/leash packaging must be bench-built; motor fuse/E-stop pole B not separately sensed |
| Twin-flywheel launcher assumptions | Foam dart 12.7×72 mm, Ø26×9 mm wheels, 11.6 mm gap/1.1 mm compression, Ø20×22 mm 130/180-class 5 V motors, 350/250/150 ms sequence are planning assumptions; motor RPM/current, wheel balance/retention/guard, driver rating, feed linkage and actual launch remain **UNRUN** |
| Cradle trim ballast | ~24.9 g steel ballast in captive rear pocket needed to keep CAD cradle COM 11.52 mm from tilt axis; real weight/CG and retention must be verified |
| Wire harness through pan/tilt joints | No wire geometry in CAD; service loop/fit check required |
| Firmware compile/flash | **NOT compiled/flashed** here; PlatformIO unavailable; source review only |
| All printed fit/mass/strength/current/thermal | **UNRUN**; masses are CAD planning estimates; fit coupon verifies critical fits |
| Walking budget overage | Likely exceeds ₹8,000; explicit warning in `docs/BUDGET.md`; no prices/links invented |
