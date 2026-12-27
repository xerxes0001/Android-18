"""Reference (non-printed) component envelopes and placements for OVIS-1.

Every dimension here is a *modelling reference*, not a claim that a purchased
part was measured.  Servo/board/camera envelopes must be checked against the
actual parts before printing; the fit coupon covers the critical servo,
bearing and shaft fits.  Front = +Y, robot right = +X, up = +Z, origin on the
floor at the pan axis.
"""
from __future__ import annotations

from functools import lru_cache
from dataclasses import dataclass

import cadquery as cq

import params as P
from util import box, cyl, cyl_x, cyl_y


@dataclass
class Ref:
    name: str
    shape: cq.Workplane
    category: str
    mass_g: float
    material: str = "reference"
    note: str = ""


# ---------------------------------------------------------------------------
# Servo envelopes
# ---------------------------------------------------------------------------


def _mg996r_height_case(cx: float, cy: float, z_case0: float, shaft_down: bool = True):
    """Vertical MG996R: 19.7 x 40.7 footprint, 36 mm case + 6.9 mm spline.

    The output shaft is offset 10.5 mm from the body centre along the long
    axis (standard MG996R layout assumption).
    """
    z0 = z_case0
    z1 = z0 + P.MG996R_CASE_H
    case = box(cx - P.MG996R_BODY[1] / 2.0, cx + P.MG996R_BODY[1] / 2.0,
               cy - P.MG996R_BODY[0] / 2.0, cy + P.MG996R_BODY[0] / 2.0,
               z0, z1)
    if shaft_down:
        spline = cyl(cx, cy + 10.5, 3.0, z0 - P.MG996R_SPLINE_L, z0 + 0.2)
    else:
        spline = cyl(cx, cy + 10.5, 3.0, z1 - 0.2, z1 + P.MG996R_SPLINE_L)
    return case.union(spline)


@lru_cache(maxsize=1)
def pan_servo():
    """Pan MG996R standing in the base, shaft up through deck hole to horn."""
    # Case 19.7 (X) x 40.7 (Y) x 36 (Z), Z80-116; shaft axis at (0,0).
    body = _mg996r_height_case(0.0, -10.5, 80.0, shaft_down=False)
    spline = cyl(0.0, 0.0, 3.0, 116.0, 122.9)
    horn = cyl(0.0, 0.0, 12.0, 118.5, 122.0)
    return Ref("pan_mg996r", body.union(spline).union(horn), "servo", 55.0,
               "MG996R", "vertical; case Z80-116, spline/horn into turntable pocket")


@lru_cache(maxsize=1)
def tilt_servo():
    """Right-side tilt MG996R, case outside right yoke arm, spline inward."""
    # Case height 36 along X: x40-76; cross-section Y19.7 x Z40.7 (axis Z205).
    case = box(40.0, 40.0 + P.MG996R_CASE_H, -P.MG996R_BODY[1] / 2.0, P.MG996R_BODY[1] / 2.0,
               P.TILT_AXIS_Z - P.MG996R_BODY[0] / 2.0, P.TILT_AXIS_Z + P.MG996R_BODY[0] / 2.0)
    spline = cyl_x(0.0, P.TILT_AXIS_Z, 3.0, 40.0 - P.MG996R_SPLINE_L, 40.2)
    return Ref("tilt_mg996r", case.union(spline), "servo", 55.0, "MG996R",
               "direct coaxial on right yoke arm; case inside right wing; spline through arm into cradle pivot")


@lru_cache(maxsize=1)
def feed_servo():
    """Feed/pusher MG996R lying on cradle bridge, shaft along +X, Z248-267.7."""
    case = box(-21.0, 15.0, -38.85, 1.85, 248.0, 248.0 + P.MG996R_BODY[1])
    spline = cyl_x(-18.5, 248.0 + P.MG996R_BODY[1] / 2.0, 3.0, 15.0, 15.0 + P.MG996R_SPLINE_L)
    return Ref("feed_mg996r", case.union(spline), "servo", 55.0, "MG996R",
               "on cradle bridge Z248; horn/pushrod to single-dart feed; +5 V gated by ARM relay")


@lru_cache(maxsize=1)
def wing_servos():
    refs = []
    for side, sx in (("right", 1.0), ("left", -1.0)):
        hx = sx * P.WING_HINGE_X
        hy = P.WING_HINGE_Y
        # SG90 case: 22.8 (X) x 12.2 (Y) x 22.5 (Z), below the wing.
        case = box(hx - P.SG90_BODY[0] / 2.0, hx + P.SG90_BODY[0] / 2.0,
                   hy - P.SG90_BODY[1] / 2.0, hy + P.SG90_BODY[1] / 2.0,
                   125.5, 125.5 + P.SG90_CASE_H)
        spline = cyl(hx, hy, 2.45, 148.0, 155.8)
        horn = cyl(hx, hy, 6.0, 155.8, 157.8)
        refs.append(Ref(f"wing_sg90_{side}", case.union(spline).union(horn), "servo", 9.0,
                        "SG90", "vertical at hinge, below wing; horn/coupler reaches wing barrel bottom"))
    return refs


@lru_cache(maxsize=1)
def hip_servos():
    refs = []
    rc = 47.5
    for name in ("front_right", "front_left", "rear"):
        ang = P.WALK_HIP_ANGLES_DEG[name]
        a = __import__("math").radians(ang)
        cx, cy = rc * __import__("math").cos(a), rc * __import__("math").sin(a)
        # Vertical case 36 mm, Z80-116; footprint 19.7 radial x 40.7 tangential.
        case = (cq.Workplane("XY")
                .box(P.MG996R_BODY[1], P.MG996R_BODY[0], P.MG996R_CASE_H)
                .rotate((0, 0, 0), (0, 0, 1), ang)
                .translate((cx, cy, 80.0 + P.MG996R_CASE_H / 2.0)))
        hx, hy = P.hip_xy(name)
        spline = cyl(hx, hy, 3.0, 73.1, 80.2)
        horn = cyl(hx, hy, 10.0, 64.0, 73.1)
        refs.append(Ref(f"hip_mg996r_{name}", case.union(spline).union(horn), "servo", 55.0,
                        "MG996R", "vertical inside walking base; spline down to hip coupler"))
    return refs


@lru_cache(maxsize=1)
def disc_servo():
    """Disc MG996R under-slung horizontal, shaft along +X at z49.15."""
    case = box(-18.0, 18.0, 3.65, 44.35, 39.3, 39.3 + P.MG996R_BODY[1])
    spline = cyl_x(24.0, 49.15, 3.0, 18.0, 18.0 + P.MG996R_SPLINE_L)
    return Ref("disc_mg996r", case.union(spline), "servo", 55.0, "MG996R",
               "under-slung below base floor; case Z39.3-59.0, shaft +X to crank")


# ---------------------------------------------------------------------------
# Bearings, shafts, guide hardware, ballast
# ---------------------------------------------------------------------------


def _ring_x(y, z, r_out, r_in, x0, x1):
    return cyl_x(y, z, r_out, x0, x1).cut(cyl_x(y, z, r_in, x0 - 1.0, x1 + 1.0))


@lru_cache(maxsize=1)
def tilt_bearing():
    return Ref("tilt_608zz_left", _ring_x(0.0, P.TILT_AXIS_Z, P.B608_OD / 2.0, P.B608_ID / 2.0, -43.0, -36.0),
               "bearing", 12.0, "608ZZ steel")


@lru_cache(maxsize=1)
def hip_bearings():
    refs = []
    for name in ("front_right", "front_left", "rear"):
        hx, hy = P.hip_xy(name)
        for i, (z0, z1) in enumerate(P.WALK_BEARING_Z):
            ring = (cyl(hx, hy, P.B608_OD / 2.0, z0, z1)
                    .cut(cyl(hx, hy, P.B608_ID / 2.0, z0 - 1.0, z1 + 1.0)))
            refs.append(Ref(f"hip_608zz_{name}_{i+1}", ring, "bearing", 12.0, "608ZZ steel"))
    return refs


@lru_cache(maxsize=1)
def guide_rods_stowed():
    """Two Ø6 x 104 steel guide rods fixed to the belly disc lugs.

    Stowed: rods run from disc bottom Z8 to Z112 through the base bushings.
    At full extension they move down 18 mm with the disc (relative body), and
    the body lifts 10 mm in world coordinates; the rods remain engaged in the
    fixed bushings (Z59-82) throughout the stroke.
    """
    return [Ref(f"guide_rod_{i}", cyl(sx, 0.0, P.GUIDE_ROD_D / 2.0, 8.0, 112.0),
                "guide", 23.0, "steel rod Ø6")
            for i, sx in enumerate((-P.GUIDE_ROD_X, P.GUIDE_ROD_X))]


def _ballast_plate_shape():
    plate = cyl(0.0, 0.0, P.BALLAST_PLATE_R, 0.0, P.BALLAST_PLATE_T)
    for name in ("front_right", "front_left", "rear"):
        hx, hy = P.hip_xy(name)
        plate = plate.cut(cyl(hx, hy, P.BALLAST_HIP_HOLE_R, -1.0, P.BALLAST_PLATE_T + 1.0))
    for sx in (-1.0, 1.0):
        xa, xb = sorted((sx * P.BALLAST_ARM_NOTCH_X0, sx * 62.0))
        plate = plate.cut(box(xa, xb, -P.BALLAST_ARM_NOTCH_Y, P.BALLAST_ARM_NOTCH_Y,
                              -1.0, P.BALLAST_PLATE_T + 1.0))
    return plate


def ballast_plate_mass_g():
    vol = _ballast_plate_shape().val().Volume()  # mm^3
    return vol * P.BALLAST_STEEL_DENSITY / 1000.0


@lru_cache(maxsize=1)
def ballast_plate_walking():
    s = _ballast_plate_shape().translate((0.0, 0.0, 64.0))
    return Ref("ballast_200g_walking", s, "ballast", ballast_plate_mass_g(), "steel plate 3.0 mm",
               "Ø121 x 3.0 steel plate with hip-coupler holes and side-arm notches; ~200 g")


@lru_cache(maxsize=1)
def ballast_plate_stationary():
    s = _ballast_plate_shape().translate((0.0, 0.0, 63.5))
    return Ref("ballast_200g_stationary", s, "ballast", ballast_plate_mass_g(), "steel plate 3.0 mm",
               "same 200 g plate on stationary base floor (Z63.5-66.5)")


# ---------------------------------------------------------------------------
# Electronics reference boards (in base lower electronics layer Z67.5-79.5)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def electronics_refs():
    pca = Ref("pca9685", box(-31.0, 31.0, 7.5, 32.5, 67.25, 79.25), "electronics", 12.0,
              "PCA9685 16-ch", "base lower layer, above ballast plate, below servos")
    esp = Ref("esp32_s3_cam_board", box(-25.0, 25.0, -34.5, -9.5, 67.5, 75.5), "electronics", 18.0,
              "Freenove ESP32-S3-WROOM CAM", "envelope 50x25x8; camera head on FPC to cradle")
    shifter = Ref("74ahct125_level_shifter", box(-55.0, -35.0, -10.0, 5.0, 67.5, 75.5), "electronics", 5.0,
                  "74AHCT125 module", "LED ring data level shifter; ≤25% brightness in firmware")
    buck = Ref("buck_5v_3v3", box(35.0, 55.0, -10.0, 5.0, 67.5, 75.5), "electronics", 8.0,
               "buck converter module", "stack/module envelope assumption; verify against purchased board")
    motor_driver = Ref("dual_flywheel_motor_driver",
                       box(26.0, 50.0, -32.0, -14.0, 67.5, 75.5), "electronics", 12.0,
                       "dual H-bridge / dual MOSFET motor driver",
                       "base lower layer right-rear quadrant, clear of walking rear hip and ESP32; planning envelope 24x18x8; PWM from GPIO47, motor power from ARM/E-stop-gated rail; verify actual board")
    return [pca, esp, shifter, buck, motor_driver]


@lru_cache(maxsize=1)
def external_power_refs():
    """Unplaced / inline power-chain references, NOT inside the base.

    The fuse, E-stop switch, ARM relay and 5 V 5 A adapter sit in the external
    inline power path/leash; physical packaging is an open build check.
    """
    return [
        Ref("relay_arm_module", box(-P.RELAY_MODULE[0] / 2.0, P.RELAY_MODULE[0] / 2.0,
                                    -P.RELAY_MODULE[1] / 2.0, P.RELAY_MODULE[1] / 2.0,
                                    0.0, P.RELAY_MODULE[2]), "external_power", 25.0,
            "2-pole ARM relay module (DPST-NO planning)",
            "inline external/leash power pack; pole A feed +5 V, pole B motor driver VM; not modelled inside base"),
        Ref("fuse_5a", box(-10.0, 10.0, -10.0, 10.0, 0.0, 12.0), "external_power", 8.0, "5 A servo fuse holder",
            "inline external power pack; separate 6 A motor fuse is in motor adapter lead"),
    ]


# ---------------------------------------------------------------------------
# Camera / LED ring references on the tilting cradle
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def camera_refs():
    cam = Ref("camera_module_ov2640", box(P.CAMERA_SLIT_X - 10.0, P.CAMERA_SLIT_X + 10.0,
                                          5.5, 15.5, P.EYE_Z - 10.0, P.EYE_Z + 10.0),
              "camera", 10.0, "OV2640/OV5640 camera head",
              "behind right eye slit; FPC tail to ESP32 board in base")
    lens = Ref("camera_lens_tube", cyl_y(P.CAMERA_SLIT_X, P.EYE_Z, 6.0, 15.5, 27.5),
               "camera", 2.0, "lens barrel", "front element ~20 mm behind inner shell at Z282")
    ring = Ref("ws2812_ring", cyl_y(P.LED_SLIT_X, P.EYE_Z, P.WS2812_RING_OD / 2.0, 5.5, 9.5)
               .cut(cyl_y(P.LED_SLIT_X, P.EYE_Z, P.WS2812_RING_ID / 2.0, 4.5, 10.5)),
               "led", 5.0, "WS2812 16-LED ring Ø28/Ø18",
               "behind left eye slit on camera-mount bar; 74AHCT125 level shifted")
    return [cam, lens, ring]


@lru_cache(maxsize=1)
def launcher_motor_refs():
    """Two 5 V brushed DC motors side-by-side behind the flywheels (ASSUMPTION)."""
    refs = []
    for side, sx in (("left", -1.0), ("right", 1.0)):
        body = cyl_y(sx * P.FLYWHEEL_X, P.FLYWHEEL_AXIS_Z,
                      P.MOTOR_BODY_D / 2.0, P.MOTOR_Y0, P.MOTOR_Y1)
        refs.append(Ref(
            f"launcher_motor_{side}", body, "launcher_motor", 20.0,
            "5 V brushed DC motor",
            "130/180-class Ø20 x 22 mm planning envelope; shaft along +Y; "
            "one motor wired reversed for counter-rotation; weigh/measure actual motor",
        ))
    return refs


@lru_cache(maxsize=1)
def flywheel_refs():
    """Two counter-rotating flywheel envelopes around the dart path (ASSUMPTION)."""
    refs = []
    for side, sx in (("left", -1.0), ("right", 1.0)):
        wheel = cyl_y(sx * P.FLYWHEEL_X, P.FLYWHEEL_AXIS_Z,
                      P.FLYWHEEL_R, P.FLYWHEEL_Y0, P.FLYWHEEL_Y1)
        refs.append(Ref(
            f"flywheel_{side}", wheel, "flywheel", 5.0,
            "flywheel Ø26 x 9 mm",
            "counter-rotating rim each side of X=0; 11.6 mm dry gap pinches 12.7 mm foam dart",
        ))
    return refs


@lru_cache(maxsize=1)
def launcher_refs():
    """All non-printed twin-motor flywheel launcher references (tilt with cradle)."""
    return launcher_motor_refs() + flywheel_refs()


@lru_cache(maxsize=1)
def trim_ballast_ref():
    """Captive steel trim ballast in the cradle rear pocket (COM tuning)."""
    x0, x1, y0, y1, z0, z1 = P.TRIM_BALLAST_ZONE
    return Ref("trim_ballast_steel", box(x0, x1, y0, y1, z0, z1), "trim_ballast",
               P.TRIM_BALLAST_MASS_G, "steel ballast ~25 g",
               "captive trim mass in rear pocket to keep tilt cradle COM within 15 mm after redesigning the launcher as twin flywheels")


@lru_cache(maxsize=1)
def wing_hinge_pins():
    return [Ref(f"wing_hinge_pin_{side}", cyl(sx * P.WING_HINGE_X, P.WING_HINGE_Y, 1.6, 157.9, 276.2),
                "hinge_pin", 3.0, "3 mm steel/printed pin")
            for side, sx in (("right", 1.0), ("left", -1.0))]


# ---------------------------------------------------------------------------
# Walking test rig references
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def rig_dummy_weight():
    """1.3 kg secured dummy block inside the elevated rig tray."""
    mass_g = P.WALK_DUMMY_WEIGHT_KG * 1000.0
    # Fits inside the 154 x 114 x 27 tray cavity above the four servos.
    return Ref("rig_dummy_1p3kg", box(-60.0, 60.0, -42.5, 42.5, 119.0, 143.0),
               "rig_dummy", mass_g, "secured 1.3 kg dummy (steel/brick/water-equivalent)",
               "placed in dummy_weight_tray sitting at Z116 above four walking servos")


# ---------------------------------------------------------------------------
# Convenience lists
# ---------------------------------------------------------------------------


def stationary_refs(include_ballast=True, include_launcher=True, include_camera=True,
                    include_trim_ballast=True):
    refs = [pan_servo(), tilt_servo(), feed_servo(), tilt_bearing()]
    refs += wing_servos()
    refs += wing_hinge_pins()
    refs += electronics_refs()
    if include_ballast:
        refs.append(ballast_plate_stationary())
    if include_camera:
        refs += camera_refs()
    if include_launcher:
        refs += launcher_refs()
    if include_trim_ballast:
        refs.append(trim_ballast_ref())
    return refs


def walking_refs(include_ballast=True, include_launcher=True, include_camera=True,
                 include_trim_ballast=True):
    refs = [pan_servo(), tilt_servo(), feed_servo(), tilt_bearing()]
    refs += wing_servos()
    refs += wing_hinge_pins()
    refs += electronics_refs()
    refs += hip_servos()
    refs.append(disc_servo())
    refs += hip_bearings()
    refs += guide_rods_stowed()
    if include_ballast:
        refs.append(ballast_plate_walking())
    if include_camera:
        refs += camera_refs()
    if include_launcher:
        refs += launcher_refs()
    if include_trim_ballast:
        refs.append(trim_ballast_ref())
    return refs


def rig_refs():
    refs = [disc_servo()] + hip_servos() + hip_bearings() + guide_rods_stowed()
    refs.append(rig_dummy_weight())
    return refs
