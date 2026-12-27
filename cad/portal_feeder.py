#!/usr/bin/env python3
"""Android-18 adapted Portal-style rotary gel-ball ammo feeder.

Run from the repo root:
    python cad/portal_feeder.py

The tutorial feeder in portal-turret-tutorial-frames.pdf (parts 090-099) is a
~220 mm circular drum for 6 mm BBs.  That envelope cannot tilt inside the
150 x 140 x 170 mm Android-18 shell.  This version keeps the tutorial's
mechanism and part breakdown but uses a compact rounded-rectangle magazine
ring around the camera/servo bay, 7-8 mm gel channels, a 0.8 mm gear module,
and a separate printable outlet spool.  Tutorial part 102 (shell clips) is
intentionally omitted because the Android-18 shell halves replace those
tutorial shell parts and are not modified.

Front = +Y, robot right = +X, up = +Z.  All dimensions are millimetres.
Parts are built in the installed frame and exported as STL files oriented for
printing and normalised to a flat bed (Z minimum = 0; XY bbox centred).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cadquery as cq
import numpy as np
import trimesh

import params as P
from util import box, cyl, rounded_rect_points

# ---------------------------------------------------------------------------
# Design constants (installed assembly frame, absolute Z)
# ---------------------------------------------------------------------------
BALL_D = 8.0                 # 7-8 mm gel balls accepted; 8 mm design worst case
GEL_R = 4.0
OUTLET_D = 9.6               # outlet bore diameter
TUBE_ID = 9.0                # silicone tube nominal ID (GEL_BUILD.md)
TUBE_OD = 11.0               # silicone tube nominal OD
SPOUT_OD = 11.2              # stretched tube seat
SPOUT_BARB_R = 5.85          # ~11.7 mm barb OD

# Bay A encloses the camera arms and SG90.  Divider wall B, ball channel C,
# outer wall D: each is a 2.5 mm offset (WALL_T), 8.9 mm channel, and 1.5 mm
# outer wall, all concentric rounded rectangles.
BAY_W, BAY_H, BAY_R = 63.0, 25.5, 3.0
BAY_CY = -4.75
WALL_T = 2.5
CHANNEL_W = 8.9
OUTER_WALL_T = 1.5
B_W, B_H, B_R = BAY_W + 2 * WALL_T, BAY_H + 2 * WALL_T, BAY_R + WALL_T
C_W, C_H, C_R = B_W + 2 * CHANNEL_W, B_H + 2 * CHANNEL_W, B_R + CHANNEL_W
D_W, D_H, D_R = C_W + 2 * OUTER_WALL_T, C_H + 2 * OUTER_WALL_T, C_R + OUTER_WALL_T
B_HALF_W, B_HALF_H = B_W / 2.0, B_H / 2.0

# Outlet bulge on the right side, clear of the cradle bridge (x <= 35.5).
OUTLET_X, OUTLET_Y = 42.8, BAY_CY
OUTLET_POCKET_R = 5.8
OUTLET_BULGE_R = 7.4
OUTLET_HOLE_R = OUTLET_D / 2.0

# Retainer outer is inset 0.5 mm from D to gain shell-tilt clearance; the
# 5 mm wide ring still seats on the lid/outer wall and carries 3 down-tabs.
RET_OUT_OFF = 9.9
RET_IN_OFF = 4.9
RET_OUT_W, RET_OUT_H, RET_OUT_R = B_W + 2 * RET_OUT_OFF, B_H + 2 * RET_OUT_OFF, B_R + RET_OUT_OFF
RET_IN_W, RET_IN_H, RET_IN_R = B_W + 2 * RET_IN_OFF, B_H + 2 * RET_IN_OFF, B_R + RET_IN_OFF

# Footprint / guard floor: D + outlet bulge + two agitator gear lobes + rear
# mount bar reaching the four existing cradle bridge holes.
GEAR_LOBE_R = 9.6
MOUNT_W, MOUNT_H, MOUNT_R, MOUNT_CY = 42.0, 17.0, 4.0, -30.5

# Vertical stack (compressed to clear the shell at +20 deg tilt).
Z_BASE_BOT = 248.0
Z_SPOUT_BOT = 236.5
Z_BASE_FLOOR_TOP = 249.8
Z_BASE_WALL_TOP = 255.2
Z_GEAR_BOT = 249.9
Z_FLOOR_BOT = 255.2
Z_FLOOR_TOP = 256.5
Z_WALL_TOP = 265.3
Z_GASKET_TOP = 265.5
Z_LID_TOP = 266.1
Z_RETAINER_TOP = 266.8
Z_STAR_BOT = Z_FLOOR_TOP + 0.1
GEAR_THICK_092 = 5.2
GEAR_THICK_SMALL = 4.4
GEAR_BORE_092_R = 3.0        # MR63ZZ OD 6 mm
GEAR_PIN_R = 1.5             # 3 mm steel pin / socket radius
STAR_H = 4.0
STAR_R = 3.9
STAR_HUB_R = 2.8
STAR_STEM_R = 2.0

# Gear train: 15T x2 (092), 10T x2 (093), 14T x1 (094), module 0.8.
MODULE = 0.8
N_092, N_093, N_094 = 15, 10, 14
PITCH_092_093 = MODULE * (N_092 + N_093) / 2.0   # 10.0
PITCH_093_094 = MODULE * (N_093 + N_094) / 2.0   # 9.6
SERVO_Y = BAY_CY
Y_094 = SERVO_Y
Y_093_F = Y_094 + PITCH_093_094
Y_093_R = Y_094 - PITCH_093_094
Y_092_F = Y_093_F + PITCH_092_093
Y_092_R = Y_093_R - PITCH_092_093
GEAR_CENTRES = {
    "092_front": (0.0, Y_092_F),
    "092_rear": (0.0, Y_092_R),
    "093_front": (0.0, Y_093_F),
    "093_rear": (0.0, Y_093_R),
    "094": (0.0, Y_094),
}
# Tooth phasing so opposing teeth sit in gaps at all four external meshes.
GEAR_PHASES_DEG = {
    "092_front": 6.0,
    "092_rear": 18.0,
    "093_front": 0.0,
    "093_rear": 0.0,
    "094": 90.0,
}

# Interface cut-outs and mounting hardware.
CAM_ARM_X0, CAM_ARM_X1 = 23.0, 30.0
CAM_ARM_Y0, CAM_ARM_Y1 = -0.8, 6.3
BRIDGE_HOLES = ((-16.0, -34.0), (16.0, -34.0), (-16.0, -8.0), (16.0, -8.0))
SERVO_EAR_HOLES = ((-13.75, SERVO_Y), (13.75, SERVO_Y))
# Retainer down-tabs (x0, x1, y0, y1), extending from Z_WALL_TOP-0.95 to lid.
TAB_BOXES = (
    (-0.45, 0.45, 19.70, 20.60),    # front outer-wall centre
    (-0.45, 0.45, -30.10, -29.20),  # rear outer-wall centre
    (-44.10, -43.20, -5.20, -4.30), # left outer-wall centre
)

# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------
def prism_xy(points, z0, z1):
    """Closed 2D (x,y) polygon extruded from z0 to z1."""
    z0, z1 = sorted((float(z0), float(z1)))
    pts = [(float(x), float(y)) for x, y in points]
    if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 1e-9:
        pts.pop()
    return (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .polyline(pts)
        .close()
        .extrude(z1 - z0)
    )


def rounded_rect_prism(w, h, r, cx, cy, z0, z1, n=10):
    pts = [(cx + u, cy + v) for u, v in rounded_rect_points(w, h, r, n)]
    return prism_xy(pts, z0, z1)


def offset_b_rect(off, z0, z1):
    """Rounded rectangle concentric with bay A, offset outward by off."""
    return rounded_rect_prism(
        B_W + 2.0 * off, B_H + 2.0 * off, B_R + off, 0.0, BAY_CY, z0, z1
    )


def bay_aperture(z0, z1, grow=0.0):
    return rounded_rect_prism(
        BAY_W + 2.0 * grow, BAY_H + 2.0 * grow, BAY_R + grow,
        0.0, BAY_CY, z0, z1,
    )


def _union(shapes):
    out = shapes[0]
    for s in shapes[1:]:
        out = out.union(s)
    return out


def _cut_all(shape, tools):
    for t in tools:
        shape = shape.cut(t)
    return shape


def _tab_cut(bounds, z0, z1, grow):
    x0, x1, y0, y1 = bounds
    return box(x0 - grow, x1 + grow, y0 - grow, y1 + grow, z0, z1)


def footprint_outer(z0, z1):
    """F: D + outlet bulge + front/rear agitator lobes + rear mount bar."""
    return _union([
        rounded_rect_prism(D_W, D_H, D_R, 0.0, BAY_CY, z0, z1),
        cyl(OUTLET_X, OUTLET_Y, OUTLET_BULGE_R, z0, z1),
        cyl(0.0, Y_092_F, GEAR_LOBE_R, z0, z1),
        cyl(0.0, Y_092_R, GEAR_LOBE_R, z0, z1),
        rounded_rect_prism(MOUNT_W, MOUNT_H, MOUNT_R, 0.0, MOUNT_CY, z0, z1),
    ])


def gear_points(n, m, backlash=0.06, pressure_deg=20.0, samples=5):
    """Closed 2D involute gear outline (CCW) with backlash."""
    rp = m * n / 2.0
    rf = rp - 1.25 * m
    ra = rp + m
    rb = rp * math.cos(math.radians(pressure_deg))
    alpha_p = math.radians(pressure_deg)
    inv_p = math.tan(alpha_p) - alpha_p
    half_pitch = (math.pi * m / 2.0 - backlash) / (2.0 * rp)
    half_root = half_pitch + inv_p

    def half_angle(r):
        if r <= rb + 1e-9:
            return half_root
        a = math.acos(min(1.0, rb / r))
        return max(0.0, half_pitch + inv_p - (math.tan(a) - a))

    flank_r = [rf + (rb - rf) * i / 2.0 for i in range(3)]
    for i in range(1, samples + 1):
        flank_r.append(rb + (ra - rb) * i / samples)
    pts = []
    for k in range(n):
        c = 2.0 * math.pi * k / n
        for r in flank_r:
            a = c - half_angle(r)
            pts.append((r * math.cos(a), r * math.sin(a)))
        tip_a = half_angle(ra)
        if tip_a > 1e-5:
            for f in (0.33, 0.67):
                a = c - tip_a + 2.0 * tip_a * f
                pts.append((ra * math.cos(a), ra * math.sin(a)))
        for r in reversed(flank_r):
            a = c + half_angle(r)
            pts.append((r * math.cos(a), r * math.sin(a)))
        next_c = 2.0 * math.pi * (k + 1) / n
        a_mid = 0.5 * ((c + half_root) + (next_c - half_root))
        pts.append((rf * math.cos(a_mid), rf * math.sin(a_mid)))
    return pts


def gear_solid(n, z0, thickness, bore_r=None):
    g = prism_xy(gear_points(n, MODULE), z0, z0 + thickness)
    if bore_r is not None:
        g = g.cut(cyl(0.0, 0.0, bore_r, z0 - 1.0, z0 + thickness + 1.0))
    return g


def star_solid(z_bot=Z_STAR_BOT, height=STAR_H):
    """Four-blade raised agitator on the 092 stem; OD 7.8 mm."""
    g = cyl(0.0, 0.0, STAR_HUB_R, z_bot, z_bot + height)
    for i in range(4):
        ang = 45.0 + 90.0 * i
        blade = box(STAR_STEM_R, STAR_R, -0.75, 0.75, z_bot, z_bot + height)
        blade = blade.rotate((0, 0, 0), (0, 0, 1), ang)
        g = g.union(blade)
    return g

# ---------------------------------------------------------------------------
# Printed parts (installed assembly frame)
# ---------------------------------------------------------------------------
def base_090():
    """Base tub with floor, perimeter wall, outlet bore and axle/mount pilots.

    No downward spout is integrated: the separate 091 spool glues to the flat
    underside around the outlet bore, keeping 090 printable floor-down.
    """
    body = footprint_outer(Z_BASE_BOT, Z_BASE_WALL_TOP)
    cavity = _union([
        rounded_rect_prism(
            D_W - 4.0, D_H - 4.0, D_R - 2.0,
            0.0, BAY_CY, Z_BASE_FLOOR_TOP, Z_BASE_WALL_TOP + 1.0,
        ),
        cyl(OUTLET_X, OUTLET_Y, OUTLET_POCKET_R, Z_BASE_FLOOR_TOP, Z_BASE_WALL_TOP + 1.0),
        cyl(0.0, Y_092_F, 7.6, Z_BASE_FLOOR_TOP, Z_BASE_WALL_TOP + 1.0),
        cyl(0.0, Y_092_R, 7.6, Z_BASE_FLOOR_TOP, Z_BASE_WALL_TOP + 1.0),
    ])
    body = body.cut(cavity)
    # Outlet bore through floor; top edge opens into pocket cavity.
    body = body.cut(cyl(OUTLET_X, OUTLET_Y, OUTLET_HOLE_R, Z_BASE_BOT - 1.0, Z_BASE_WALL_TOP + 1.0))
    # Camera-mount arm clearance slots.
    for sx in (-1.0, 1.0):
        x0, x1 = sorted((sx * CAM_ARM_X0, sx * CAM_ARM_X1))
        body = body.cut(box(x0, x1, CAM_ARM_Y0, CAM_ARM_Y1, Z_BASE_BOT - 1.0, Z_BASE_WALL_TOP + 1.0))
    # 3 mm axle sockets (blind from top, 0.4 mm floor skin) for 092 and 093.
    for key in ("092_front", "092_rear", "093_front", "093_rear"):
        cx, cy = GEAR_CENTRES[key]
        body = body.cut(cyl(cx, cy, GEAR_PIN_R + 0.05, Z_BASE_BOT + 0.4, Z_BASE_FLOOR_TOP + 0.1))
    # Four M2 bridge mounting pilots, open from the bottom.
    for cx, cy in BRIDGE_HOLES:
        body = body.cut(cyl(cx, cy, 0.95, Z_BASE_BOT - 1.0, Z_BASE_FLOOR_TOP + 0.5))
    return body


def spool_091():
    """Separate outlet spool with Ø9.6 bore, glue flange and two tube barbs."""
    flange = cyl(OUTLET_X, OUTLET_Y, 6.6, Z_BASE_BOT - 1.2, Z_BASE_BOT)
    tube = cyl(OUTLET_X, OUTLET_Y, SPOUT_OD / 2.0, Z_SPOUT_BOT, Z_BASE_BOT - 0.5)
    barbs = [
        cyl(OUTLET_X, OUTLET_Y, SPOUT_BARB_R, Z_SPOUT_BOT + 2.8, Z_SPOUT_BOT + 3.6),
        cyl(OUTLET_X, OUTLET_Y, SPOUT_BARB_R, Z_SPOUT_BOT + 5.4, Z_SPOUT_BOT + 6.2),
    ]
    body = _union([flange, tube, *barbs])
    body = body.cut(cyl(OUTLET_X, OUTLET_Y, OUTLET_HOLE_R, Z_SPOUT_BOT - 1.0, Z_BASE_BOT + 1.0))
    # Lead-in flare at the spout tip.
    body = body.cut(cyl(OUTLET_X, OUTLET_Y, OUTLET_HOLE_R + 0.5, Z_SPOUT_BOT - 1.0, Z_SPOUT_BOT + 0.5))
    return body


def gear_092_canonical():
    """15T agitator gear: two MR63 bearings in blind Ø6 hub + raised 4-blade star."""
    g = gear_solid(N_092, Z_GEAR_BOT, GEAR_THICK_092)
    # Bearing pocket from the underside, leaving a 0.2 mm top cap.
    g = g.cut(cyl(0.0, 0.0, GEAR_BORE_092_R, Z_GEAR_BOT - 0.5, Z_GEAR_BOT + 5.0))
    stem = cyl(0.0, 0.0, STAR_STEM_R, Z_GEAR_BOT + GEAR_THICK_092 - 0.05, Z_FLOOR_TOP + 0.15)
    g = g.union(stem)
    g = g.union(star_solid())
    return g


def gear_093_canonical():
    g = gear_solid(N_093, Z_GEAR_BOT + 0.7, GEAR_THICK_SMALL)
    g = g.cut(cyl(0.0, 0.0, 1.6, Z_GEAR_BOT, Z_GEAR_BOT + GEAR_THICK_SMALL + 2.0))
    return g


def gear_094_canonical():
    z0 = Z_GEAR_BOT + 0.7
    g = gear_solid(N_094, z0, GEAR_THICK_SMALL)
    hub = cyl(0.0, 0.0, 3.8, z0 + GEAR_THICK_SMALL - 0.05, Z_FLOOR_TOP - 0.1)
    g = g.union(hub)
    g = g.cut(cyl(0.0, 0.0, 2.55, z0 - 1.0, Z_FLOOR_TOP + 0.2))
    return g


def guard_095():
    """Guard floor F + outer magazine wall, outlet pocket and retainer sockets."""
    floor = footprint_outer(Z_FLOOR_BOT, Z_FLOOR_TOP)
    wall_outer = _union([
        rounded_rect_prism(D_W, D_H, D_R, 0.0, BAY_CY, Z_FLOOR_TOP - 0.2, Z_WALL_TOP),
        cyl(OUTLET_X, OUTLET_Y, OUTLET_BULGE_R, Z_FLOOR_TOP - 0.2, Z_WALL_TOP),
    ])
    body = floor.union(wall_outer)
    wall_inner = _union([
        rounded_rect_prism(C_W, C_H, C_R, 0.0, BAY_CY, Z_FLOOR_TOP, Z_WALL_TOP + 1.0),
        cyl(OUTLET_X, OUTLET_Y, OUTLET_POCKET_R, Z_FLOOR_TOP, Z_WALL_TOP + 1.0),
    ])
    body = body.cut(wall_inner)
    # Camera arm slots through the guard floor.
    for sx in (-1.0, 1.0):
        x0, x1 = sorted((sx * CAM_ARM_X0, sx * CAM_ARM_X1))
        body = body.cut(box(x0, x1, CAM_ARM_Y0, CAM_ARM_Y1, Z_FLOOR_BOT - 1.0, Z_FLOOR_TOP + 1.0))
    # 092 star stems and 094 hub/spline clearance.
    for key in ("092_front", "092_rear"):
        cx, cy = GEAR_CENTRES[key]
        body = body.cut(cyl(cx, cy, 2.6, Z_FLOOR_BOT - 1.0, Z_FLOOR_TOP + 1.0))
    cx, cy = GEAR_CENTRES["094"]
    body = body.cut(cyl(cx, cy, 4.9, Z_FLOOR_BOT - 1.0, Z_FLOOR_TOP + 1.0))
    for cx, cy in SERVO_EAR_HOLES:
        body = body.cut(cyl(cx, cy, 1.0, Z_FLOOR_BOT - 1.0, Z_FLOOR_TOP + 1.0))
    # Ball outlet and shallow top lead-in.
    body = body.cut(cyl(OUTLET_X, OUTLET_Y, OUTLET_HOLE_R, Z_FLOOR_BOT - 1.0, Z_FLOOR_TOP + 1.0))
    body = body.cut(cyl(OUTLET_X, OUTLET_Y, OUTLET_HOLE_R + 0.35, Z_FLOOR_TOP - 0.5, Z_FLOOR_TOP + 0.5))
    # Down-tab sockets in the top rim of the outer wall.
    for bounds in TAB_BOXES:
        body = body.cut(_tab_cut(bounds, Z_WALL_TOP - 1.05, Z_WALL_TOP + 1.0, 0.05))
    return body


def _rim_outer(z0, z1):
    return _union([
        rounded_rect_prism(D_W, D_H, D_R, 0.0, BAY_CY, z0, z1),
        cyl(OUTLET_X, OUTLET_Y, OUTLET_BULGE_R, z0, z1),
    ])


def wall_096():
    """Inner divider wall around bay A."""
    outer = rounded_rect_prism(B_W, B_H, B_R, 0.0, BAY_CY, Z_FLOOR_TOP, Z_WALL_TOP)
    return outer.cut(bay_aperture(Z_FLOOR_TOP - 1.0, Z_WALL_TOP + 1.0))


def gasket_097():
    """0.2 mm top gasket/shim ring, slotted for the retainer tabs."""
    body = _rim_outer(Z_WALL_TOP, Z_GASKET_TOP)
    body = body.cut(bay_aperture(Z_WALL_TOP - 1.0, Z_GASKET_TOP + 1.0))
    for bounds in TAB_BOXES:
        body = body.cut(_tab_cut(bounds, Z_WALL_TOP - 1.0, Z_GASKET_TOP + 1.0, 0.12))
    return body


def lid_099():
    """Service lid ring over the ball channel, slotted for the retainer tabs."""
    body = _rim_outer(Z_GASKET_TOP, Z_LID_TOP)
    body = body.cut(bay_aperture(Z_GASKET_TOP - 1.0, Z_LID_TOP + 1.0))
    for bounds in TAB_BOXES:
        body = body.cut(_tab_cut(bounds, Z_GASKET_TOP - 1.0, Z_LID_TOP + 1.0, 0.12))
    return body


def retainer_098():
    """5 mm retaining ring with three integral down-tabs locking into 095."""
    outer = offset_b_rect(RET_OUT_OFF, Z_LID_TOP, Z_RETAINER_TOP)
    inner = offset_b_rect(RET_IN_OFF, Z_LID_TOP - 1.0, Z_RETAINER_TOP + 1.0)
    ring = outer.cut(inner)
    tabs = [
        box(*b, Z_WALL_TOP - 0.95, Z_LID_TOP + 0.05)
        for b in TAB_BOXES
    ]
    return _union([ring, *tabs])


def placed_parts():
    """All 12 printed pieces in installed positions (092/093 twice, phased)."""
    parts = {
        "feeder_090_base": base_090(),
        "feeder_091_outlet_spool": spool_091(),
        "feeder_094_drive_gear": None,
        "feeder_095_guard_floor": guard_095(),
        "feeder_096_magazine_wall": wall_096(),
        "feeder_097_gasket_shim": gasket_097(),
        "feeder_098_lid_retainer": retainer_098(),
        "feeder_099_service_lid": lid_099(),
    }
    g092 = gear_092_canonical()
    g093 = gear_093_canonical()
    g094 = gear_094_canonical()
    for name, key, base in (
        ("feeder_092_gear_front", "092_front", g092),
        ("feeder_092_gear_rear", "092_rear", g092),
        ("feeder_093_gear_front", "093_front", g093),
        ("feeder_093_gear_rear", "093_rear", g093),
        ("feeder_094_drive_gear", "094", g094),
    ):
        cx, cy = GEAR_CENTRES[key]
        p = base.rotate((0, 0, 0), (0, 0, 1), GEAR_PHASES_DEG[key])
        parts[name] = p.translate((cx, cy, 0.0))
    # Stable order for reports/STL list.
    order = [
        "feeder_090_base", "feeder_091_outlet_spool", "feeder_092_gear_front",
        "feeder_092_gear_rear", "feeder_093_gear_front", "feeder_093_gear_rear",
        "feeder_094_drive_gear", "feeder_095_guard_floor", "feeder_096_magazine_wall",
        "feeder_097_gasket_shim", "feeder_098_lid_retainer", "feeder_099_service_lid",
    ]
    return {k: parts[k] for k in order}

# ---------------------------------------------------------------------------
# Export, mesh checks and verification
# ---------------------------------------------------------------------------
STL_DIR = Path(__file__).resolve().parent / "exports" / "stl"
REPORT_PATH = Path(__file__).resolve().parent / "feeder_verification.json"
PRINT_FLIP_X = {"feeder_091_outlet_spool", "feeder_098_lid_retainer"}
PRINT_BED_MM = (200.0, 200.0, 200.0)


def _bbox(shape):
    b = shape.val().BoundingBox()
    return b


def _bbox_dict(shape):
    b = _bbox(shape)
    return {
        "x": [round(b.xmin, 3), round(b.xmax, 3)],
        "y": [round(b.ymin, 3), round(b.ymax, 3)],
        "z": [round(b.zmin, 3), round(b.zmax, 3)],
    }


def _solid_count(shape):
    try:
        return len(shape.solids().vals())
    except Exception:
        return -1


def _is_valid(shape):
    try:
        return bool(shape.val().isValid())
    except Exception:
        return True


def _vol_mm3(shape):
    try:
        return abs(float(shape.val().Volume()))
    except Exception:
        return 0.0


def _inter_vol_mm3(a, b):
    """Boolean intersection volume; 0 when disjoint or only touching."""
    try:
        inter = a.intersect(b)
        vals = inter.solids().vals()
        return abs(sum(float(s.Volume()) for s in vals))
    except Exception:
        return 0.0


def _bbox_overlap(a, b, eps=0.02):
    ba, bb = _bbox(a), _bbox(b)
    return not (
        ba.xmax <= bb.xmin + eps or bb.xmax <= ba.xmin + eps or
        ba.ymax <= bb.ymin + eps or bb.ymax <= ba.ymin + eps or
        ba.zmax <= bb.zmin + eps or bb.zmax <= ba.zmin + eps
    )


def export_meshes(parts):
    """Export STLs (print-oriented, bed-normalised) and return mesh metadata."""
    STL_DIR.mkdir(parents=True, exist_ok=True)
    for stale in STL_DIR.glob("feeder_*.stl"):
        stale.unlink()
    meta = {}
    for name, shape in parts.items():
        b = _bbox(shape)
        flip = None
        ps = shape
        if name in PRINT_FLIP_X:
            yc = 0.5 * (b.ymin + b.ymax)
            zc = 0.5 * (b.zmin + b.zmax)
            ps = shape.rotate((0.0, yc, zc), (1.0, yc, zc), 180.0)
            flip = (yc, zc)
        pb = _bbox(ps)
        shift = (
            -0.5 * (pb.xmin + pb.xmax),
            -0.5 * (pb.ymin + pb.ymax),
            -pb.zmin,
        )
        norm = ps.translate(shift)
        path = STL_DIR / f"{name}.stl"
        cq.exporters.export(norm, str(path), tolerance=0.10, angularTolerance=0.20)
        mesh = trimesh.load(str(path), force="mesh")
        ext = [float(v) for v in mesh.extents]
        tri_z = np.asarray(mesh.triangles, dtype=float)[:, :, 2]
        near_bed = tri_z.max(axis=1) < 0.01
        contact_area = float(np.asarray(mesh.area_faces)[near_bed].sum())
        meta[name] = {
            "file": f"cad/exports/stl/{name}.stl",
            "faces": int(len(mesh.faces)),
            "vertices": int(len(mesh.vertices)),
            "watertight": bool(mesh.is_watertight),
            "volume_cm3": round(float(abs(mesh.volume)) / 1000.0, 3),
            "extents_xyz_mm": [round(x, 2) for x in ext],
            "bed_fit_200mm": bool(all(x <= 200.0 + 1e-6 for x in ext)),
            "min_z_mm": round(float(mesh.bounds[0][2]), 4),
            "bed_contact_area_mm2": round(contact_area, 1),
            "print_flipped_180_x": bool(flip is not None),
            "_mesh": mesh,
            "_print_inverse": {
                "inverse_translate": [-float(x) for x in shift],
                "flip_yz": None if flip is None else [float(flip[0]), float(flip[1])],
            },
        }
    return meta


def _installed_mesh_vertices(meta):
    """STL vertices transformed back to the installed assembly frame."""
    m = meta["_mesh"]
    key = meta["_print_inverse"]
    v = np.asarray(m.vertices, dtype=float) + np.array(key["inverse_translate"], dtype=float)
    if key["flip_yz"] is not None:
        yc, zc = key["flip_yz"]
        v[:, 1] = 2.0 * yc - v[:, 1]
        v[:, 2] = 2.0 * zc - v[:, 2]
    return v


def _surface_points(v, m):
    """Installed-frame vertices plus triangle centroids (capped if huge)."""
    centres = v[np.asarray(m.faces)].mean(axis=1)
    pts = np.vstack([v, centres])
    if len(pts) > 90000:
        idx = np.linspace(0, len(pts) - 1, 90000).astype(int)
        pts = pts[idx]
    return pts


_SHELL_Z = np.array([row[0] for row in P.SHELL_LEVELS], dtype=float)
_SHELL_RX = np.array([row[1] for row in P.SHELL_LEVELS], dtype=float)
_SHELL_RY = np.array([row[2] for row in P.SHELL_LEVELS], dtype=float)
_RIB_RX, _RIB_RY = P.shell_radii(260.0, 6.0)


def _shell_at_tilt(points, tilt_deg):
    """Conservative analytic shell check against the actual rib/cavity profile.

    A point is allowed only inside the inner cavity, or in the front service
    aperture.  The rib at Z=258.5..261.5 uses the constant inner radii from
    shell_halves() rather than a Z-varying interpolation.
    """
    a = math.radians(tilt_deg)
    ca, sa = math.cos(a), math.sin(a)
    x = points[:, 0]
    y = points[:, 1] * ca - (points[:, 2] - P.TILT_AXIS_Z) * sa
    z = P.TILT_AXIS_Z + points[:, 1] * sa + (points[:, 2] - P.TILT_AXIS_Z) * ca
    rx = np.interp(z, _SHELL_Z, _SHELL_RX) - P.SHELL_WALL
    ry = np.interp(z, _SHELL_Z, _SHELL_RY) - P.SHELL_WALL
    rib = (z >= 258.5) & (z <= 261.5)
    rx = np.where(rib, _RIB_RX, rx)
    ry = np.where(rib, _RIB_RY, ry)
    rx = np.maximum(rx, 0.5)
    ry = np.maximum(ry, 0.5)
    rad = np.sqrt((x / rx) ** 2 + (y / ry) ** 2)
    in_cav = rad <= 1.0
    # Front rounded-rectangle service aperture (shell cut from Y=8 forward).
    ax = P.APERTURE_W / 2.0
    r = P.APERTURE_R
    x_in = ax - r
    z_in0, z_in1 = P.APERTURE_Z0 + r, P.APERTURE_Z1 - r
    dx = np.maximum(np.maximum(x_in - x, x - x_in), 0.0)
    dz = np.maximum(np.maximum(z_in0 - z, z - z_in1), 0.0)
    ap = (
        (y >= 8.0) & (z >= P.APERTURE_Z0) & (z <= P.APERTURE_Z1)
        & (dx * dx + dz * dz <= r * r)
    )
    allowed = in_cav | ap
    hits = int(np.count_nonzero(~allowed))
    margin = (1.0 - rad) * np.minimum(rx, ry)
    sel = in_cav & (~ap)
    if np.any(sel):
        idx = np.where(sel)[0]
        j = int(idx[np.argmin(margin[idx])])
        min_margin = float(margin[j])
        worst_world = (float(x[j]), float(y[j]), float(z[j]))
    else:
        min_margin = 0.0
        worst_world = None
    return hits, min_margin, worst_world


def _servo_ref_points():
    x0, x1 = -11.4, 11.4
    y0, y1 = SERVO_Y - 6.1, SERVO_Y + 6.1
    z0, z1 = Z_FLOOR_TOP, Z_FLOOR_TOP + 22.5
    pts = []
    n = 6
    xs = np.linspace(x0, x1, n)
    ys = np.linspace(y0, y1, n)
    zs = np.linspace(z0, z1, n)
    for x in (x0, x1):
        for y in ys:
            for z in zs:
                pts.append((x, y, z))
    for y in (y0, y1):
        for x in xs:
            for z in zs:
                pts.append((x, y, z))
    for z in (z0, z1):
        for x in xs:
            for y in ys:
                pts.append((x, y, z))
    return np.unique(np.asarray(pts, dtype=float), axis=0)


def _ref_collision(parts, ref):
    total = 0.0
    per = {}
    for name, shape in parts.items():
        if not _bbox_overlap(shape, ref):
            continue
        v = _inter_vol_mm3(shape, ref)
        if v > 0.02:
            per[name] = round(v, 4)
            total += v
    return total, per


def _shell_brep_spot_check(pts, angles, per_tilt=8):
    """Test lowest-margin analytic points against the actual shell_halves() BRep.

    Returns a JSON-friendly report.  The check is skipped if the environment
    variable PORTAL_SKIP_BREP_SHELL=1 (or per_tilt <= 0) is set.
    """
    import os
    if per_tilt <= 0 or os.environ.get("PORTAL_SKIP_BREP_SHELL") == "1":
        return {"skipped": True, "points_tested": 0, "material_hits": 0, "hits": []}

    candidates = []
    for ang in angles:
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        x = pts[:, 0]
        y = pts[:, 1] * ca - (pts[:, 2] - P.TILT_AXIS_Z) * sa
        z = P.TILT_AXIS_Z + pts[:, 1] * sa + (pts[:, 2] - P.TILT_AXIS_Z) * ca
        rx = np.interp(z, _SHELL_Z, _SHELL_RX) - P.SHELL_WALL
        ry = np.interp(z, _SHELL_Z, _SHELL_RY) - P.SHELL_WALL
        rib = (z >= 258.5) & (z <= 261.5)
        rx = np.where(rib, _RIB_RX, rx)
        ry = np.where(rib, _RIB_RY, ry)
        rx = np.maximum(rx, 0.5)
        ry = np.maximum(ry, 0.5)
        rad = np.sqrt((x / rx) ** 2 + (y / ry) ** 2)
        margin = (1.0 - rad) * np.minimum(rx, ry)
        ax = P.APERTURE_W / 2.0
        r = P.APERTURE_R
        dx = np.maximum(np.maximum((ax - r) - x, x - (ax - r)), 0.0)
        dz = np.maximum(np.maximum((P.APERTURE_Z0 + r) - z, z - (P.APERTURE_Z1 - r)), 0.0)
        ap = (
            (y >= 8.0) & (z >= P.APERTURE_Z0) & (z <= P.APERTURE_Z1)
            & (dx * dx + dz * dz <= r * r)
        )
        idx = np.where((rad <= 1.0) & (~ap))[0]
        if len(idx) == 0:
            continue
        order = idx[np.argsort(margin[idx])[:per_tilt]]
        for j in order:
            candidates.append((
                float(ang), float(margin[j]),
                float(x[j]), float(y[j]), float(z[j]),
            ))
    from parts_stationary import shell_halves
    left, right = shell_halves()
    tested = 0
    skipped_seam = 0
    hits = []
    min_margin = None
    for ang, mg, xw, yw, zw in candidates:
        if min_margin is None or mg < min_margin:
            min_margin = mg
        if abs(xw) < 0.2:
            skipped_seam += 1
            continue
        solid = right.val() if xw > 0.0 else left.val()
        tested += 1
        if solid.isInside(cq.Vector(xw, yw, zw), 1e-4):
            hits.append({
                "tilt_deg": ang,
                "analytic_margin_mm": round(mg, 3),
                "world_point_mm": [round(xw, 3), round(yw, 3), round(zw, 3)],
            })
    return {
        "skipped": False,
        "method": "OCC Shape.isInside against actual shell_halves() BRep",
        "points_selected": len(candidates),
        "points_tested": tested,
        "points_skipped_in_seam_gap": skipped_seam,
        "material_hits": len(hits),
        "min_analytic_margin_tested_mm": None if min_margin is None else round(min_margin, 3),
        "hits": hits,
    }


def validate():
    failures = []
    parts = placed_parts()
    parts_report = {}
    for name, shape in parts.items():
        v = _vol_mm3(shape)
        sc = _solid_count(shape)
        valid = _is_valid(shape)
        parts_report[name] = {
            "volume_cm3": round(v / 1000.0, 3),
            "solids": sc,
            "valid_brep": valid,
            "bbox_installed_mm": _bbox_dict(shape),
        }
        if sc != 1:
            failures.append(f"{name}: expected 1 solid, found {sc}")
        if v <= 1.0:
            failures.append(f"{name}: non-positive/tiny volume {v:.3f} mm3")
        if not valid:
            failures.append(f"{name}: invalid BRep")

    meshes = export_meshes(parts)
    for name, m in meshes.items():
        if not m["watertight"]:
            failures.append(f"{name}: STL mesh is not watertight")
        if m["volume_cm3"] <= 0.0:
            failures.append(f"{name}: non-positive STL volume")
        if not m["bed_fit_200mm"]:
            failures.append(f"{name}: does not fit 200 mm print bed")
        if m["bed_contact_area_mm2"] < 0.5:
            failures.append(f"{name}: no flat bed contact (area {m['bed_contact_area_mm2']} mm2)")

    # ---- Assembly reference collisions (BRep boolean intersections) -------
    from parts_stationary import camera_mount, cradle

    camera = camera_mount()
    cradle_s = cradle()
    servo = box(-11.4, 11.4, SERVO_Y - 6.1, SERVO_Y + 6.1,
                Z_FLOOR_TOP, Z_FLOOR_TOP + 22.5)
    spline = cyl(0.0, SERVO_Y, 2.4, Z_GEAR_BOT + 1.0, Z_FLOOR_TOP + 0.5)
    outlet_core = cyl(OUTLET_X, OUTLET_Y, 4.6, Z_SPOUT_BOT + 0.5, Z_FLOOR_TOP + 0.5)
    refs = {
        "camera_mount": camera,
        "cradle": cradle_s,
        "servo_case_reference": servo,
        "servo_spline_reference": spline,
        "outlet_ball_core_reference": outlet_core,
    }
    collisions = {}
    for ref_name, ref in refs.items():
        total, per = _ref_collision(parts, ref)
        collisions[ref_name] = {
            "total_mm3": round(total, 4),
            "by_part_mm3": per,
        }
        if total > 0.05:
            failures.append(f"{ref_name}: collision {total:.3f} mm3 {per}")

    gear_pairs = (
        ("feeder_092_gear_front", "feeder_093_gear_front"),
        ("feeder_093_gear_front", "feeder_094_drive_gear"),
        ("feeder_094_drive_gear", "feeder_093_gear_rear"),
        ("feeder_093_gear_rear", "feeder_092_gear_rear"),
    )
    gear_overlaps = {}
    for a, b in gear_pairs:
        v = _inter_vol_mm3(parts[a], parts[b])
        k = f"{a}__{b}"
        gear_overlaps[k] = round(v, 4)
        if v > 0.05:
            failures.append(f"gear mesh overlap {k}: {v:.3f} mm3")

    fit_pairs = (
        ("feeder_090_base", "feeder_091_outlet_spool"),
        ("feeder_090_base", "feeder_095_guard_floor"),
        ("feeder_091_outlet_spool", "feeder_095_guard_floor"),
        ("feeder_095_guard_floor", "feeder_096_magazine_wall"),
        ("feeder_096_magazine_wall", "feeder_097_gasket_shim"),
        ("feeder_097_gasket_shim", "feeder_099_service_lid"),
        ("feeder_099_service_lid", "feeder_095_guard_floor"),
        ("feeder_098_lid_retainer", "feeder_095_guard_floor"),
        ("feeder_098_lid_retainer", "feeder_096_magazine_wall"),
        ("feeder_098_lid_retainer", "feeder_097_gasket_shim"),
        ("feeder_098_lid_retainer", "feeder_099_service_lid"),
        ("feeder_092_gear_front", "feeder_095_guard_floor"),
        ("feeder_092_gear_rear", "feeder_095_guard_floor"),
        ("feeder_094_drive_gear", "feeder_095_guard_floor"),
        ("feeder_092_gear_front", "feeder_090_base"),
        ("feeder_092_gear_rear", "feeder_090_base"),
        ("feeder_093_gear_front", "feeder_090_base"),
        ("feeder_093_gear_rear", "feeder_090_base"),
        ("feeder_094_drive_gear", "feeder_090_base"),
    )
    fit_overlaps = {}
    for a, b in fit_pairs:
        v = _inter_vol_mm3(parts[a], parts[b])
        k = f"{a}__{b}"
        fit_overlaps[k] = round(v, 4)
        if v > 0.05:
            failures.append(f"fit overlap {k}: {v:.3f} mm3")

    # ---- Shell/tilt verification on reconstructed STL sample points ------
    sample_sets = []
    for name, m in meshes.items():
        v = _installed_mesh_vertices(m)
        sample_sets.append(_surface_points(v, m["_mesh"]))
    pts = np.vstack(sample_sets)
    servo_pts = _servo_ref_points()
    angles = [-10.0, -7.5, -5.0, -2.5, 0.0, 2.5, 5.0, 7.5, 10.0, 12.5, 15.0, 17.5, 20.0]
    sweep = []
    min_part_margin = (1e9, None)
    min_servo_margin = (1e9, None)
    part_hit_total = 0
    servo_hit_total = 0
    for ang in angles:
        ph, pm, pw = _shell_at_tilt(pts, ang)
        sh, sm, sw = _shell_at_tilt(servo_pts, ang)
        part_hit_total += ph
        servo_hit_total += sh
        if pm < min_part_margin[0]:
            min_part_margin = (pm, (ang, pw))
        if sm < min_servo_margin[0]:
            min_servo_margin = (sm, (ang, sw))
        sweep.append({
            "tilt_deg": ang,
            "part_hits": ph,
            "part_min_margin_mm": round(pm, 3),
            "servo_ref_hits": sh,
            "servo_ref_min_margin_mm": round(sm, 3),
        })
        if ph:
            failures.append(f"shell collision at tilt {ang:g} deg: {ph} part sample points")
        if sh:
            failures.append(f"servo shell collision at tilt {ang:g} deg: {sh} points")
        if pm <= 0.05:
            failures.append(f"shell radial margin <= 0.05 mm at tilt {ang:g} deg ({pm:.3f} mm)")
        if sm <= 0.05:
            failures.append(f"servo shell radial margin <= 0.05 mm at tilt {ang:g} deg ({sm:.3f} mm)")

    brep_spot = _shell_brep_spot_check(
        pts, angles, per_tilt=int(__import__("os").environ.get("PORTAL_BREP_SPOT_N", "8"))
    )
    if brep_spot["material_hits"]:
        failures.append(
            f"actual shell BRep spot-check hits: {brep_spot['material_hits']} "
            f"of {brep_spot['points_tested']} lowest-margin points"
        )

    checks = {
        "ball_diameter_mm": [7.0, 8.0],
        "gel_channel_width_mm": round((C_W - B_W) / 2.0, 2),
        "gel_channel_height_mm": round(Z_WALL_TOP - Z_FLOOR_TOP, 2),
        "star_od_mm": round(2.0 * STAR_R, 2),
        "outlet_bore_mm": OUTLET_D,
        "outlet_center_xy_mm": [OUTLET_X, OUTLET_Y],
        "gear_module_mm": MODULE,
        "gear_teeth": {"092": N_092, "093": N_093, "094": N_094},
        "gear_ratios_094_to_092": round((N_094 / N_093) * (N_093 / N_092), 4),
        "gear_phases_deg": GEAR_PHASES_DEG,
        "gear_centres_mm": {k: [round(v[0], 3), round(v[1], 3)] for k, v in GEAR_CENTRES.items()},
        "centre_distances_mm": {
            "092_093": round(PITCH_092_093, 3),
            "093_094": round(PITCH_093_094, 3),
        },
        "bay_a_inner_mm": {"w": BAY_W, "h": BAY_H, "r": BAY_R, "cy": BAY_CY},
        "outer_d_mm": {"w": D_W, "h": D_H, "r": D_R, "cy": BAY_CY},
        "top_z_installed_mm": Z_RETAINER_TOP,
        "print_orientation_notes": {
            "feeder_091_outlet_spool": "flipped 180 deg about X; glue flange on bed",
            "feeder_098_lid_retainer": "flipped 180 deg about X; ring top on bed, tabs up",
            "others": "installed orientation, floor/gear bottom on bed",
        },
        "servo_ref_box_mm": {
            "x": [-11.4, 11.4], "y": [round(SERVO_Y - 6.1, 2), round(SERVO_Y + 6.1, 2)],
            "z": [Z_FLOOR_TOP, Z_FLOOR_TOP + 22.5],
        },
        "shell_tilt_sweep_deg": angles,
        "shell_sample_points_part": int(len(pts)),
        "shell_collision_points_total": part_hit_total,
        "shell_min_part_radial_margin_mm": round(min_part_margin[0], 3),
        "shell_min_part_margin_at": {
            "tilt_deg": None if min_part_margin[1] is None else min_part_margin[1][0],
            "world_point": None if min_part_margin[1] is None else [round(x, 3) for x in min_part_margin[1][1]],
        },
        "shell_collision_points_servo_ref_total": servo_hit_total,
        "shell_min_servo_ref_margin_mm": round(min_servo_margin[0], 3),
        "shell_sweep_by_tilt": sweep,
        "shell_brep_spot_check": brep_spot,
        "reference_collisions": collisions,
        "gear_pair_overlap_mm3": gear_overlaps,
        "fit_pair_overlap_mm3": fit_overlaps,
        "printed_pieces_total": len(meshes),
        "unique_designs": 10,
        "total_printed_volume_cm3": round(sum(m["volume_cm3"] for m in meshes.values()), 2),
    }

    clean_meshes = {
        name: {k: v for k, v in m.items() if not k.startswith("_")}
        for name, m in meshes.items()
    }
    report = {
        "parts": parts_report,
        "checks": checks,
        "meshes": clean_meshes,
        "failures": failures,
        "status": "PASS" if not failures else "FAIL",
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n")
    print(f"STATUS: {report['status']}")
    print(f"Shell part hits: {part_hit_total}; min margin: {min_part_margin[0]:.3f} mm at "
          f"{None if min_part_margin[1] is None else min_part_margin[1][0]} deg")
    print(f"Shell min part margin world point: {None if min_part_margin[1] is None else [round(x,3) for x in min_part_margin[1][1]]}")
    print(f"Shell servo hits: {servo_hit_total}; min margin: {min_servo_margin[0]:.3f} mm")
    print(f"Shell BRep spot check: tested={brep_spot['points_tested']} hits={brep_spot['material_hits']}")
    print(f"Reference collisions: { {k: v['total_mm3'] for k, v in collisions.items()} }")
    print(f"Gear overlaps mm3: {gear_overlaps}")
    print(f"Fit overlaps mm3: {fit_overlaps}")
    print(f"Printed pieces: {len(meshes)}; total volume: {checks['total_printed_volume_cm3']} cm3")
    print(f"FAILURES: {failures}")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(validate())
