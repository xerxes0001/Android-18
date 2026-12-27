"""OVIS-1 parametric dimensions (mm) and design assumptions.

All dimensions in millimetres.  Angles in degrees.  Values marked ASSUMPTION
must be checked against purchased hardware or the rough walking rig before
final printing; see docs/OPEN_ISSUES.md.
"""
from __future__ import annotations

import math

# --- global envelope ------------------------------------------------------
TOTAL_HEIGHT = 300.0
SHELL_Z0 = 130.0
SHELL_Z1 = 300.0
SHELL_H = SHELL_Z1 - SHELL_Z0
SHELL_W = 150.0
SHELL_D = 140.0
SHELL_WALL = 2.0

# --- footprint / legs -----------------------------------------------------
FOOT_CIRCLE_D = 220.0
FOOT_RADIUS = FOOT_CIRCLE_D / 2.0
LEG_ANGLES_DEG = {"front_right": 30.0, "front_left": 150.0, "rear": 270.0}
LEG_ANGLES = tuple(LEG_ANGLES_DEG.values())
LEG_TOP_Z = 60.0
HIP_RADIUS = 48.0
LEG_PLAN_LENGTH = FOOT_RADIUS - HIP_RADIUS  # 62
FOOT_W = 34.0
FOOT_D = 26.0
FOOT_H = 8.0
PAD_POCKET_W = 28.0
PAD_POCKET_D = 20.0
PAD_THICK = 2.0

# --- base / pan -----------------------------------------------------------
BASE_OD = 130.0
BASE_R = BASE_OD / 2.0
BASE_Z0 = 60.0
BASE_Z1 = 120.0
BASE_WALL = 3.5
BASE_FLOOR_T = 3.5
BASE_TOP_T = 4.0

LAZY_OD = 80.0
LAZY_ID = 55.0
LAZY_H = 8.0
LAZY_Z0 = 120.0
LAZY_Z1 = LAZY_Z0 + LAZY_H

TURN_OD = 100.0
TURN_R = TURN_OD / 2.0
TURN_Z0 = 120.0
TURN_Z1 = 130.0
TURN_PLATE_T = 2.0
TURN_SKIRT_ID = 84.0

PAN_LIMIT_DEG = 80.0
TILT_MIN_DEG = -10.0
TILT_MAX_DEG = 20.0
TILT_AXIS_Z = 205.0

# --- shell profile --------------------------------------------------------
# (z, x-radius, y-radius): egg/ovoid with exact 170 mm height, 150 x 140
# max width/depth at mid-height. Bottom is truncated for the turntable.
SHELL_LEVELS = (
    (130.0, 48.0, 44.0),
    (142.0, 62.0, 57.0),
    (160.0, 71.0, 66.0),
    (180.0, 74.5, 69.5),
    (195.0, 75.0, 70.0),
    (225.0, 75.0, 70.0),
    (250.0, 69.0, 64.0),
    (270.0, 62.0, 57.0),
    (288.0, 48.0, 44.0),
    (296.0, 38.0, 35.0),
    (300.0, 28.0, 25.0),
)


def shell_radii(z: float, inset: float = 0.0) -> tuple[float, float]:
    """Linear interpolation of the shell ovoid radii at height z."""
    zs = [row[0] for row in SHELL_LEVELS]
    if z <= zs[0]:
        rx, ry = SHELL_LEVELS[0][1], SHELL_LEVELS[0][2]
    elif z >= zs[-1]:
        rx, ry = SHELL_LEVELS[-1][1], SHELL_LEVELS[-1][2]
    else:
        rx = ry = None
        for (z0, x0, y0), (z1, x1, y1) in zip(SHELL_LEVELS, SHELL_LEVELS[1:]):
            if z0 <= z <= z1:
                t = (z - z0) / (z1 - z0)
                rx = x0 + (x1 - x0) * t
                ry = y0 + (y1 - y0) * t
                break
    return max(0.5, rx - inset), max(0.5, ry - inset)


# Front service aperture (for the tilting launcher/eye cradle).
APERTURE_W = 78.0
APERTURE_Z0 = 134.0
APERTURE_Z1 = 265.0
APERTURE_R = 16.0

# Twin vertical eye slits in the upper front bridge.
EYE_SLIT_X = 22.0
EYE_SLIT_W = 10.0
EYE_SLIT_Z0 = 268.0
EYE_SLIT_Z1 = 296.0
EYE_Z = (EYE_SLIT_Z0 + EYE_SLIT_Z1) / 2.0
CAMERA_SLIT_X = +EYE_SLIT_X   # robot right = camera lens
LED_SLIT_X = -EYE_SLIT_X      # robot left = WS2812 ring

# --- wings ----------------------------------------------------------------
WING_OFFSET_INNER = 3.2   # clearance from shell outer surface (clears right tilt servo)
WING_OFFSET_OUTER = 5.7   # wing outer surface radial offset (2.5 mm thick)
WING_Z0 = 156.0
WING_Z1 = 278.0
WING_Y0 = -46.5
WING_Y1 = 30.0
WING_HINGE_X = 59.5
WING_HINGE_Y = -48.5
WING_OPEN_DEG = 23.8     # tuned by check to put open width near 210 mm
WING_CLOSED_MAX_X = 75.0 + WING_OFFSET_OUTER

# --- cradle / twin-motor flywheel launcher / yoke -------------------------
CRADLE_W = 71.0
CRADLE_HALF_W = CRADLE_W / 2.0
COUNTERWEIGHT_ZONE = (-16.0, 16.0, -65.0, -49.0, 168.0, 222.0)
FEED_SERVO_ZONE = (-20.5, 20.5, -35.0, 1.0, 248.0, 268.0)
EYE_MODULE_Y = 24.0
EYE_MODULE_Z = EYE_Z

# --- twin-motor counter-rotating flywheel launcher (ASSUMPTIONS) ----------
# Foam dart / pellet only: standard ~72 x 12.7 mm foam dart.  The two printed
# or moulded flywheels sit side-by-side on +Y axes, one each side of X=0, with
# a slightly smaller dry gap than the dart so the spinning rims pinch and
# accelerate the dart along +Y.  All dimensions below are planning envelopes
# and must be replaced with measured motor/flywheel/dart dimensions.
DART_D = 12.7
DART_LENGTH = 72.0
FLYWHEEL_OD = 26.0
FLYWHEEL_R = FLYWHEEL_OD / 2.0
FLYWHEEL_WIDTH = 9.0
FLYWHEEL_GAP = 11.6                 # 1.1 mm compression on a 12.7 mm foam dart
FLYWHEEL_X = FLYWHEEL_GAP / 2.0 + FLYWHEEL_R  # 18.8 mm from centreline
FLYWHEEL_AXIS_Z = TILT_AXIS_Z       # firing axis on tilt axis Z=205
FLYWHEEL_Y0 = 63.5
FLYWHEEL_Y1 = FLYWHEEL_Y0 + FLYWHEEL_WIDTH
FLYWHEEL_AXIS_Y = (FLYWHEEL_Y0 + FLYWHEEL_Y1) / 2.0
MOTOR_BODY_D = 20.0                 # 130/180-class brushed DC motor reference envelope
MOTOR_BODY_L = 22.0
MOTOR_Y0 = 41.0
MOTOR_Y1 = MOTOR_Y0 + MOTOR_BODY_L
MOTOR_BODY = (MOTOR_BODY_D, MOTOR_BODY_L)
LAUNCHER_MOUNT_Y0 = 38.0
LAUNCHER_MOUNT_Y1 = 42.0
LAUNCHER_MOUNT_HALF_W = 30.5
LAUNCHER_MOUNT_Z0 = 150.0
LAUNCHER_MOUNT_Z1 = 222.0
LAUNCHER_MOUNT_BORE_D = 21.2        # 0.6 mm radial clearance around 20 mm motor can
LAUNCHER_DART_SLOT_HALF_W = 7.0
LAUNCHER_DART_SLOT_Z0 = 198.3
LAUNCHER_DART_SLOT_Z1 = 211.7
LAUNCHER_FOOT_HALF_W = 27.5
LAUNCHER_FOOT_Y0 = 25.0
LAUNCHER_FOOT_Y1 = 50.0
LAUNCHER_FOOT_Z1 = 153.0
DART_GUIDE_Y0 = 0.0
DART_GUIDE_Y1 = 63.0
DART_GUIDE_SIDE_INNER_X = DART_D / 2.0 + 0.45   # 0.45 mm radial clearance
DART_GUIDE_SIDE_OUTER_X = 8.3
DART_GUIDE_FLOOR_Z0 = 197.5
DART_GUIDE_FLOOR_Z1 = 198.5
DART_GUIDE_SIDE_Z0 = 198.5
DART_GUIDE_SIDE_Z1 = 211.5
TRIM_BALLAST_ZONE = (-22.0, 22.0, -52.0, -44.0, 197.0, 206.0)
TRIM_BALLAST_MASS_G = 24.9          # calculated lead/steel bookkeeping trim in rear pocket

YOKE_BASE_R = 40.0
YOKE_BASE_Z0 = 130.0
YOKE_BASE_Z1 = 134.0
YOKE_ARM_L_X = (-43.0, -36.0)
YOKE_ARM_R_X = (36.0, 40.0)
YOKE_ARM_Y = 13.0

# --- apron ----------------------------------------------------------------
APRON_Z0 = 25.0
APRON_Z1 = 132.0
APRON_Y0 = 67.0
APRON_Y1 = 70.0
APRON_MAX_W = 78.0

# --- servos / bearings (ASSUMPTION: verify with purchased parts) ----------
MG996R_BODY = (40.7, 19.7, 42.9)   # overall L x W x H INCLUDING spline
MG996R_CASE_H = 36.0               # case height along shaft; spline adds ~6.9
MG996R_SPLINE_L = 6.9
SG90_CASE_H = 22.5                 # case; overall ~29 with spline
SG90_BODY = (22.8, 12.2, 22.5)     # case; ~29 overall w/ spline
B608_OD = 22.0
B608_ID = 8.0
B608_H = 7.0
B608_POCKET_D = 22.15
B608_POCKET_H = 7.1
SHAFT_D = 8.0
SHAFT_HOLE_D = 8.2
M3_CLEAR_D = 3.4
M3_PILOT_D = 2.6
M2_CLEAR_D = 2.4

# --- stationary legs ------------------------------------------------------
LEG_ROOT_R = 58.0
LEG_ROOT_Z = 60.0

# --- walking subsystem ----------------------------------------------------
WALK_HIP_ANGLES_DEG = LEG_ANGLES_DEG
WALK_HIP_BOSS_R = 14.5
WALK_HIP_BOSS_Z0 = 40.0
WALK_HIP_BOSS_Z1 = 60.0
WALK_BEARING_Z = ((42.0, 49.0), (52.0, 59.0))
WALK_HIP_SHAFT_Z0 = 28.0
WALK_HIP_SHAFT_Z1 = 74.0
WALK_LEG_HUB_Z0 = 28.0
WALK_LEG_HUB_Z1 = 40.0
WALK_LEG_HUB_R = 11.0
WALK_LEG_FOOT_Z0 = 0.0
WALK_LEG_FOOT_Z1 = 8.0

DISC_OD = 90.0
DISC_R = DISC_OD / 2.0
DISC_THICK = 10.0
DISC_Z_STOW_BOTTOM = 8.0
DISC_STROKE_DOWN = 18.0
DISC_LIFT_PAST_FEET = 10.0
DISC_STOW_TOP = DISC_Z_STOW_BOTTOM + DISC_THICK
GUIDE_ROD_X = 28.0
GUIDE_ROD_D = 6.0
GUIDE_ROD_CLEAR_D = 6.3
GUIDE_BUSHING_OD = 10.0
GUIDE_BUSHING_FLANGE_OD = 14.0
GUIDE_BUSHING_H = 23.0  # flange 3 + sleeve 20
GUIDE_BUSHING_FLANGE_T = 3.0
GUIDE_BRIDGE_Z0 = 62.0
GUIDE_BRIDGE_Z1 = 67.0
GUIDE_BUSHING_Z0 = 59.0   # flange bottom (bridge underside is 62)
GUIDE_BUSHING_Z1 = 82.0   # sleeve top
CRANK_RADIUS = 22.0
DISC_LINK_LENGTH = 35.0   # pin-centre length; fits crank r22 + 18 mm slider stroke
DISC_LINK_HOLE_D = 3.2
WALK_STAGGER_MS = 100
WALK_HIP_DEG = 35.0
WALK_TURN_DEG = 35.0
WALK_CYCLE_TARGET_S = (1.0, 1.5)
WALK_SPEED_TARGET_CMS = (2.0, 3.0)
WALK_TURN_TARGET_DEG = 20.0
WALK_DUMMY_WEIGHT_KG = 1.3
WALK_LEASH_LENGTH_M = 1.5

# --- fit coupon / print bed ------------------------------------------------
COUPON_SIZE = (90.0, 70.0, 8.0)
PRINTER_BED = (220.0, 220.0, 250.0)
PLA_PLUS_DENSITY = 1.24   # g/cm^3
PETG_DENSITY = 1.27       # g/cm^3
TPU_DENSITY = 1.21        # g/cm^3

# Approximate slicer mass factor relative to solid volume for the print
# settings in the brief (2 walls 15% infill; brackets 4 walls 30%).  This is
# a planning estimate, NOT a slicer result - label as estimate everywhere.
PRINT_MASS_FACTOR_SHELL = 0.32
PRINT_MASS_FACTOR_BRACKET = 0.48

# --- support triangle / COM -------------------------------------------------
# Equilateral triangle on circle R=110: inradius = R/2 = 55 mm.
SUPPORT_INRADIUS = FOOT_RADIUS / 2.0

# --- reference envelopes (approximate, not printed) -----------------------
ESP32_BOARD = (45.0, 20.0, 8.0)   # ASSUMPTION (with camera/headers ~50x25)
CAMERA_MODULE = (20.0, 10.0, 20.0)   # ASSUMPTION: compact OV2640 module, verify
WS2812_RING_OD = 28.0
WS2812_RING_ID = 18.0
RELAY_MODULE = (34.0, 25.0, 18.0)
PCA9685_BOARD = (62.0, 25.0, 12.0)
MOTOR_DRIVER_BOARD = (32.0, 18.0, 8.0)
BUCK_LED_SHIFTER = (20.0, 15.0, 8.0)
BALLAST_PLATE_R = 60.5
BALLAST_PLATE_T = 3.0
BALLAST_HIP_HOLE_R = 14.0
BALLAST_ARM_NOTCH_Y = 7.2
BALLAST_ARM_NOTCH_X0 = 19.5
BALLAST_STEEL_DENSITY = 7.85
BALLAST_ZONE = (-60.5, 60.5, -60.5, 60.5, 64.0, 67.0)

# --- rough walking rig ------------------------------------------------------
RIG_W = 190.0
RIG_D = 190.0
RIG_T = 8.0
RIG_TRAY_W = 160.0
RIG_TRAY_D = 120.0
RIG_TRAY_H = 30.0


def hip_xy(name: str) -> tuple[float, float]:
    a = math.radians(LEG_ANGLES_DEG[name])
    return HIP_RADIUS * math.cos(a), HIP_RADIUS * math.sin(a)


def foot_xy(name: str) -> tuple[float, float]:
    a = math.radians(LEG_ANGLES_DEG[name])
    return FOOT_RADIUS * math.cos(a), FOOT_RADIUS * math.sin(a)
