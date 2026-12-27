# Portal-style rotary gel-ball feeder (Android-18 adaptation)

This is an Android-18 adaptation of the sentry-turret ammo feeder in
`portal-turret-tutorial-frames.pdf` (tutorial parts **090-099**). It replaces
the placeholder `gel_hopper` and the unused feed-servo zone on the tilting
cradle bridge with a working rotary magazine and agitator gear train.

The tutorial drum is about Ø220 mm for 6 mm BBs; that envelope cannot tilt
inside the Android-18 shell (150 × 140 × 170 mm nominal, 300 mm total height,
tilt **-10°…+20°** about Z=205). This design instead uses a compact
rounded-rectangle magazine ring around the camera/SG90 bay, with 7-8 mm gel
channels and a reduced **0.8 mm** gear module. All dimensions are millimetres
in the installed frame: front = +Y, robot right = +X, up = +Z.

## Tutorial-to-Android mapping

| Part | Printed function in this design | Adaptation notes |
|---|---|---|
| `feeder_090_base` | Base tub/floor, perimeter wall, outlet bore, blind axle sockets, four M2 bridge pilots | Tutorial base adapted; flat-bottomed so it prints floor-down. Downward spout is split off as 091. |
| `feeder_091_outlet_spool` | Separate outlet spool: Ø9.6 bore, glue flange, two tube barbs | Split from the base for printability; flange glues and seals to the underside of 090 around its outlet bore. |
| `feeder_092_gear_front/rear` | 15T gears ×2 carrying raised four-blade agitator stars; two MR63ZZ bearings each | Tutorial 092 layout adapted to module 0.8 and 7-8 mm gel channels. |
| `feeder_093_gear_front/rear` | 10T idler gears ×2 | Module 0.8, running on 3 mm steel pins. |
| `feeder_094_drive_gear` | 14T centre drive gear ×1 with raised hub | Driven by a continuous-rotation SG90-class servo spline from above. |
| `feeder_095_guard_floor` | Guard floor footprint F + outer magazine wall + outlet pocket + retainer sockets | Combines the guard/outer-wall role adapted from the tutorial stack. |
| `feeder_096_magazine_wall` | Inner divider wall around the central camera/servo bay A | 2.5 mm wall; keeps gel balls out of the camera/servo aperture. |
| `feeder_097_gasket_shim` | 0.2 mm top gasket/shim ring with tab slots | Printable in place of an optional thin gasket; can also be cut from thin sheet if preferred. |
| `feeder_098_lid_retainer` | 5 mm retaining ring with three integral down-tabs | Tabs pass through 097/099 and lock into the outer wall of 095. |
| `feeder_099_service_lid` | Service lid ring over the ball channel | Removable for loading/service after the retainer is lifted. |
| tutorial 100/101 | **Omitted** — existing Android-18 `shell_left`/`shell_right` are used | No core shell CAD is modified. |
| tutorial 102 | **Omitted** — tutorial shell clips do not fit the Android-18 shell | Existing shell halves and this low-profile stack replace that retention. |

The feeder uses the four existing cradle-bridge M2 clearance holes at
`(±16, -34)` and `(±16, -8)`. It is intended to sit below the camera-mount
crossbar; the modelled camera mount, cradle, servo envelope and ball-outlet
core have zero BRep interference in `cad/feeder_verification.json`.

## Geometry and mechanism

### Magazine ring and envelope

- Bay A (camera arms + SG90): `63 × 25.5`, corner radius 3, centre
  `Y=-4.75`.
- Divider wall B: offset 2.5 outward from A → `68 × 30.5`, radius 5.5.
- Ball channel C: **8.9 mm wide**, **8.8 mm tall** between guard floor top
  (Z256.5) and outer wall top (Z265.3); single-layer 7-8 mm gel balls.
- Outer wall D: offset 1.5 outward from C → `88.8 × 51.3`, radius 15.9
  (`X=-44.4…+44.4`, `Y=-30.4…+20.9` before outlet bulge).
- Outlet bulge/pocket on the right side: centre `(42.8, -4.75)`, pocket
  radius 5.8, outer radius 7.4, outlet bore Ø9.6.
- Top of retaining ring: **Z266.8**. Vertical stack: base 248.0-255.2
  (floor top 249.8), gear cavity 249.9-255.1, guard floor 255.2-256.5,
  channel 256.5-265.3, gasket 265.3-265.5, lid 265.5-266.1, retainer
  266.1-266.8 (tabs down to 264.35).
- Guard-floor footprint F is the union of D, the outlet bulge, the two
  front/rear agitator gear lobes (radius 9.6) and the rear mounting bar
  (42 × 17, centre Y=-30.5) carrying the two rear M2 bridge holes.

### Gear train

Module **0.8 mm**, pressure angle 20°, 15 teeth (092) / 10 teeth (093) /
14 teeth (094). Centres all lie on X=0:

| Gear | Centre Y | Thickness/carrier |
|---|---|---|
| `092_front` agitator | +14.85 | 5.2 mm, two MR63ZZ bearings in blind Ø6 pocket, star above floor |
| `093_front` idler | +4.85 | 4.4 mm on 3 mm pin |
| `094` drive | -4.75 | 4.4 mm + hub to Z256.4, Ø5.1 spline bore |
| `093_rear` idler | -14.35 | 4.4 mm on 3 mm pin |
| `092_rear` agitator | -24.35 | 5.2 mm, two MR63ZZ bearings, star above floor |

Centre distances: 092–093 = **10.0 mm**, 093–094 = **9.6 mm**. CAD tooth
phases are `092_front 6°`, `092_rear 18°`, `093_front/rear 0°`,
`094 90°`; all four gear pairs have zero Boolean overlap at these phases.
Each 092 star is Ø7.8 mm (max radius 3.9) and fits the 8.9 mm wide channel
with clearance; blades run from Z256.6 to 260.6 inside the channel.

The 094 hub bore is 5.1 mm diameter for an SG90-class spline; the servo case
reference is 22.8 × 12.2 × 22.5 mm with ear-hole spacing 27.5 mm, ears resting
on the guard floor at Z256.5 and the spline entering from above. Servo fixed
body is assumed to occupy X±11.4, Y -10.85…+1.35, Z256.5…279.0.

### Outlet and tube

The outlet drops balls vertically through the guard-floor lead-in hole, the
base pocket/floor bore and the glued 091 spool into the silicone tube. Spool
flange glue face is at Z248.0; spout bottom Z236.5; tube seat Ø11.2 with two
barbs Ø11.7. The spout footprint clears the bridge (`X≤35.5`) by **0.7 mm**
at the flange and **1.45 mm** at the barbs. A stretched 9 mm ID / 11 mm OD
silicone tube over the barbs is tight: nominal 1 mm wall predicts roughly
**0.45 mm** clearance to the bridge side wall; check actual tube wall and
routing before committing the build.

Nominal single-layer capacity is about **24-27 balls** (channel centreline
perimeter ≈ 215 mm at ~8-8.5 mm per ball); 7 mm balls may approach ~28,
8 mm balls are fewer. This is an estimate, not a measured feed test.

## Printed parts and STLs

STLs are in `cad/exports/stl/`, generated by `python3 cad/portal_feeder.py`.
Each STL is print-oriented and bed-normalised (minimum Z = 0, XY bounding
box centred); all fit a 200 × 200 × 200 mm envelope. Mesh counts are in
`cad/feeder_verification.json`.

| STL / report name | Qty | Print orientation | STL solid volume (cm³ each) |
|---|---:|---|---:|
| `feeder_090_base.stl` | 1 | Installed upright, floor bottom on bed | 12.70 |
| `feeder_091_outlet_spool.stl` | 1 | **Flipped 180° about X**, glue-flange face on bed, spout up | 0.35 |
| `feeder_092_gear_front.stl` | 1 | Gear bottom on bed, star up | 0.56 |
| `feeder_092_gear_rear.stl` | 1 | Gear bottom on bed, star up (phased copy) | 0.56 |
| `feeder_093_gear_front.stl` | 1 | Gear bottom on bed | 0.17 |
| `feeder_093_gear_rear.stl` | 1 | Gear bottom on bed | 0.17 |
| `feeder_094_drive_gear.stl` | 1 | Gear bottom on bed, hub up | 0.35 |
| `feeder_095_guard_floor.stl` | 1 | Installed upright, guard-floor bottom on bed | 9.20 |
| `feeder_096_magazine_wall.stl` | 1 | Installed upright ring | 3.95 |
| `feeder_097_gasket_shim.stl` | 1 | Flat | 0.56 |
| `feeder_098_lid_retainer.stl` | 1 | **Flipped 180° about X**, flat ring top on bed, tabs up | 0.82 |
| `feeder_099_service_lid.stl` | 1 | Flat | 1.68 |

**Total = 12 printed pieces / 10 unique designs**, 31.07 cm³ solid mesh
volume (actual filament use with walls/infill/supports differs). The two 092
STLs and two 093 STLs are phased copies of the same gear design; printing one
spare gear design and rotating it also works. Suggested material: PETG or
PLA+ for the mating rings/walls/gears; tune flow and test the small gears and
blind bearing pockets before the full set. The 092 bearing pocket is open to
the bed and its Ø6 top cap is a short bridge; inspect/unblock the bearing
seats after printing. The 097 gasket is only 0.2 mm thick and may print
poorly on a worn bed — a thin paper/TPU gasket or leaving it out with a light
clearance check is an option, but its 0.2 mm height is included in the stack.

### Hardware BOM (not included)

- **1 ×** SG90-class 9 g micro servo, continuous rotation (or standard SG90
  modified for continuous rotation), nominal case 22.8 × 12.2 × 22.5 mm,
  27.5 mm mounting-ear hole spacing, shaft down at `(0, -4.75)`.
- **4 ×** MR63ZZ bearings, 3 × 6 × 2.5 mm (two in each 092 hub).
- **4 ×** 3 mm steel pins, cut/trimmed to about **6.4 mm** (two for 092, two
  for 093); bond into the blind base sockets. Keep pin tops below the 092
  bearing bore cap (Z254.9) and below the 093 gear top (Z255.0). A 7 mm
  uncut pin is too long and can bottom in the 092 hub cap or stand proud.
- **4 ×** M2 × 8 screws for the four existing cradle-bridge holes, inserted
  from below into the 090 pilots.
- **2 ×** M2 × 6 self-tapping screws for the SG90 ears into the 095 pilots;
  check protruding tips clear the gears/pins below the guard floor and trim
  if needed.
- Silicone tube, nominal **9 mm ID / 11 mm OD**, length to the blaster
  gearbox inlet; **7-8 mm gel balls**.
- Small amounts of CA/epoxy or silicone sealant for the 091 flange and pin
  seating; a removable tack (silicone/tape) for the 090/095 rim if the upper
  magazine is handled separately. Light grease for gear teeth/bearings.
- Retaining ring 098 is held by its three integral tabs in the 095 outer-wall
  sockets; if your print is loose, use a removable tape/silicone dab rather
  than scaling the tabs.

## Assembly and service

1. **Print/test:** print one 092/093 pair and check module-0.8 mesh, MR63ZZ
   bearing press, 3 mm pin fit, and the SG90 spline fit before the full set.
   Deburr the bed-side bores and tab sockets. Verify no stringing blocks the
   ball channel or outlet.
2. **092 hubs:** press two MR63ZZ bearings into the open underside Ø6 × 5
   mm pocket of each 092 gear, one on top of the other, until they seat
   against the 0.2 mm top cap. The bearings must end up flush-to-slightly-
   recessed at the gear underside.
3. **091 spool:** dry-fit the silicone tube over the two Ø11.7 barbs (warm the
   tube end if needed). Apply a thin bead of sealant around the flat glue
   flange and bond it to the underside of 090, centred on the Ø9.6 outlet
   bore. Keep the bore clear and let it cure flat.
4. **Axles:** dry-fit the four 3 mm pins in the base sockets, then bond them
   square with CA/epoxy. Trim to ~6.4 mm first; confirm each pin extends cleanly
   through its gear bore/bearings without touching the 092 top cap. Remember
   that the feeder mounts above the bridge, so the pins must be fixed before
   the feeder is bolted down.
5. **Gear train:** light grease on bearings/teeth. Lower the two 092 gears
   onto the front/rear pins with the raised stars above the floor (the stars
   pass through the 095 stem holes later). Place the two 093 idlers and the
   094 drive gear on their pins; rotate by hand and confirm free running. The
   CAD phases are a verified starting set for assembly, not a timing
   requirement for free-running idlers. Confirm the 094 hub top sits just
   below Z256.4 and the 092 stars are centred in the front/rear channel arcs.
6. **Guard and walls:** lower 095 over the base, feeding the two stars, 094
   hub, and outlet pocket through their holes; seat it on the base rim. Dry-fit
   096 inner divider wall on the guard floor around the camera/servo bay. If
   the upper stack will be removed without the base, put three small dabs of
   removable silicone at the 090/095 rim after alignment; the CAD does not add
   a separate screw joint between 090 and 095.
7. **Lid stack:** place 097 gasket and 099 lid on the outer wall, aligning all
   three tab slots, then press 098 retainer down so its three tabs pass through
   097/099 and enter the 095 wall sockets. Check the ring sits flat on the lid
   and lifts off with gentle prying. The ring has no modelled finger notch;
   lift at the inner aperture edge with a thin tool.
8. **Servo:** bolt the SG90 ears to the guard-floor pilots with the two M2
   self-tappers, shaft down through the centre hole into the 094 Ø5.1 bore.
   Check the actual spline/hub fit: ream, heat-seat, or use a thin glue/adapter
   as required; spline dimensions vary between clones. Route the servo lead
   through bay A and clear of the gears/outlet. Power the servo only on a
   bench supply first and verify rotation direction/clearance through at
   least one full turn.
9. **Tube/blaster:** run the silicone tube from the 091 spool to the gel
   blaster gearbox inlet with no sharp bends or low loops; secure as needed.
   The tube/spout lies just outboard of the bridge (`X≈35.5`), with under
   1 mm nominal tube-wall clearance — inspect for rubbing through the full
   tilt sweep and trim/routing changes if your tube wall is thicker.
10. **Mount to bridge:** install the complete feeder on the cradle bridge with
    four M2 × 8 screws from underneath through the existing `(±16,-34)` and
    `(±16,-8)` holes into the 090 pilots. Check camera-mount crossbar clearance
    (feeder top Z266.8 vs crossbar underside Z272), tilt range, and that no
    screw/tube/wire fouls the cradle or moving gears.

### Loading and use

- The feeder is a gravity-fed rotary channel. Load gel balls into the open
  channel in a single layer (channel height 8.8 mm does not allow a second
  7-8 mm layer), then refit gasket/lid/retainer. The 092 stars rotate to stir
  and advance balls around the annular channel toward the right-side outlet;
  the SG90 drives 094, the 093 idlers, and both 092 agitators.
- **Reload access with the shell closed is not provided.** Load on the bench
  with the feeder removed, or with the Android-18 shell opened/separated.
  The top stack (retainer, lid, gasket, inner wall) can be lifted for service,
  and the lid aperture is designed to clear the modelled camera arms and SG90,
  but real camera/LED module overhangs and the closed-shell assembly sequence
  are unverified. Remove/verify the camera module if it overhangs the lid
  lifting path.
- Keep the tube, spout and outlet free of gel fragments and debris; gel balls
  swell and deform. The modelled outlet Ø9.6 is sized for dry 7-8 mm balls.
- Safety: follow `GEL_BUILD.md` and the project safety documentation. Wear eye
  protection; never aim at people or animals; bench-test the servo and feeder
  with no gel blaster ammunition/drive power connected first.

## Verification (`cad/feeder_verification.json`)

Regenerate everything from the repo root with:

```bash
python3 cad/portal_feeder.py
```

The script rebuilds the 12 placed parts, exports/overwrites only
`cad/exports/stl/feeder_*.stl`, and rewrites `cad/feeder_verification.json`.
It does not modify core, gel-blaster, firmware, or tutorial-reference files.
The actual-shell BRep spot-check adds about 20 s; set
`PORTAL_SKIP_BREP_SHELL=1` to skip it, or `PORTAL_BREP_SPOT_N=70` to select
70 lowest-margin points per tilt (910-point spot-check).

Current report: **STATUS PASS, `failures: []`**.

- **Parts:** all 12 placed pieces have one valid CadQuery solid; all 12 STLs
  are watertight, positive-volume, within the 200 mm bed envelope, and have
  flat bed contact area; total printed mesh volume **31.07 cm³**.
- **Channel/feed envelope:** 7-8 mm balls, channel **8.9 mm wide × 8.8 mm
  tall**, Ø7.8 mm agitator stars, Ø9.6 mm outlet bore, module 0.8 mm gear
  train with centre distances 10.0/9.6 mm.
- **Tilt/shell sweep:** 13 tilts from **-10° to +20°** in 2.5° steps,
  tested on **24,822** points reconstructed from the exported STL meshes
  (vertices + triangle centroids, mapped back to the installed frame).
  **0 shell hits** (allowed only inside the inner cavity or front service
  aperture); minimum analytic radial margin **0.568 mm at +15°** (world point
  `[40.96, -38.74, 258.60]`, the upper rear/right corner of the magazine).
  Per-tilt margins are in the JSON; all are positive, with the tightest
  region at +12.5°…+20°.
- **Actual shell BRep spot-check:** the 8 lowest-margin mesh points per tilt
  (**104 tested points**) tested with `Shape.isInside` against the actual
  `shell_halves()` solids: **0 material hits**. A broader development audit
  at 70 points/tilt (**910 tested points**) also returned 0 hits.
- **Servo reference:** the 22.8 × 12.2 × 22.5 mm SG90-case sample grid has
  **0 shell hits**, minimum analytic margin **17.393 mm** through the same
  tilt sweep.
- **Assembly-reference Boolean collisions (mm³):** `camera_mount 0.0`,
  `cradle 0.0`, `servo_case_reference 0.0`, `servo_spline_reference 0.0`,
  `outlet_ball_core_reference 0.0`.
- **Gear pair overlaps:** all four external meshes (092F-093F, 093F-094,
  094-093R, 093R-092R) = **0.0 mm³** at the reported phases.
- **Fit/clearance pair overlaps:** all 19 checked interfaces (base/spool,
  guard/outer wall/inner wall/gasket/lid/retainer, retainer tab/socket
  spans, 092/094 guard-floor holes, and gear/base cavity checks) = **0.0 mm³**.
- **Limits:** the shell check is a numerical CAD envelope test, not a
  physical fit check. The minimum 0.568 mm radial margin is modest for FDM
  shrink/strings; dry-fit the upper stack at +15° and sand/clear as needed.
  BRep interference does not include unmodelled screws, wires, actual servo
  ears/spline, camera/LED module bodies or the silicone tube.

## Assumptions and open physical checks

These are **not yet verified on a printed/hardware assembly**:

- **Servo:** SG90 ear-hole spacing 27.5 mm and case envelope are nominal
  assumptions; continuous-rotation modification, output-spline diameter
  (modelled Ø5.1 bore), shaft length, torque and speed must be checked with
  the actual servo. Only one servo is assumed to drive the whole train.
- **Gears/pins:** module-0.8 printed teeth and 0.2 mm backlash are small;
  check tooth durability, layer orientation, backlash and hand-mesh at all
  gears. MR63ZZ press fit in the Ø6 × 5 pocket and 3 mm pins trimmed to
  ~6.4 mm need a trial print. Pin engagement in the base is only 1.4 mm deep
  (bond with CA/epoxy); watch for wobble and for pins bottoming in the 092
  cap.
- **Outlet/tube:** Ø11.2 spout / Ø11.7 barbs are deliberately sized for a
  nominal 9 mm ID / 11 mm OD silicone tube. Stretch force, wall thickness,
  barb retention, seal at the glued 091 flange, and tube clearance to the
  cradle/bridge (under ~1 mm nominal at the tube/wall) are unverified.
- **Feed performance:** single-layer gravity feed, agitator effectiveness,
  outlet flow and ball capacity (~24-27 nominal) are estimates; no gel
  ball/tilt/jam test has been run. Tilted operation near ± limits and
  gel-ball friction may reduce flow.
- **Access/mounting:** loading requires the shell open/feeder removed; there
  is no closed-shell loading hatch. Camera/LED module overhang above the lid
  and the real lifting/assembly sequence are unverified. The 090/095 rim has
  no separate screw joint in CAD; use a removable tack if handling the upper
  stack separately. Servo ear screw tips and bridge-screw protrusions inside
  the base should be checked dry.
- **Safety:** the feeder does not make the gel blaster safe; follow
  `GEL_BUILD.md`, eye protection, and all project safety limits. Bench-test
  with the blaster drive/motor disconnected first.
