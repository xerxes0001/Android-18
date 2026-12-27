"""Verification checks for OVIS-1 CAD/assembly (source/CAD verified only).

This module checks BRep validity, dimensions, clearances, sweeps, masses and
static stability from the CAD geometry.  It is NOT a substitute for physical
printing, fit-up or powered testing; see docs/OPEN_ISSUES.md.
"""
from __future__ import annotations

import itertools
import math
import time
from collections import defaultdict

import cadquery as cq

import params as P
import parts_stationary as S
import parts_walking as W
import assembly as A
import refs as R
from util import bbox, box


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------


def _bb(shape):
    b = bbox(shape)
    return b


def _bb_overlap(a, b, eps=1e-4):
    ba = _bb(a)
    bb = _bb(b)
    return not (
        ba[1] <= bb[0] + eps or bb[1] <= ba[0] + eps or
        ba[3] <= bb[2] + eps or bb[3] <= ba[2] + eps or
        ba[5] <= bb[4] + eps or bb[5] <= ba[4] + eps
    )


def inter_volume(a, b):
    """Boolean intersection volume (mm^3); returns (volume, bbox_or_None)."""
    if not _bb_overlap(a, b):
        return 0.0, None
    try:
        s = a.intersect(b)
        if s.val().isValid():
            v = s.val().Volume()
            if v > 1e-3:
                return v, [round(x, 3) for x in bbox(s)]
        return 0.0, None
    except Exception as exc:  # pragma: no cover - diagnostic path
        return -1.0, f"error: {exc}"


def max_pair_overlap(movers, fixed, pairs_out=None, ignore_self=False):
    """Return max overlap over mover x fixed pairs, plus failure list."""
    worst = 0.0
    failures = []
    count = 0
    for m_name, m_shape in movers:
        for f_name, f_shape in fixed:
            if ignore_self and m_name == f_name:
                continue
            count += 1
            v, bb = inter_volume(m_shape, f_shape)
            if v > 1e-3:
                failures.append({"a": m_name, "b": f_name, "volume_mm3": round(v, 3), "bbox": bb})
                worst = max(worst, v)
            elif v < 0:
                failures.append({"a": m_name, "b": f_name, "error": bb})
            if pairs_out is not None:
                pairs_out.append((m_name, f_name, v))
    return {"checked_pairs": count, "max_overlap_mm3": round(worst, 3),
            "failures": failures}


def part_center(shape):
    c = shape.val().Center()
    return c.x, c.y, c.z


# ---------------------------------------------------------------------------
# Part report
# ---------------------------------------------------------------------------


def part_report():
    out = {}
    parts = A.all_printable_parts()
    for name, part in parts.items():
        sh = part.shape
        val = sh.val()
        bb = bbox(sh)
        dims = sorted([bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4]])
        bed = sorted(P.PRINTER_BED)
        out[name] = {
            "valid_brep": bool(val.isValid()),
            "solids": len(sh.solids().vals()),
            "volume_mm3": round(val.Volume(), 1),
            "volume_cm3": round(val.Volume() / 1000.0, 2),
            "bbox": [round(x, 2) for x in bb],
            "dims_sorted_mm": [round(x, 2) for x in dims],
            "fits_bed_220x220x250": bool(all(d <= b + 1e-6 for d, b in zip(dims, bed))),
            "material": part.material,
            "qty": part.qty,
            "print_factor": part.factor,
            "estimated_mass_g": round(part.mass_g(), 1),
            "note": part.note,
        }
    return out


# ---------------------------------------------------------------------------
# Dimensions / geometry report
# ---------------------------------------------------------------------------


def geometry_report():
    stat = A.placed_stationary_parts(False)
    walk = A.placed_walking_parts(False)
    left, right = S.shell_halves()
    shell = left.union(right)
    shell_bb = bbox(shell)
    wing_r = A.group_map(stat)["wing_right"].shape
    wing_l = A.group_map(stat)["wing_left"].shape
    stat_bb = bbox(cq.Workplane("XY").add(cq.Compound.makeCompound([p.shape.val() for p in stat])))
    walk_bb = bbox(cq.Workplane("XY").add(cq.Compound.makeCompound([p.shape.val() for p in walk])))

    # Open wing width from actual placed/rotated printed wings.
    stat_open = A.placed_stationary_parts(True)
    wings_open = [p for p in stat_open if p.name in ("wing_left", "wing_right")]
    wn = cq.Workplane("XY").add(cq.Compound.makeCompound([p.shape.val() for p in wings_open]))
    open_bb = bbox(wn)
    open_width = open_bb[1] - open_bb[0]
    closed_bb = bbox(cq.Workplane("XY").add(cq.Compound.makeCompound([wing_l.val(), wing_r.val()])))

    # Disc extension kinematics / heights
    disc_stowed = W.belly_disc().translate((0, 0, P.DISC_Z_STOW_BOTTOM))
    disc_ext = W.belly_disc().translate((0, 0, P.DISC_Z_STOW_BOTTOM - P.DISC_STROKE_DOWN))
    disc_stowed_bb = bbox(disc_stowed)
    disc_ext_bb = bbox(disc_ext)
    rods_stowed = R.guide_rods_stowed()
    rod_z_stowed = bbox(rods_stowed[0].shape)[4:6]
    rod_z_ext = [rod_z_stowed[0] - P.DISC_STROKE_DOWN, rod_z_stowed[1] - P.DISC_STROKE_DOWN]
    bushing_z = [P.GUIDE_BUSHING_Z0, P.GUIDE_BUSHING_Z1]
    engaged_stowed = min(rod_z_stowed[1], bushing_z[1]) - max(rod_z_stowed[0], bushing_z[0])
    engaged_ext = min(rod_z_ext[1], bushing_z[1]) - max(rod_z_ext[0], bushing_z[0])
    lifted_height = walk_bb[5] + P.DISC_LIFT_PAST_FEET
    disc_world_min = disc_ext_bb[4] + P.DISC_LIFT_PAST_FEET
    feet_world_min_lifted = walk_bb[4] + P.DISC_LIFT_PAST_FEET

    return {
        "stationary_bbox_mm": [round(x, 2) for x in stat_bb],
        "stationary_height_mm": round(stat_bb[5] - stat_bb[4], 2),
        "walking_stowed_bbox_mm": [round(x, 2) for x in walk_bb],
        "walking_stowed_height_mm": round(walk_bb[5] - walk_bb[4], 2),
        "walking_lifted_height_mm": round(lifted_height, 2),
        "walking_lifted_height_target_mm": 310.0,
        "disc_stowed_z_mm": [round(x, 2) for x in disc_stowed_bb[4:6]],
        "disc_extended_relative_z_mm": [round(x, 2) for x in disc_ext_bb[4:6]],
        "disc_extended_world_min_z_mm": round(disc_world_min, 2),
        "feet_world_min_z_when_lifted_mm": round(feet_world_min_lifted, 2),
        "disc_stowed_floor_clearance_mm": round(disc_stowed_bb[4], 2),
        "disc_diameter_mm": P.DISC_OD,
        "base_shadow_diameter_mm": P.BASE_OD,
        "disc_hidden_in_base_shadow": P.DISC_OD < P.BASE_OD,
        "guide_rod_z_stowed_mm": [round(rod_z_stowed[0], 2), round(rod_z_stowed[1], 2)],
        "guide_rod_z_extended_relative_mm": [round(x, 2) for x in rod_z_ext],
        "bushing_z_mm": bushing_z,
        "guide_rod_engagement_stowed_mm": round(engaged_stowed, 2),
        "guide_rod_engagement_extended_mm": round(engaged_ext, 2),
        "shell_nominal_mm": [P.SHELL_W, P.SHELL_D, P.SHELL_H],
        "shell_levels_z_mm": [P.SHELL_Z0, P.SHELL_Z1],
        "shell_finished_bbox_mm": [round(x, 2) for x in shell_bb],
        "shell_finished_width_mm": round(shell_bb[1] - shell_bb[0], 2),
        "shell_finished_depth_mm": round(shell_bb[3] - shell_bb[2], 2),
        "shell_finished_height_mm": round(shell_bb[5] - shell_bb[4], 2),
        "shell_wall_mm": P.SHELL_WALL,
        "wing_open_angle_deg": P.WING_OPEN_DEG,
        "wing_open_width_mm": round(open_width, 2),
        "wing_open_width_target_mm": 210.0,
        "wing_closed_bbox_mm": [round(x, 2) for x in closed_bb],
        "feet_centres_radius_mm": P.FOOT_RADIUS,
        "feet_centres_circle_d_mm": 2 * P.FOOT_RADIUS,
        "foot_angles_deg": P.LEG_ANGLES_DEG,
        "ballast_mass_steel_g": round(R.ballast_plate_mass_g(), 2),
        "ballast_plate_bbox_walking_mm": [round(x, 2) for x in bbox(R.ballast_plate_walking().shape)],
        "launcher_flywheel_gap_mm": round(2.0 * P.FLYWHEEL_X - 2.0 * P.FLYWHEEL_R, 3),
        "launcher_dart_diameter_mm": P.DART_D,
        "launcher_dart_length_mm": P.DART_LENGTH,
        "launcher_dart_compression_mm": round(P.DART_D - (2.0 * P.FLYWHEEL_X - 2.0 * P.FLYWHEEL_R), 3),
    }


# ---------------------------------------------------------------------------
# Collision / clearance checks
# ---------------------------------------------------------------------------


def sweep_tilt_check():
    stat = A.group_map(A.placed_stationary_parts(False))
    left, right = S.shell_halves()
    movers_base = [
        ("cradle", stat["cradle"].shape),
        ("launcher_mount", stat["launcher_mount"].shape),
        ("camera_mount", stat["camera_mount"].shape),
        ("feed_mg996r", R.feed_servo().shape),
    ] + [(r.name, r.shape) for r in R.camera_refs()]
    movers_base += [(r.name, r.shape) for r in R.launcher_refs()]
    movers_base.append(("trim_ballast_steel", R.trim_ballast_ref().shape))
    fixed = [
        ("shell_left", left), ("shell_right", right),
        ("tilt_yoke", stat["tilt_yoke"].shape),
        ("turntable", stat["turntable"].shape),
        ("base_drum", stat["base_drum"].shape),
        ("base_drum_walk", W.base_drum_walk()),
        ("front_apron", stat["front_apron"].shape),
        ("wing_left_closed", stat["wing_left"].shape),
        ("wing_right_closed", stat["wing_right"].shape),
        ("wing_left_open", A.group_map(A.placed_stationary_parts(True))["wing_left"].shape),
        ("wing_right_open", A.group_map(A.placed_stationary_parts(True))["wing_right"].shape),
    ]
    results = {}
    for deg in (-10.0, 0.0, 20.0):
        movers = [(n, A.rotate_tilt(sh, deg)) for n, sh in movers_base]
        results[str(deg)] = max_pair_overlap(movers, fixed)
    return {"tilts_deg": [-10.0, 0.0, 20.0], "by_tilt": results}


def sweep_pan_check():
    stat = A.group_map(A.placed_stationary_parts(False))
    walk = A.group_map(A.placed_walking_parts(False))
    moving_names = ["turntable", "shell_left", "shell_right", "wing_left", "wing_right",
                    "tilt_yoke", "cradle", "launcher_mount", "camera_mount"]
    movers_base = [(n, stat[n].shape) for n in moving_names]
    fixed = [
        ("base_drum_stat", stat["base_drum"].shape),
        ("base_drum_walk", walk["base_drum_walk"].shape),
        ("front_apron", stat["front_apron"].shape),
    ]
    for n in ("leg_stationary_front_right", "leg_stationary_front_left", "leg_stationary_rear"):
        fixed.append((n, stat[n].shape))
    for n in ("walking_leg_front_right", "walking_leg_front_left", "walking_leg_rear"):
        fixed.append((n, walk[n].shape))
    results = {}
    for deg in (-P.PAN_LIMIT_DEG, 0.0, P.PAN_LIMIT_DEG):
        movers = [(n, A.rotate_pan(sh, deg)) for n, sh in movers_base]
        results[str(deg)] = max_pair_overlap(movers, fixed)
    return {"pan_deg": [-P.PAN_LIMIT_DEG, 0.0, P.PAN_LIMIT_DEG], "by_angle": results}


def wing_clearance_check():
    left, right = S.shell_halves()
    shell_parts = [("shell_left", left), ("shell_right", right)]
    tilt_ref = [("tilt_mg996r", R.tilt_servo().shape)]
    sg_refs = [(r.name, r.shape) for r in R.wing_servos()]
    results = {}
    for deg in (0.0, P.WING_OPEN_DEG):
        wl = S.place_wing("left", opened=deg > 0)
        wr = S.place_wing("right", opened=deg > 0)
        wings = [("wing_left", wl), ("wing_right", wr)]
        res = max_pair_overlap(wings, shell_parts)
        res2 = max_pair_overlap(wings, tilt_ref)
        res3 = max_pair_overlap(wings, sg_refs)
        comb = {"shell": res, "tilt_servo": res2, "wing_servos": res3}
        results[str(deg)] = comb
    return results


def static_clearance_checks():
    out = {}
    for kind, parts, refs in (
        ("stationary", A.placed_stationary_parts(False), R.stationary_refs()),
        ("walking", A.placed_walking_parts(False), R.walking_refs()),
        ("rough_rig", A.placed_rig_parts(), R.rig_refs()),
    ):
        pp = max_pair_overlap([(p.name, p.shape) for p in parts],
                              [(p.name, p.shape) for p in parts], ignore_self=True)
        # ignore duplicate unordered pairs: recompute count note
        # Use combinations directly instead for accurate pair list:
        failures = []
        worst = 0.0
        checked = 0
        for a, b in itertools.combinations(parts, 2):
            checked += 1
            v, bb = inter_volume(a.shape, b.shape)
            if v > 1e-3:
                failures.append({"a": a.name, "b": b.name, "volume_mm3": round(v, 3), "bbox": bb})
                worst = max(worst, v)
            elif v < 0:
                failures.append({"a": a.name, "b": b.name, "error": bb})
        pp = {"checked_pairs": checked, "max_overlap_mm3": round(worst, 3), "failures": failures}
        rp_fail = []
        rp_worst = 0.0
        rp_checked = 0
        for r in refs:
            for p in parts:
                rp_checked += 1
                v, bb = inter_volume(r.shape, p.shape)
                if v > 1e-3:
                    rp_fail.append({"a": r.name, "b": p.name, "volume_mm3": round(v, 3), "bbox": bb})
                    rp_worst = max(rp_worst, v)
                elif v < 0:
                    rp_fail.append({"a": r.name, "b": p.name, "error": bb})
        rr_fail = []
        rr_worst = 0.0
        rr_checked = 0
        for a, b in itertools.combinations(refs, 2):
            rr_checked += 1
            v, bb = inter_volume(a.shape, b.shape)
            if v > 1e-3:
                rr_fail.append({"a": a.name, "b": b.name, "volume_mm3": round(v, 3), "bbox": bb})
                rr_worst = max(rr_worst, v)
            elif v < 0:
                rr_fail.append({"a": a.name, "b": b.name, "error": bb})
        out[kind] = {
            "part_part": pp,
            "ref_part": {"checked_pairs": rp_checked, "max_overlap_mm3": round(rp_worst, 3), "failures": rp_fail},
            "ref_ref": {"checked_pairs": rr_checked, "max_overlap_mm3": round(rr_worst, 3), "failures": rr_fail},
        }
    return out


def walking_leg_swing_check():
    walk = A.placed_walking_parts(False)
    base = A.group_map(walk)["base_drum_walk"].shape
    disc = W.belly_disc().translate((0, 0, P.DISC_Z_STOW_BOTTOM))
    rods = [(r.name, r.shape) for r in R.guide_rods_stowed()]
    legs = {n: A.group_map(walk)[f"walking_leg_{n}"].shape for n in P.LEG_ANGLES_DEG}
    pads = {n: A.group_map(walk)[f"walking_foot_pad_{n}"].shape for n in P.LEG_ANGLES_DEG}
    failures = []
    checked = 0
    worst = 0.0
    for name in P.LEG_ANGLES_DEG:
        hx, hy = P.hip_xy(name)
        for deg in (-P.WALK_HIP_DEG, P.WALK_HIP_DEG):
            leg = legs[name].rotate((hx, hy, 0.0), (hx, hy, 1.0), deg)
            pad = pads[name].rotate((hx, hy, 0.0), (hx, hy, 1.0), deg)
            fixed = [("base_drum_walk", base), ("belly_disc", disc)] + rods
            fixed += [(f"leg_{n}", legs[n]) for n in legs if n != name]
            fixed += [(f"pad_{n}", pads[n]) for n in pads if n != name]
            for label, mover in ((f"leg_{name}", leg), (f"pad_{name}", pad)):
                res = max_pair_overlap([(label, mover)], fixed)
                checked += res["checked_pairs"]
                worst = max(worst, res["max_overlap_mm3"])
                failures.extend({"angle_deg": deg, **f} for f in res["failures"])
    return {"sweep_deg": [-P.WALK_HIP_DEG, P.WALK_HIP_DEG], "checked_pairs": checked,
            "max_overlap_mm3": round(worst, 3), "failures": failures}


def disc_stroke_check():
    walk = A.placed_walking_parts(False)
    parts = [(p.name, p.shape) for p in walk if p.name not in
             ("belly_disc", "disc_crank", "disc_link")]
    refs = [(r.name, r.shape) for r in R.walking_refs()
            if r.name not in ("guide_rod_0", "guide_rod_1")]
    # Extended disc + rods translated -18 relative to body.
    disc_ext = W.belly_disc().translate((0, 0, P.DISC_Z_STOW_BOTTOM - P.DISC_STROKE_DOWN))
    rods_ext = [(r.name, r.shape.translate((0, 0, -P.DISC_STROKE_DOWN))) for r in R.guide_rods_stowed()]
    crank_ext, link_ext = A.disc_drive_pose(P.DISC_STROKE_DOWN)
    movers = ([("belly_disc_ext", disc_ext), ("disc_crank_ext", crank_ext), ("disc_link_ext", link_ext)]
              + rods_ext)
    res_parts = max_pair_overlap(movers, parts)
    res_refs = max_pair_overlap(movers, refs)
    # Stowed drive collision (parts already checked by static, add explicit).
    crank0, link0 = A.disc_drive_pose(0.0)
    res0p = max_pair_overlap([("disc_crank_stowed", crank0), ("disc_link_stowed", link0)], parts)
    res0r = max_pair_overlap([("disc_crank_stowed", crank0), ("disc_link_stowed", link0)], refs)
    return {"extended_vs_parts": res_parts, "extended_vs_refs": res_refs,
            "stowed_drive_vs_parts": res0p, "stowed_drive_vs_refs": res0r}


def launcher_check():
    """Verify the twin counter-rotating flywheel geometry and dart path.

    This is a CAD/planning-geometry check only: it verifies that the dry wheel
    gap is slightly smaller than the assumed foam dart, the wheels sit inside
    the front service aperture, and the central dart path is free of printed
    parts and other reference envelopes (the flywheel compression itself is
    the one intentional overlap).  Flywheel RPM, nip force, motor current and
    actual dart launch are **UNRUN** physical tests.
    """
    gap = 2.0 * P.FLYWHEEL_X - 2.0 * P.FLYWHEEL_R
    compression = P.DART_D - gap
    wheel_outer_half_x = P.FLYWHEEL_X + P.FLYWHEEL_R
    aperture_half_x = P.APERTURE_W / 2.0
    wheel_z0 = P.FLYWHEEL_AXIS_Z - P.FLYWHEEL_R
    wheel_z1 = P.FLYWHEEL_AXIS_Z + P.FLYWHEEL_R
    dart_y0 = P.DART_GUIDE_Y0
    dart_y1 = 100.0
    channel = box(
        -P.DART_D / 2.0, P.DART_D / 2.0,
        dart_y0, dart_y1,
        P.FLYWHEEL_AXIS_Z - P.DART_D / 2.0,
        P.FLYWHEEL_AXIS_Z + P.DART_D / 2.0,
    )
    parts = [(p.name, p.shape) for p in A.placed_stationary_parts(False)]
    refs = [(r.name, r.shape) for r in R.stationary_refs() if r.category != "flywheel"]
    channel_parts = max_pair_overlap([("dart_channel", channel)], parts)
    channel_refs = max_pair_overlap([("dart_channel", channel)], refs)
    return {
        "dart_diameter_mm": P.DART_D,
        "dart_length_mm": P.DART_LENGTH,
        "flywheel_od_mm": P.FLYWHEEL_OD,
        "flywheel_width_mm": P.FLYWHEEL_WIDTH,
        "flywheel_gap_mm": round(gap, 3),
        "dart_compression_mm": round(compression, 3),
        "gap_compresses_foam_dart": bool(0.2 <= compression <= P.DART_D * 0.25),
        "flywheel_centres_x_mm": [-round(P.FLYWHEEL_X, 2), round(P.FLYWHEEL_X, 2)],
        "flywheel_axis_y_mm": P.FLYWHEEL_AXIS_Y,
        "flywheel_axis_z_mm": P.FLYWHEEL_AXIS_Z,
        "firing_axis_on_tilt_axis": bool(abs(P.FLYWHEEL_AXIS_Z - P.TILT_AXIS_Z) < 1e-6),
        "wheel_outer_half_width_mm": round(wheel_outer_half_x, 2),
        "front_aperture_half_width_mm": round(aperture_half_x, 2),
        "wheels_inside_aperture_width": bool(wheel_outer_half_x < aperture_half_x),
        "wheel_aperture_side_margin_mm": round(aperture_half_x - wheel_outer_half_x, 2),
        "wheel_z_span_mm": [round(wheel_z0, 2), round(wheel_z1, 2)],
        "aperture_z_span_mm": [P.APERTURE_Z0, P.APERTURE_Z1],
        "wheels_inside_aperture_height": bool(wheel_z0 > P.APERTURE_Z0 and wheel_z1 < P.APERTURE_Z1),
        "dart_channel_bbox_mm": [round(x, 2) for x in bbox(channel)],
        "dart_channel_vs_printed": channel_parts,
        "dart_channel_vs_refs_except_flywheels": channel_refs,
        "note": "Planning geometry only; wheel compression, guard/finger clearance and launch performance are UNRUN physical tests",
    }


# ---------------------------------------------------------------------------
# Mass, COM and static stability
# ---------------------------------------------------------------------------


def _points_support(vertices):
    # vertices CCW
    n = len(vertices)
    edges = []
    for i in range(n):
        x0, y0 = vertices[i]
        x1, y1 = vertices[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        edges.append((x0, y0, -dy / L, dx / L))  # inward normal for CCW
    return edges


def support_margin(com_xy, vertices):
    x, y = com_xy
    edges = _points_support(vertices)
    return min((x - x0) * nx + (y - y0) * ny for x0, y0, nx, ny in edges)


def mass_com(parts, refs):
    total = 0.0
    sx = sy = sz = 0.0
    rows = []
    for p in parts:
        m = p.mass_g()
        cx, cy, cz = part_center(p.shape)
        total += m
        sx += m * cx
        sy += m * cy
        sz += m * cz
        rows.append({"name": p.name, "kind": "printed", "mass_g": round(m, 2),
                     "center": [round(cx, 2), round(cy, 2), round(cz, 2)]})
    for r in refs:
        m = r.mass_g
        if abs(m) < 1e-9:
            continue
        cx, cy, cz = part_center(r.shape)
        total += m
        sx += m * cx
        sy += m * cy
        sz += m * cz
        rows.append({"name": r.name, "kind": "reference", "mass_g": round(m, 2),
                     "center": [round(cx, 2), round(cy, 2), round(cz, 2)]})
    if total <= 0:
        return {"mass_g": 0.0}
    return {"mass_g": total, "com_mm": [sx / total, sy / total, sz / total], "items": rows}


def mass_and_com_report():
    support_vertices = [P.foot_xy(n) for n in ("front_right", "front_left", "rear")]
    out = {}
    for kind, parts, refs in (
        ("stationary", A.placed_stationary_parts(False), R.stationary_refs()),
        ("walking", A.placed_walking_parts(False), R.walking_refs()),
        ("rough_rig", A.placed_rig_parts(), R.rig_refs()),
    ):
        mc = mass_com(parts, refs)
        printed = defaultdict(float)
        for p in parts:
            printed[p.material] += p.mass_g()
        com = mc["com_mm"]
        margin = support_margin((com[0], com[1]), support_vertices)
        out[kind] = {
            "printed_mass_g_by_material": {k: round(v, 2) for k, v in printed.items()},
            "printed_mass_g": round(sum(printed.values()), 2),
            "reference_mass_g": round(mc["mass_g"] - sum(printed.values()), 2),
            "total_mass_g": round(mc["mass_g"], 2),
            "com_mm": [round(x, 2) for x in com],
            "support_triangle_inradius_mm": round(P.SUPPORT_INRADIUS, 2),
            "com_inside_support_triangle": bool(margin > 0),
            "com_margin_inside_triangle_mm": round(margin, 2),
            "com_radial_from_axis_mm": round(math.hypot(com[0], com[1]), 2),
            "com_inside_disc_support_r45_margin_mm": round(P.DISC_R - math.hypot(com[0], com[1]), 2),
        }
        if kind == "stationary":
            out[kind]["items"] = mc["items"]
        else:
            out[kind]["items_count"] = len(mc["items"])

    # Cradle moving-group COM relative to tilt axis (Y=0, Z=205).
    stat = A.group_map(A.placed_stationary_parts(False))
    cradle_items = [
        ("cradle", stat["cradle"].shape, stat["cradle"].mass_g()),
        ("launcher_mount", stat["launcher_mount"].shape, stat["launcher_mount"].mass_g()),
        ("camera_mount", stat["camera_mount"].shape, stat["camera_mount"].mass_g()),
        ("feed_mg996r", R.feed_servo().shape, R.feed_servo().mass_g),
    ]
    for r in R.camera_refs():
        cradle_items.append((r.name, r.shape, r.mass_g))
    for r in R.launcher_refs():
        cradle_items.append((r.name, r.shape, r.mass_g))
    trim = R.trim_ballast_ref()
    cradle_items.append((trim.name, trim.shape, trim.mass_g))
    m_tot = sum(m for _, _, m in cradle_items)
    cy = sum(m * part_center(sh)[1] for _, sh, m in cradle_items) / m_tot
    cz = sum(m * part_center(sh)[2] for _, sh, m in cradle_items) / m_tot
    tilt_dist = math.hypot(cy, cz - P.TILT_AXIS_Z)
    out["tilt_cradle_group"] = {
        "mass_g": round(m_tot, 2),
        "com_yz_mm": [round(cy, 2), round(cz, 2)],
        "tilt_axis_yz_mm": [0.0, P.TILT_AXIS_Z],
        "distance_from_tilt_axis_mm": round(tilt_dist, 2),
        "within_15mm_target": bool(tilt_dist <= 15.0),
        "trim_ballast_mass_used_g": round(trim.mass_g, 2),
        "note": "cradle+launcher_mount+feed servo+camera/LED refs+2 motors+2 flywheels+captive trim ballast",
    }
    return out


def ref_counts():
    def counts(refs):
        c = defaultdict(int)
        for r in refs:
            c[r.category] += 1
        return dict(c)
    return {
        "stationary_refs": counts(R.stationary_refs()),
        "walking_refs": counts(R.walking_refs()),
        "stationary_servos_total": sum(r.category == "servo" for r in R.stationary_refs()),
        "walking_servos_total": sum(r.category == "servo" for r in R.walking_refs()),
        "walking_mg996r": sum(r.category == "servo" and r.material == "MG996R" for r in R.walking_refs()),
        "walking_sg90": sum(r.category == "servo" and r.material == "SG90" for r in R.walking_refs()),
        "stationary_launcher_motors": sum(r.category == "launcher_motor" for r in R.stationary_refs()),
        "walking_launcher_motors": sum(r.category == "launcher_motor" for r in R.walking_refs()),
        "stationary_flywheels": sum(r.category == "flywheel" for r in R.stationary_refs()),
        "walking_flywheels": sum(r.category == "flywheel" for r in R.walking_refs()),
    }


def run_all(include_static=True):
    t0 = time.time()
    out = {
        "generated_by": "cad/checks.py",
        "scope": "CAD/source verification only; not physical printing, fit-up or powered testing",
        "parts": part_report(),
        "geometry": geometry_report(),
        "sweeps": {
            "tilt": sweep_tilt_check(),
            "pan": sweep_pan_check(),
            "wings": wing_clearance_check(),
            "walking_legs": walking_leg_swing_check(),
            "disc_stroke": disc_stroke_check(),
            "launcher": launcher_check(),
        },
        "masses_com": mass_and_com_report(),
        "reference_counts": ref_counts(),
    }
    if include_static:
        out["static_clearance"] = static_clearance_checks()
    out["runtime_s"] = round(time.time() - t0, 1)
    return out


if __name__ == "__main__":
    import json
    res = run_all()
    print(json.dumps({k: v for k, v in res.items() if k not in ("parts", "masses_com")}, indent=2, default=str)[:4000])
