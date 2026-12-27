#!/usr/bin/env python3
"""Export OVIS-1 STL/STEP artifacts, run CAD checks and write reports.

Run from the repository root:

    PYTHONPATH=cad python3 cad/build.py [--skip-checks] [--skip-step]

The full checks take several minutes on the phone-class build host.  Results
are written to cad/verification.json and docs/MASS_REPORT.md.

Scope honesty: every result in verification.json is CAD/source verification.
No STL has been printed, no servo measured and no firmware compiled/flashed.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAD = ROOT / "cad"
if str(CAD) not in sys.path:
    sys.path.insert(0, str(CAD))

import cadquery as cq  # noqa: E402
import trimesh  # noqa: E402

import assembly as A  # noqa: E402
import checks  # noqa: E402
import params as P  # noqa: E402
import refs as R  # noqa: E402
from util import bbox  # noqa: E402

STL_DIR = CAD / "exports" / "stl"
STEP_DIR = CAD / "exports" / "step"
STEP_PARTS_DIR = STEP_DIR / "parts"
VERIFICATION = CAD / "verification.json"
MASS_REPORT = ROOT / "docs" / "MASS_REPORT.md"


def export_stl(parts):
    STL_DIR.mkdir(parents=True, exist_ok=True)
    report = {}
    for name, part in parts.items():
        sh = part.shape
        bb = bbox(sh)
        norm = sh.translate((-(bb[0] + bb[1]) / 2.0, -(bb[2] + bb[3]) / 2.0, -bb[4]))
        path = STL_DIR / f"{name}.stl"
        cq.exporters.export(norm, str(path), tolerance=0.15, angularTolerance=0.25)
        tm = trimesh.load(str(path), force="mesh")
        report[name] = {
            "file": str(path.relative_to(ROOT)),
            "size_bytes": path.stat().st_size,
            "watertight": bool(tm.is_watertight),
            "winding_consistent": bool(tm.is_winding_consistent),
            "is_volume": bool(tm.is_volume),
            "faces": int(len(tm.faces)),
            "vertices": int(len(tm.vertices)),
            "mesh_volume_cm3": round(float(abs(tm.volume)) / 1000.0, 2),
            "bbox_sorted_mm": [round(float(x), 2) for x in sorted(tm.extents)],
            "fits_bed_220x220x250": bool(all(float(d) <= b + 1e-4 for d, b in zip(sorted(tm.extents), sorted(P.PRINTER_BED)))),
        }
        print(f"STL {name}: {report[name]['size_bytes']//1024} KiB, "
              f"watertight={report[name]['watertight']}, "
              f"winding={report[name]['winding_consistent']}", flush=True)
    return report


def _compound(shapes):
    return cq.Workplane("XY").add(cq.Compound.makeCompound([s.val() for s in shapes]))


def export_step_assembly(path: Path, parts, refs, label):
    shutil_bak = None
    shapes = [p.shape for p in parts] + [r.shape for r in refs]
    comp = _compound(shapes)
    cq.exporters.export(comp, str(path))
    size = path.stat().st_size
    print(f"STEP {label}: {size // (1024*1024)} MiB -> {path.relative_to(ROOT)}", flush=True)
    return {"file": str(path.relative_to(ROOT)), "size_bytes": size,
            "printed_parts": len(parts), "references": len(refs), "label": label}


def export_part_steps(parts):
    STEP_PARTS_DIR.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, part in parts.items():
        path = STEP_PARTS_DIR / f"{name}.step"
        cq.exporters.export(part.shape, str(path))
        out[name] = {"file": str(path.relative_to(ROOT)), "size_bytes": path.stat().st_size}
    print(f"STEP parts: {len(out)} files", flush=True)
    return out


def export_step_all():
    STEP_DIR.mkdir(parents=True, exist_ok=True)
    out = {}
    out["parts"] = export_part_steps(A.all_printable_parts())
    stat_parts = A.placed_stationary_parts(False)
    walk_parts = A.placed_walking_parts(False)
    rig_parts = A.placed_rig_parts()
    out["stationary"] = export_step_assembly(
        STEP_DIR / "ovis1_stationary_assembly.step", stat_parts, R.stationary_refs(),
        "stationary baseline assembly (printed parts + reference envelopes)")
    out["walking"] = export_step_assembly(
        STEP_DIR / "ovis1_walking_assembly.step", walk_parts, R.walking_refs(),
        "Phase-2 walking assembly stowed (printed parts + reference envelopes)")
    out["rig"] = export_step_assembly(
        STEP_DIR / "ovis1_walk_test_rig.step", rig_parts, R.rig_refs(),
        "rough 4-servo walking rig with 1.3 kg dummy on elevated tray")
    # Convenience copy: ovis1_assembly.step = stationary baseline assembly.
    target = STEP_DIR / "ovis1_assembly.step"
    shutil.copyfile(STEP_DIR / "ovis1_stationary_assembly.step", target)
    out["combined_stationary_copy"] = {"file": str(target.relative_to(ROOT)),
                                       "size_bytes": target.stat().st_size,
                                       "note": "copy of ovis1_stationary_assembly.step (baseline first)"}
    return out


def summarize(res, stl_report, step_report):
    checks_failures = []
    parts = res["parts"]
    for name, p in parts.items():
        if not p["valid_brep"]:
            checks_failures.append(f"part {name}: invalid BRep")
        if p["solids"] != 1:
            checks_failures.append(f"part {name}: {p['solids']} solids")
        if not p["fits_bed_220x220x250"]:
            checks_failures.append(f"part {name}: does not fit bed")
    for name, s in stl_report.items():
        if not s["watertight"]:
            checks_failures.append(f"STL {name}: not watertight")
        if not s["winding_consistent"]:
            checks_failures.append(f"STL {name}: winding inconsistent")
        if not s["fits_bed_220x220x250"]:
            checks_failures.append(f"STL {name}: does not fit bed")

    def walk(node, path):
        if isinstance(node, dict):
            if node.get("failures"):
                checks_failures.append(f"{path}: {len(node['failures'])} clearance failure(s)")
            for k, v in node.items():
                if k != "failures":
                    walk(v, f"{path}/{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")

    walk(res["sweeps"], "sweeps")
    walk(res.get("static_clearance", {}), "static_clearance")

    g = res["geometry"]
    m = res["masses_com"]
    rc = res["reference_counts"]
    targets = {
        "height_300_plus_minus_10": bool(abs(g["stationary_height_mm"] - 300.0) <= 10.0),
        "walking_stowed_height_300_plus_minus_10": bool(abs(g["walking_stowed_height_mm"] - 300.0) <= 10.0),
        "walking_lifted_height_~310": bool(abs(g["walking_lifted_height_mm"] - 310.0) <= 0.5),
        "wing_open_width_210_plus_minus_1": bool(abs(g["wing_open_width_mm"] - 210.0) <= 1.0),
        "ballast_mass_~200g": bool(abs(g["ballast_mass_steel_g"] - 200.0) <= 5.0),
        "feet_centres_circle_220": bool(abs(g["feet_centres_circle_d_mm"] - 220.0) <= 0.1),
        "stationary_servos_5": bool(rc["stationary_servos_total"] == 5),
        "walking_servos_9_with_7_mg996r_2_sg90": bool(
            rc["walking_servos_total"] == 9 and rc["walking_mg996r"] == 7 and rc["walking_sg90"] == 2),
        "stationary_printed_mass_under_600g": bool(m["stationary"]["printed_mass_g"] < 600.0),
        "walking_printed_mass_under_600g": bool(m["walking"]["printed_mass_g"] < 600.0),
        "stationary_com_inside_support_triangle": bool(m["stationary"]["com_inside_support_triangle"]),
        "walking_com_inside_support_triangle": bool(m["walking"]["com_inside_support_triangle"]),
        "walking_com_inside_disc_support": bool(m["walking"]["com_inside_disc_support_r45_margin_mm"] > 0),
        "cradle_com_within_15mm_of_tilt_axis": bool(m["tilt_cradle_group"]["within_15mm_target"]),
        "guide_rods_engaged_stowed_and_extended": bool(
            g["guide_rod_engagement_stowed_mm"] > 0 and g["guide_rod_engagement_extended_mm"] > 0),
        "disc_extended_world_min_z_zero": bool(abs(g["disc_extended_world_min_z_mm"]) <= 0.2),
        "launcher_twin_flywheels_pinch_foam_dart": bool(
            res["sweeps"]["launcher"]["gap_compresses_foam_dart"]
            and res["sweeps"]["launcher"]["wheels_inside_aperture_width"]
            and res["sweeps"]["launcher"]["wheels_inside_aperture_height"]
            and res["sweeps"]["launcher"]["firing_axis_on_tilt_axis"]),
        "launcher_twin_motors_and_flywheels_present": bool(
            rc["stationary_launcher_motors"] == 2 and rc["walking_launcher_motors"] == 2
            and rc["stationary_flywheels"] == 2 and rc["walking_flywheels"] == 2),
    }
    for k, v in targets.items():
        if not v:
            checks_failures.append(f"target not met: {k}")

    status = "PASS_CAD_SOURCE_VERIFIED" if not checks_failures else "FAIL_CAD_CHECKS"
    summary = {
        "status": status,
        "cad_source_checks_passed": not checks_failures,
        "failures": checks_failures,
        "targets": targets,
        "not_verified": [
            "No STL has been printed; dimensional fit, warping and layer strength are unverified",
            "No servo, brushless/brushed motor, flywheel, foam dart, bearing, shaft, magnet, switch, fuse, relay, motor driver, PCA9685 or ESP32 hardware was measured or powered",
            "Firmware was not compiled or flashed here (PlatformIO/toolchain unavailable)",
            "Stationary bench, dart feed/pusher linkage, flywheel spin-up/launch, finger guard, E-stop/ARM hardware cut, motor/servo current/thermal/sag and walking speed/turn/1.3 kg rig tests are unrun",
            "External inline fuse/E-stop/relay/adapters/motor-power packaging is not modelled inside the base; dual flywheel motor supply/fuse/relay contact rating is unverified",
            "Camera lens sits behind the narrow eye slit; FOV/vignette and cable routing through the pan/tilt joints need bench validation",
        ],
        "artifacts": {
            "stl_dir": str(STL_DIR.relative_to(ROOT)),
            "step_dir": str(STEP_DIR.relative_to(ROOT)),
            "stl_files": len(stl_report),
            "step_parts_dir": str(STEP_PARTS_DIR.relative_to(ROOT)),
            "step_parts_files": len(step_report.get("parts", {})),
            "step_assembly_labels": [k for k in step_report if k != "parts"],
            "export_symlink": "cad/export -> exports",
            "checks_verification": str(VERIFICATION.relative_to(ROOT)),
            "mass_report": str(MASS_REPORT.relative_to(ROOT)),
        },
        "notes": [
            "Print masses are planning estimates (volume x material density x print factor), not slicer results.",
            "All clearance/sweep results are CAD boolean checks; tolerance fits rely on the printed fit coupon.",
            "Walking targets 2-3 cm/s, ~20 deg/step and 1-1.5 s cycle remain unmeasured physical goals.",
        ],
    }
    return summary


def write_mass_report(res, summary):
    g = res["geometry"]
    m = res["masses_com"]
    parts = res["parts"]
    rc = res["reference_counts"]
    lines = []
    lines.append("# OVIS-1 mass, balance and CAD verification report\n")
    lines.append("> **Scope:** generated from `cad/checks.py` / `cad/build.py` using CAD volumes and planning "
                 "factors. **No printed part, servo, bearing or power measurement has been made on physical hardware.** "
                 "Print factors are planning assumptions (shell/display 0.32; structural 0.48; TPU pads 0.90), "
                 "not slicer-generated masses. Weigh every printed part and all purchased hardware before bench/walking tests.\n")
    lines.append(f"**CAD/source status:** `{summary['status']}` — "
                 f"`{len(summary['failures'])}` CAD check failures.\n")
    lines.append("## Geometry summary\n")
    lines.append(f"- Stationary overall bbox: `{g['stationary_bbox_mm']}` mm; height `{g['stationary_height_mm']}` mm "
                 f"(target 300 ± 10 mm).")
    lines.append(f"- Foot centres: Ø`{g['feet_centres_circle_d_mm']}` mm at angles `{g['foot_angles_deg']}`; "
                 f"foot pads extend beyond the centre circle (rear tip at y={g['stationary_bbox_mm'][2]} mm).")
    lines.append(f"- Shell nominal `{g['shell_nominal_mm']}` mm (W×D×H); finished loft bbox `{g['shell_finished_bbox_mm']}` mm "
                 f"→ width `{g['shell_finished_width_mm']}` mm, depth `{g['shell_finished_depth_mm']}` mm "
                 f"(front service/eye aperture opens the front, so depth is less than nominal), height `{g['shell_finished_height_mm']}` mm.")
    lines.append(f"- Wings closed bbox `{g['wing_closed_bbox_mm']}` mm; open at `{g['wing_open_angle_deg']}`° gives "
                 f"width `{g['wing_open_width_mm']}` mm (target ≈210 mm).")
    lines.append(f"- Walking stowed height `{g['walking_stowed_height_mm']}` mm; lifted on belly disc height "
                 f"`{g['walking_lifted_height_mm']}` mm (target ≈310 mm = 300 + 10 mm body lift).")
    lines.append(f"- Belly disc: Ø`{g['disc_diameter_mm']}` mm hidden under Ø`{g['base_shadow_diameter_mm']}` mm base; "
                 f"stowed Z `{g['disc_stowed_z_mm']}`; extended Z relative body `{g['disc_extended_relative_z_mm']}`; "
                 f"world min Z when lifted `{g['disc_extended_world_min_z_mm']}` mm; feet lift to "
                 f"Z `{g['feet_world_min_z_when_lifted_mm']}` mm.")
    lines.append(f"- Guide rods: Ø6 mm × 104 mm, Z `{g['guide_rod_z_stowed_mm']}` stowed, "
                 f"`{g['guide_rod_z_extended_relative_mm']}` extended relative body; engagement in fixed bushings "
                 f"(Z `{g['bushing_z_mm']}`) = `{g['guide_rod_engagement_stowed_mm']}` mm stowed / "
                 f"`{g['guide_rod_engagement_extended_mm']}` mm extended.")
    b = g["ballast_plate_bbox_walking_mm"]
    tc = m["tilt_cradle_group"]
    lines.append(f"- Base steel ballast plate: Ø121 × 3.0 mm, CAD mass `{g['ballast_mass_steel_g']}` g "
                 f"(bbox `{b}` walking Z64–67); the 200 g requirement is in the **base drum**. "
                 f"The lighter twin-motor/flywheel launcher shifts cradle balance, so a captive ~25 g steel trim ballast "
                 f"(reference mass `{tc['trim_ballast_mass_used_g']}` g) is included in the rear cradle pocket to keep the tilt crank COM within 15 mm.")
    lines.append("")
    lines.append("## Printed parts (one STL per unique body; qty included in estimated mass)\n")
    lines.append("| STL | Material | Qty | Volume (cm³) | Est. mass (g) | Sorted dims (mm) | Bed 220×220×250 | Watertight (STL) |")
    lines.append("|---|---|---:|---:|---:|---|---|---|")
    for name, p in parts.items():
        st = res.get("stl", {}).get(name, {})
        lines.append(f"| `{name}` | {p['material']} | {p['qty']} | {p['volume_cm3']} | {p['estimated_mass_g']} | "
                     f"{p['dims_sorted_mm']} | {'yes' if p['fits_bed_220x220x250'] else 'NO'} | "
                     f"{'yes' if st.get('watertight') else 'see json'} |")
    lines.append("")
    lines.append("Note: `foot_pad_stationary_optional` is an optional TPU pad STL; the stationary leg already includes an "
                 "integrated printed foot so the optional pad is not placed in the stationary assembly floor plane. "
                 "Walking pads are separate TPU parts placed under the walking leg feet (leg foot bottom Z2, pad Z0–2). "
                 "`walk_test_rig`, `dummy_weight_tray`, `disc_crank`, `disc_link` and `leash_pendant` are Phase-2/rig parts "
                 "and are not part of the stationary baseline robot.\n")
    lines.append("## Robot mass and static balance (CAD estimate)\n")
    lines.append("| Configuration | Printed total (g) | Reference/hardware (g) | Total (g) | COM XYZ (mm) | "
                 "Support-triangle margin (mm) | Disc-support margin (mm) |")
    lines.append("|---|---:|---:|---:|---|---:|---:|")
    for key in ("stationary", "walking", "rough_rig"):
        d = m[key]
        lines.append(f"| {key.replace('_', ' ')} | {d['printed_mass_g']} | {d['reference_mass_g']} | "
                     f"{d['total_mass_g']} | `{d['com_mm']}` | {d['com_margin_inside_triangle_mm']} | "
                     f"{d['com_inside_disc_support_r45_margin_mm']} |")
    lines.append("")
    lines.append(f"- Support triangle inradius = `{m['stationary']['support_triangle_inradius_mm']}` mm. Positive margin = COM projected "
                 "inside the triangle of the three foot centres; walking-on-disc margin = 45 mm minus COM radial offset.")
    lines.append("- Stationary/walking masses include the 200 g-class base steel plate (actual CAD mass in geometry section), servos, "
                 "bearings, camera/LED, electronics board envelopes (including the dual flywheel motor driver), guide rods, "
                 "two **5 V brushed flywheel-motor envelopes**, two flywheel envelopes and the captive ~25 g cradle trim ballast. "
                 "They exclude external wall adapters, USB charger, relay/fuse/E-stop packaging and the 1.5 m leash (not carried by the robot).")
    lines.append("- Rough rig mass includes the three hip servos + disc servo, six 608ZZ bearings, guide rods, printed rig/tray/legs "
                 "and the 1.3 kg dummy block; it excludes the external supply/leash.\n")
    lines.append("### Material split (placed robot parts)\n")
    for key in ("stationary", "walking", "rough_rig"):
        lines.append(f"- **{key.replace('_', ' ')}**: " +
                     ", ".join(f"{mat} {grams:.1f} g" for mat, grams in m[key]["printed_mass_g_by_material"].items()))
    lines.append("")
    lines.append("### Tilt cradle group (cradle + launcher mount + feed servo + camera/LED refs + 2 motors + 2 flywheels + trim ballast)\n")
    tc = m["tilt_cradle_group"]
    lines.append(f"- Mass `{tc['mass_g']}` g; COM (Y,Z) = `{tc['com_yz_mm']}` mm; tilt axis at `{tc['tilt_axis_yz_mm']}` mm; "
                 f"distance `{tc['distance_from_tilt_axis_mm']}` mm (target ≤ 15 mm) → "
                 f"`{'within target' if tc['within_15mm_target'] else 'OUTSIDE target'}`; trim ballast used `{tc['trim_ballast_mass_used_g']}` g.")
    lines.append("- The 200 g base plate is intentionally not part of the cradle group; the former stock-blaster bookkeeping envelope has been "
                 "replaced by the lighter twin-motor/flywheel launcher and a captive steel trim ballast box in the rear pocket keeps the cradle-group COM "
                 "within 15 mm of the tilt axis. Weigh/balance the real assembly before any powered tilt or firing.\n")
    lines.append("## Launcher geometry summary (planning geometry only, not a firing test)\n")
    lines.append(f"- Assumed foam dart: Ø`{g['launcher_dart_diameter_mm']}` × `{g.get('launcher_dart_length_mm', 72.0)}` mm (standard foam-dart class only).")
    lines.append(f"- Two counter-rotating flywheel envelopes Ø26 × 9 mm at X=`{res['sweeps']['launcher']['flywheel_centres_x_mm']}` mm, "
                 f"axis Y=`{res['sweeps']['launcher']['flywheel_axis_y_mm']}` / Z=`{res['sweeps']['launcher']['flywheel_axis_z_mm']}` mm "
                 f"(firing axis on tilt axis), dry gap `{res['sweeps']['launcher']['flywheel_gap_mm']}` mm → "
                 f"`{res['sweeps']['launcher']['dart_compression_mm']}` mm planned foam compression.")
    lines.append(f"- Wheel outer width ±`{res['sweeps']['launcher']['wheel_outer_half_width_mm']}` mm vs aperture half-width "
                 f"`{res['sweeps']['launcher']['front_aperture_half_width_mm']}` mm; dart channel (X±6.35, Z±6.35) checked clear of printed parts "
                 f"and non-flywheel refs from Y0 to Y100. **RPM, nip force, feed timing and actual foam-dart launch remain UNRUN.**\n")
    lines.append("## Reference component masses used (bookkeeping values)\n")
    lines.append("| Reference | Category | Mass (g) | Note |")
    lines.append("|---|---|---:|---|")
    seen = set()
    for kind, refs in (("stationary", R.stationary_refs()), ("walking", R.walking_refs()), ("rig", R.rig_refs())):
        for r in refs:
            key = (r.name, r.mass_g)
            if key in seen:
                continue
            seen.add(key)
            lines.append(f"| `{r.name}` | {r.category} | {r.mass_g:.1f} | {r.note} |")
    lines.append("")
    lines.append("## Reference counts\n")
    lines.append(f"- Stationary: {rc['stationary_servos_total']} servos (3× MG996R pan/tilt/feed + 2× SG90 wings), "
                 f"{rc['stationary_launcher_motors']}× launcher motors, {rc['stationary_flywheels']}× flywheels; "
                 f"categories `{rc['stationary_refs']}`.")
    lines.append(f"- Walking: {rc['walking_servos_total']} servos = {rc['walking_mg996r']}× MG996R + "
                 f"{rc['walking_sg90']}× SG90; {rc['walking_launcher_motors']}× launcher motors, "
                 f"{rc['walking_flywheels']}× flywheels; categories `{rc['walking_refs']}`.")
    lines.append("")
    lines.append("## Checks included in `cad/verification.json`\n")
    lines.append("- BRep validity/single-solid/bed-fit for every printable STL; STL watertightness/winding/volume.")
    lines.append("- Static part-part, reference-part and reference-reference clearances for stationary, walking and rough rig.")
    lines.append("- Tilt sweep −10°/0°/+20° (cradle, launcher mount, camera mount, feed servo, camera/LED refs, 2 launcher motors, 2 flywheels, trim ballast) vs shell/yoke/turntable/base/apron/wings.")
    lines.append("- Launcher planning check: 11.6 mm dry wheel gap vs 12.7 mm foam dart, wheel envelope inside front aperture, firing axis on tilt axis, and central dart channel clear of printed parts/non-flywheel refs.")
    lines.append("- Static clearance checks include flywheel/motor/driver/feed-servo reference envelopes vs printed parts and each other.")
    lines.append("- Pan sweep ±80° of upper assembly vs base/legs/apron.")
    lines.append("- Wing closed/open vs shell, tilt servo and wing-servo refs; walking hip leg ±35° swing vs base/other legs/rods.")
    lines.append("- Belly-disc stowed/extended and crank/link kinematic collision checks; guide-rod engagement and lifted-height calculation.")
    lines.append("- Static COM/support-triangle and disc-support calculations; cradle tilt-axis COM; target checks.\n")
    lines.append("## Explicitly NOT verified by these CAD checks\n")
    for item in summary["not_verified"]:
        lines.append(f"- {item}")
    lines.append("")
    MASS_REPORT.write_text("\n".join(lines) + "\n")
    print(f"Wrote {MASS_REPORT.relative_to(ROOT)}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-checks", action="store_true",
                    help="reuse existing verification checks? (not implemented; rebuilds checks)")
    ap.add_argument("--skip-step", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    print("Exporting printable STLs...", flush=True)
    stl_report = export_stl(A.all_printable_parts())
    if args.skip_step:
        step_report = {}
    else:
        print("Exporting STEP assemblies...", flush=True)
        step_report = export_step_all()
    print("Running full CAD checks (several minutes)...", flush=True)
    res = checks.run_all(include_static=True)
    res["stl"] = stl_report
    res["step"] = step_report
    summary = summarize(res, stl_report, step_report)
    res["summary"] = summary
    VERIFICATION.write_text(json.dumps(res, indent=2, default=str) + "\n")
    print(f"Wrote {VERIFICATION.relative_to(ROOT)}", flush=True)
    write_mass_report(res, summary)
    print(f"STATUS {summary['status']} failures={len(summary['failures'])} runtime={round(time.time()-t0,1)}s")
    if summary["failures"]:
        for f in summary["failures"][:20]:
            print(" -", f)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
