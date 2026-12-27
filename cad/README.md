# OVIS-1 CAD pipeline

CadQuery 2.8.0 parametric model of OVIS-1 (stationary baseline with twin-flywheel launcher +
Phase-2 walking subsystem + rough walking test rig), with automated BRep/STL/sweep/clearance/
balance/launcher checks.

> **Verification scope:** CAD/source checks pass (`cad/verification.json` status
> `PASS_CAD_SOURCE_VERIFIED`, `0` failures, **18/18 targets true**; 25 watertight/bed-fit STLs
> and 25 per-part STEP + 4 assembly STEP files). Nothing was printed or physically measured;
> printed masses are planning estimates, not slicer results. **Non-lethal foam darts only.**

## Files

| File | Purpose |
|---|---|
| `params.py` | All dimensions/assumptions (height 300, Ø220 foot centres, shell loft, limits, launcher/motor/flywheel/dart geometry, trim ballast, walk gait/stroke/crank/link, ballast, print bed/factors). |
| `parts_stationary.py` | Stationary printable parts: shell halves, wings, turntable, base drum, stationary legs, yoke, cradle (feed bridge/pilot holes/trim pocket), **`launcher_mount`** (bulkhead, motor bores, dart slot, U-channel guide), camera mount, front apron, fit coupon, optional stationary pads. |
| `parts_walking.py` | Walking parts: walking base drum, walking legs/pads, belly disc, guide bushings, disc crank/link, optional printed hip shafts, rough test rig/tray, optional leash pendant. |
| `refs.py` | Purchased/reference envelopes: MG996R/SG90, 608ZZ, WS2812 ring/camera, PCA9685/ESP32/74AHCT125 refs, dual flywheel motor-driver envelope (base right-rear X26–50, Y−32…−14, Z67.5–75.5), 200 g ballast plate, two Ø20×22 mm launcher motors, two Ø26×9 mm flywheels, feed/linkage refs, guide rods, dummy 1.3 kg, hinge pins, **24.9 g captive steel trim-ballast envelope**. |
| `assembly.py` | Placement, pan/tilt rotations, materials/colors, unique printable part map (`all_printable_parts`), disc drive kinematics, launcher placement. |
| `checks.py` | Part validity/single-solid/bed fit, static clearances, pan ±80° / tilt −10…+20° sweeps (incl. launcher mount/motors/flywheels/trim ballast), wing open/closed, hip ±35° leg swing, disc stowed/extended collisions, launcher pinch/channel/aperture checks, mass/COM/support/cradle checks. |
| `build.py` | Exports normalized STLs, per-part STEP, assembly STEPs, runs all checks, writes `verification.json` and `docs/MASS_REPORT.md`. |
| `gallery.py` | CPU software renderer for `docs/gallery/*.png` using actual BRep/STL geometry (not required for CAD checks). |
| `util.py` | Small geometry helpers. |
| `verification.json` | Machine-readable CAD results/geometry/masses/clearances/artifacts. |
| `exports/` | Generated artifact tree (symlinked as `export/` for brief-compatible paths). |

## Commands

```bash
cd Android-18   # repository root
# Full CAD export + checks (~464 s recorded on the build phone host):
PYTHONPATH=cad python3 cad/build.py

# Gallery renders from CAD/STL (~70 s; writes docs/gallery/*.png):
PYTHONPATH=cad:tools python3 cad/gallery.py
```

Dependencies available on the build host: Python 3.12, CadQuery 2.8.0, numpy, scipy, trimesh,
Pillow; matplotlib is used only by `hardware/wiring/generate_schematic.py`. Tools such as KiCad,
FreeCAD GUI, browsers, ffmpeg, ImageMagick, reportlab/cairosvg were not present.

## Exports

All STLs are normalized to bed **XY centre, min Z = 0**; one STL per unique body; quantities are
listed in `docs/MASS_REPORT.md` / `docs/PRINTING.md`. Each STL was checked watertight, winding
consistent, volume-positive and fits a 220×220×250 mm bed.

```
cad/exports/stl/*.stl                    25 normalized STLs (printable bodies)
cad/exports/step/parts/*.step            25 per-part STEP files
cad/exports/step/ovis1_stationary_assembly.step
cad/exports/step/ovis1_walking_assembly.step
cad/exports/step/ovis1_walk_test_rig.step
cad/exports/step/ovis1_assembly.step     alias/copy of stationary baseline assembly
cad/export -> exports                    relative symlink (brief path cad/export/...)
```

Assembly STEPs include printed parts + reference envelopes (not a manufacturable assembly BOM;
references are envelope solids). `cad/build.py` exports per-part STEPs on every full run;
`verification.json` records 25 part STEP files and 4 assembly labels in `summary.artifacts`.
**The two Ø26×9 mm flywheels are reference/purchased envelopes, not printed parts in the 25 STL
set** (BOM S22 allows verified printed PETG/TPU or purchased wheels; model/verify hub fit,
balance and retention separately if printing).

## Final CAD numbers (from `verification.json`, final rebuild after motor-driver reference move)

- Stationary bbox `[-114.29, 114.29, -127.0, 72.56, 0.0, 300.0]` mm → height **300.0 mm**;
  walking stowed height 300, lifted on belly disc **310.0 mm**; disc stowed Z8–32, extended
  relative Z−10–14, feet lifted 10 mm, disc Ø90 hidden in Ø130 base shadow.
- Foot centres Ø**220** mm at FR 30° / FL 150° / rear 270°; foot pads extend beyond the centre
  circle (rear tip y=−127).
- Shell nominal **150×140×170** mm; finished loft bbox `[-75.44, 74.68, -70.44, 60.3, 130, 300]`
  → width **150.12**, depth **130.74** (front aperture opens front), height **170.0** mm;
  2 mm wall + 3 ring ribs; front aperture X±39, Z134–265, r16; eye slits 10×28 at X±22, Z268–296.
- Wings: closed bbox `[-81.14, 81.14, -51.7, 30, 156, 278]` mm; open 23.8° width **209.95 mm**;
  hinge (±59.5, −48.5); right wing covers tilt servo relief.
- Tilt axis Z**205** mm, limits −10…+20°; cradle outer width 71 mm; right-side direct-coaxial
  MG996R + left 608ZZ; **cradle group mass 265.01 g, COM YZ [1.96, 216.35] mm, 11.52 mm from tilt
  axis (≤15 mm target), 24.9 g captive steel trim ballast** in rear pocket
  `TRIM_BALLAST_ZONE=(-22,22,-52,-44,197,206)`.
- **Twin-flywheel launcher (planning geometry; non-lethal foam darts only):**
  - Foam dart envelope Ø**12.7** × **72** mm; two Ø**26** × **9** mm flywheels at X±**18.8**,
    Y**63.5–72.5**, Z**205** mm (axis Y68, Z205); dry gap **11.6 mm** / planned foam compression
    **1.1 mm**; firing axis +Y at X=0, Z205; wheel outer ±31.8 mm inside ±39 mm aperture
    (7.2 mm side margin), wheel Z192–218 inside aperture Z134–265.
  - Two 5 V brushed motor envelopes (planning Ø20×22 mm) at X±18.8, Y41–63, Z205; one output/lead
    reversed for counter-rotation.
  - Printed PETG `launcher_mount`: valid single solid, 20.66 cm³, 61×63×72 mm bbox, est. 12.6 g,
    fits bed; Y38–42 bulkhead with Ø21.2 mm motor bores + dart slot; ±27.5 mm foot with 4× M3
    pilots at X±23.5/Y30,46; U-channel guide Y0–63 (inner rails ±6.8, outer ±8.3, floor
    Z197.5–198.5). **Not a wheel guard.**
  - Dart channel bbox `[-6.35, 6.35, 0, 100, 198.65, 211.35]` mm: overlap **0 mm³** against
    14 printed part pairs and 20 reference pairs except flywheels; gap compresses foam check true.
- Ballast steel plate Ø121×3.0 mm, CAD mass **200.6 g** (in base drum).
- Walking: 3 hip MG996R at radius 47.5/48 mm in two 608ZZ/hip; disc MG996R under-slung at
  (Y24, Z49.15) = 20.7 mm below base bottom; crank r22, link 35 mm, crank 98.54°→56.05°;
  guide rods Ø6×104 fixed to disc lugs, bushings Z59–82, engagement 23 mm stowed/extended.
  Motor-driver reference at X26–50, Y−32…−14, Z67.5–75.5 is clear of walking rear hip/ESP32/base.
- Printed mass estimates (planning factors, **not slicer**): stationary **382.34 g** (PLA+ 78.25 +
  PETG 304.09; total 930.85 g incl. reference hardware), walking **418.19 g** (PLA+ 78.25 + PETG
  335.87 + TPU 4.06; total 1304.69 g), rough rig 1896.1 g incl. 1.3 kg dummy.
- COM/support: stationary COM `[3.38, −2.0, 139.22]` mm, triangle margin **51.07 mm**; walking
  COM `[2.44, −0.37, 118.48]` mm, triangle margin **52.7 mm**, lifted disc-support margin
  **42.54 mm**.
- Checks/sweeps: **0 failures, 18/18 targets true**; pan ±80° and tilt −10/0/+20° sweeps,
  static reference/part clearances for stationary/walking/rough rig, wing open/closed, hip ±35°,
  disc stroke/crank collision, launcher pinch/aperture/channel checks, support/COM margins pass.

## Known limitations

- Printed part fit, strength, warping and tolerances require the fit coupon + physical prints.
  `launcher_mount` motor bores/dart slot/U-channel fit and printed/retained flywheel balance are
  **unverified**; no wheel guard or feed-pusher linkage geometry is fully modelled.
- Reference envelopes (servos, motors, flywheels, boards, camera/LED, lazy Susan, ballast) are
  approximate volumes; purchased hardware must be measured. Some mounting brackets/seam
  retention/harness routes/wheel guard/feed spring return are intentionally not detailed (see
  `docs/ASSEMBLY.md`, `docs/OPEN_ISSUES.md`).
- Launcher RPM/current/driver rating/thermal, dart compression/speed/accuracy, flywheel retention/
  balance/guard and feed force/release are **planning assumptions only, not physically tested**.
- Camera lens is ~20 mm behind the right eye slit; FOV/vignette is unmeasured.
- External 5 A/6 A fuses, 2-pole E-stop, 2-pole ARM relay, three adapters and walking leash are
  outside the robot envelope/CAD; motor fuse/E-stop pole B is not separately sensed.
- `cad/build.py` full run takes several minutes (~464 s recorded); avoid running concurrently
  with other heavy jobs on the phone host. Do not rerun for doc-only changes.
