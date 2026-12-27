# OVIS-1 assembly guide

> **Status:** assembly instructions are derived from CAD envelopes/source checks. No physical
> assembly has been performed. Use the fit coupon and current-limited bench supplies; follow
> `docs/SAFETY.md`, `hardware/wiring/wiring.md` and `hardware/power/power_budget.md` before
> connecting power or any foam dart. **Non-lethal foam darts only; wear eye protection and fit a
> physical wheel guard before any powered flywheel test.**

## 1. Tools and consumables

- Small hex drivers/keys for M2/M3 hardware, flush cutters, tweezers, fine screwdriver, pin vice/
  drill bits (2.4/3.4 mm, 2.6 mm for PETG self-tap), reamer/needle files, digital caliper, scale,
  multimeter/continuity tester, current-limited bench supply/current clamp/meter, soldering iron
  for wires/connectors, crimpers, heat-shrink, cable ties, threadlocker for metal-to-metal
  setscrews (keep away from printed holes/bearings), glue suitable for PETG/PLA+ only where
  noted, small clamps/tape.
- Recommended: printed/spare fit coupon, printed hinge pin gauge, masking tape for neutral
  witness marks, safe backstop, eye protection, a physical wheel guard/containment (build-time,
  not in STL set) for launcher tests.
- Keep all three mains/USB adapters outside the printed pod. Have a clear, dry, non-conductive
  bench and marked floor area (if testing walking) ready.

## 2. Printed parts and purchased hardware before assembly

1. Print `fit_coupon` first (see `docs/PRINTING.md`). Verify 608ZZ bearing press fit, 8 mm shaft/
   rod clearance, M2/M3 hole sizes, MG996R body gauge and SG90 body gauge against the actual
   purchased parts. Adjust/reprint if binding or cracking; do not force.
2. Dry-fit all printed subassemblies without screws/force: lazy Susan 80 OD × 55 ID × 8 mm inside
   `turntable` skirt/between base deck and turntable top plate; servo cases in pockets; 608ZZ in
   yoke/hip bosses; wing hinge pin; apron fit in front aperture; camera module and LED ring holes
   on `camera_mount`; **`launcher_mount`** against cradle floor/bulkhead with the purchased
   Ø20×22 mm motors dry-seated in the Ø21.2 mm bores, a 12.7 mm foam dart sliding in the U-channel,
   and flywheel/hub dry-fit with no rub. Verify the launcher motor/wheel envelopes clear the front
   aperture at tilt −10/0/+20° before wiring.
3. Lay out parts by phase. **Build and validate the stationary baseline first** before printing or
   assembling the walking base. Keep the rough walking rig separate until the stationary pod is
   complete and safe.

## 3. Stationary pod assembly (Phase 1)

### 3.1 Base, legs, ballast and pan drive

1. Clean/deburr `base_drum`; test-fit the three `leg_stationary` roots against the base bottom.
   Confirm foot centres land on the Ø220 mm circle at 30°, 150°, 270° (rear at −Y). Secure each
   leg with **two M3 screws** through the leg root clearance holes into the base Ø2.6 mm pilot
   holes (or M3 nuts/bolts if you open the pilots; CAD has pilot holes only). Check all three feet
   sit flat on the bench.
2. Cut/obtain the **200 g steel ballast plate**: Ø121 × 3.0 mm with three R14 hip-coupler holes
   and side-arm notches (see `docs/DESIGN.md`; `cad/refs.py` has exact shape). Deburr edges. Place
   on the stationary base floor at Z63.5–66.5 mm. **Retention hardware is not fully modelled**—
   add printed/silicone straps or a bracket so the plate cannot slide or lift when the pod is
   moved/tilted; verify it does not touch the pan servo/horn/wires.
3. Test-fit pan MG996R upright in base (reference case Z80–116, spline/horn up into turntable).
   **Note:** the base drum STL does not include a detailed printed pan-servo bracket or electronics
   stack mounts; add a printed/DIY bracket/perfboard or removable mount that holds the pan servo
   rigidly and supports the PCA9685/ESP32/74AHCT125/motor-driver envelopes at Z67.5–75.5 without
   interfering with the turntable/ballast. Keep the pan spline centered on the pod axis. This is
   an open build-time detail (see OPEN_ISSUES).
4. Fit the **lazy Susan** (80×55×8) into the `turntable` carrier: printed turntable skirt OD100/
   ID84, top plate Z128–130, hub; bearing envelope sits at Z120–128 around the hub/inside skirt.
   Verify the purchased bearing OD/ID/H fits the printed recess and fastens to base deck/turntable
   without rocking. Attach the printed turntable to the bearing's rotating face and base to the
   fixed face using the hardware appropriate to the purchased bearing. Pan servo horn drives the
   turntable hub pocket (Z119–124 pocket + central screw hole) after calibration; do not force
   the horn/spline.
5. Make a small service loop for pan wiring; route it through the base so ±80° pan does not pull
   connectors. Keep wires clear of the pan horn and bearing.

### 3.2 Fixed yoke, tilt bearing, tilt servo, cradle and twin-flywheel launcher

1. Install the **608ZZ bearing** in the left arm pocket of `tilt_yoke` (pocket Ø22.15×7 mm, arm
   at X−43…−36), flush/secure; install right side tilt **MG996R** with its case on the outside of
   the right yoke arm (case X40–76, spline to X40, axis at Y0/Z205) and horn on the inside/right
   cradle pivot. Verify the servo is mounted so its spline is coaxial with the yoke's left 608ZZ
   bearing axis **at Z=205 mm**. The servo horn/pivot connection to the cradle and retention of
   the servo case are build-time hardware details (screws/bracket to be confirmed against the
   purchased servo); the shell's right-side service relief is normally covered by the closed
   right wing—remove that wing to service the tilt servo.
2. Bolt `tilt_yoke` onto the turntable (yoke base sits on turntable top at Z130; four corner/arm
   mounting holes in yoke base). Keep the servo cable slack; it rotates with the pod during pan.
3. **Feed/pusher MG996R:** mount under the cradle bridge (Z242–248) using the four M2 mounting
   holes in the bridge; servo horn/pushrod toward the single-dart U-channel/feed side; wire slot
   between holes. `+5 V` is supplied only through ARM relay pole A NO; signal is PCA9685 **ch2**.
   Rest pulse `1500 µs`, push pulse `1050 µs` during the 250 ms feed phase. Orient the horn so
   one short push advances one foam dart from the U-channel into the spinning wheel nip and then
   **fully retracts** to rest when unpowered (ARM off/E-stop/boot). Add adjustable pushrod/end
   stops with positive return and verify with the dart **unloaded** and motors unpowered before
   fitting flywheels. Feed linkage geometry is **not fully modelled/unverified**.
4. **Launcher mount and motors:** bolt `launcher_mount` (PETG) to the cradle floor using the 4×
   M3 screws/pilot holes at X±23.5, Y30/46 (foot ±27.5 mm); the bulkhead sits at Y38–42 with two
   Ø21.2 mm motor bores and center dart slot. Insert the two 5 V brushed motors (planning
   Ø20×22 mm, Y41–63) with shafts toward +Y; secure against rotation/back-out with clamps,
   straps or retaining compound as appropriate, keeping motor leads twisted and clear. Fit the
   two Ø26 × 9 mm flywheels at X±18.8, Y63.5–72.5, Z205 with verified hubs/collets/set screws;
   confirm **11.6 mm dry gap** and free rotation with no rub against `launcher_mount`/cradle or
   each other. Verify one motor's leads (or driver output) are reversed for counter-rotation so
   both rims drive a foam dart along +Y. **Wheel retention, balance, motor fit and guard are
   build-time safety items** — fit a physical guard/containment around the wheel bay before any
   powered test; do not spin loose/damaged wheels.
5. **Captive trim ballast:** obtain ~25 g of steel ballast (BOM S26), weigh to match the CAD
   reference (~24.9 g), place in the printed captive rear-cradle pocket
   (`TRIM_BALLAST_ZONE=(-22,22,-52,-44,197,206)`) and secure with a positive cover/retainer so it
   cannot shift or become a projectile. CAD cradle group COM is 11.52 mm from the tilt axis with
   this trim; re-weigh the real assembly (motors/flywheels/camera/servo) and adjust/verify
   balance **before** powered tilt, keeping COM ≤15 mm from the tilt axis.
6. Mount the **camera module** on the right side of `camera_mount` (X≈+22, Z282; four M2 holes
   X±8, Z±7) with lens pointing +Y through the right eye slit; mount the **WS2812 ring** on the
   left side (X≈−22, two M2 holes Z±10). Front face `camera_mount` is Y=5.5; lens front ~Y27.5.
   Bolt the camera mount arms to the cradle bridge (Z248) using M2 hardware; route the camera FPC
   to the ESP32 in base with a service loop that survives ±80° pan and −10…+20° tilt. Check the
   lens is not clipped by the shell slit and that the ring sits behind the left slit.
7. Install the cradle pivot into the yoke at Z205/Y0; check it rotates freely by hand. Bolt the
   **608ZZ left pivot** and right **tilt MG996R horn** to the cradle pivot holes (cradle side walls
   have Ø4.2 mm pivot holes at X±35.5). Add the feed servo/links, launcher motor/flywheel
   harnesses, camera/LED/harness and trim ballast before checking tilt sweep by hand. Verify the
   launcher U-channel is empty and the wheel guard is clear of tilt/pan motion.
8. Verify tilt −10°/0°/+20° and pan ±80° clear shell, yoke, base, apron and wires. The CAD
   clearance/sweep checks pass for envelopes (cradle, `launcher_mount`, feed servo, motors,
   flywheels, trim ballast, camera/LED) with zero collision; physical service loops, wheel guard
   and actual part envelopes are unverified.

### 3.3 Wings and front apron

1. Press/secure a **3 mm hinge pin** (or verified printed/steel pin) through each wing hinge barrel
   into the shell hinge at (X=±59.5, Y=−48.5, Z≈158–276). Install one SG90 wing servo each side at
   the printed pocket (body Z125.5–148.0, spline up, horn to wing underside); secure with the
   supplied screws/printed retainer. Attach horn-to-wing linkage (not fully modelled; use short
   pushrod or direct horn pocket as fits purchased horn) and set closed/open endpoints per
   `docs/CALIBRATION.md`. Verify closed wings sit clear of the shell and right wing covers the
   tilt servo service relief; open wings reach ≈210 mm width without binding (CAD 23.8° gives
   209.95 mm).
2. Fit `front_apron`: two small magnets/clips at X±15, Z122 in the apron holes mate to matching
   shell magnets/steel pads (matching features are build-time; add small magnets/epoxy or clips
   without interfering with launcher/aperture). Check petal profile sits in front of the shell
   Z25–132 and clears the cradle/launcher sweep. **Remove the apron for live firing** and fit the
   wheel guard/eye protection.
3. Fit shell halves around the assembled internal structure: left shell has LED slit; right shell
   has camera slit and tilt-servo relief. The shell halves have no modelled screw bosses or seam
   magnets; add alignment/retention features (hidden magnets/tape/printed clips or discrete M2/M3
   brackets) so they align at the X=0 seam and stay captive without obstructing apron removal,
   wing motion or pan/tilt. Check the rear cable pass (lower rear) allows service wiring.

### 3.4 Electronics and wiring

1. Assemble per `hardware/wiring/wiring.md` and `wiring_table.csv` (69 nets):
   - **Logic:** separate USB 5 V ≥2 A charger → ESP32-S3 CAM, PCA9685 VCC (3.3 V), motor-driver
     logic (verify board voltage), 74AHCT125 and LED ring. Keep the **microSD slot empty**
     (GPIO38/39 are SD_CMD/SD_CLK).
   - **Servo rail:** external 5 V **5 A** adapter → **5 A fuse** → **2-pole latching NC E-stop
     pole A** → 5 V servo rail (+2200 µF). PCA9685 V+ may tie to this rail; pan, tilt, wings, hips,
     belly disc and the ARM relay coil (via physical ARM switch) are on this E-stopped rail.
   - **Motor rail:** separate external 5 V **≥6 A** adapter → **6 A fuse** → **E-stop pole B** →
     5 V motor rail (+1500 µF low-ESR near driver + 100 nF across each motor) → **2-pole/DPST-NO
     ARM relay pole B NO** → motor driver VM. Pole A NO switches +5 V to the feed/pusher MG996R
     only. Coil is fed only from the E-stop servo rail through the physical ARM switch with a
     flyback diode; no ESP32 GPIO can energize it.
   - **Motor driver:** mount actual dual H-bridge/MOSFET board (planning envelope 24×18×8 mm in
     base right-rear lower layer X26–50, Y−32…−14, Z67.5–75.5; verify actual board fits and make
     a removable bracket). Connect driver OUT1/OUT2 to the two motors with **one output/lead
     reversed** for counter-rotation. GPIO47 → driver PWM/EN (3.3 V logic) with **100 kΩ pulldown**
     at the driver input to star ground (off at reset/boot); verify driver rating/thermal/3.3 V
     compatibility. Keep motor leads twisted/short and away from I2C/sense/camera wiring.
   - **Sense/control:** GPIO38 ARM sense divider (10 kΩ/15 kΩ) from relay-switched feed MG996R
     +5 V; GPIO39 E-stop sense divider from E-stop-switched servo +5 V rail; GPIO42 physical FIRE
     button to GND with 100 nF; GPIO41 → 74AHCT125 → 330 Ω → WS2812 ring; GPIO1/2 I2C to PCA9685
     address 0x40. GPIO14/21 spare (GPIO14 candidate future motor-rail sense).
2. Keep **motor rail/fuse loss unsensed** in mind during bring-up: if flywheels fail while feed
   moves, inspect 6 A fuse/E-stop pole B/relay pole B/driver. No card in microSD. Provide strain
   relief for servo/motor plugs, feed linkage, launcher harness and camera FPC; single star ground
   at one point; do not power servos/motors through the ESP32 USB cable.
3. **Before connecting loads:** verify divider voltages (GPIO38/39/42/47 ≤3.3 V), 5 A and 6 A
   fuse continuity, **both** E-stop poles open on press, **both** ARM relay poles open with ARM
   off/closed with ARM on, feed +5 V and motor VM only via relay, GPIO47 pulldown holds driver off
   when ESP32 reset, polarities and adapter voltages. Then calibrate per `docs/CALIBRATION.md`:
   motors with wheels removed/current-limited first; feed servo horn/linkage off first; then
   guarded wheel fit, feed linkage, servo endpoints, trim balance; only then any foam-dart test.
4. Add the physical FIRE button/cable (momentary NO GPIO42–GND; stationary cable or walking
   leash) with strain relief; add external fuse/E-stop/relay/adapter pack (not inside printed pod;
   packaging is build-time). Label E-STOP, ARM and FIRE; verify E-stop is reachable without
   pulling the pod and cannot be confused with FIRE.

### 3.5 Stationary pre-power / bench checks (all UNRUN)

- Inspect shell/base/leg fasteners, base ballast and captive trim ballast retention, no wires
  pinched, bearing free, horns secure, feed pushrod free and returns fully to rest with power off,
  wheel guard fitted and wheels retained, apron removed for any firing.
- Power logic only; confirm boot DISARMED, no servo jump, no motor twitch (driver PWM pulldown),
  I2C address 0x40, camera stream, AP single client, UDP frames.
- Verify both E-stop poles and both ARM relay poles with meter (no loads, then current-limited
  loads); verify GPIO38/39 divider voltages and motor driver PWM=0/255 with **wheels removed**;
  measure motor pair current/start/inrush and driver temperature; verify feed only with motors
  disabled/dart unloaded; then guarded flywheel/feed sequence checks.
- Run the safety matrix in `docs/SAFETY.md` with launcher unloaded before any live foam-dart test:
  boot disarmed; ARM/FIRE edge; 750 ms latched sequence; hold/new-press rules; E-stop both rails;
  ARM loss abort; heartbeat loss abort; motor-fuse unsensed caveat understood.

## 4. Walking conversion (Phase 2) — only after stationary baseline and rough rig gate

1. **Rough rig first:** print/make `walk_test_rig` (or scrap frame) + `dummy_weight_tray`; install
   three hip MG996R, one disc MG996R, 6×608ZZ in hip bosses, optional hip shafts or 8 mm steel
   rods, two printed `guide_bushing`s pressed into bridge seats, two Ø6×104 guide rods fixed to
   `belly_disc` lugs, crank/link and belly disc. Put the **secured 1.3 kg dummy weight** in the
   tray on standoffs/straps above the four servos. Verify all four servos/linkage clear the frame
   and dummy; bind/secured so it cannot fall during tests. Run the complete rough-rig gate in
   `docs/WALKING.md` (UNRUN). Only after it passes, print/fit final walking base and legs.
2. **Final walking base:** transfer pan/turntable/yoke/cradle/shell/electronics/launcher from
   stationary base to `base_drum_walk` (same shell/turntable/upper pod; reuse the same three
   supplies, 5 A servo fuse, 6 A motor fuse, 2-pole E-stop and 2-pole ARM relay; only the base,
   legs, hip/disc hardware, wiring and leash change). Seat 6×608ZZ in the two bearing pockets per
   hip (pocket Z42–49 and Z52–59, open from top; lower bearing rests on blind shoulder). Insert hip
   shafts (optional printed or 8 mm steel rod) up through leg hub, bearings, and into servo
   couplers/horns at Z64–73.1; clamp leg hub M3 pinch screw and top coupler; servo cases Z80–116
   tangential at radius 47.5/48 mm. Disc servo under-slung at (Y24, Z49.15) below base floor
   (case Z39.3–59.0)—mounting bracket detail is build-time; verify no interference with
   crank/link/rods/ballast. Check the motor driver envelope (X26–50, Y−32…−14) clears the walking
   rear hip (now verified in CAD); verify actual board/connectors clear.
3. **Belly disc and guide rods:** attach two Ø6×104 rods to the disc lugs (M3 set-screw bosses at
   X±28) so rods are **fixed to the disc** and slide through the printed bushings fixed in the
   base bridge (bushing flange Z59, sleeve to Z82; 23 mm engagement stowed/extended). Connect
   `disc_crank` to the disc servo (press/bond to spline or fasten to purchased horn with M3 setscrew
   in hub); connect `disc_link` between crank pin (22 mm radius) and belly-disc lug hole at
   Y24/Z17 relative; use M3 pins/clips secure against falling out; keep link/crank parallel to
   YZ plane (crank x19.5–23.5, link x23.6–27.6) so they don't hit the rods/bushings. Stow disc at
   bottom Z8 above floor and verify crank at stowed stop; extend disc 18 mm (8 mm contact +10 mm
   lift) with over-centre/hard-stop at full extension.
4. **Legs/feet:** attach three `walking_leg` hubs to hip shafts with M3 clamp screws; install
   separate 2 mm foot pads with M2 screws: **front pads rubber TPU** (grip/push), **rear smooth
   skid** (slides during turns); neutral witness marks aligned with base marks and disc retracted
   by hand before power-up. Verify hip ±35° swings clear base, rods, disc, other legs and wires.
5. **Ballast:** place the same 200 g steel plate in walking base at Z64–67 (holes/notches clear
   hip couplers/side arms); secure against motion. Check disc/crank/rods/guide bushing clearance.
   Keep the captive ~25 g cradle trim ballast secured in the rear pocket and re-check cradle
   balance after moving the pod to the walking base.
6. **Leash:** replace stationary FIRE cable with **1.5 m leash**: 18 AWG flexible +5 V/0 V servo
   power pair, physical FIRE wiring, latching 2-pole E-stop wiring, keyed/strain-relieved
   connectors, optional printed `leash_pendant` (FIRE + E-stop cutouts, cable entries). **If
   launching while walking, add a second 18 AWG motor-supply pair or keep the motor adapter
   disconnected/launcher-disabled** until the harness is re-rated and tested. Route leash through
   base rear grommet and strain-relief; test continuity, voltage drop and connector temperature.
7. **Power/current:** verify 5 V servo rail at pod during disc lift/hip swings/turns and FIRE
   during walking; verify 5 V motor rail at driver VM during spin-up/launch if using the second
   pair; confirm 5 A servo and 6 A motor fuses hold normal steps/launches; verify 2-pole E-stop cuts
   both rails (disc holds mechanically via over-centre/hard-stop), 2-pole ARM relay cuts feed +5 V
   and motor VM; verify link-loss/ARM-off settle behavior. Mark 1.5 m floor circle; walk only on
   flat floor, never a table.
8. **Calibrate/gait test:** hip neutral/±35° endpoints, disc stowed/extended endpoints/hard stops,
   hip direction/channel mapping (ch5 FL, ch6 FR, ch7 rear, ch8 disc), 100 ms stagger. Measure
   forward/back step travel, turn angle, cycle time, current, slip and stability against targets
   2–3 cm/s, ≈20°/step, ~1–1.5 s cycle (all unverified/UNRUN).

## 5. Open assembly details requiring physical design decisions

- Pan-servo/electronics/motor-driver mounting brackets inside base are not detailed in the printed
  CAD; add rigid removable mounts and verify clearances/airflow/hip clearance. The CAD reference
  envelope for a `buck_5v_3v3` module is optional; final wiring uses the ESP32 board 3.3 V pin for
  PCA9685 VCC (if using a separate buck, add it to the build/BOM and verify grounding).
- Shell-half seam joining, shell-to-base/turntable retention, wing-servo horn linkages, apron
  mating magnets/clips, base/trim ballast retention, feed-pusher pushrod/linkage and positive
  return, wheel guard/containment, flywheel hub retention, motor clamps and servo-case brackets/
  horn fasteners are only partially represented; design/build/print as needed and record what you
  used.
- External 5 A/6 A fuses, 2-pole E-stop, 2-pole ARM relay modules, three adapters and leash strain
  relief/packaging; relay coil/module type; connector current ratings; charging/service access.
- Camera FPC and all harness service loops through pan/tilt/base moving parts are not modelled
  in CAD; check full range with shell open/closed before final assembly.
- All physical fit, motor/flywheel balance/guard, feed linkage/release, torque, current, thermal,
  safety and walking tests remain **UNRUN**; see `docs/OPEN_ISSUES.md` for the tracked list.
