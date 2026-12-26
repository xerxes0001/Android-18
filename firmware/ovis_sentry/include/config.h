// OVIS-1 firmware configuration (source only; NOT compiled/flashed in this repo build).
#pragma once

#include <Arduino.h>

// Optional local secrets override (copy secrets.h.example -> secrets.h):
#if __has_include("secrets.h")
#include "secrets.h"
#endif

// ---------------- Safety / build status ----------------
// Boot disarmed, no network arm/fire path, physical FIRE only.
#define FW_VERSION "0.1.0-source-uncompiled"

// ------ Pin map: brief-mandated direct safety/status GPIOs (servo PWM is I2C PCA9685) ------
#define PIN_I2C_SDA       1     // PCA9685 SDA
#define PIN_I2C_SCL       2     // PCA9685 SCL
#define PIN_LED_RING      41    // WS2812 data through 74AHCT125 level shifter
#define PIN_FIRE_BUTTON   42    // physical FIRE button to GND, internal pull-up; pressed = LOW
#define PIN_ARM_SENSE     38    // divided ARM-switched trigger rail sense (also SD_CMD: microSD EMPTY)
#define PIN_ESTOP_SENSE   39    // divider from E-stop-switched 5 V servo rail: rail up=HIGH, E-stop/fuse loss=LOW (also SD_CLK: microSD EMPTY)
// Spare GPIOs reserved by brief: 14, 21, 47.
#define PIN_SPARE_14      14
#define PIN_SPARE_21      21
#define PIN_SPARE_47      47

// FIRE button and E-stop electrical levels (documented in docs/WIRING.md):
#define FIRE_PRESSED_LEVEL   LOW   // button to GND with internal pull-up
#define ESTOP_PRESSED_LEVEL  LOW   // servo rail down / broken sense wire reads LOW = ESTOP (fail-safe)
#define ARM_SENSE_ACTIVE     HIGH

// ---------------- PCA9685 servo driver ----------------
#define PCA9685_I2C_ADDR     0x40
#define PCA9685_OSC_HZ       27000000UL
#define SERVO_PWM_HZ         50

// PCA9685 channels: the single source of PWM for all 9 servos.
enum ServoChannel : uint8_t {
  CH_PAN = 0,
  CH_TILT = 1,
  CH_TRIGGER = 2,
  CH_WING_LEFT = 3,
  CH_WING_RIGHT = 4,
  CH_HIP_FRONT_LEFT = 5,
  CH_HIP_FRONT_RIGHT = 6,
  CH_HIP_REAR = 7,
  CH_BELLY_DISC = 8,
  CH_COUNT = 9,
  CH_UNUSED = 15
};

// Safe power-on pulse defaults (microseconds).  Calibrate every endpoint on the
// bench with servo horns removed before attaching linkages.
#define SERVO_US_MIN         500
#define SERVO_US_MAX        2500
#define SERVO_US_NEUTRAL    1500

#define PAN_US_PER_DEG        8.0f
#define PAN_CENTER_US      1500
#define TILT_US_PER_DEG       8.0f
#define TILT_CENTER_US     1500

// Trigger MG996R: hardware power-gated by ARM relay; logic pulses only on
// physical FIRE edge.  Keep mechanical stops so TRIGGER_REST_US fully releases.
#define TRIGGER_REST_US    1500
#define TRIGGER_PULL_US    1050

#define WING_CLOSED_US     1450
#define WING_OPEN_US       1650

#define HIP_US_PER_DEG        6.0f
#define HIP_CENTER_US      1500

// Belly disc crank: stowed ~98.5 deg, extended ~56.0 deg -> 42.5 deg stroke.
// Tune these two pulses to the actual crank/link hard stops on the rough rig.
#define DISC_STOW_US       1650
#define DISC_DOWN_US       1400

// ---------------- Timing / safety limits ----------------
#define HEARTBEAT_TIMEOUT_MS 300
#define FIRE_DEBOUNCE_MS      30
#define FIRE_PULL_MS         250
#define PAN_MIN_DEG         -80.0f
#define PAN_MAX_DEG          80.0f
#define TILT_MIN_DEG        -10.0f
#define TILT_MAX_DEG         20.0f

// Walking gait (Phase 2 addendum)
#define WALK_HIP_DEG          35.0f
#define WALK_TURN_DEG         35.0f
#define WALK_STAGGER_MS      100
#define WALK_DISC_MS         250
#define WALK_HIP_MOVE_MS     350

// ---------------- Wi-Fi AP + UDP + camera ----------------
#define AP_SSID_PREFIX       "OVIS-1-"
#ifndef AP_PASSWORD
#define AP_PASSWORD          "ovis1-turret"  // WPA2; >=8 chars. Override in secrets.h before deployment.
#endif
#define AP_CHANNEL           6
#define AP_MAX_CLIENTS       1

#define UDP_COMMAND_PORT     4210
#define UDP_TELEMETRY_PORT   4211
#define TELEMETRY_PERIOD_MS   50
#define MAX_FRAME_BYTES     1024

// LED ring: 74AHCT125 level shifts GPIO41 to 5 V; firmware caps brightness <=25%.
#define LED_RING_COUNT       16
#define LED_MAX_BRIGHTNESS   63   // 63/255 = 24.7%; hard cap in code <=63 (<=25%)

// Camera stream is WPA2 AP + single client only; no microSD because GPIO38/39
// are ARM/ESTOP sense and the SD slot must remain EMPTY.
// ASSUMPTION: verify this DVP pin map against the actual Freenove FNK0085
// board schematic/silkscreen before flashing.  Pins chosen avoid all brief-
// mandated GPIOs (1,2,38,39,41,42,14,21,47).
#define CAM_PIN_PWDN        -1
#define CAM_PIN_RESET       -1
#define CAM_PIN_XCLK        15
#define CAM_PIN_SIOD         4
#define CAM_PIN_SIOC         5
#define CAM_PIN_D7          16
#define CAM_PIN_D6          17
#define CAM_PIN_D5          18
#define CAM_PIN_D4          12
#define CAM_PIN_D3          10
#define CAM_PIN_D2           8
#define CAM_PIN_D1           9
#define CAM_PIN_D0          11
#define CAM_PIN_VSYNC        6
#define CAM_PIN_HREF         7
#define CAM_PIN_PCLK        13

#define CAM_FRAME_SIZE      FRAMESIZE_QVGA
#define CAM_JPEG_QUALITY     12
