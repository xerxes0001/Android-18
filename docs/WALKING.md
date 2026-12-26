# OVIS-1 — walking and waist-turn subsystem (Phase 2 addendum)

> **Status:** design + source/CAD phase. The walking mechanism and rough test rig are modelled and
> source/CAD verified; **no walking hardware has been printed, powered or tested**. The addendum
> requires building the stationary turret first, then testing one rough frame with the four
> walking servos and a secured 1.3 kg dummy weight before printing/fitting final legs. All
> measured targets below remain **UNRUN** until that test; see `docs/OPEN_ISSUES.md`.

## 1. What the addendum changes

| Item | Stationary pod (Phase 1) | Walking pod (Phase 2) |
|---|---|---|
| Servos | 3 × MG996R (pan, tilt, trigger) + 2 × SG90 wings = 5 | **+ 3 hip MG996R + 1 belly-disc MG996R = 7 × MG996R + 2 × SG90 (9 total)** |
| PWM | **PCA9685 16-channel PWM over I2C** (GPIO1 SDA, GPIO2 SCL) drives all 5 servos — this is the final stationary baseline, not direct GPIO | **same PCA9685**, adding hip/disc channels 5 (FL hip), 6 (FR hip), 7 (rear hip), 8 (belly disc); avoids GPIO exhaustion and LEDC/camera timer clashes |
| Legs | fixed printed PETG legs, Z 0–60 | each leg swings on a **vertical hip axis**; each hip shaft runs in **two 608ZZ bearings** so the servo only turns the leg |
| Underside | open under base drum | **hidden belly disc** (Ø90 mm) lowered by one under-slung MG996R through a crank r22 + 35 mm link and two fixed-to-disc guide rods |
| Safety cable | 5 V servo power → fuse → E-stop, plus physical FIRE cable | **one 1.5 m leash**: 18 AWG +5 V/0 V servo power pair, physical FIRE button, latching E-stop, strain relief |
| Protocol | aim/deploy/stow | adds optional `walk` request (manual mode only); still **no arm/fire/trigger/shoot fields** |
| Budget | stationary caps S01–S20 include PCA9685; **₹6,650 cap + ₹1,200 reserve = ₹7,850 ≤ ₹8,000** (arithmetic only, prices unverified) | **walking delta W01–W09 adds 4 MG996R, 6 extra 608ZZ, guide rods, linkage/leash/pads/hardware/filament — likely exceeds the ₹8,000 cap; see `BOM.csv`/`docs/BUDGET.md` (no prices invented)** |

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
  It is the brief's base ballast; the cradle trim pocket is optional small trim only (CAD cradle
  group COM is 7.55 mm from tilt axis, ≤15 mm, trim 0 g needed). Retention straps/clips are a
  build-time detail (see `docs/ASSEMBLY.md` / `docs/OPEN_ISSUES.md`).
- **Common-platform note:** the pan servo, PCA9685/ESP32/74AHCT125 stack, turntable, yoke,
  cradle and shell carry over. Servo/electronics brackets, disc-servo mount, seam/ballast
  retention and wiring service loops are not all detailed in CAD; verify/design during build.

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

- The 5 V 5 A adapter/fuse is retained with staggered starts to limit inrush:
  - disc servo moves alone; hips hold position while disc moves;
  - hip starts are offset ~100 ms (turns 0/100/200 ms) and slew-limited; never start all three
    simultaneously;
  - **Pan/tilt aim updates are still accepted/applied during a manual walk step** — they are not
    held by the controller/firmware. Tracking never requests walking, so tracking cannot move the
    legs, and the dashboard should remain in manual mode for walking. Manual pan/tilt commands or
    wing/flap changes can move those servos while hips/disc move; keep the current budget margin
    in mind. This matches `software/ovis/controller_model.py` and firmware source.
  - A physical FIRE press while armed + fresh link may still pull the trigger for 250 ms during a
    walk step (allowed); include that load case in bench current/thermal tests.
- Worst-case simultaneous stall (9 servos/mechanics jam) is estimated >15–18 A, far above 5 A.
  The 5 A fuse protects the rail; verify normal step + lift + fire peak and rail sag at the pod.
  If sag/reset occurs, use a verified higher-current 5 V supply (budget delta W09) — do not
  raise the fuse above wiring/adapter limits.

## 4. Leash and power

```
mains → 5 V 5 A adapter (outside enclosure/leash pack)
          │ +5 V / 0 V, 18 AWG pair, 1.5 m leash
          ├─ 5 A fuse → latching NC E-STOP → 5 V servo rail (+ 2200 µF)
          │      ├─ pan, tilt, wings, 3 hips, disc servos via PCA9685 V+ (E-stop switched)
          │      └─ ARM key/toggle → 5 V relay coil; relay NO → trigger servo +5 V ONLY
          └─ star ground shared with logic charger at the pod
USB charger (separate) → ESP32-S3-WROOM CAM + PCA9685 VCC (3.3 V) + 74AHCT125 + LED ring
FIRE physical NO button (in leash pendant) → GPIO42–GND, internal pull-up, pressed LOW
E-stop sense divider: E-stop-switched servo +5 V → 10 kΩ → GPIO39 → 15 kΩ → GND; LOW=ESTOP
ARM sense divider: relay-switched trigger +5 V → 10 kΩ → GPIO38 → 15 kΩ → GND
microSD slot EMPTY (GPIO38/39 are SD_CMD/SD_CLK)
```

- Leash length **1.5 m** working radius; treat it as a floor hazard and mark a smaller walking
  area so it cannot pull the pod off a step/table. **Never walk on a table**; flat floor only.
- 18 AWG copper pair drop at 5 A over 1.5 m ≈ `2 × 1.5 m × 0.0205 Ω/m × 5 A ≈ 0.31 V` plus
  connector drop; measure rail at the pod under lift/hip/fire peaks, use keyed/strain-relieved
  connectors, crimp/solder and test connector temperature.
- PCA9685 VCC=3.3 V logic, I2C address 0x40, V+ from E-stopped servo rail (never trigger-unswitched
  rail). Trigger +5 V comes only through the ARM relay NO contacts; no ESP32 GPIO controls ARM or
  the relay. Verify purchased MG996R/SG90 accept 3.3 V PWM high or add a verified level solution
  without weakening interlocks (open bench item).

## 5. Controller/firmware behaviour

- Non-blocking walking state machine: `idle → disc_down → swing_air → disc_up → push → idle`;
  abort enters **`settled`** (hips frozen, disc support requested); next fresh direction request
  runs **`recover_home`** (return hips to 0 staggered on the disc) then **`recover_up`** (retract
  disc) → idle. The original step is not auto-resumed; request it again.
- A walk direction is accepted only when: **manual mode, armed, E-stop clear, heartbeat fresh, no
  fault, idle/settled with fresh edge** (`walk` previous ≠ direction → direction). One request =
  one step. At most one extra direction is queued while a step is active; safety aborts clear the
  queue. `halt` edge enters `settled`; no new step until a fresh request after recovery.
- **Heartbeat loss > 300 ms:** aim freezes, trigger is blocked/dropped, walking settles/freezes and
  disc supports; arming is dropped. Reconnection alone changes nothing; needs fresh heartbeat +
  physical **ARM off→on** cycle (ARM sense must be observed LOW while E-stop released first).
- **ARM off mid-step:** walking becomes inactive → settles to disc support/hips freeze; new steps
  blocked until ARM is cycled on (and fresh link). **E-stop** cuts all servo +5 V in hardware;
  controller latches ESTOP, reports it, trigger/walk stop; release + fresh link + ARM cycle
  required. Over-centre disc/three-foot stability on hardware is unverified (§6).
- **Firing during walking:** physical FIRE is evaluated every loop; one new debounced press while
  armed + fresh link + no E-stop triggers one 250 ms pull even during a walk step. Network
  dashboard/UDP commands can never arm or fire.
- **Tracking never moves legs:** the host tracking controller has no walking API; walk commands
  are manual-only edge-triggered dashboard actions using the protocol `walk` field. Pan/tilt aim
  is not automatically held during a step (see §3.4); manual aim commands remain available.
- **Telemetry** adds: `walk_state`, `walk_kind`, `walk_steps` (plus `walk_step_count`),
  `walk_disc_down` (alias `disc_down`), `walk_hip_targets` (object front_right/front_left/rear,
  alias `walk_hip_deg`), `walk_moving_hips`, `walk_stagger_ms`, `walk_manual_only`.
  See `docs/PROTOCOL.md` and `firmware/ovis_sentry/src/main.cpp`.
- **Boot:** walk idle, disc stowed, hips neutral; no homing switches. The operator must array
  witness marks/retract disc by hand before power-up; firmware does not auto-home or hot-move.

## 6. Rough-frame gate before printing final legs

Do **not** print/fit the final walking legs first. Build/test the low-cost rough rig
(`cad/export/stl/walk_test_rig.stl` + `dummy_weight_tray.stl`, or equivalent scrap-wood/acrylic
plate with printed brackets) carrying:

- four walking servos (3 hip MG996R + 1 disc MG996R), 6×608ZZ in hip bosses, optional hip shafts,
- crank, 35 mm link, two Ø6×104 guide rods fixed to disc lugs, fixed bushings, belly disc,
- **secured 1.3 kg dummy weight** in the tray at intended COM (strapped/bound so it cannot fall),
- temporary legs/foot pads, 5 V 5 A fused/E-stopped supply + current measurement, E-stop/ARM/FIRE
  as appropriate. Use only a clear flat floor/bench-safe rig; keep hands/feet clear.

### Pass criteria (record actual numbers; all UNRUN)

| Test | Target / pass criterion | Measured |
|---|---|---|
| Lift 1.3 kg disc support | Full 18 mm stroke up/down under 1.3 kg; no servo stall; no ESP32 reset; rail ≥4.5 V at pod; fuse intact | **not yet tested** |
| Current by phase | Disc alone inrush ≤5 A/within supply; hip steps within adapter/fuse rating; record peak with physical FIRE pull during walking | **not yet tested** |
| Over-centre/hard-stop hold | With 1.3 kg on disc, remove servo power: pod stays supported on disc without collapsing/back-driving; on feet stays on three feet; never rests on two legs | **not yet tested** |
| Forward/back gait | 10 clean steps on flat floor; speed target 2–3 cm/s (source nominal 1.4 s cycle); repeatable; rear skid drags, front rubber pads grip | **not yet tested** |
| Body turn | Left/right turn; measure degrees/step (target ≈20°; source nominal 1.6 s cycle); no foot/leg/rod collision | **not yet tested** |
| Link-loss settle | Cut heartbeat mid-step: aim freezes, trigger blocked/dropped, hips stop, disc support, no auto re-arm; needs ARM off→on + fresh link | **not yet tested** |
| E-stop mid-step | On disc: supported after hardware cut; logic stays up and reports `ESTOP`; no auto re-arm; release+cycle required | **not yet tested** |
| Leash/strain relief | 1.5 m leash does not pull pod or unseat connectors through full turn; 18 AWG drop measured; marked area respected | **not yet tested** |
| Thermal | Servos/relay/fuse/wires stay touch-safe through 10 steps + 1.3 kg lifts + FIRE load | **not yet tested** |

Only after these pass should final PETG walking base/legs be printed and the stationary pod
transferred. The stationary baseline must pass its own bench/safety checks before conversion.
See `docs/ASSEMBLY.md §4` for build order.

## 7. Budget, deviations and safety caveats

- **Explicit walking-budget overage:** 4 extra MG996R + 6 extra 608ZZ + Ø6 steel guide rods +
  linkage pins/clips + leash hardware/pendant + TPU/PETG filament/extra fasteners are **not covered
  by the stationary cap** and likely push a fully purchased walking build over ₹8,000. The PCA9685
  is already in the stationary baseline/BOM (so not counted again in the delta). Options in
  `docs/BUDGET.md`: reuse/owned parts, verified cheaper suppliers, defer walking kit/drop reserve;
  **no price or link is invented** — fill real quotes/dates in `BOM.csv`.
- CAD deviations recorded in `docs/DESIGN.md`/`docs/MASS_REPORT.md`: disc servo is under-slung
  20.7 mm below base bottom (hidden in Ø130 footprint), hip bearing bosses extend below stationary
  base floor, guide rods are fixed to disc lugs (not body), and shell finished depth is 130.74 mm
  vs 140 nominal because the front aperture opens the front. These are CAD/source-verified
  geometry; physical fit remains unverified.
- Walking only in a **marked flat floor area** inside the 1.5 m leash radius; never near stairs,
  table/bench edges, people's feet or pets. Rubber-padded front feet, smooth rear skid.
- At full disc extension the pod is ~310 mm tall (+10 mm over 300 mm nominal, at the upper
  tolerance boundary); verify physical height/lift with final build.
- Printed fit, servo/gearbox strength, bearing alignment, over-centre hold, gait speed/turn,
  slip, current/thermal, leash and all safety interlocks remain **UNRUN**; tracked in
  `docs/OPEN_ISSUES.md`. Firmware is **UNCOMPILED/UNFLASHED/UNBENCHED**.
