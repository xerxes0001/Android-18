# OVIS-1 — walking and waist-turn subsystem (Phase 2 addendum)

> **Status:** design + source/CAD phase. The walking mechanism and rough test rig are modelled and
> source/CAD verified; **no walking hardware has been printed, powered or tested**. The addendum
> requires building the stationary turret first, then testing one rough frame with the four
> walking servos and a secured 1.3 kg dummy weight before printing/fitting final legs. All
> measured targets below remain **UNRUN** until that test; see `docs/OPEN_ISSUES.md`.

## 1. What the addendum changes

| Item | Stationary pod (Phase 1) | Walking pod (Phase 2) |
|---|---|---|
| Actuators | 3 × MG996R (pan, tilt, **feed/pusher**) + 2 × SG90 wings = 5 servos, **plus two counter-rotating 5 V brushed flywheel motors** on a dual H-bridge/MOSFET driver (GPIO47 PWM) | **+ 3 hip MG996R + 1 belly-disc MG996R = 7 × MG996R + 2 × SG90 (9 servos total)**, plus the same twin-flywheel launcher |
| PWM | **PCA9685 16-channel PWM over I2C** (GPIO1 SDA, GPIO2 SCL) drives all 5 servos (ch2 = feed/pusher); motor driver PWM/EN on GPIO47 with 100 kΩ pulldown | **same PCA9685**, adding hip/disc channels 5 (FL hip), 6 (FR hip), 7 (rear hip), 8 (belly disc); avoids GPIO exhaustion and LEDC/camera timer clashes; same GPIO47 motor PWM |
| Legs | fixed printed PETG legs, Z 0–60 | each leg swings on a **vertical hip axis**; each hip shaft runs in **two 608ZZ bearings** so the servo only turns the leg |
| Underside | open under base drum | **hidden belly disc** (Ø90 mm) lowered by one under-slung MG996R through a crank r22 + 35 mm link and two fixed-to-disc guide rods |
| Safety cable | stationary FIRE cable; 2-pole E-stop and 2-pole ARM relay in external power pack | **one 1.5 m leash**: 18 AWG +5 V/0 V servo power pair, physical FIRE button, latching 2-pole E-stop wiring, strain relief; **add a second 18 AWG motor-supply pair if launching while walking**, or keep the motor adapter disconnected/launcher-disabled until the harness is re-rated/tested |
| Power | **three supplies**: USB logic 5 V ≥2 A; servo 5 V 5 A → 5 A fuse → E-stop pole A; motor 5 V ≥6 A → 6 A fuse → E-stop pole B; 2-pole ARM relay gates feed +5 V (pole A) and motor VM (pole B); motor fuse/E-stop pole B/rail **not separately sensed** | same three supplies/fuses/2-pole E-stop/2-pole ARM relay carried over; leash current/voltage-drop and simultaneous walking+launch loads must be bench-verified |
| Protocol | aim/deploy/stow; physical FIRE launches 750 ms latched sequence (spinup 350 ms → feed 250 ms → coast 150 ms) | adds optional `walk` request (manual mode only); still **no arm/fire/trigger/shoot fields**; tracking never walks or fires |
| Budget | stationary BOM S01–S26: **₹7,750 planning cap + ₹200 reserve = ₹7,950 ≤ ₹8,000** (₹50 headroom; arithmetic only, prices/links unverified) | **walking delta W01–W09 adds 4 MG996R, 6 extra 608ZZ, guide rods, linkage/leash/pads/hardware/filament (plus second motor pair if walking+launching) — likely exceeds the ₹8,000 cap; see `BOM.csv`/`docs/BUDGET.md` (no prices invented)** |

The stationary turret remains buildable and testable first; the walking parts are additive. Waist
turn is the existing pan servo, limited to ±80°. The files in `cad/params.py` and
`cad/parts_walking.py` are the geometry of record; `docs/MASS_REPORT.md` has the checked numbers.

## 2. Geometry and support rule

- Three feet on a Ø220 mm circle at 120°: front-right at 30°, front-left at 150°, rear at **270°
  (−90°; rear at −Y)**. Foot pads extend beyond the Ø220 centre circle in CAD (rear tip y=−127 mm).
- Hip axes are vertical at radius **48 mm** from the pan axis (CAD hip servo cases centred at
  radius 47.5 mm, tangential, Z80–116). Plan leg length from hip to foot is `110 − 48 = 62 mm`.
- **Always supported on the belly disc or all three feet, never on two legs.** Hips only swing
  while the disc is down and supports the pod; when the disc is up, all three feet are planted.
- **Belly disc:** Ø90 mm, stowed hidden inside the Ø130 mm base plan shadow. Its bottom sits
  **Z=8 mm** above the floor when feet are at Z=0. It travels **18 mm** downward relative to the
  body: **8 mm to contact the floor + 10 mm lifting the body** so all three feet are ~10 mm off
  the floor; world pod height at full extension is **≈310 mm** (CAD 310.0).
- **Over-centre / hard-stop support:** at full extension the crank passes over-centre onto a
  hard stop as design intent so a power loss/E-stop while on the disc does not drop the pod; with
  feet planted, the pod remains on all three feet. **Physical holding under 1.3 kg with servo
  power removed is UNVERIFIED** and is a mandatory rough-rig gate (§6). CAD confirms disc
  stroke/collision/support margins only.
- **Disc drive (final CAD):** one under-slung MG996R case at **Y3.65–44.35, Z39.3–59.0** (shaft
  at Y24, Z49.15 = **20.7 mm below base bottom Z60**, still inside the Ø130 plan footprint) turns
  a **crank radius 22 mm** and **connecting link 35.0 mm** pin centres (crank x19.5–23.5, link
  x23.6–27.6, parallel to YZ). Crank angle **98.54° stowed → 56.05° extended**; pin moves Z25→7
  (relative body), disc relative Z8–32 stowed → −10–14 extended. Two **Ø6 × 104 mm guide rods are
  fixed to the belly-disc lugs** (X=±28) and slide through **printed bushings fixed in the base
  bridge at Z59–82**; engagement is **23 mm** both stowed and extended. The rods take side loads
  and stop disc rotation; they do not float with the body.
- **Hip bearings:** two 608ZZ per hip in the walking base (pockets Z42–49 and Z52–59, open from
  the top); hip shaft/clamp engages servo couplers at Z64–73.1; optional printed or steel
  Ø8×36 mm shafts. Hip bearing bosses extend below the stationary base floor (local Z40–60).
- **Ballast:** the same removable **200 g steel plate (Ø121×3.0 mm; CAD mass 200.6 g)** stays low
  in the base drum at **walking Z64–67**, with three R14 hip-coupler holes and side-arm notches.
  It is the brief's base ballast. The redesigned twin-flywheel launcher shifts the cradle balance,
  so a **captive ~24.9 g steel trim ballast** sits in the rear cradle pocket
  (`TRIM_BALLAST_ZONE=(-22,22,-52,-44,197,206)`); CAD cradle group is **265.01 g**, COM YZ
  **[1.96, 216.35] mm**, **11.52 mm** from the tilt axis (≤15 mm target). Retention straps/clips/
  covers for both ballast items are build-time details (see `docs/ASSEMBLY.md` / `docs/OPEN_ISSUES.md`);
  weigh the real assembly and verify cradle/base balance before powered motion.
- **Launcher carried over:** the same printed PETG `launcher_mount`, two Ø26×9 mm flywheels on
  counter-rotating 5 V brushed motors, single-dart U-channel guide and PCA ch2 feed/pusher stay on
  the tilting cradle; CAD walking stowed/lifted geometry checks include the launcher/trim ballast
  and sweeps (see `cad/verification.json`). The motor-driver reference envelope moved to
  X26–50, Y−32…−14, Z67.5–75.5 (right-rear base quadrant) and is checked clear of walking rear hip/
  ESP32/base wall; verify the actual purchased board/connectors fit there.
- **Common-platform note:** the pan servo, PCA9685/ESP32/74AHCT125/motor-driver stack, turntable,
  yoke, cradle, launcher and shell carry over. Servo/electronics/driver brackets, disc-servo
  mount, seam/ballast/wheel-guard retention and wiring service loops are not all detailed in CAD;
  verify/design during build.

## 3. Gait (reference/controller and firmware constants)

Let β be hip rotation from neutral looking down from +Z; horn orientation/signs are tuned on the
rough rig (`config.h`/calibration). One manual edge-trigger request = one step. Source timing
constants: **disc stroke 250 ms**, **hip move 350 ms** (slew ~100°/s; firmware updates at 50 Hz,
≤2°/20 ms tick), **stagger 100 ms**. Controller/firmware phase names:
`idle → disc_down → swing_air → disc_up → push → idle`.

### 3.1 Forward step

1. **`disc_down` (250 ms):** disc servo alone extends the disc 18 mm; after 8 mm it touches the
   floor and lifts the feet 10 mm, passing over-centre to the hold stop.
2. **`swing_air` (~450 ms incl. stagger):** front-right rotates **+35°** and front-left **−35°**
   (CCW/CW from above), moving both front feet forward (+Y) and inward while supported on the
   disc; rear stays neutral. The two hips start **staggered 100 ms** (FR at t=0, FL at t=100 ms),
   each moving 350 ms at ~100°/s.
3. **`disc_up` (250 ms):** disc retracts 18 mm relative to body; the feet settle on the floor in
   their forward position.
4. **`push` (~450 ms incl. stagger):** both front hips return to 0° (100 ms stagger), pushing
   the body forward while the rubber-padded front feet grip; the smooth rear skid is dragged
   forward and slips. Ends neutral; body advanced.

For β = 35°, hip radius 48 mm, foot radius 110 mm, theoretical front-foot forward travel is
`Δy = L·[sin(θ+β) − sin(θ)]`, θ=30° → **≈25 mm per step** before slip. Source forward/back cycle
is nominally **250 + 450 + 250 + 450 = 1400 ms (1.4 s)**, giving theoretical ~1.8 cm/s; the
**target is 2–3 cm/s with ~1–1.5 s cycle**, to be measured on the rough rig and tuned (slip,
surface, actual slew). Targets are unverified purposes, not measured results.

### 3.2 Reverse step

Same four phases/source timings with signs reversed in `swing_air` and `push`: front feet swing
backward on the disc, then push backward while planted; rear skid drags backward.

### 3.3 Turn the whole body (`turn_left` / `turn_right`)

1. `disc_down` 250 ms.
2. All three hips rotate the **same local direction** by 35°, **staggered 0 / 100 / 200 ms** (order
   FR, FL, rear; 350 ms each). Feet triangle rotates relative to body theory:
   `Δψ = atan2(L·sin β, r_hip + L·cos β) = atan2(62·sin35°, 48 + 62·cos35°) ≈ 19.8°`.
3. `disc_up` 250 ms; feet settle.
4. All three hips return to 0° (same stagger), pushing the body around in the opposite direction
   while feet grip/slip. Nominal source cycle **1600 ms (1.6 s)**; target rotation **≈20° per
   step** (unmeasured; slip varies with floor).
`turn_left` uses local **+35°** on the disc then returns to 0 (body CCW); `turn_right` uses −35°.
To turn only the head at the waist, use the pan servo (±80°), not the legs.

### 3.4 Stagger, current, and what moves during a step

- The 5 V 5 A servo adapter/fuse and 6 A motor fuse are retained with staggered starts to limit
  servo inrush:
  - disc servo moves alone; hips hold position while disc moves;
  - hip starts are offset ~100 ms (turns 0/100/200 ms) and slew-limited; never start all three
    simultaneously;
  - **Pan/tilt aim updates are still accepted/applied during a manual walk step** — they are not
    held by the controller/firmware. Tracking never requests walking, so tracking cannot move the
    legs, and the dashboard should remain in manual mode for walking. Manual pan/tilt commands or
    wing/flap changes can move those servos while hips/disc move; keep the current budget margin
    in mind. This matches `software/ovis/controller_model.py` and firmware source.
  - A physical FIRE press while armed + fresh link may still run the **latched launch sequence
    (spin-up 350 ms → feed 250 ms → coast 150 ms)** during a walk step (allowed). It loads the
    E-stop-switched servo rail (feed MG996R on ARM relay pole A) and the motor rail/driver (ARM
    relay pole B). Include that simultaneous load case in bench current/thermal tests; keep
    fingers/hair/cables clear of the wheel nip and ensure the wheel guard/backstop are fitted.
  - Worst-case simultaneous servo stall (9 servos/mechanics jam) is estimated >15–18 A, far above
    the 5 A servo fuse; motor pair inrush/run current is additional on the separate 6 A rail.
    Fuses protect the rails/wiring; verify normal step + lift + feed + flywheel launch peak and
    rail sag at the pod. If sag/reset occurs, use a verified higher-current 5 V servo supply
    (budget delta W09) — do not raise a fuse above wiring/adapter/driver limits.

## 4. Leash and power

```
mains → 5 V 5 A servo adapter (outside enclosure/leash pack)
          │ +5 V / 0 V, 18 AWG pair, 1.5 m leash
          ├─ 5 A servo fuse → latching 2-pole NC E-STOP pole A → 5 V servo rail (+ 2200 µF)
          │      ├─ pan, tilt, wings, 3 hips, disc servos via PCA9685 V+ (E-stop switched)
          │      └─ ARM key/toggle → 5 V 2-pole/DPST-NO relay coil; pole A NO → feed MG996R +5 V ONLY
mains → separate 5 V ≥6 A motor adapter (outside enclosure/leash pack)
          │ +5 V / 0 V, 18 AWG second pair if launching while walking (otherwise keep motor
          │   adapter disconnected/launcher-disabled until leash harness re-rated/tested)
          └─ 6 A motor fuse → E-STOP pole B → 5 V motor rail (+ 1500 µF + 100 nF/motor)
                 └─ ARM relay pole B NO → motor driver VM → two counter-rotating 5 V brushed motors
USB charger (separate 5 V ≥2 A) → ESP32-S3-WROOM CAM + PCA9685 VCC (3.3 V) + motor-driver logic
                                  + 74AHCT125 + LED ring
FIRE physical NO button (in leash pendant) → GPIO42–GND, internal pull-up, pressed LOW,
  100 nF debounce; one new press = one latched 350/250/150 ms launch sequence
E-stop sense divider: E-stop-switched servo +5 V → 10 kΩ → GPIO39 → 15 kΩ → GND; LOW=ESTOP
ARM sense divider: relay-switched feed MG996R +5 V → 10 kΩ → GPIO38 → 15 kΩ → GND
Motor driver PWM/EN: GPIO47 → 100 kΩ pulldown to star GND → driver input (3.3 V logic)
microSD slot EMPTY (GPIO38/39 are SD_CMD/SD_CLK); GPIO14/21 spare (GPIO14 candidate future
  motor-rail sense)
```

- **Motor fuse/E-stop pole B is not separately sensed** in the baseline: a blown 6 A fuse or
  open E-stop pole B stops both flywheels while GPIO39 still sees the E-stop-servo rail and the
  feed servo can still pulse if armed/fired. The logic cannot distinguish this from a dead driver;
  monitor/check the motor fuse/E-stop pole B physically, or add the optional future motor-rail
  divider to spare GPIO14 plus firmware fault check.
- **Walking+launcher leash warning:** the existing 18 AWG servo pair is sized for the servo rail
  only; it is **not sufficient for the motor rail** (flywheel start/run current). Add a second
  18 AWG motor-supply pair (with fuse/E-stop pole B/relay wiring as above, strain-relieved,
  keyed/colour-coded) or leave the motor adapter disconnected and launcher disabled while walking.
  Re-rate/test harness voltage drop, connector current and thermal before walking with a live
  launcher.
- Leash length **1.5 m** working radius; treat it as a floor hazard and mark a smaller walking
  area so it cannot pull the pod off a step/table. **Never walk on a table**; flat floor only.
- 18 AWG copper pair drop at 5 A over 1.5 m ≈ `2 × 1.5 m × 0.0205 Ω/m × 5 A ≈ 0.31 V` plus
  connector drop; measure the **servo** rail and (if used) **motor** rail at the pod under lift/
  hip/feed/flywheel launch peaks; use keyed/strain-relieved connectors, crimp/solder and test
  connector temperature. Do not daisy-chain motor current through the servo pair.
- PCA9685 VCC=3.3 V logic, I2C address 0x40, V+ from E-stopped servo rail (never unswitched or
  ARM-only rail). Feed MG996R +5 V comes only through ARM relay pole A NO; motor driver VM comes
  only through ARM relay pole B NO; no ESP32 GPIO controls ARM or either relay. Verify purchased
  MG996R/SG90 accept 3.3 V PWM high or add a verified level solution without weakening interlocks
  (open bench item). Verify motor driver rating/3.3 V PWM/thermal/GPIO47 boot state.

## 5. Controller/firmware behaviour

- Non-blocking walking state machine: `idle → disc_down → swing_air → disc_up → push → idle`;
  abort enters **`settled`** (hips frozen, disc support requested); next fresh direction request
  runs **`recover_home`** (return hips to 0 staggered on the disc) then **`recover_up`** (retract
  disc) → idle. The original step is not auto-resumed; request it again.
- A walk direction is accepted only when: **manual mode, armed, E-stop clear, heartbeat fresh, no
  fault, idle/settled with fresh edge** (`walk` previous ≠ direction → direction). One request =
  one step. At most one extra direction is queued while a step is active; safety aborts clear the
  queue. `halt` edge enters `settled`; no new step until a fresh request after recovery.
- **Heartbeat loss > 300 ms:** aim freezes, any active launch aborts immediately (motors off, feed
  rest), walking settles/freezes and disc supports; arming is dropped. Reconnection alone changes
  nothing; needs fresh heartbeat + physical **ARM off→on** cycle (ARM sense must be observed LOW
  while E-stop released first).
- **ARM off mid-step:** walking becomes inactive → settles to disc support/hips freeze; new steps
  blocked until ARM is cycled on (and fresh link). Also immediately drops motor VM and feed +5 V
  via both relay poles. **2-pole E-stop** cuts **both** servo +5 V and motor +5 V in hardware;
  controller latches ESTOP, reports it, launch/walk stop; release + fresh link + ARM cycle
  required. Over-centre disc/three-foot stability on hardware is unverified (§6).
- **Launch during walking:** physical FIRE is evaluated every loop; one new debounced press while
  armed + fresh link + no E-stop starts one **latched sequence — spin-up 350 ms (motors only) →
  feed 250 ms (motors + ch2 pusher) → coast 150 ms (pusher rest, motors on) → idle (motors off),
  750 ms total** — even during a walk step. Shots increment when feed starts; new presses during
  an active sequence are ignored; release during spin-up still completes the latched launch;
  E-stop/heartbeat/ARM loss aborts immediately. Network dashboard/UDP commands can never arm,
  spin motors, move the feed or launch.
- **Tracking never moves legs:** the host tracking controller has no walking API; walk commands
  are manual-only edge-triggered dashboard actions using the protocol `walk` field. Pan/tilt aim
  is not automatically held during a step (see §3.4); manual aim commands remain available.
- **Telemetry** adds: `walk_state`, `walk_kind`, `walk_steps` (plus `walk_step_count`),
  `walk_disc_down` (alias `disc_down`), `walk_hip_targets` (object front_right/front_left/rear,
  alias `walk_hip_deg`), `walk_moving_hips`, `walk_stagger_ms`, `walk_manual_only`; launch fields
  `flywheel_on`, `feed_active`, `launch_phase`, `launch_remaining_ms`, `shots`,
  `fire_release_required`. See `docs/PROTOCOL.md` and `firmware/ovis_sentry/src/main.cpp`.
- **Boot:** walk idle, disc stowed, hips neutral, motors off, feed at rest; no homing switches. The
  operator must align witness marks/retract disc by hand before power-up; firmware does not
  auto-home or hot-move.

## 6. Rough-frame gate before printing final legs

Do **not** print/fit the final walking legs first. Build/test the low-cost rough rig
(`cad/export/stl/walk_test_rig.stl` + `dummy_weight_tray.stl`, or equivalent scrap-wood/acrylic
plate with printed brackets) carrying:

- four walking servos (3 hip MG996R + 1 disc MG996R), 6×608ZZ in hip bosses, optional hip shafts,
- crank, 35 mm link, two Ø6×104 guide rods fixed to disc lugs, fixed bushings, belly disc,
- **secured 1.3 kg dummy weight** in the tray at intended COM (strapped/bound so it cannot fall),
- temporary legs/foot pads, 5 V 5 A fused/E-stopped servo supply + current measurement,
  E-stop/ARM/FIRE as appropriate. Use only a clear flat floor/bench-safe rig; keep hands/feet
  clear of servos/linkage and any launcher. If testing simultaneous launch loads, use the separate
  6 A fused/E-stopped motor rail and second 18 AWG pair, with a guarded/unloaded or safely
  backstopped foam-only launcher; otherwise keep launcher disabled/motor supply disconnected.

### Pass criteria (record actual numbers; all UNRUN)

| Test | Target / pass criterion | Measured |
|---|---|---|
| Lift 1.3 kg disc support | Full 18 mm stroke up/down under 1.3 kg; no servo stall; no ESP32 reset; servo rail ≥4.5 V at pod; 5 A fuse intact | **not yet tested** |
| Current by phase | Disc alone inrush ≤5 A/within supply; hip steps within adapter/fuse rating; record peak with physical FIRE launch during walking if tested (separate 6 A motor rail) | **not yet tested** |
| Over-centre/hard-stop hold | With 1.3 kg on disc, remove servo power: pod stays supported on disc without collapsing/back-driving; on feet stays on three feet; never rests on two legs | **not yet tested** |
| Forward/back gait | 10 clean steps on flat floor; speed target 2–3 cm/s (source nominal 1.4 s cycle); repeatable; rear skid drags, front rubber pads grip | **not yet tested** |
| Body turn | Left/right turn; measure degrees/step (target ≈20°; source nominal 1.6 s cycle); no foot/leg/rod collision | **not yet tested** |
| Link-loss settle | Cut heartbeat mid-step: aim freezes, launch aborts (motors off/feed rest), hips stop, disc support, no auto re-arm; needs ARM off→on + fresh link | **not yet tested** |
| E-stop mid-step | On disc: supported after hardware cut of **both** servo and motor rails; logic stays up and reports `ESTOP`; no auto re-arm; release+cycle required | **not yet tested** |
| Leash/strain relief | 1.5 m leash does not pull pod or unseat connectors through full turn; servo (and motor, if fitted) pair drops measured; marked area respected | **not yet tested** |
| Thermal | Servos/relay/fuses/wires/motor driver stay touch-safe through 10 steps + 1.3 kg lifts + launch load (if tested) | **not yet tested** |

Only after these pass should final PETG walking base/legs be printed and the stationary pod
transferred. The stationary baseline must pass its own bench/safety checks before conversion.
See `docs/ASSEMBLY.md §4` for build order.

## 7. Budget, deviations and safety caveats

- **Explicit walking-budget overage:** 4 extra MG996R + 6 extra 608ZZ + Ø6 steel guide rods +
  linkage pins/clips + leash hardware/pendant + TPU/PETG filament/extra fasteners (and a second
  18 AWG motor-supply pair if walking with launcher powered) are **not covered by the stationary
  cap** and likely push a fully purchased walking build over ₹8,000. The stationary BOM is S01–S26
  with planning caps **₹7,750 + ₹200 reserve = ₹7,950 ≤ ₹8,000** (₹50 headroom; arithmetic only).
  The PCA9685 is already in the stationary baseline/BOM (so not counted again in the delta).
  Options in `docs/BUDGET.md`: reuse/owned parts, verified cheaper suppliers, defer walking kit/
  drop reserve; **no price or link is invented** — fill real quotes/dates in `BOM.csv`.
- CAD deviations recorded in `docs/DESIGN.md`/`docs/MASS_REPORT.md`: disc servo is under-slung
  20.7 mm below base bottom (hidden in Ø130 footprint), hip bearing bosses extend below stationary
  base floor, guide rods are fixed to disc lugs (not body), and shell finished depth is 130.74 mm
  vs 140 nominal because the front aperture opens the front. These are CAD/source-verified
  geometry; physical fit remains unverified.
- Walking only in a **marked flat floor area** inside the 1.5 m leash radius; never near stairs,
  table/bench edges, people's feet or pets. Rubber-padded front feet, smooth rear skid. Keep the
  launcher pointed safely/backstopped and wheels guarded when powered; remove front apron for any
  live firing.
- At full disc extension the pod is ~310 mm tall (+10 mm over 300 mm nominal, at the upper
  tolerance boundary); verify physical height/lift with final build.
- Printed fit, servo/gearbox strength, bearing alignment, over-centre hold, gait speed/turn,
  slip, current/thermal, motor/flywheel retention/guard/driver/fuse sensing, leash and all safety
  interlocks remain **UNRUN**; tracked in `docs/OPEN_ISSUES.md`. Firmware is
  **UNCOMPILED/UNFLASHED/UNBENCHED**.
