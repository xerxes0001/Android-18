# OVIS-1 gallery

All images in `docs/gallery/` are **CPU software renders of the actual OVIS-1 CAD/STL geometry**
(`cad/gallery.py` + `tools/render_lib.py`), not photographs of a physical build and not
stock/AI-generated imagery. Reference envelopes (servos, camera/LED, ballast, twin launcher
motors/flywheels, trim ballast, dummy weight) are drawn in contrasting colours; white/black
shell+pods are printed parts. See `docs/MASS_REPORT.md` for exact geometry, masses and the explicit
unverified list.

| Image | What it shows |
|---|---|
| [`hero.png`](gallery/hero.png) | Stationary baseline, wings open 23.8° (width 209.95 mm), white PLA+ shell + apron + PETG legs; colored ghosts show the twin motor/flywheel launcher envelopes and captive trim ballast. |
| [`front.png`](gallery/front.png) | Front elevation: twin vertical eye slits high on front bridge, right = camera, left = WS2812 ring; petal apron; Ø220 foot centres. |
| [`launcher_fit.png`](gallery/launcher_fit.png) | Same pod with removable front apron removed, showing the clear front service aperture and the twin-flywheel launcher fit: `launcher_mount`, two Ø26 × 9 mm wheels at X±18.8 mm with 11.6 mm dry gap, two 5 V brushed motors behind them, and the single-dart U-channel guide on the +Y firing axis at Z205 mm. This is a CAD planning render, **not** a firing/containment test. |
| [`side_right.png`](gallery/side_right.png) | Right side/wing closed; wing covers tilt-servo service relief; rear foot at −Y (left in view); launcher/wheel envelopes inside the cradle. |
| [`rear_iso.png`](gallery/rear_iso.png) | Rear three-quarter with smooth rear foot at 270° (−Y), rear cable grommet, lofted shell halves and rear cradle trim-ballast zone. |
| [`top.png`](gallery/top.png) | Top/plan view with wings open, showing Ø220 foot circle, base Ø130, apron forward (+Y), pan axis origin and launcher U-guide on centerline. |
| [`walking.png`](gallery/walking.png) | Phase-2 walking configuration (stowed disc hidden under base) — same upper pod with twin-flywheel launcher on walking base with three swing legs/TPU pads. |
| [`walking_under.png`](gallery/walking_under.png) | Underside mechanical detail from below (upper pod hidden): Ø90 belly disc under Ø130 base, three tangential hip MG996R, 2×608ZZ per hip, two Ø6 guide rods fixed to disc lugs, under-slung disc MG996R + crank/link. |
| [`walk_test_rig.png`](gallery/walk_test_rig.png) | Rough 4-servo walking test rig with secured 1.3 kg dummy tray (CAD envelope); this rough-frame gate must pass **physically** before final legs are printed. |
| [`exploded.png`](gallery/exploded.png) | Exploded stationary printed parts (shell halves, wings, apron, camera mount, turntable, yoke, cradle, `launcher_mount`, base, legs) using translated copies of actual CAD shapes. |
| [`parts.png`](gallery/parts.png) | Contact sheet of all 25 printable STLs normalized to the print bed, labelled with material/qty. |

## Regenerating

```bash
cd Android-18   # repository root
PYTHONPATH=cad:tools python3 cad/gallery.py
```

This reads actual CadQuery BRep shapes for assembly scenes and exported STLs for the parts sheet;
it takes ~70 s on the build phone host and writes PNGs into `docs/gallery/`. It does not require a
GPU, display, or browser. `cad/gallery.py` is intentionally separate from full CAD verification in
`cad/build.py`.

> **Physical status:** no physical printed/painted/powered build exists in this repository; the
> gallery proves what the CAD/source checks cover, not fit, finish, strength, wheel guard,
> spinning/firing performance or walking performance. See `docs/OPEN_ISSUES.md`.
