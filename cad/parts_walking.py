"""Printable Phase-2 walking parts (mm), built in the assembly frame.

All geometry here is CAD/source-verified only until the rough walking rig is
printed, powered and tested with the 1.3 kg dummy weight (see docs/WALKING.md).
"""
from __future__ import annotations

from functools import lru_cache
import math

import cadquery as cq

import params as P
from util import (
    bb_size,
    bbox,
    beam_between,
    box,
    cyl,
    cyl_x,
    cyl_y,
    rounded_slab,
)


# ---------------------------------------------------------------------------
# Walking base drum
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def base_drum_walk():
    """Walking base: same OD130 Z60-120 shell/top deck, bottom ring with
    central Ø94 pass for the belly disc, three under-slung two-bearing hip
    bosses (local boss Z40-60) and an integral low guide-bushing bridge.

    Hip bosses: Ø29 OD, blind bottom shoulder at Z41.5, two 608ZZ pockets
    (Z42-49 and Z52-59) open from the top so the shaft/retainer can be fitted
    from inside the base.  The hip servos sit above at Z80-116 (reference).
    """
    wall = cyl(0, 0, P.BASE_R, 60.0, 120.0).cut(
        cyl(0, 0, P.BASE_R - P.BASE_WALL, 60.0, 120.0)
    )
    bottom_ring = cyl(0, 0, P.BASE_R - P.BASE_WALL + 0.2, 60.0, 64.0).cut(
        cyl(0, 0, P.DISC_R + 2.0, 59.5, 64.5)  # Ø94 pass
    )
    deck = cyl(0, 0, P.BASE_R - P.BASE_WALL + 0.2, 116.0, 120.0).cut(
        cyl(0, 0, 27.0, 115.0, 121.0)
    )
    b = wall.union(bottom_ring).union(deck)

    # Low side-arm guide-bushing supports (Y +/-5, Z62-67) instead of a full
    # cross-bar: this keeps the centre clear for the under-slung disc MG996R.
    for sx in (-P.GUIDE_ROD_X, P.GUIDE_ROD_X):
        xa, xb = sorted((sx * 0.75, sx * 2.0))
        b = b.union(box(xa, xb, -5.0, 5.0, 62.0, 67.0))
        b = b.union(cyl(sx, 0.0, 7.0, 62.0, 67.0))
    # Guide bushing seats Ø10.2 through the local bosses.
    for sx in (-P.GUIDE_ROD_X, P.GUIDE_ROD_X):
        b = b.cut(cyl(sx, 0.0, P.GUIDE_BUSHING_OD / 2.0 + 0.1, 61.0, 68.0))

    # Under-slung hip bearing bosses and pockets.
    for name in ("front_right", "front_left", "rear"):
        hx, hy = P.hip_xy(name)
        b = b.union(cyl(hx, hy, P.WALK_HIP_BOSS_R, P.WALK_HIP_BOSS_Z0, 64.0))
    for name in ("front_right", "front_left", "rear"):
        hx, hy = P.hip_xy(name)
        # Bearing bore open from the top; bottom shoulder supports lower 608.
        b = b.cut(cyl(hx, hy, P.B608_POCKET_D / 2.0, 41.5, 65.0))
        # Through hole for the Ø8 hip shaft below the shoulder.
        b = b.cut(cyl(hx, hy, P.SHAFT_HOLE_D / 2.0, 39.5, 41.8))

    # Rear cable grommet hole.
    b = b.cut(cyl_y(0.0, 98.0, 7.0, -85.0, -45.0))
    return b


# ---------------------------------------------------------------------------
# Walking leg + foot pad
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def walking_leg_local():
    """Swinging PETG leg in local frame: hip axis at origin, foot at x=+62.

    Hub Z28-40 clamps to the vertical Ø8 hip shaft; foot body Z2-10 sits on
    the separate 2 mm foot pad (so all three feet share the Z=0 floor plane).
    """
    hub = cyl(0.0, 0.0, P.WALK_LEG_HUB_R, P.WALK_LEG_HUB_Z0, P.WALK_LEG_HUB_Z1)
    hub = hub.cut(cyl(0.0, 0.0, P.SHAFT_HOLE_D / 2.0, 27.0, 41.0))
    # M3 pinch/clamp hole across the hub.
    hub = hub.cut(cyl_y(0.0, 34.0, 1.7, -15.0, 15.0))
    # Start the arm outside the Ø8.2 hub bore (keep the original beam line).
    arm = beam_between((8.0, 30.15), (54.0, 8.0), 16.0, 10.0)
    foot = rounded_slab(P.FOOT_W, P.FOOT_D, 2.0, 10.0, 6.0).translate((62.0, 0.0, 0.0))
    leg = hub.union(arm).union(foot)
    # Lightening slot through the arm.
    slot = (
        box(-10.0, 10.0, -20.0, 20.0, -2.5, 2.5)
        .rotate((0, 0, 0), (0, 1, 0), 25.7)
        .translate((27.0, 0.0, 21.0))
    )
    leg = leg.cut(slot)
    # Two M2 pad attachment holes through the foot.
    for x in (54.0, 70.0):
        leg = leg.cut(cyl(x, 0.0, P.M2_CLEAR_D / 2.0, 1.2, 11.0))
    return leg


def place_walking_leg(name: str):
    a = math.radians(P.WALK_HIP_ANGLES_DEG[name])
    hx, hy = P.hip_xy(name)
    leg = walking_leg_local().rotate((0, 0, 0), (0, 0, 1), P.WALK_HIP_ANGLES_DEG[name])
    return leg.translate((hx, hy, 0.0))


def place_foot_pad(name: str):
    """Place the separate 2 mm foot pad under a walking leg."""
    a = math.radians(P.WALK_HIP_ANGLES_DEG[name])
    hx, hy = P.hip_xy(name)
    # Pad is modelled at the foot centre in the leg's local +X direction.
    pad = foot_pad().translate((P.LEG_PLAN_LENGTH, 0.0, 0.0))
    pad = pad.rotate((0, 0, 0), (0, 0, 1), P.WALK_HIP_ANGLES_DEG[name])
    return pad.translate((hx, hy, 0.0))


@lru_cache(maxsize=1)
def foot_pad():
    """30 x 22 x 2 mm foot pad; 2x TPU for front feet, 1x smooth PETG rear."""
    pad = rounded_slab(30.0, 22.0, 0.0, 2.0, 4.0)
    for x in (-8.0, 8.0):
        pad = pad.cut(cyl(x, 0.0, P.M2_CLEAR_D / 2.0, -0.5, 2.5))
    for x in (-4.0, 4.0):
        pad = pad.cut(box(x - 0.8, x + 0.8, -7.0, 7.0, -0.2, 0.7))
    return pad


# ---------------------------------------------------------------------------
# Belly disc, bushings, crank/link
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def belly_disc():
    """Ø90 x 10 mm belly disc with two guide-rod holes and a link lug.

    Local frame: disc bottom at Z=0, top at Z=10; lug rises to Z=24.
    Assembly stows the disc at Z=8 (8 mm floor clearance) and moves it down
    18 mm relative to the body (8 mm contact + 10 mm lift past the feet).
    """
    disc = cyl(0.0, 0.0, P.DISC_R, 0.0, P.DISC_THICK)
    # Rounded rim relief grooves (top and bottom), also traction-pad seats.
    disc = disc.cut(cyl(0.0, 0.0, 38.0, -0.5, 1.0))
    disc = disc.cut(cyl(0.0, 0.0, 41.0, -0.5, 0.4))
    # Guide rod press/retainer holes.
    for sx in (-P.GUIDE_ROD_X, P.GUIDE_ROD_X):
        disc = disc.cut(cyl(sx, 0.0, P.GUIDE_ROD_CLEAR_D / 2.0, -0.5, 10.5))
    # Central lug and reinforcing rib to the link pin.
    lug = box(-7.0, 7.0, 20.0, 28.0, 10.0, 24.0)
    rib = box(-3.0, 3.0, 0.0, 24.0, 10.0, 15.0)
    disc = disc.union(lug).union(rib)
    disc = disc.cut(cyl_x(24.0, 17.0, P.DISC_LINK_HOLE_D / 2.0, -12.0, 12.0))
    # Two M3 anti-rotation / set-screw bosses for the guide rods.
    for sx in (-P.GUIDE_ROD_X, P.GUIDE_ROD_X):
        disc = disc.cut(cyl_y(sx, 5.0, 1.4, 0.0, 46.0))
    return disc


@lru_cache(maxsize=1)
def guide_bushing():
    """Flanged guide bushing, 2x: flange Ø14 x 3, sleeve Ø10 x 20, ID 6.3.

    Assembly places the flange bottom at Z=59 under the base bridge, sleeve
    up through the Ø10.2 bridge seat to Z=82.
    """
    flange = cyl(0.0, 0.0, P.GUIDE_BUSHING_FLANGE_OD / 2.0, 0.0, P.GUIDE_BUSHING_FLANGE_T)
    sleeve = cyl(
        0.0, 0.0, P.GUIDE_BUSHING_OD / 2.0,
        P.GUIDE_BUSHING_FLANGE_T, P.GUIDE_BUSHING_H,
    )
    b = flange.union(sleeve)
    b = b.cut(cyl(0.0, 0.0, P.GUIDE_ROD_CLEAR_D / 2.0, -0.5, P.GUIDE_BUSHING_H + 0.5))
    # Two small flange grip notches.
    for sx in (-6.0, 6.0):
        b = b.cut(box(sx - 0.8, sx + 0.8, -1.0, 1.0, 2.5, 4.0))
    return b


@lru_cache(maxsize=1)
def disc_crank():
    """Printable crank arm: hub + 22 mm pin radius (metal horn alternative)."""
    hub = cyl(0.0, 0.0, 8.0, 0.0, 4.0)
    arm = box(0.0, P.CRANK_RADIUS + 4.0, -4.0, 4.0, 0.0, 4.0)
    crank = hub.union(arm)
    # 25T servo-spline clearance (MG996R spline ~Ø6): bond/press on, or
    # fasten to a purchased horn via the radial M3 set-screw hole.
    crank = crank.cut(cyl(0.0, 0.0, 3.15, -0.5, 4.5))
    crank = crank.cut(cyl_y(0.0, 2.0, 1.4, -10.0, 10.0))
    crank = crank.cut(cyl(P.CRANK_RADIUS, 0.0, P.DISC_LINK_HOLE_D / 2.0, -0.5, 4.5))
    # Lightening slot.
    crank = crank.cut(box(8.0, 16.0, -2.0, 2.0, -0.5, 4.5))
    return crank


@lru_cache(maxsize=1)
def disc_link():
    """Printable connecting link, 35 mm pin centres, 4 mm thick."""
    body = box(-P.DISC_LINK_LENGTH / 2.0, P.DISC_LINK_LENGTH / 2.0, -4.0, 4.0, 0.0, 4.0)
    for sx in (-P.DISC_LINK_LENGTH / 2.0, P.DISC_LINK_LENGTH / 2.0):
        body = body.union(cyl(sx, 0.0, 4.0, 0.0, 4.0))
    for sx in (-P.DISC_LINK_LENGTH / 2.0, P.DISC_LINK_LENGTH / 2.0):
        body = body.cut(cyl(sx, 0.0, P.DISC_LINK_HOLE_D / 2.0, -0.5, 4.5))
    body = body.cut(box(-12.0, 12.0, -1.8, 1.8, -0.5, 4.5))
    return body


# ---------------------------------------------------------------------------
# Optional printed hip shaft
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def hip_shaft_local():
    """Optional printed PETG hip shaft, 36 mm long x 7.8 mm, 3x.

    Local frame: Z0-36; placed at Z=28-64 from the leg hub through both
    608ZZ bearings to the servo coupler above the base boss.  Alternative to
    an 8 mm steel rod; print vertically with 4 walls, 40% infill.
    """
    shaft = cyl(0.0, 0.0, 3.9, 0.0, 36.0)
    # Cross holes for hub clamp and top coupler (M3).
    shaft = shaft.cut(cyl_y(0.0, 6.0, 1.7, -6.0, 6.0))
    shaft = shaft.cut(cyl_y(0.0, 30.0, 1.7, -6.0, 6.0))
    # Small D-flat for coupler grip.
    shaft = shaft.cut(box(-5.0, 1.0, -5.0, 5.0, 24.0, 36.0))
    return shaft


# ---------------------------------------------------------------------------
# Rough walking rig and dummy tray
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def walk_test_rig():
    """Quick-draft rough walking frame (190 x 190 x 8 plate at Z60-68).

    Carries the four walking servos, crank/link, guide bushings, belly disc
    and the secured 1.3 kg dummy tray.  Same three under-slung hip bosses
    and guide bridge as the walking base; no shell/upper turret.  Print with
    supports; this is a test fixture, not a final part.
    """
    plate = rounded_slab(P.RIG_W, P.RIG_D, 60.0, 60.0 + P.RIG_T, 10.0)
    plate = plate.cut(cyl(0.0, 0.0, P.DISC_R + 2.0, 55.0, 70.0))  # Ø94 disc pass
    # Side-arm guide-bushing supports, local bosses and bushing seats (the
    # centre stays open for the disc servo/crank on the rough rig too).
    for sx in (-P.GUIDE_ROD_X, P.GUIDE_ROD_X):
        xa, xb = sorted((sx * 0.75, sx * 2.0))
        plate = plate.union(box(xa, xb, -5.0, 5.0, 62.0, 67.0))
        plate = plate.union(cyl(sx, 0.0, 7.0, 62.0, 67.0))
        plate = plate.cut(cyl(sx, 0.0, P.GUIDE_BUSHING_OD / 2.0 + 0.1, 61.0, 68.0))
    # Hip bearing bosses at the same 48 mm radius / 120 deg layout.
    for name in ("front_right", "front_left", "rear"):
        hx, hy = P.hip_xy(name)
        plate = plate.union(cyl(hx, hy, P.WALK_HIP_BOSS_R, P.WALK_HIP_BOSS_Z0, 62.0))
    for name in ("front_right", "front_left", "rear"):
        hx, hy = P.hip_xy(name)
        plate = plate.cut(cyl(hx, hy, P.B608_POCKET_D / 2.0, 41.5, 65.0))
        plate = plate.cut(cyl(hx, hy, P.SHAFT_HOLE_D / 2.0, 39.5, 41.8))
        # Open clearance above each boss for the hip coupler/horn and spline
        # (the final base has this cavity inside the base drum; the open rig
        # plate needs the holes cut explicitly).
        plate = plate.cut(cyl(hx, hy, 14.0, 62.0, 75.0))
    # Grid of M3 bracket holes and four perimeter clamp holes.
    for x in (-70.0, -47.0, -24.0, 0.0, 24.0, 47.0, 70.0):
        for y in (-70.0, -47.0, 47.0, 70.0):
            if math.hypot(x, y) > 42.0 and math.hypot(x, y) < 84.0:
                plate = plate.cut(cyl(x, y, P.M3_CLEAR_D / 2.0, 59.0, 69.0))
    # Four strap slots for the dummy tray.
    for y in (-46.0, 46.0):
        for x in (-30.0, 0.0, 30.0):
            plate = plate.cut(box(x - 6.0, x + 6.0, y - 2.0, y + 2.0, 59.0, 69.0))
    # Corner tie-down holes.
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            plate = plate.cut(cyl(sx * 82.0, sy * 82.0, 2.2, 59.0, 69.0))
    return plate


@lru_cache(maxsize=1)
def dummy_weight_tray():
    """Open tray 160 x 120 x 30 for the secured 1.3 kg dummy weight."""
    w, d, h = P.RIG_TRAY_W, P.RIG_TRAY_D, P.RIG_TRAY_H
    outer = rounded_slab(w, d, 0.0, h, 8.0)
    inner = rounded_slab(w - 6.0, d - 6.0, 3.0, h + 1.0, 6.0)
    tray = outer.cut(inner)
    # Strap slots through the base and walls.
    for x in (-45.0, 0.0, 45.0):
        for y in (-40.0, 40.0):
            tray = tray.cut(box(x - 7.0, x + 7.0, y - 2.5, y + 2.5, -0.5, 4.0))
    for sx in (-55.0, 55.0):
        tray = tray.cut(box(sx - 2.5, sx + 2.5, -20.0, 20.0, 10.0, 25.0))
    return tray


# ---------------------------------------------------------------------------
# Optional leash pendant housing
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def leash_pendant():
    """Optional hand/leash pendant body: FIRE button, E-stop, cable entries.

    Usable as a dry-fit reference for the 1.5 m leash end; cable strain relief
    and enclosure lid are left as build-time details.  No wiring is implied.
    """
    body = rounded_slab(82.0, 54.0, 0.0, 32.0, 8.0)
    # Hollow rear cavity for switch terminals/wiring.
    body = body.cut(box(-34.0, 34.0, -22.0, 22.0, -1.0, 24.0))
    # Top face cutouts: E-stop Ø22.5 and FIRE button Ø12.5 (through top).
    body = body.cut(cyl(-20.0, 0.0, 11.25, 22.0, 33.0))
    body = body.cut(cyl(18.0, 0.0, 6.25, 22.0, 33.0))
    # Cable entry holes: 18 AWG servo/fire/estop leash at rear and charger side.
    body = body.cut(cyl_y(0.0, 16.0, 5.0, -30.0, 30.0))
    body = body.cut(cyl_x(0.0, 16.0, 5.0, 36.0, 46.0))
    # Four corner M3 screw pilots.
    for sx in (-34.0, 34.0):
        for sy in (-20.0, 20.0):
            body = body.cut(cyl(sx, sy, P.M3_PILOT_D / 2.0, 23.0, 33.0))
    return body
