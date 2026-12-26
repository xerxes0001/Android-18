# OVIS-1 assembly guide

> **Status:** assembly instructions are derived from CAD envelopes/source checks. No physical
> assembly has been performed. Use the fit coupon and a current-limited bench supply; follow
> `docs/SAFETY.md` and `hardware/wiring/wiring.md` before connecting power or a loaded blaster.

## 1. Tools and consumables

- Small hex drivers/keys for M2/M3 hardware, flush cutters, tweezers, fine screwdriver, pin vice/
  drill bits (2.4/3.4 mm, 2.6 mm for PETG self-tap), reamer/needle files, digital caliper, scale,
  multimeter/continuity tester, current-limited bench supply or power meter, soldering iron for
  wires/connectors, heat-shrink, cable ties, threadlocker for metal-to-metal setscrews (keep away
  from printed holes/bearings), glue suitable for PETG/PLA+ only where noted, small clamps/tape.
- Optional but recommended: printed/spare fit coupon, printed hinge pin gauge, masking tape for
  neutral witness marks, safe backstop and eye protection for trigger testing.
- Keep mains adapters outside the printed pod. Have a clear, dry, non-conductive bench and marked
  floor area (if testing walking) ready.

## 2. Printed parts and purchased hardware before assembly

1. Print `fit_coupon` first (see `docs/PRINTING.md`). Verify 608ZZ bearing press fit, 8 mm shaft/
   rod clearance, M2/M3 hole sizes, MG996R body gauge and SG90 body gauge against the actual
   purchased parts. Adjust/reprint if binding or cracking; do not force.
2. Dry-fit all printed subassemblies without screws/force: lazy Susan 80 OD × 55 ID × 8 mm inside
   `turntable` skirt/between base deck and turntable top plate; servo cases in pockets; 608ZZ in
   yoke/hip bosses; wing hinge pin; apron fit in front aperture; camera module and LED ring holes
   on `camera_mount`; blaster envelope/actual stock blaster in cradle.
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
   rigidly and supports the PCA9685/ESP32/74AHCT125 envelopes at Z67.5–79.5 without interfering
   with the turntable/ballast. Keep the pan spline centered on the pod axis. This is an open
   build-time detail (see OPEN_ISSUES).
4. Fit the **lazy Susan** (80×55×8) into the `turntable` carrier: printed turntable skirt OD100/
   ID84, top plate Z128–130, hub; bearing envelope sits at Z120–128 around the hub/inside skirt.
   Verify the purchased bearing OD/ID/H fits the printed recess and fastens to base deck/turntable
   without rocking. Attach the printed turntable to the bearing's rotating face and base to the
   fixed face using the hardware appropriate to the purchased bearing. Pan servo horn drives the
   turntable hub pocket (Z119–124 pocket + central screw hole) after calibration; do not force
   the horn/spline.
5. Make a small service loop for pan wiring; route it through the base so ±80° pan does not pull
   connectors. Keep wires clear of the pan horn and bearing.

### 3.2 Fixed yoke, tilt bearing, tilt servo and cradle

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
3. Mount the **trigger MG996R** under the cradle bridge (Z242–248) using the four M2 mounting
   holes in the bridge; servo horn toward the blaster trigger area; wire slot between holes.
   Orient so the horn pulls the physical trigger and returns fully when unpowered; attach the
   pushrod/bellcrank with slack/adjustable end stops only after bench calibration (all trigger
   linkage geometry is **not** fully modelled; verify with real blaster unloaded first).
4. Mount the **camera module** on the right side of `camera_mount` (X≈+22, Z282; four M2 holes
   X±8, Z±7) with lens pointing +Y through the right eye slit; mount the **WS2812 ring** on the
   left side (X≈−22, two M2 holes Z±10). Front face `camera_mount` is Y=5.5; lens front ~Y27.5.
   Bolt the camera mount arms to the cradle bridge (Z248) using M2 hardware; route the camera FPC
   to the ESP32 in base with a service loop that survives ±80° pan and −10…+20° tilt. Check the
   lens is not clipped by the shell slit and that the ring sits behind the left slit.
5. Install the cradle pivot into the yoke at Z205/Y0; check it rotates freely by hand. Bolt the
   **608ZZ left pivot** and right **tilt MG996R horn** to the cradle pivot holes (cradle side walls
   have Ø4.2 mm pivot holes at X±35.5). Add the trigger servo/links, camera/LED/harness, and the
   blaster (unloaded) before checking tilt sweep by hand. Ensure the blaster sits inside the
   cradle bay envelope X±22.5, Y−50…+90, Z150–240 and is retained against sliding/tilting with
   straps/foam/hardware (retention detail is build-time; no loaded blaster until safety checks).
6. Verify tilt −10°/0°/+20° and pan ±80° clear shell, yoke, base, apron and wires. The CAD
   clearance checks pass for envelopes; physical service loops are unverified.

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
   without interfering with blaster/aperture). Check petal profile sits in front of the shell
   Z25–132 and clears the cradle/blaster sweep. **Remove the apron for live firing.**
3. Fit shell halves around the assembled internal structure: left shell has LED slit; right shell
   has camera slit and tilt-servo relief. The shell halves have no modelled screw bosses or seam
   magnets; add alignment/retention features (hidden magnets/tape/printed clips or discrete M2/M3
   brackets) so they align at the X=0 seam and stay captive without obstructing apron removal,
   wing motion or pan/tilt. Check the rear cable pass (lower rear) allows service wiring.

### 3.4 Electronics and wiring

1. Assemble per `hardware/wiring/wiring.md` and `wiring_table.csv`: PCA9685 in base electronics
   layer (3.3 V VCC, I2C GPIO1/2, V+ to E-stopped 5 V servo rail), ESP32-S3 CAM envelope in base
   with camera FPC to the cradle, 74AHCT125 shifter near LED wiring, 5 V USB charger for logic,
   separate external 5 V 5 A adapter → fuse → E-stop → servo rail with 2200 µF cap.
2. Keep the **microSD slot empty**; do not install a card. Provide strain relief for servo plugs
   and camera FPC. Star-ground at one point; do not power servos through the ESP32 USB cable.
3. Before connecting servos: verify all divider voltages with a meter (GPIO38/39/42 ≤3.3 V),
   E-stop and ARM relay cuts, fuse continuity, polarities. Then calibrate with horns removed per
   `docs/CALIBRATION.md`; only then attach horns/links/blaster (unloaded) and run the safety
   bench matrix.
4. Add the physical FIRE button/cable (momentary NO GPIO42–GND; stationary cable or walking
   leash) with strain relief; add external in-line fuse/E-stop/relay pack (not inside printed
   pod; packaging is build-time). Label E-STOP and FIRE; verify E-stop is reachable without
   pulling the pod.

### 3.5 Stationary pre-power / bench checks (all UNRUN)

- Inspect shell/base/leg fasteners, ballast retention, no wires pinched, bearing free, horns
  secure, trigger linkage free and spring-return with power off, apron removed for any firing.
- Power logic only; confirm boot DISARMED, no servo jump; check I2C/address, camera stream, AP
  single client, UDP frames; then current-limited servo rail and calibrate endpoints; then run the
  safety matrix in `docs/SAFETY.md` with blaster unloaded before any live foam-dart test.

## 4. Walking conversion (Phase 2) — only after stationary baseline and rough rig gate

1. **Rough rig first:** print/make `walk_test_rig` (or scrap frame) + `dummy_weight_tray`; install
   three hip MG996R, one disc MG996R, 6×608ZZ in hip bosses, optional hip shafts or 8 mm steel
   rods, two printed `guide_bushing`s pressed into bridge seats, two Ø6×104 guide rods fixed to
   `belly_disc` lugs, crank/link and belly disc. Put the **secured 1.3 kg dummy weight** in the
   tray on standoffs/straps above the four servos. Verify all four servos/linkage clear the frame
   and dummy; bind/secured so it cannot fall during tests. Run the complete rough-rig gate in
   `docs/WALKING.md` (UNRUN). Only after it passes, print/fit final walking base and legs.
2. **Final walking base:** transfer pan/turntable/yoke/cradle/shell/electronics from stationary
   base to `base_drum_walk` (same shell/turntable/upper pod, same 5 V supply/fuse/E-stop/relay;
   only the base, legs, hip/disc hardware, wiring and leash change). Seat 6×608ZZ in the two
   bearing pockets per hip (pocket Z42–49 and Z52–59, open from top; lower bearing rests on
   blind shoulder). Insert hip shafts (optional printed or 8 mm steel rod) up through leg hub,
   bearings, and into servo couplers/horns at Z64–73.1; clamp leg hub M3 pinch screw and top
   coupler; servo cases Z80–116 tangential at radius 47.5/48 mm. Disc servo under-slung at
   (Y24, Z49.15) below base floor (case Z39.3–59.0)—mounting bracket detail is build-time; verify
   no interference with crank/link/rods/ballast.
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
6. **Leash:** replace stationary FIRE cable with **1.5 m leash**: 18 AWG flexible +5 V/0 V servo
   power pair, physical FIRE wiring, latching E-stop wiring, keyed/strain-relieved connectors,
   optional printed `leash_pendant` (FIRE + E-stop cutouts, cable entries). Route leash through
   base rear grommet and strain-relief; test continuity, voltage drop and connector temperature.
7. **Power/current:** verify 5 V rail at pod during disc lift/hip swings/turns and FIRE during
   walking; confirm 5 A fuse holds normal steps; verify E-stop cuts all servo power (disc holds
   mechanically via over-centre/hard-stop), ARM relay cuts trigger +5 V only; verify link-loss/
   ARM-off settle behavior. Mark 1.5 m floor circle; walk only on flat floor, never a table.
8. **Calibrate/gait test:** hip neutral/±35° endpoints, disc stowed/extended endpoints/hard stops,
   hip direction/channel mapping (ch5 FL, ch6 FR, ch7 rear, ch8 disc), 100 ms stagger. Measure
   forward/back step travel, turn angle, cycle time, current, slip and stability against targets
   2–3 cm/s, ≈20°/step, ~1–1.5 s cycle (all unverified/UNRUN).

## 5. Open assembly details requiring physical design decisions

- Pan-servo/electronics mounting brackets inside base are not detailed in the printed CAD;
  add rigid removable mounts and verify clearances/airflow. The CAD reference envelope for a
  `buck_5v_3v3` module is optional; final wiring uses the ESP32 board 3.3 V pin for PCA9685 VCC
  (if using a separate buck, add it to the build/BOM and verify grounding).
- Shell-half seam joining, shell-to-base/turntable retention, wing-servo horn linkages, apron
  mating magnets/clips, ballast retention straps and servo-case brackets/horn fasteners are only
  partially represented; design/print as needed and record what you used.
- External fuse/E-stop/relay/adapters packaging/leash strain relief; relay coil module type;
  connector ratings; charging/service access.
- Camera FPC and all harness service loops through pan/tilt/base moving parts are not modelled
  in CAD; check full range with shell open/closed before final assembly.
- All physical fit, torque, current, thermal, safety and walking tests remain **UNRUN**; see
  `docs/OPEN_ISSUES.md` for the tracked list.
