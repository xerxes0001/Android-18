"""Printable stationary OVIS-1 parts, built in the assembly frame (mm).

Front = +Y, robot right = +X, up = +Z.  Origin is the floor point on the pan
axis.  Functions return CadQuery Workplane solids; parts that are printed
three times (legs) are built in a canonical local frame and placed by the
assembly module.
"""
from __future__ import annotations

from functools import lru_cache
import math

import cadquery as cq

import params as P
from util import (
    bbox,
    beam_between,
    box,
    cyl,
    cyl_x,
    cyl_y,
    loft_ellipses,
    prism_xz,
    prism_yz,
    rounded_prism_xz,
    rounded_prism_yz,
    rounded_slab,
)


# ---------------------------------------------------------------------------
# Shell
# ---------------------------------------------------------------------------


def _loft_profile(zs, inset=0.0):
    wires = []
    for z in zs:
        rx, ry = P.shell_radii(z, inset)
        wires.append(
            cq.Workplane("XY").workplane(offset=z).ellipse(rx, ry).val()
        )
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, ruled=False))


@lru_cache(maxsize=1)
def shell_halves():
    """Return (shell_left, shell_right), split along the X=0 seam.

    Outer profile is the nominal 150 x 140 x 170 mm ovoid loft.  Wall is
    2 mm, with three internal ring ribs, a front service aperture, twin
    vertical eye slits (robot-right slit = camera, robot-left = LED ring),
    a rear cable pass and a right-side tilt-servo service relief (normally
    covered by the right wing).
    """
    outer = _loft_profile([z for z, _, _ in P.SHELL_LEVELS], 0.0)
    inner_zs = [130.0, 142.0, 160.0, 180.0, 195.0, 225.0, 250.0, 270.0, 288.0, 298.0]
    cavity = _loft_profile(inner_zs, P.SHELL_WALL)
    shell = outer.cut(cavity)

    # Internal horizontal ring ribs (3 mm tall, 4 mm inward from wall).
    for zc in (150.0, 195.0, 260.0):
        ro = P.shell_radii(zc, 1.5)   # 0.5 mm into the wall for a solid union
        ri = P.shell_radii(zc, 6.0)   # 4 mm proud of the inner wall
        outer_ring = loft_ellipses([(zc - 1.5, *ro), (zc + 1.5, *ro)])
        inner_ring = loft_ellipses([(zc - 1.5, *ri), (zc + 1.5, *ri)])
        shell = shell.union(outer_ring.cut(inner_ring))

    # Front service aperture.
    ap_cz = (P.APERTURE_Z0 + P.APERTURE_Z1) / 2.0
    ap_h = P.APERTURE_Z1 - P.APERTURE_Z0
    shell = shell.cut(
        rounded_prism_xz(P.APERTURE_W, ap_h, P.APERTURE_R, 0.0, ap_cz, 8.0, 120.0)
    )

    # Twin vertical eye slits.
    slit_h = P.EYE_SLIT_Z1 - P.EYE_SLIT_Z0
    for sx in (P.CAMERA_SLIT_X, P.LED_SLIT_X):
        shell = shell.cut(
            rounded_prism_xz(
                P.EYE_SLIT_W, slit_h, P.EYE_SLIT_W / 2.0, sx, P.EYE_Z, 12.0, 120.0
            )
        )

    # Rear cable pass (lower rear).
    shell = shell.cut(cyl_y(0.0, 145.0, 8.0, -120.0, 10.0))
    # Right side tilt-servo service relief, hidden by the closed right wing:
    # vertical slot clears the MG996R case (Y +/-9.85, Z axis +/-20.35) with
    # ~1.5-2 mm fitting clearance.
    shell = shell.cut(box(52.0, 120.0, -12.0, 12.0, 183.0, 227.0))

    left = shell.intersect(box(-200.0, -0.2, -200.0, 200.0, 0.0, 400.0))
    right = shell.intersect(box(0.2, 200.0, -200.0, 200.0, 0.0, 400.0))
    return left, right


# ---------------------------------------------------------------------------
# Wings
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def wing_right_closed():
    """Curved right side shield in the closed pose, hinged vertically."""
    # Use the same profile levels as the shell so the offset loft stays
    # parallel to the actual shell surface (a coarse level list drifts inside).
    zs = [z for z, _, _ in P.SHELL_LEVELS]

    def off_loft(off):
        wires = []
        for z in zs:
            rx, ry = P.shell_radii(z)
            wires.append(
                cq.Workplane("XY")
                .workplane(offset=z)
                .ellipse(rx + off, ry + off)
                .val()
            )
        return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, ruled=False))

    panel = off_loft(P.WING_OFFSET_OUTER).cut(off_loft(P.WING_OFFSET_INNER))
    # Shield shape in YZ: full wrap at hinge height (Z 180-205), sweeping
    # forward at top/bottom so the curved rear edge does not swing into the
    # upper shell when the wing opens from its rear hinge.
    shield_yz = [
        (-30.0, 156.0), (6.0, 156.0), (21.0, 165.0), (29.0, 184.0),
        (30.0, 250.0), (20.0, 270.0), (5.0, 278.0), (-11.0, 278.0),
        (-28.0, 252.0), (-39.0, 228.0), (-46.5, 205.0), (-46.5, 181.0),
        (-41.0, 164.0),
    ]
    clip = prism_yz(shield_yz, 0.0, 100.0)
    wing = panel.intersect(clip)
    # Hinge barrel and vertical pin hole.
    wing = wing.union(
        cyl(P.WING_HINGE_X, P.WING_HINGE_Y, 3.2, P.WING_Z0 + 2.0, P.WING_Z1 - 2.0)
    )
    wing = wing.cut(
        cyl(P.WING_HINGE_X, P.WING_HINGE_Y, 1.7, P.WING_Z0 - 4.0, P.WING_Z1 + 4.0)
    )
    return wing


@lru_cache(maxsize=1)
def wing_left_closed():
    return wing_right_closed().mirror("YZ")


def place_wing(side: str, opened: bool = False):
    if side == "right":
        w = wing_right_closed()
        if opened:
            w = w.rotate(
                (P.WING_HINGE_X, P.WING_HINGE_Y, 0.0),
                (P.WING_HINGE_X, P.WING_HINGE_Y, 1.0),
                -P.WING_OPEN_DEG,
            )
        return w
    if side == "left":
        w = wing_left_closed()
        if opened:
            w = w.rotate(
                (-P.WING_HINGE_X, P.WING_HINGE_Y, 0.0),
                (-P.WING_HINGE_X, P.WING_HINGE_Y, 1.0),
                P.WING_OPEN_DEG,
            )
        return w
    raise ValueError(side)


# ---------------------------------------------------------------------------
# Base, turntable
# ---------------------------------------------------------------------------


LEG_ROOT_SCREW_OFFSETS = ((-4.0, -8.0), (-4.0, 8.0))


@lru_cache(maxsize=1)
def base_drum():
    """Stationary base drum OD 130, Z 60-120, 3.5 mm wall/floor, 4 mm deck."""
    wall = cyl(0, 0, P.BASE_R, 60.0, 120.0).cut(
        cyl(0, 0, P.BASE_R - P.BASE_WALL, 60.0, 120.0)
    )
    floor = cyl(0, 0, P.BASE_R - P.BASE_WALL + 0.2, 60.0, 60.0 + P.BASE_FLOOR_T)
    deck = cyl(0, 0, P.BASE_R - P.BASE_WALL + 0.2, 116.0, 120.0).cut(
        cyl(0, 0, 27.0, 115.0, 121.0)
    )
    b = wall.union(floor).union(deck)
    # Bottom pilot holes for the three fixed leg roots.
    for ang in P.LEG_ANGLES:
        ca = math.cos(math.radians(ang))
        sa = math.sin(math.radians(ang))
        for dx, dy in LEG_ROOT_SCREW_OFFSETS:
            # local x radial, local y tangent
            lx = P.LEG_ROOT_R + dx
            wx = lx * ca - dy * sa
            wy = lx * sa + dy * ca
            b = b.cut(cyl(wx, wy, P.M3_PILOT_D / 2.0, 59.0, 64.5))
    # Rear cable grommet hole.
    b = b.cut(cyl_y(0.0, 98.0, 7.0, -85.0, -45.0))
    return b


@lru_cache(maxsize=1)
def turntable():
    """OD 100 turntable, envelope Z 120-130: 2 mm top plate + outer skirt + hub."""
    skirt = cyl(0, 0, P.TURN_R, 120.0, 128.0).cut(cyl(0, 0, 42.0, 119.0, 129.0))
    plate = cyl(0, 0, P.TURN_R, 128.0, 130.0)
    hub = cyl(0, 0, 20.0, 120.0, 130.0)
    t = skirt.union(plate).union(hub)
    # Bottom horn pocket: clears the pan MG996R spline + 24 mm horn up into
    # the hub while leaving a 6 mm thick top web and central screw.
    t = t.cut(cyl(0, 0, 12.5, 119.0, 124.0))
    t = t.cut(cyl(0, 0, 2.4, 119.0, 131.0))  # pan-horn screw clearance
    # Four lightening / alignment holes in the outer skirt.
    for i in range(4):
        a = math.radians(45 + 90 * i)
        x, y = 46.0 * math.cos(a), 46.0 * math.sin(a)
        t = t.cut(cyl(x, y, 1.7, 119.0, 129.0))
    return t


# ---------------------------------------------------------------------------
# Stationary legs and pads
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def leg_stationary_local():
    """Fixed PETG leg in local frame: root at origin, foot centre at x=+52."""
    root = box(-8.0, 14.0, -12.0, 12.0, 52.0, 60.0)
    root = root.union(cyl(0.0, 0.0, 9.0, 50.0, 60.0))
    # Two mounting screw clearance holes (match base pilots).
    for dx, dy in LEG_ROOT_SCREW_OFFSETS:
        root = root.cut(cyl(dx, dy, P.M3_CLEAR_D / 2.0, 49.0, 61.0))
    beam = beam_between((0.0, 54.0), (48.0, 8.0), 16.0, 11.0)
    foot = rounded_slab(P.FOOT_W, P.FOOT_D, 2.0, 10.0, 6.0).translate((52.0, 0.0, 0.0))
    # Foot pad body from Z 0-10; leg overall root top is Z=60.
    foot = foot.union(rounded_slab(30.0, 22.0, 0.0, 3.0, 4.0).translate((52.0, 0.0, 0.0)))
    leg = root.union(beam).union(foot)
    # Lightening slot through the beam (keeps filament use down).
    slot = box(-11.0, 11.0, -20.0, 20.0, -3.0, 3.0).rotate(
        (0, 0, 0), (0, 1, 0), 43.8
    ).translate((24.0, 0.0, 31.0))
    leg = leg.cut(slot)
    return leg


def place_stationary_leg(name: str):
    import math

    a = math.radians(P.LEG_ANGLES_DEG[name])
    x, y = P.LEG_ROOT_R * math.cos(a), P.LEG_ROOT_R * math.sin(a)
    # Rotate the local leg about its own origin first, then place its root.
    leg = leg_stationary_local().rotate((0, 0, 0), (0, 0, 1), P.LEG_ANGLES_DEG[name])
    return leg.translate((x, y, 0.0))


def foot_pad():
    """2 mm rubber/smooth foot pad; print 2x TPU (front) + 1x smooth PETG (rear)."""
    pad = rounded_slab(30.0, 22.0, 0.0, 2.0, 4.0)
    # Two shallow anti-slip grooves on the floor face (smooth side).
    for x in (-6.0, 6.0):
        pad = pad.cut(box(x - 0.8, x + 0.8, -7.0, 7.0, -0.2, 0.8))
    return pad


# ---------------------------------------------------------------------------
# Tilt yoke, cradle, camera mount
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def tilt_yoke():
    """Fixed inner PETG yoke: base on turntable, arms to tilt axis Z=205."""
    base = cyl(0, 0, P.YOKE_BASE_R, P.YOKE_BASE_Z0, P.YOKE_BASE_Z1)
    # Base weight-relief ribs/holes and mounting holes.
    for i in range(4):
        a = math.radians(45 + 90 * i)
        base = base.cut(
            cyl(32.0 * math.cos(a), 32.0 * math.sin(a), 1.7, 129.0, 135.0)
        )
    left_arm = box(
        P.YOKE_ARM_L_X[0], P.YOKE_ARM_L_X[1],
        -P.YOKE_ARM_Y, P.YOKE_ARM_Y, 134.0, 205.0,
    )
    right_arm = box(
        P.YOKE_ARM_R_X[0], P.YOKE_ARM_R_X[1],
        -P.YOKE_ARM_Y, P.YOKE_ARM_Y, 134.0, 205.0,
    )
    left_boss = cyl_x(0.0, P.TILT_AXIS_Z, 14.0, -43.0, -36.0)
    right_boss = cyl_x(0.0, P.TILT_AXIS_Z, 14.0, 36.0, 40.0)
    y = base.union(left_arm).union(right_arm).union(left_boss).union(right_boss)
    # Left 608ZZ pocket through the left arm (7 mm deep = bearing width).
    y = y.cut(cyl_x(0.0, P.TILT_AXIS_Z, P.B608_POCKET_D / 2.0, -44.0, -35.0))
    # Right servo horn clearance.
    y = y.cut(cyl_x(0.0, P.TILT_AXIS_Z, 5.0, 34.0, 42.0))
    # Gussets on the outside of each arm.
    for s in (-1.0, 1.0):
        pts = [
            (s * 40.0, 134.0),
            (s * 43.5, 134.0),
            (s * 43.5, 160.0),
            (s * 40.0, 172.0),
        ]
        if s < 0:
            pts = list(reversed(pts))
        y = y.union(prism_xz(pts, -4.0, 4.0))
    return y


@lru_cache(maxsize=1)
def cradle():
    """Tilting cradle, outer width 71 mm (X +/-35.5).

    Sweep-safe design for tilt -10..+20 deg about Z=205: the side walls follow
    the shell inner envelope with clearance, the floor is trimmed at the rear
    to stay above the yoke base at +20 deg, and the counterweight pocket is a
    shallow open-front pod behind the launcher (Y <= -50.4).  The bridge at
    Z242-248 carries the feed/pusher MG996R and the camera mount; the separate
    printable launcher_mount bolts to the floor and carries the twin flywheel
    motors and single-shot dart guide.
    """
    # Floor supports the launcher mount Z=150 over Y -30..+70; the front
    # tapers so it clears the aperture corners when tilted to -10 deg.
    plan = [
        (-32.0, -30.0), (32.0, -30.0), (35.5, -26.5), (35.5, 22.0),
        (32.5, 38.0), (27.0, 55.0), (25.0, 70.0), (-25.0, 70.0),
        (-27.0, 55.0), (-32.5, 38.0), (-35.5, 22.0), (-35.5, -26.5),
    ]
    body = (
        cq.Workplane("XY")
        .polyline(plan)
        .close()
        .extrude(4.0)
        .translate((0.0, 0.0, 146.0))
    )
    # Sweep-safe side walls: (Y,Z) profile, extruded X28..35.5 each side,
    # following the shell envelope including the swept internal ring ribs.
    wall_yz = [
        (38.0, 146.0), (38.0, 245.0), (-44.5, 245.0), (-47.0, 240.0),
        (-49.0, 235.0), (-50.7, 230.0), (-52.5, 225.0), (-54.0, 220.0),
        (-51.2, 215.0), (-55.8, 210.0), (-55.8, 205.0), (-55.8, 200.0),
        (-51.5, 195.0), (-54.0, 190.0), (-48.8, 185.0), (-52.3, 180.0),
        (-51.0, 175.0), (-50.0, 170.0), (-48.0, 165.0), (-46.0, 160.0),
        (-42.0, 155.0), (-38.0, 150.0), (-32.0, 146.0),
    ]
    body = body.union(prism_yz(wall_yz, 28.0, 35.5))
    body = body.union(prism_yz(wall_yz, -35.5, -28.0))
    # Rear counterweight pocket pod: open toward the launcher bay, 1.8 mm rear
    # wall, 2 mm side walls; sweep-safe rear profile (2 mm shell clearance),
    # including relief around the Z=193.5-196.5 shell rib.
    pocket_outer_yz = [
        (-50.4, 163.0), (-50.4, 239.0), (-51.1, 239.0), (-52.7, 235.0),
        (-54.5, 230.0), (-56.3, 225.0), (-58.3, 220.0), (-55.3, 215.0),
        (-59.7, 210.0), (-59.7, 205.0), (-59.7, 200.0), (-55.3, 195.0),
        (-58.0, 190.0), (-52.7, 185.0), (-56.0, 180.0), (-55.0, 175.0),
        (-54.0, 170.0), (-52.0, 165.0), (-51.2, 163.0),
    ]
    cavity_yz = [
        (-40.0, 163.0), (-40.0, 239.0), (-49.3, 239.0), (-50.9, 235.0),
        (-52.7, 230.0), (-54.5, 225.0), (-56.5, 220.0), (-53.5, 215.0),
        (-57.9, 210.0), (-57.9, 205.0), (-57.9, 200.0), (-53.5, 195.0),
        (-56.2, 190.0), (-50.9, 185.0), (-54.2, 180.0), (-53.2, 175.0),
        (-52.2, 170.0), (-50.2, 165.0), (-49.4, 163.0),
    ]
    pocket = prism_yz(pocket_outer_yz, -30.0, 30.0)
    cavity_yz = [
        (-40.0, 163.0), (-40.0, 239.0), (-49.2, 239.0), (-52.4, 230.0),
        (-56.0, 220.0), (-57.8, 210.0), (-57.8, 200.0), (-55.2, 198.5),
        (-53.2, 197.0), (-53.2, 193.0), (-54.7, 191.5), (-56.0, 190.0),
        (-54.0, 180.0), (-51.8, 170.0), (-49.4, 164.0),
    ]
    pocket = pocket.cut(prism_yz(cavity_yz, -28.0, 28.0))
    body = body.union(pocket)
    # Feed/pusher-servo bridge above the launcher bay (Z=242-248).
    body = body.union(box(-35.5, 35.5, -42.0, 8.0, 242.0, 248.0))
    # Side-wall lightening windows (through both walls).
    for cy, cz, rr in ((16.0, 176.0, 9.0), (16.0, 224.0, 7.0), (-18.0, 176.0, 7.0)):
        body = body.cut(cyl_x(cy, cz, rr, -40.0, 40.0))
    # Pivot holes through both side walls at tilt axis Z=205, Y=0.
    body = body.cut(cyl_x(0.0, P.TILT_AXIS_Z, 4.2, -36.5, 36.5))
    # Feed/pusher-servo M2 mounting holes and pushrod/wire slot in the bridge.
    for x in (-16.0, 16.0):
        for y in (-34.0, -8.0):
            body = body.cut(cyl(x, y, P.M2_CLEAR_D / 2.0, 241.0, 249.0))
    body = body.cut(box(-10.0, 10.0, -24.0, -14.0, 241.0, 249.0))
    # Four M3 pilot holes in the floor for the bolted launcher_mount foot
    # (holes are in the 4 mm floor at Y=30/46, X=+/-23.5; see launcher_mount()).
    for x in (-23.5, 23.5):
        for y in (30.0, 46.0):
            body = body.cut(cyl(x, y, P.M3_PILOT_D / 2.0, 145.0, 151.0))
    # Two zip-tie slots across the pocket rear-side walls (ballast retention).
    for sx in (-29.0, 29.0):
        body = body.cut(box(sx - 1.5, sx + 1.5, -60.0, -50.0, 186.0, 190.0))
    return body


@lru_cache(maxsize=1)
def launcher_mount():
    """PETG launcher bulkhead, motor bores, dart guide and mounting foot.

    Bolts onto the cradle floor (4x M3 pilot holes at X=+/-23.5, Y=30/46) and
    holds two 5 V brushed flywheel motors side-by-side behind the wheels.  The
    open U-channel guides one standard ~72 x 12.7 mm foam dart from the rear
    (+Y direction) into the counter-rotating wheel nip.  All dimensions are
    planning assumptions: fit-check the purchased motors, wheels and darts
    before printing the final part.  The motor can sits in two through-bores
    (21.2 mm); retain it with printed/printed-or-metal clamp straps and M3
    screws (straps not modelled) and keep finger guards around the spinning
    wheel nip.
    """
    y0, y1 = P.LAUNCHER_MOUNT_Y0, P.LAUNCHER_MOUNT_Y1
    hw = P.LAUNCHER_MOUNT_HALF_W
    x_guide = P.DART_GUIDE_SIDE_OUTER_X
    # Vertical bulkhead with central dart slot and two motor bores.
    body = box(-hw, hw, y0, y1, P.LAUNCHER_MOUNT_Z0, P.LAUNCHER_MOUNT_Z1)
    for sx in (-1.0, 1.0):
        body = body.cut(cyl_y(sx * P.FLYWHEEL_X, P.FLYWHEEL_AXIS_Z,
                              P.LAUNCHER_MOUNT_BORE_D / 2.0, y0 - 1.0, y1 + 1.0))
    body = body.cut(box(-P.LAUNCHER_DART_SLOT_HALF_W, P.LAUNCHER_DART_SLOT_HALF_W,
                        y0 - 1.0, y1 + 1.0,
                        P.LAUNCHER_DART_SLOT_Z0, P.LAUNCHER_DART_SLOT_Z1))
    # Horizontal foot on the cradle floor (Z150) with 4x M3 clearance holes.
    fhw = P.LAUNCHER_FOOT_HALF_W
    foot = box(-fhw, fhw, P.LAUNCHER_FOOT_Y0, P.LAUNCHER_FOOT_Y1,
               P.LAUNCHER_MOUNT_Z0, P.LAUNCHER_FOOT_Z1)
    for x in (-23.5, 23.5):
        for y in (30.0, 46.0):
            foot = foot.cut(cyl(x, y, P.M3_CLEAR_D / 2.0, P.LAUNCHER_MOUNT_Z0 - 1.0,
                                P.LAUNCHER_FOOT_Z1 + 1.0))
    body = body.union(foot)
    # Single-shot U-channel: floor + two side rails from rear Y0 to just
    # behind the flywheels (Y=63); the dart is pinched by the wheels at Y63.5.
    floor = box(-x_guide, x_guide, P.DART_GUIDE_Y0, P.DART_GUIDE_Y1,
                P.DART_GUIDE_FLOOR_Z0, P.DART_GUIDE_FLOOR_Z1)
    body = body.union(floor)
    for sx in (-1.0, 1.0):
        xa, xb = sorted((sx * P.DART_GUIDE_SIDE_INNER_X, sx * x_guide))
        rail = box(xa, xb, P.DART_GUIDE_Y0, P.DART_GUIDE_Y1,
                   P.DART_GUIDE_SIDE_Z0, P.DART_GUIDE_SIDE_Z1)
        body = body.union(rail)
    return body


@lru_cache(maxsize=1)
def camera_mount():
    """Eye-module carrier bolted on the cradle bridge; holds camera + LED ring.

    Camera lens axis +Y at X=+22; WS2812 ring axis +Y at X=-22; eye height
    Z=EYE_Z=282 mm.  The printed carrier is a crossbar with two arms and M2
    holes; front mounting face is Y=5.5 (set back so camera/LED envelopes
    clear the shell inner wall through the full -10..+20 deg tilt sweep).
    """
    # Front face Y=5.5; bar Y1.5-5.5; arms follow; refs mount at Y>=5.5.
    bar = box(-29.0, 29.0, 1.5, 5.5, 272.0, 292.0)
    mount = bar
    # Two arms down to the cradle bridge top (Z=248); one per side.
    for sx in (-1.0, 1.0):
        xa, xb = sorted((sx * 24.0, sx * 29.0))
        pts = [(0.0, 248.0), (5.5, 248.0), (5.5, 288.0), (2.5, 288.0), (0.0, 258.0)]
        mount = mount.union(prism_yz(pts, xa, xb))
    # M2 mounting holes for camera module (right) and LED ring (left).
    holes = [
        (P.CAMERA_SLIT_X - 8.0, P.EYE_Z - 7.0),
        (P.CAMERA_SLIT_X + 8.0, P.EYE_Z - 7.0),
        (P.CAMERA_SLIT_X - 8.0, P.EYE_Z + 7.0),
        (P.CAMERA_SLIT_X + 8.0, P.EYE_Z + 7.0),
        (P.LED_SLIT_X, P.EYE_Z - 10.0),
        (P.LED_SLIT_X, P.EYE_Z + 10.0),
    ]
    for hx, hz in holes:
        mount = mount.cut(cyl_y(hx, hz, P.M2_CLEAR_D / 2.0, 0.5, 6.5))
    return mount


# ---------------------------------------------------------------------------
# Front apron
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def front_apron():
    """Removable white front petal fairing Z 25-132, ~2.5 mm thick."""
    profile = [
        (25.0, 7.0), (30.0, 18.0), (42.0, 29.0), (62.0, 35.0),
        (88.0, 38.5), (106.0, 36.5), (120.0, 32.5), (132.0, 23.0),
    ]
    pts = [(-w, z) for z, w in profile] + [(w, z) for z, w in reversed(profile)]
    apron = prism_xz(pts, P.APRON_Y0, P.APRON_Y1)
    # Lightening/inset lines on the face (shallow grooves, 1 mm deep).
    for x in (-12.0, 0.0, 12.0):
        apron = apron.cut(box(x - 1.0, x + 1.0, P.APRON_Y1 - 0.9, P.APRON_Y1 + 0.5, 42.0, 118.0))
    # Two small magnet/clip holes near the top edge.
    for x in (-15.0, 15.0):
        apron = apron.cut(cyl_y(x, 122.0, 1.6, P.APRON_Y0 - 1.0, P.APRON_Y1 + 1.0))
    return apron


# ---------------------------------------------------------------------------
# Fit coupon
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def fit_coupon():
    """90 x 70 x 8 mm calibration coupon for bearings, shafts and servos."""
    w, d, h = P.COUPON_SIZE
    c = rounded_slab(w, d, 0.0, h, 5.0)
    # 608ZZ blind pocket (diameter 22.15, depth 7.1) with push-out hole.
    c = c.cut(cyl(-28.0, 18.0, P.B608_POCKET_D / 2.0, 0.9, 8.2))
    c = c.cut(cyl(-28.0, 18.0, 4.1, -0.2, 1.0))
    # M3 clearance and pilot holes; M2 clearance; 8 mm shaft clearance.
    c = c.cut(cyl(-4.0, 24.0, P.M3_CLEAR_D / 2.0, -0.2, 8.2))
    c = c.cut(cyl(8.0, 24.0, P.M3_PILOT_D / 2.0, -0.2, 8.2))
    c = c.cut(cyl(22.0, 24.0, P.SHAFT_HOLE_D / 2.0, -0.2, 8.2))
    c = c.cut(cyl(34.0, 24.0, P.M2_CLEAR_D / 2.0, -0.2, 8.2))
    # MG996R body pass-through gauge 41.2 x 20.2 mm.
    c = c.cut(box(-20.6, 20.6, -10.1, 10.1, -0.2, 8.2).translate((-18.0, -14.0, 0.0)))
    # SG90 body pass-through gauge 23.0 x 12.4 mm.
    c = c.cut(box(-11.5, 11.5, -6.2, 6.2, -0.2, 8.2).translate((26.0, -14.0, 0.0)))
    return c
