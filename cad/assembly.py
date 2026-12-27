"""Placed OVIS-1 assemblies: stationary, walking and rough walking rig."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import math

import cadquery as cq

import params as P
import parts_stationary as S
import parts_walking as W
import refs as R


@dataclass
class Part:
    name: str
    shape: cq.Workplane
    material: str          # PLA+, PETG, TPU
    category: str          # shell, wing, structure, leg, walking, rig, accessory
    color: str             # hex colour for rendering
    factor: float          # planning print mass factor (not a slicer result)
    qty: int = 1
    print_only: bool = False
    note: str = ""

    def mass_g(self):
        dens = {"PLA+": P.PLA_PLUS_DENSITY, "PETG": P.PETG_DENSITY, "TPU": P.TPU_DENSITY}[self.material]
        vol_mm3 = self.shape.val().Volume()
        return vol_mm3 / 1000.0 * dens * self.factor * self.qty


COLORS = {
    "white": "#e8e7e1",
    "dark": "#22262d",
    "petg": "#3e4a55",
    "leg": "#343b44",
    "tpu": "#16181b",
    "accent": "#b8a24a",
    "orange": "#d65a31",
}



def disc_drive_pose(disc_down: float = 0.0):
    """Kinematic crank + link shapes for the belly-disc stroke.

    disc_down = 0 is the stowed pose (disc bottom Z8); disc_down = 18 is the
    extended pose relative to the body (disc bottom Z-10; the body lifts 10 mm
    in world coordinates so the disc rests on the floor).
    """
    cy, cz = 24.0, 49.15
    r, L = P.CRANK_RADIUS, P.DISC_LINK_LENGTH
    py, pz = 24.0, 25.0 - disc_down
    d = cz - pz
    a = (r * r - L * L + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, r * r - a * a))
    qy, qz = cy + h, cz - a
    theta = math.atan2(qy - cy, -(qz - cz))
    hubx = 19.5
    crank = (W.disc_crank()
             .rotate((0, 0, 0), (0, 1, 0), 90)
             .rotate((0, 0, 0), (1, 0, 0), math.degrees(theta))
             .translate((hubx, cy, cz)))
    my, mz = (qy + py) / 2.0, (qz + pz) / 2.0
    vy, vz = (py - qy) / L, (pz - qz) / L
    phi = math.atan2(vy, -vz)
    linkx = 23.6
    link = (W.disc_link()
            .rotate((0, 0, 0), (0, 1, 0), 90)
            .rotate((0, 0, 0), (1, 0, 0), math.degrees(phi))
            .translate((linkx, my, mz)))
    return crank, link

def _upper_parts(opened: bool = False):
    left, right = S.shell_halves()
    parts = [
        Part("shell_left", left, "PLA+", "shell", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL),
        Part("shell_right", right, "PLA+", "shell", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL),
        Part("wing_left", S.place_wing("left", opened), "PLA+", "wing", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL),
        Part("wing_right", S.place_wing("right", opened), "PLA+", "wing", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL),
        Part("turntable", S.turntable(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET),
        Part("tilt_yoke", S.tilt_yoke(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET),
        Part("cradle", S.cradle(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET),
        Part("launcher_mount", S.launcher_mount(), "PETG", "structure", COLORS["petg"], P.PRINT_MASS_FACTOR_BRACKET,
             note="bolted launcher bulkhead + twin motor bores + single-dart U-guide; print supports as needed"),
        Part("camera_mount", S.camera_mount(), "PLA+", "structure", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL),
        Part("front_apron", S.front_apron(), "PLA+", "shell", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL),
    ]
    return parts


@lru_cache(maxsize=4)
def placed_stationary_parts(opened: bool = False):
    parts = _upper_parts(opened)
    parts.append(Part("base_drum", S.base_drum(), "PETG", "structure", COLORS["petg"], P.PRINT_MASS_FACTOR_BRACKET))
    for name in ("front_right", "front_left", "rear"):
        parts.append(Part(f"leg_stationary_{name}", S.place_stationary_leg(name), "PETG", "leg",
                          COLORS["leg"], P.PRINT_MASS_FACTOR_BRACKET,
                          note="printed PETG leg; integrate foot into leg (optional TPU foot_pad STL)"))
    return parts


@lru_cache(maxsize=4)
def placed_walking_parts(opened: bool = False):
    parts = _upper_parts(opened)
    parts.append(Part("base_drum_walk", W.base_drum_walk(), "PETG", "structure", COLORS["petg"], P.PRINT_MASS_FACTOR_BRACKET))
    for name in ("front_right", "front_left", "rear"):
        parts.append(Part(f"walking_leg_{name}", W.place_walking_leg(name), "PETG", "leg",
                          COLORS["leg"], P.PRINT_MASS_FACTOR_BRACKET))
        # Separate TPU/custom pad placed under each walking foot (Z0-2).
        pad = W.foot_pad().translate((P.LEG_PLAN_LENGTH, 0.0, 0.0))
        hx, hy = P.hip_xy(name)
        pad = pad.rotate((0, 0, 0), (0, 0, 1), P.LEG_ANGLES_DEG[name]).translate((hx, hy, 0.0))
        parts.append(Part(f"walking_foot_pad_{name}", pad, "TPU", "leg", COLORS["tpu"], 0.9,
                          note="front feet = rubber TPU pad, rear = smooth PETG/TPU skid"))
        sha = W.hip_shaft_local().translate((hx, hy, P.WALK_HIP_SHAFT_Z0))
        parts.append(Part(f"hip_shaft_{name}", sha, "PETG", "walking", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET,
                          note="optional printed PETG shaft (or 8 mm steel rod)"))
    disc = W.belly_disc().translate((0.0, 0.0, P.DISC_Z_STOW_BOTTOM))
    parts.append(Part("belly_disc", disc, "PETG", "walking", COLORS["orange"], P.PRINT_MASS_FACTOR_BRACKET))
    for i, sx in enumerate((-P.GUIDE_ROD_X, P.GUIDE_ROD_X)):
        bush = W.guide_bushing().translate((sx, 0.0, P.GUIDE_BUSHING_Z0))
        parts.append(Part(f"guide_bushing_{i+1}", bush, "PETG", "walking", COLORS["accent"],
                          P.PRINT_MASS_FACTOR_BRACKET))
    crank, link = disc_drive_pose(0.0)
    parts.append(Part("disc_crank", crank, "PETG", "walking", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET))
    parts.append(Part("disc_link", link, "PETG", "walking", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET))
    return parts


@lru_cache(maxsize=1)
def placed_rig_parts():
    parts = [
        Part("walk_test_rig", W.walk_test_rig(), "PETG", "rig", COLORS["petg"], 0.42,
             note="rough draft test frame; print with supports"),
        Part("dummy_weight_tray", W.dummy_weight_tray().translate((0.0, 0.0, 116.0)), "PETG", "rig",
             COLORS["accent"], 0.42, note="tray sits at Z116 on the four-servo rig on standoffs/straps"),
        Part("belly_disc", W.belly_disc().translate((0.0, 0.0, P.DISC_Z_STOW_BOTTOM)), "PETG", "rig",
             COLORS["orange"], P.PRINT_MASS_FACTOR_BRACKET),
    ]
    for i, sx in enumerate((-P.GUIDE_ROD_X, P.GUIDE_ROD_X)):
        parts.append(Part(f"guide_bushing_{i+1}", W.guide_bushing().translate((sx, 0.0, P.GUIDE_BUSHING_Z0)),
                          "PETG", "rig", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET))
    for name in ("front_right", "front_left", "rear"):
        hx, hy = P.hip_xy(name)
        parts.append(Part(f"hip_shaft_{name}", W.hip_shaft_local().translate((hx, hy, P.WALK_HIP_SHAFT_Z0)),
                          "PETG", "rig", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET))
        parts.append(Part(f"walking_leg_{name}", W.place_walking_leg(name), "PETG", "rig", COLORS["leg"],
                          P.PRINT_MASS_FACTOR_BRACKET))
        pad = W.foot_pad().translate((P.LEG_PLAN_LENGTH, 0.0, 0.0))
        pad = pad.rotate((0, 0, 0), (0, 0, 1), P.LEG_ANGLES_DEG[name]).translate((hx, hy, 0.0))
        parts.append(Part(f"walking_foot_pad_{name}", pad, "TPU", "rig", COLORS["tpu"], 0.9))
    crank, link = disc_drive_pose(0.0)
    parts.append(Part("disc_crank", crank, "PETG", "rig", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET))
    parts.append(Part("disc_link", link, "PETG", "rig", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET))
    return parts


@lru_cache(maxsize=2)
def all_printable_parts():
    """Unique printable STL bodies (including optional and rig parts)."""
    out = {}
    left, right = S.shell_halves()
    out["shell_left"] = Part("shell_left", left, "PLA+", "shell", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL)
    out["shell_right"] = Part("shell_right", right, "PLA+", "shell", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL)
    out["wing_left"] = Part("wing_left", S.wing_left_closed(), "PLA+", "wing", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL)
    out["wing_right"] = Part("wing_right", S.wing_right_closed(), "PLA+", "wing", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL)
    out["turntable"] = Part("turntable", S.turntable(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET)
    out["tilt_yoke"] = Part("tilt_yoke", S.tilt_yoke(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET)
    out["cradle"] = Part("cradle", S.cradle(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET)
    out["launcher_mount"] = Part("launcher_mount", S.launcher_mount(), "PETG", "structure", COLORS["petg"], P.PRINT_MASS_FACTOR_BRACKET,
                                note="bolted launcher bulkhead + twin motor bores + single-dart U-guide; print supports as needed")
    out["camera_mount"] = Part("camera_mount", S.camera_mount(), "PLA+", "structure", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL)
    out["front_apron"] = Part("front_apron", S.front_apron(), "PLA+", "shell", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL)
    out["base_drum"] = Part("base_drum", S.base_drum(), "PETG", "structure", COLORS["petg"], P.PRINT_MASS_FACTOR_BRACKET)
    out["leg_stationary"] = Part("leg_stationary", S.leg_stationary_local(), "PETG", "leg", COLORS["leg"], P.PRINT_MASS_FACTOR_BRACKET, qty=3)
    out["foot_pad_stationary_optional"] = Part("foot_pad_stationary_optional", S.foot_pad(), "TPU", "leg", COLORS["tpu"], 0.9, qty=3, print_only=True, note="optional; leg has integrated foot")
    out["fit_coupon"] = Part("fit_coupon", S.fit_coupon(), "PETG", "accessory", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET)
    out["base_drum_walk"] = Part("base_drum_walk", W.base_drum_walk(), "PETG", "structure", COLORS["petg"], P.PRINT_MASS_FACTOR_BRACKET)
    out["walking_leg"] = Part("walking_leg", W.walking_leg_local(), "PETG", "leg", COLORS["leg"], P.PRINT_MASS_FACTOR_BRACKET, qty=3)
    out["foot_pad_walking"] = Part("foot_pad_walking", W.foot_pad(), "TPU", "leg", COLORS["tpu"], 0.9, qty=3)
    out["belly_disc"] = Part("belly_disc", W.belly_disc(), "PETG", "walking", COLORS["orange"], P.PRINT_MASS_FACTOR_BRACKET)
    out["guide_bushing"] = Part("guide_bushing", W.guide_bushing(), "PETG", "walking", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET, qty=2)
    out["disc_crank"] = Part("disc_crank", W.disc_crank(), "PETG", "walking", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET)
    out["disc_link"] = Part("disc_link", W.disc_link(), "PETG", "walking", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET)
    out["hip_shaft"] = Part("hip_shaft", W.hip_shaft_local(), "PETG", "walking", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET, qty=3)
    out["walk_test_rig"] = Part("walk_test_rig", W.walk_test_rig(), "PETG", "rig", COLORS["petg"], 0.42)
    out["dummy_weight_tray"] = Part("dummy_weight_tray", W.dummy_weight_tray(), "PETG", "rig", COLORS["accent"], 0.42)
    out["leash_pendant"] = Part("leash_pendant", W.leash_pendant(), "PETG", "accessory", COLORS["dark"], 0.42)
    return out


def group_map(parts):
    return {p.name: p for p in parts}


def rotate_tilt(shape, deg):
    """Rotate a cradle-group shape about the tilt axis X at Z=205, Y=0."""
    # CadQuery takes two points defining the axis line, not (point, vector).
    return shape.rotate((0.0, 0.0, P.TILT_AXIS_Z), (1.0, 0.0, P.TILT_AXIS_Z), deg)


def rotate_pan(shape, deg):
    return shape.rotate((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), deg)
