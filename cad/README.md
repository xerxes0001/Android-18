# OVIS-1 CAD pipeline

CadQuery 2.8.0 parametric model of OVIS-1 (stationary baseline + Phase-2 walking
subsystem + rough walking test rig), with automated BRep/STL/sweep/clearance/balance checks.

> **Verification scope:** CAD/source checks pass (`cad/verification.json` status
> `PASS_CAD_SOURCE_VERIFIED`, `0` failures, 16/16 targets true). Nothing was printed or
> physically measured; printed masses are planning estimates, not slicer results.

## Files

| File | Purpose |
|---|---|
| `params.py` | All dimensions/assumptions (height 300, Ø220 foot centres, shell loft, limits, walk gait/stroke/crank/link, ballast, print bed/factors). |
| `parts_stationary.py` | Stationary printable parts: shell halves, wings, turntable, base drum, stationary legs, yoke, cradle, camera mount, front apron, fit coupon, optional stationary pads. |
| `parts_walking.py` | Walking parts: walking base drum, walking legs/pads, belly disc, guide bushings, disc crank/link, optional printed hip shafts, rough test rig/tray, optional leash pendant. |
| `refs.py` | Purchased/reference envelopes: MG996R/SG90, 608ZZ, WS2812 ring/camera, PCA9685/ESP32/74AHCT125 refs, 200 g ballast plate, blaster envelope, guide rods, dummy 1.3 kg, hinge pins, optional trim-ballast envelope. |
| `assembly.py` | Placement, pan/tilt rotations, materials/colors, unique printable part map (`all_printable_parts`), disc drive kinematics. |
| `checks.py` | Part validity/single-solid/bed fit, static clearances, pan ±80° / tilt −10…+20° sweeps, wing open/closed, hip ±35° leg swing, disc stowed/extended collisions, mass/COM/support/cradle checks. |
| `build.py` | Exports normalized STLs, per-part STEP, assembly STEPs, runs all checks, writes `verification.json` and `docs/MASS_REPORT.md`. |
| `gallery.py` | CPU software renderer for `docs/gallery/*.png` using actual BRep/STL geometry (not required for CAD checks). |
| `util.py` | Small geometry helpers. |
| `verification.json` | Machine-readable CAD results/geometry/masses/clearances/artifacts. |
| `exports/` | Generated artifact tree (symlinked as `export/` for brief-compatible paths). |

## Commands

```bash
cd ovis-sentry   # repository root
# Full CAD export + checks (several minutes; ~389 s recorded on the build phone host):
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
cad/exports/stl/*.stl                 24 normalized STLs (printable bodies)
cad/exports/step/parts/*.step         24 per-part STEP files
cad/exports/step/ovis1_assembly.step  alias/copy of stationary baseline assembly
cad/exports/step/ovis1_stationary_assembly.step
cad/exports/step/ovis1_walking_assembly.step
cad/exports/step/ovis1_walk_test_rig.step
cad/export -> exports                  relative symlink (brief path cad/export/...)
```

Assembly STEPs include printed parts + reference envelopes (not a manufacturable assembly BOM;
references are envelope solids). `cad/build.py` now exports per-part STEPs on every full run; the
existing `verification.json` records 24 part STEP files in `summary.artifacts`.

## Final CAD numbers (from `verification.json`)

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
  MG996R + left 608ZZ; cradle group mass 377.56 g, COM 7.55 mm from axis (≤15 mm, trim 0 g).
- Ballast steel plate Ø121×3.0 mm, CAD mass **200.6 g** (in base drum).
- Walking: 3 hip MG996R at radius 47.5/48 mm in two 608ZZ/hip; disc MG996R under-slung at
  (Y24, Z49.15) = 20.7 mm below base bottom; crank r22, link 35 mm, crank 98.54°→56.05°;
  guide rods Ø6×104 fixed to disc lugs, bushings Z59–82, engagement 23 mm stowed/extended.
- Printed mass estimates (planning factors, **not slicer**): stationary 369.8 g (total 1031.4 g),
  walking 405.64 g (total 1405.25 g), rough rig 1896.1 g incl. 1.3 kg dummy.
- Checks/sweeps: zero failures; pan ±80° and tilt −10/0/+20° sweeps, static reference/part
  clearances, wing open/closed, hip ±35°, disc stroke/crank collision, support/COM margins pass.

## Known limitations

- Printed part fit, strength, warping and tolerances require the fit coupon + physical prints.
- Reference envelopes (servos, boards, camera/LED, blaster, lazy Susan, ballast) are approximate
  volumes; purchased hardware must be measured. Some mounting brackets/seam retention/harness
  routes are intentionally not detailed (see `docs/ASSEMBLY.md`, `docs/OPEN_ISSUES.md`).
- Camera lens is ~20 mm behind the right eye slit; FOV/vignette is unmeasured.
- External fuse/E-stop/relay/adapters and walking leash are outside the robot envelope/CAD.
- `cad/build.py` full run takes several minutes; avoid running concurrently with other heavy jobs
  on the phone host. Do not rerun for doc-only changes.
- `cad/verification.json` was generated before per-part STEP export was added to `build.py`, so
  the part STEP metadata was patched into `summary.artifacts`; the BRep/sweep checks themselves
  are unchanged from the passed run.
