#!/usr/bin/env python3
"""Render OVIS-1 gallery images from actual CAD BRep tessellations / STL meshes.

Run from repo root:
    PYTHONPATH=cad:tools python3 cad/gallery.py

All images are CPU software-rendered from OVIS-1 CAD geometry (no stock/render
service imagery).  They are visualisations of CAD envelopes, not photographs
of a physical build.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT / "cad", ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import assembly as A  # noqa: E402
import refs as R  # noqa: E402
import render_lib as RL  # noqa: E402

OUT = ROOT / "docs" / "gallery"
OUT.mkdir(parents=True, exist_ok=True)

BG = dict(top="#0a1220", bottom="#16243a", glow="#2b4d72",
          glow_center=(0.5, 0.42), glow_radius=0.85, vignette=0.35, dots=False)

REF_COLORS = {
    "servo": "#2a5f8f",
    "bearing": "#a7b2bd",
    "ballast": "#7c8794",
    "electronics": "#1f7d63",
    "camera": "#1c2028",
    "led": "#ffcf5a",
    "launcher_motor": "#b85c38",
    "flywheel": "#d08a2e",
    "guide": "#b4bdc6",
    "hinge_pin": "#20242a",
    "trim_ballast": "#9aa4ae",
    "rig_dummy": "#6c8fb5",
}


def ref_color(r):
    if r.category == "servo":
        if "sg90" in r.name:
            return "#3b74a8"
        return "#244f78"
    return REF_COLORS.get(r.category, "#8c96a0")


def meshes_parts(parts, tol=0.32, ang=0.42):
    out = []
    for p in parts:
        out.append(RL.mesh_from_shape(p.shape, p.color, name=p.name, tol=tol, ang=ang))
    return out


def meshes_refs(refs, include_dummy=True, ghost_launcher=True):
    out = []
    for r in refs:
        if not include_dummy and r.category == "rig_dummy":
            continue
        kw = {}
        if r.category == "launcher_motor":
            kw = dict(ghost=bool(ghost_launcher), alpha=0.72 if ghost_launcher else 1.0)
        elif r.category == "flywheel":
            kw = dict(ghost=bool(ghost_launcher), alpha=0.62 if ghost_launcher else 1.0)
        if r.category == "trim_ballast":
            continue
        out.append(RL.mesh_from_shape(r.shape, ref_color(r), name=r.name, tol=0.45, ang=0.55, **kw))
    return out


def wrap_text(text, width=112):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def title(img, text, sub=None, color=(238, 243, 248)):
    d = ImageDraw.Draw(img)
    RL.draw_text(d, (34, 24), text, size=32, fill=color, bold=True, stroke=2, stroke_fill=(5, 9, 16))
    if sub:
        for i, line in enumerate(wrap_text(sub, 118)[:2]):
            RL.draw_text(d, (36, 66 + i * 21), line, size=16, fill=(154, 180, 204), stroke=1, stroke_fill=(5, 9, 16))
    RL.draw_text(d, (img.width - 30, img.height - 22), "OVIS-1 · CAD render (source/CAD-verified, not a physical photo)",
                 size=14, fill=(120, 145, 168), anchor="rs")
    return img


def render(name, objects, az, el, title_text, sub=None, width=1100, height=850,
           ss=2, shadow=True, zoom=1.0, bg=None):
    t0 = time.time()
    box_px = (32, 114 if sub else 90, width - 32, height - 42)
    img, _ = RL.render_scene(objects, width, height, az, el, ss=ss,
                             shadow=shadow, zoom=zoom, bg=bg or BG, box_px=box_px)
    img = title(img, title_text, sub)
    path = OUT / name
    img.save(path, optimize=True)
    print(f"{name}: {width}x{height} {time.time()-t0:.1f}s", flush=True)
    return img


def selected_refs(refs, names):
    nameset = set(names)
    return [r for r in refs if r.name in nameset]


def main():
    t0 = time.time()
    stat_open = A.placed_stationary_parts(True)
    stat_closed = A.placed_stationary_parts(False)
    stat_parts_open = meshes_parts(stat_open)
    stat_parts_closed = meshes_parts(stat_closed)
    stat_refs = R.stationary_refs()
    face_refs = selected_refs(stat_refs, ["camera_module_ov2640", "camera_lens_tube", "ws2812_ring"])
    face_meshes = meshes_refs(face_refs)
    launcher_mesh = meshes_refs(selected_refs(stat_refs, ["launcher_motor_left", "launcher_motor_right",
                                                           "flywheel_left", "flywheel_right", "feed_mg996r"]))
    no_apron_parts = meshes_parts([p for p in stat_closed if p.name != "front_apron"])

    # 1. Hero: stationary, wings open, actual parts + eye refs + ghost twin-motor launcher.
    render("hero.png", stat_parts_open + face_meshes + launcher_mesh, 24, 15,
           "OVIS-1 compact sentry pod", "Stationary baseline · 300 mm high · white PLA+ shell, petal apron, shield wings open (23.8°, 209.95 mm) · ghost = twin-motor flywheel launcher")

    # 2. Front elevation.
    render("front.png", stat_parts_closed + face_meshes + launcher_mesh, 0, 7,
           "Front elevation", "Twin vertical eye slits: right = OV2640/OV5640 camera, left = WS2812 ring · removable apron · 3 PETG legs",
           height=900)

    # 2b. Launcher fit / apron removed.
    render("launcher_fit.png", no_apron_parts + face_meshes + launcher_mesh, 33, 15,
           "Twin-motor flywheel launcher · front apron removed", "Two 5 V motors + Ø26 mm counter-rotating wheels pinch a ~12.7 mm foam dart at X±18.8, Z205; dry gap 11.6 mm · 2× Ø20×22 motor envelopes shown",
           height=900)

    # 3. Right side.
    render("side_right.png", stat_parts_closed + face_meshes + launcher_mesh, 84, 8,
           "Right side / wing closed", "Closed shield wing covers tilt servo relief · rear at left (−Y) · Ø220 foot-centre circle",
           height=900)

    # 4. Rear isometric.
    render("rear_iso.png", stat_parts_closed + launcher_mesh, 208, 16,
           "Rear three-quarter", "Rear smooth foot at −Y (270°) · rear service seam · white ovoid shell built from lofted halves")

    # 5. Top.
    render("top.png", stat_parts_open, 18, 78,
           "Top / plan view", "Wings open to ≈210 mm · Ø220 foot centres · apron forward (+Y) · camera/shell centred on pan axis")

    # 6. Walking assembly, wings open, parts + small visible refs.
    walk_open = A.placed_walking_parts(True)
    walk_parts = meshes_parts(walk_open)
    walk_refs = meshes_refs(R.walking_refs())
    render("walking.png", walk_parts, 28, 14,
           "Phase 2 walking configuration (stowed)", "Same pod on walking base · 3 hip MG996R + 4th disc MG996R hidden · 6 extra 608ZZ · TPU foot pads")

    # 7. Walking underside mechanical detail: omit shell/upper to expose base, hips, rods, disc.
    under_names = {"base_drum_walk", "belly_disc", "guide_bushing_1", "guide_bushing_2",
                   "disc_crank", "disc_link"}
    under_parts = [p for p in walk_open if p.name in under_names or p.name.startswith("walking_leg_")
                   or p.name.startswith("walking_foot_pad_") or p.name.startswith("hip_shaft_")]
    under_meshes = meshes_parts(under_parts)
    # Include walking mechanical refs only (hips, disc servo, bearings, guide rods, ballast).
    mech_refs = [r for r in R.walking_refs() if (r.category in ("servo", "bearing", "guide", "ballast")
                                                  and ("hip" in r.name or "disc" in r.name or "guide" in r.name or "ballast" in r.name))]
    under_meshes += meshes_refs(mech_refs)
    render("walking_under.png", under_meshes, 36, -22,
           "Walking base underside (3D CAD, stowed)", "Disc Ø90 under Ø130 base · 3 hip MG996R tangential · 2×608ZZ/hip · guide rods fixed to disc lugs · disc servo 20.7 mm below base",
           shadow=False)

    # 8. Rough walking test rig with 1.3 kg dummy and 4 walking servos.
    rig_parts = meshes_parts(A.placed_rig_parts())
    rig_refs = meshes_refs(R.rig_refs())
    render("walk_test_rig.png", rig_parts + rig_refs, 32, 16,
           "Rough 4-servo walking test rig", "Gate before final legs · 3 hip + 1 disc MG996R, 6×608ZZ, rods/disc, secured 1.3 kg dummy tray · physical test UNRUN")

    # 9. Exploded stationary assembly using translated copies of actual printed parts.
    offsets = {
        "base_drum": (0, 0, 0), "leg_stationary_front_right": (0, 0, 0),
        "leg_stationary_front_left": (0, 0, 0), "leg_stationary_rear": (0, 0, 0),
        "turntable": (0, 0, 40),
        "tilt_yoke": (0, 0, 68),
        "cradle": (0, 0, 102), "launcher_mount": (0, 18, 96), "camera_mount": (0, 0, 102),
        "shell_left": (-62, 0, 62), "shell_right": (62, 0, 62),
        "wing_left": (-105, 0, 72), "wing_right": (105, 0, 72),
        "front_apron": (0, 86, 18),
    }
    exploded = []
    for p, m in zip(stat_open, stat_parts_open):
        off = offsets.get(p.name, (0, 0, 0))
        exploded.append(m.translated(off))
    render("exploded.png", exploded, 28, 18,
           "Exploded stationary assembly (printed parts)", "White PLA+: shell halves, wings, apron, camera mount · PETG: base drum, legs, turntable, yoke, cradle · reference envelopes shown separately",
           width=1200, height=950)

    # 10. Printable parts contact sheet from actual exported STL files.
    all_parts = A.all_printable_parts()
    cols = 6
    rows = max(4, (len(all_parts) + cols - 1) // cols)
    tile_w, tile_h = 260, 220
    top_margin = 46
    sheet = Image.new("RGB", (cols * tile_w, rows * tile_h + top_margin), (12, 20, 33))
    d = ImageDraw.Draw(sheet)
    for idx, (name, part) in enumerate(sorted(all_parts.items())):
        stl_path = ROOT / "cad" / "exports" / "stl" / f"{name}.stl"
        if stl_path.exists():
            mesh = RL.mesh_from_stl(stl_path, part.color, name=name)
            mesh = mesh.transformed_rotate_z(0.0) if hasattr(mesh, "transformed_rotate_z") else mesh
        else:
            mesh = RL.mesh_from_shape(part.shape, part.color, name=name, tol=0.4, ang=0.5)
        img, _ = RL.render_scene([mesh], tile_w, tile_h - 34, 32, 24, ss=1,
                                 shadow=True, bg=dict(top="#0e1828", bottom="#15243a", vignette=0.25))
        r, c = divmod(idx, cols)
        x0, y0 = c * tile_w, r * tile_h + top_margin
        sheet.paste(img, (x0, y0))
        label = name if len(name) <= 23 else name[:22] + "…"
        RL.draw_text(d, (x0 + 8, y0 + tile_h - 27), label, size=14, fill=(232, 238, 245), bold=True)
        RL.draw_text(d, (x0 + 8, y0 + tile_h - 13), f"{part.material} · {part.qty}×", size=11, fill=(144, 174, 198))
    RL.draw_text(d, (16, 12), f"OVIS-1 printable STL set ({len(all_parts)} unique bodies; normalized to bed, one watertight solid each)",
                 size=22, fill=(238, 243, 248), bold=True, stroke=2, stroke_fill=(5, 9, 16))
    sheet.save(OUT / "parts.png", optimize=True)
    print(f"parts.png: {sheet.width}x{sheet.height}", flush=True)

    print(f"gallery complete in {time.time()-t0:.1f}s -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
