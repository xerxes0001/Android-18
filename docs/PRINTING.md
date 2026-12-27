# OVIS-1 printing guide

> **Status:** STL/source-verified only. Nothing was sliced or printed for this repository build.
> Masses in `docs/MASS_REPORT.md` use planning factors, not a slicer. Print the fit coupon first
> and record actual slicer grams/time and measured part masses.

## 1. Printer, materials and profiles

- **Bed assumption:** 220 × 220 × 250 mm. All 25 exported STLs are normalized to bed XY centre,
  min Z = 0, and were checked to fit this bed as single watertight solids.
- **Materials:** white PLA+ for shell halves, wings, front apron and camera mount (display);
  PETG for base drum, turntable, tilt yoke, cradle, `launcher_mount`, stationary/walking legs,
  belly disc, bushings, crank/link, optional hip shafts, rough rig/tray/pendant; TPU for walking
  foot pads (front feet rubber grip; rear smooth skid may be PETG or TPU); optional stationary TPU
  pads. Flywheels (Ø26 × 9 mm) are reference/purchased envelopes in CAD (BOM S22 allows verified
  printed PETG/TPU or purchased wheels; no flywheel STL is supplied — model/verify balance and hub
  fit before printing or spinning).
- **Planning mass factors (not slicer):** shell/display 0.32 ≈ 2 walls/15% infill; structural
  PETG 0.48 ≈ 4 walls/30% infill; TPU 0.90. Use these target profiles so the estimate is
  comparable: PLA+ 0.2 mm layers, 0.4 mm nozzle, 2 perimeters for shell/display; PETG 0.2 mm,
  4 perimeters/30% gyroid or grid for structural parts; TPU 0.2 mm, 2–3 perimeters, 20–30%
  infill, slow speed, dry filament. If you change walls/infill, re-weigh parts and update balance.
- **Targets:** stationary printed estimate **382.34 g** (PLA+ 78.25 g + PETG 304.09 g), walking
  **418.19 g** (PLA+ 78.25 g + PETG 335.87 g + TPU 4.06 g) — both under 600 g **by estimate only**;
  total stationary robot estimate 930.85 g / walking 1304.69 g including reference hardware
  envelopes and the 200 g steel base plate. A real scale, the actual purchased motors/flywheels/
  servos/steel plate and measured original parts determine true mass/COM; re-balance the cradle
  and re-check the captive trim ballast after weighing.

## 2. Files and orientation notes

Exports:
- STL: `cad/export/stl/*.stl` (symlink to `cad/exports/stl`, 25 files; one per unique body;
  quantities are not duplicated in filenames — print qty in file table below).
- Per-part STEP: `cad/export/step/parts/*.step`; assemblies: `cad/export/step/ovis1_*.step`.
- Gallery of actual CAD/STL renders: `docs/gallery/` (see `docs/GALLERY.md`).

| STL | Material | Qty | Notes / suggested orientation & supports |
|---|---|---:|---|
| `fit_coupon` | PETG | 1 | Print first, flat; no supports needed. Test all fits before printing the rest. |
| `shell_left` / `shell_right` | white PLA+ | 1 each | Halves are split on X=0 seam, 2 mm wall + 3 ring ribs. STL is normalized minZ=0 (upright on rounded bottom); rotate so seam face/edge can print cleanly and use tree/organic supports for overhangs; brim recommended. Test fit to turntable/cradle before final finishing. Seam joining hardware is not modelled—plan clips/tape/hidden magnets (see ASSEMBLY). |
| `wing_left` / `wing_right` | white PLA+ | 1 each | Thin 2.5 mm curved shield; print with curved outer face clean; supports for hinge barrel/overhangs as needed; verify 3.2 mm hinge barrel and 1.7 mm pin hole. |
| `front_apron` | white PLA+ | 1 | 2.5 mm petal fairing; print face-up/flat with supports; two 3.2 mm magnet/clip holes near top edge; remove for live firing. |
| `camera_mount` | white PLA+ | 1 | Small crossbar; print with arms supported; M2 clearance holes for camera (right) and LED ring (left); front face Y=5.5. |
| `base_drum` | PETG | 1 | Stationary base Ø130×60; print open/deck orientation per slicer preview; supports for internal deck/floor overhang if needed. Base leg pilot holes Ø2.6; no detailed pan-servo bracket (see ASSEMBLY). |
| `leg_stationary` | PETG | 3 | Print flat on beam/foot or as oriented; integrated foot; two M3 clearance root holes; optional TPU pads separate. |
| `foot_pad_stationary_optional` | TPU | 3 | Optional 2 mm pads; no supports. Leg already has integrated foot. |
| `turntable` | PETG | 1 | Printed carrier ring/plate (Ø100, Z120–130 envelope) that surrounds the 80/55/8 lazy Susan between base deck and top plate; verify bearing fit; top plate print face-down if clean face desired, supports for skirt/hub as needed. |
| `tilt_yoke` | PETG | 1 | Structural; 608ZZ pocket in left arm and right horn clearance; print with arms upright/appropriate orientation; supports likely on gussets/arms; check bearing press fit with coupon. |
| `cradle` | PETG | 1 | Largest structural part (est. 103.2 g); thin walls/pocket/feed bridge/launcher pilot holes/trim-ballast pocket; print upright/oriented per preview with supports for bridge/pocket; verify feed-servo M2 holes, launcher_mount M3 pilot holes at X±23.5/Y30,46, pivot holes, captive trim-ballast pocket and pivot clearance. |
| `launcher_mount` | PETG | 1 | New twin-flywheel launcher bulkhead + guide (20.66 cm³, est. 12.6 g; bbox 61×63×72 mm). Bulkhead Y38–42 with two Ø21.2 mm motor bores and center dart slot; foot sits on cradle floor ±27.5 mm with 4× M3 holes/pilots at X±23.5/Y30,46; single-dart U-channel guide Y0–63 with inner rail ±6.8 mm, outer ±8.3 mm, floor Z197.5–198.5 mm. Print vertical/appropriately oriented with supports as needed; ream bores to fit actual motors, verify no sharp edges in dart path, and dry-fit motors/wheels before power. **Not a wheel guard.** |
| `base_drum_walk` | PETG | 1 | Walking base: print with bosses/bridge oriented to avoid sag; supports needed under low bridge and overhanging hip bosses; bearing pockets and 8.2 mm shaft holes must be round/clear; ream carefully. |
| `walking_leg` | PETG | 3 | Print with hub/beam supported as needed; 8.2 mm hub bore, M3 clamp hole, two M2 pad holes. **Do not print final legs before the rough rig passes.** |
| `foot_pad_walking` | TPU | 3 | Front feet grip pads: print 2× TPU; rear can be smooth PETG/TPU skid. Two M2 holes + shallow grooves. |
| `belly_disc` | PETG | 1 | Ø90×10 disc with lug/rib; print flat with disc bottom down, supports for lug overhang; ensure Ø6.3 guide holes and Ø3.2 link hole fit. |
| `guide_bushing` | PETG | 2 | Small 23 mm flanged bushing; print upright/flange down with supports if needed; ID 6.3 for Ø6 rods should slide freely. |
| `disc_crank` | PETG | 1 | 4 mm thick crank; print flat, no supports; spline bore Ø6.3 + M3 set-screw hole; check against purchased horn (metal horn alternative). |
| `disc_link` | PETG | 1 | 4 mm thick link, 35 mm pin centres; print flat with holes vertical; no supports; check pin-hole fit and straightness. |
| `hip_shaft` | PETG | 3 | Optional printed Ø7.8×36 mm shaft; print vertically with brim/4 walls 40% infill; alternative is verified 8 mm steel rod (cut to length). |
| `walk_test_rig` | PETG/scrap | 1 | Rough draft-only fixture 190×190×8 with tall bosses; print with supports or make from scrap wood/acrylic; mass estimate 129.4 g. |
| `dummy_weight_tray` | PETG | 1 | Open tray 160×120×30; draft print or wood/plastic tray; holds secured 1.3 kg dummy weight. |
| `leash_pendant` | PETG | 1 | Optional pendant body for FIRE/E-stop/leash strain relief; lid/strain-relief details are build-time; print with cavity side up/supports as needed. |

## 3. Slicer / print checks

1. Load the STL; confirm it imports as one solid; repair only if your slicer reports an error.
2. Verify orientation and supports in preview; watch thin shell/wing walls (2–2.5 mm) and small holes
   (M2 clearance 2.4, M3 clearance 3.4/pilot 2.6, shaft 8.2, 608 pocket 22.15, guide hole 6.3,
   crank bore 6.3, launcher motor bores 21.2). PETG holes tend to print undersize: ream/drill to fit, don't force bearings. For `launcher_mount`, check both motor bores are round/concentric with the dart slot and that the U-channel floor/rails are smooth (snag-free for foam darts).
3. Use brim/slow first layer for tall curved shell halves, wings and small bushings. Avoid supports
   inside tight bearing pockets where possible; face pockets upward when orientation allows.
4. Record slicer-estimated mass and time for each part. Weigh completed parts and compare with
   `docs/MASS_REPORT.md` estimates; update balance calculations if materially heavier.
5. Print fit coupon first; check purchased 608ZZ, 8 mm shaft/rod, M2/M3 screws, MG996R, SG90, lazy
   Susan, magnets and servo horns before committing long prints. Reprint/scale pockets if vendor
   parts differ.
6. Do not print the walking base/legs until stationary baseline and rough-rig gate are complete;
   draft rig can be printed in scrap/leftover PETG or built from wood/acrylic.

## 4. Not verified / open

- No physical print has been made; wall strength, layer adhesion, dimensional shrinkage, support
  marks and fit are **UNRUN**.
- Printed mass factors exclude purge/prime tower, supports/brim, failed prints and optional parts;
  actual filament use is unverified.
- Seam joining, shell-to-turntable retention, pan-servo/electronics brackets, ballast/trim-ballast
  retention, wheel guard/containment, feed-pusher linkage, wire channels/service loops and camera
  ribbon routing are **build-time details not fully modelled in CAD**; see `docs/ASSEMBLY.md` and
  `docs/OPEN_ISSUES.md`. Flywheel balance/retention, motor fit and firing tests are **UNRUN**.
- Support/overhang recommendations are generic; inspect every part in your slicer.
