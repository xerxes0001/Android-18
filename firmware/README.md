# OVIS-1 ESP32-S3-WROOM CAM firmware (source only)

> ## Verification status: **UNCOMPILED / UNFLASHED / UNBENCHED**
> This repository build host did **not** have PlatformIO or the ESP32-S3 toolchain installed,
> so the firmware was **not compiled, flashed, or run**. The source is a complete reference
> implementation of the required safety/protocol/walking logic, but treat it as source to
> review and bench-test — not as proven firmware. The Python reference model in
> `software/ovis/controller_model.py` is the executable, tested safety specification.

## Project layout

```
firmware/ovis_sentry/
  platformio.ini
  include/
    config.h             pin map, PWM channels, calibration pulse defaults, limits, timings
    secrets.h.example    copy to secrets.h (gitignored) to override AP_PASSWORD
    protocol.h           OVIS1 CRC32 framing declarations, command struct, receiver API
    safety.h             controller/sequencer declarations and state
    servos.h             PCA9685 bank declarations
  src/
    protocol.cpp         CRC32 framing, ArduinoJson validation, forbidden-key scan, seq/token
    safety.cpp           FIRE debounce, boot-disarmed ARM/E-stop/heartbeat state machine, WalkSequencer
    servos.cpp           PCA9685 16-ch PWM driver wrapper, trigger/wing/disc/hip mapping, hip slew
    main.cpp             AP + UDP 4210/4211 + MJPEG HTTP + camera + WS2812 LED + 20 Hz telemetry loop
```

Only one board is used: **Freenove ESP32-S3-WROOM CAM (FNK0085, ESP32-S3-WROOM-1, 8 MB PSRAM,
OV2640/OV5640)**. The **microSD slot must remain EMPTY** because GPIO38/39 are SD_CMD/SD_CLK and
are used for ARM/E-stop sense; the firmware never initializes the SD card.

## Pin map (resolved)

| Function | GPIO / bus | Notes |
|---|---|---|
| PCA9685 SDA | GPIO1 | 3.3 V logic I2C, address 0x40; pull-ups to 3.3 V |
| PCA9685 SCL | GPIO2 | 3.3 V logic I2C; replaces original direct pan/tilt PWM on GPIO1/2 |
| LED ring data | GPIO41 | → 74AHCT125 level shifter → WS2812 DIN; firmware brightness cap **63/255 = 24.7% (≤25%)** |
| Physical FIRE button | GPIO42 | button to GND, internal pull-up; pressed = LOW; debounced 30 ms; add 100 nF debounce cap near GPIO if needed |
| ARM sense | GPIO38 | divider from ARM-relay-switched 5 V trigger rail → ≤3.3 V; also SD_CMD (SD empty) |
| E-stop sense | GPIO39 | divider (10 kΩ top / 15 kΩ bottom → 3.0 V at 5.0 V, 3.15 V at 5.25 V, safely ≤3.3 V) from E-stop-switched 5 V servo rail: released/rail live=HIGH, E-stop/blown fuse/broken wire=LOW=ESTOP; also SD_CLK (SD empty) |
| PCA9685 ch 0 | Pan MG996R | signal only; +5 V from E-stop-switched servo rail |
| PCA9685 ch 1 | Tilt MG996R | signal only |
| PCA9685 ch 2 | Trigger MG996R | signal only; **+5 V physically switched by ARM relay NO contacts** |
| PCA9685 ch 3 / 4 | Left / right wing SG90 | signal only; closed on boot/freeze |
| PCA9685 ch 5 | Front-left hip MG996R | Phase 2 walking |
| PCA9685 ch 6 | Front-right hip MG996R | Phase 2 walking |
| PCA9685 ch 7 | Rear hip MG996R | Phase 2 walking |
| PCA9685 ch 8 | Belly-disc MG996R | Phase 2 walking |
| PCA9685 ch 9–15 | unused | leave unconnected |
| Spare / test pads | GPIO14, GPIO21, GPIO47 | original direct-PWM pins now free; unused in firmware |
| microSD | **EMPTY / not initialized** | GPIO38/39 conflict; never insert a card for this build |

### Why PCA9685 replaced direct PWM

The compact brief originally assigned direct PWM: pan GPIO1, tilt GPIO2, trigger GPIO14,
left wing GPIO21, right wing GPIO47. Adding four walking servos (3 hips + disc) exhausts the
Freenove ESP32-S3-WROOM CAM's free GPIOs: camera DVP uses GPIO4–18 (SIOD 4, SIOC 5, VSYNC 6,
HREF 7, Y4 8, Y3 9, Y5 10, Y2 11, Y6 12, PCLK 13, XCLK 15, Y9 16, Y8 17, Y7 18), GPIO38/39 are
SD/ARM/E-stop, GPIO41/42 are LED/FIRE, GPIO48 is onboard WS2812, and GPIO0/3/45/46 are strapping
pins. Moving **all nine servo PWM signals** to one **PCA9685 at I2C 0x40 on GPIO1/2** frees the
GPIOs, avoids LEDC timer/channel conflicts with camera XCLK, and lets the direct safety inputs
(GPIO38/39/41/42) stay unchanged. `config.h` uses 3.3 V PCA9685 VCC so PWM logic high is ≈3.3 V;
verify on the bench that the purchased MG996R/SG90 accept 3.3 V PWM before final assembly.
PCA9685 V+ may be tied to the 5 V servo rail, but the trigger servo +5 V still goes through the
ARM relay NO contacts only.

### Camera pin assumption — VERIFY AGAINST YOUR BOARD

`config.h` defines the DVP camera map:

```
PWDN -1, RESET -1, XCLK 15, SIOD 4, SIOC 5,
D7 16, D6 17, D5 18, D4 12, D3 10, D2 8, D1 9, D0 11,
VSYNC 6, HREF 7, PCLK 13
```

This matches the common Freenove/ESP32-S3 DVP mapping and avoids every brief-mandated GPIO, but
the exact FNK0085 board revision was **not physically inspected** in this build environment.
Confirm against the purchased board's schematic/silkscreen before flashing. If the camera fails
to initialize, telemetry reports `camera_ok=false`; UDP/safety remain up, but the MJPEG stream
returns HTTP 500 until the pin map/PSRAM config is corrected.

## Electrical safety assumptions (must be wired before power-up)

1. **Separate supplies:** 5 V 5 A adapter → 5 A fuse → latching NC E-stop → 5 V servo rail
   (2200 µF bulk capacitor near rail). A separate USB charger (5 V ≥ 2 A) powers the ESP32-S3 CAM,
   PCA9685 logic (VCC 3.3 V), and LED ring/74AHCT125. All 0 V rails meet at **one star ground**.
   E-stop hardware cuts **only** the servo rail; logic stays powered and reports ESTOP.
2. **ARM hardware gate:** ARM key/toggle feeds the 5 V relay module coil from the
   E-stop-switched servo rail. Relay NO contacts switch +5 V to the **trigger MG996R only**.
   ARM off → trigger servo unpowered; E-stop pressed → relay drops → trigger unpowered and
   GPIO38 falls. Pan/tilt/wings/hips/disc remain powered from the E-stop rail until E-stop.
3. **3.3 V-only logic inputs:** GPIO38/39/42 never see 5 V directly. Use resistor dividers /
   pull-ups as in `hardware/wiring/wiring.md`; verify with a meter before connecting the ESP32.
4. **FIRE** is a physical normally-open pushbutton wired between GPIO42 and GND; GPIO42 uses its
   internal pull-up, so pressed reads LOW. Add a 100 nF capacitor GPIO42–GND near the ESP32 for
   contact debounce in addition to the 30 ms firmware debounce. No network packet can arm or fire.
5. **E-stop sense** GPIO39: external divider from the **E-stop-switched 5 V servo rail** to ground
   (10 kΩ series + 15 kΩ lower, 1% resistors → 3.0 V at 5.0 V, 3.15 V at 5.25 V; verify with a
   meter that GPIO39 never exceeds 3.3 V). Servo rail present → HIGH ≈3.0 V; E-stop pressed,
   blown fuse, or broken sense wire → LOW → firmware latches/reports ESTOP (fail-safe). The
   15 kΩ lower resistor provides a defined LOW if the sense wire opens.

GPIO38 is the **ARM-sense** input (relay-switched trigger rail divided down), not a raw switch
contact. The controller requires seeing ARM sense **LOW while E-stop is released** (proving the
physical ARM path was off) before a later LOW→HIGH edge can arm. This prevents an E-stop release
with the ARM key still on from looking like a fresh arm edge. After boot, E-stop, or heartbeat
loss, cycle the physical ARM control off and back on with a fresh heartbeat and E-stop released.

## Safety / fire state machine (mirrors `software/ovis/controller_model.py`)

- **Boot:** all servos safe/rest (pan/tilt 0°, wings closed, trigger rest, hips 0°, disc stowed),
  **DISARMED**, no heartbeat. A boot-time high ARM sense does not arm; require the ARM cycle.
- **Network command:** after CRC/token/seq validation, can only set `mode` (`stow`/`manual`/
  `track`), aim (`pan` ±80°, `tilt` -10…+20°), wings (`closed`/`open`), and in **manual** mode
  an edge-triggered `walk` request. Any JSON key `arm`, `fire`, `trigger` or `shoot` at any depth
  (case-insensitive after trim) is rejected before other validation. No network arm/fire path.
- **Heartbeat:** a valid accepted command with `hb:true` refreshes the link timer. If >300 ms pass
  without a heartbeat: aim freezes at last commanded pulse, wings close, trigger drops, walking
  aborts/settles onto disc, controller disarms, and telemetry reports `heartbeat_fault=true`.
  Recovery requires fresh heartbeat **and** ARM off→on cycle; walking does not resume automatically.
- **ARM:** `ARMED` only after a valid ARM off→on sense edge with fresh heartbeat, E-stop released,
  ARM cycle proven, and no fault. ARM off mid-step aborts walking and settles the disc.
- **E-stop:** hardware cuts all servo power; firmware latches/reports `ESTOP` while logic stays up.
  Release + ARM cycle + fresh link required before motion; no auto re-arm.
- **FIRE:** one released→pressed edge (30 ms debounce) while `ARMED` + fresh heartbeat + no
  E-stop/fault starts exactly one **250 ms** trigger pull, then releases. Holding never repeats.
  If FIRE is held while arming, it must be released before a new press can fire.
  A physical FIRE press is still evaluated during a manual walking step (allowed by brief).
- **Walking (`WalkSequencer`):**
  - Manual mode + `ARMED` + fresh link + no E-stop only. Tracking never moves legs.
  - One fresh edge request = one step; while a step is active at most one direction is queued.
  - Phases: `idle → disc_down (250 ms) → swing_air (staggered hips) → disc_up (250 ms) →
    push (staggered hips) → idle`, plus `settled` / `recover_home` / `recover_up` paths.
  - Forward/back: front-right and front-left hips opposite signs (±35°), rear neutral; turn:
    all three hips same local sign (±35°) staggered 0/100/200 ms. Hip motion 350 ms, slew about
    100°/s; disc moves alone before/after hip motion.
  - `halt`, ARM off, E-stop, link loss or leaving manual mode mid-step → `settled`: freeze hips at
    current angles, keep/lower disc to support, clear queued request. E-stop physically cuts all
    servo power, so the mechanical over-centre/hard-stop holds the disc-supported pose.
  - Boot requires legs on neutral witness marks and disc retracted by hand (no homing switches);
    the firmware does not auto-home or hot-move legs at boot.

## Protocol and telemetry

- Command frames: `OVIS1|<8 lowercase hex IEEE CRC32>|<compact JSON>\n` to **UDP 4210**.
  Required JSON fields: `v` (1), `seq` (uint32 wrap-aware strictly increasing per boot),
  `token` (16 lowercase hex, fresh per boot and printed on serial), `mode`, `pan`, `tilt`,
  `flaps` (`closed`/`open`), `hb` (bool); optional `walk` (`none`/`forward`/`back`/`turn_left`/
  `turn_right`/`halt`, default `none`). Max frame 1024 bytes. Unexpected fields rejected.
- Telemetry: CRC-framed compact JSON sent from **UDP 4211** to the last valid command sender's
  `IP:4211` at ~20 Hz. Includes `seq`, `ts_ms`, `token`, `boot_token`, `state`, `armed`,
  `trigger`, `trigger_remaining_ms`, `shots`, `estop`, `estop_latched`, `link`,
  `heartbeat_fault`, `freeze_aim`, `fire_release_required`, `mode`, `pan`, `tilt`, `flaps`,
  `walk_state`, `walk_kind`, `walk_steps`, `walk_step_count`, `walk_disc_down`, `disc_down`,
  `walk_hip_targets`, `walk_hip_deg`, `walk_moving_hips`, `walk_stagger_ms`, `walk_manual_only`,
  `camera_ok`, `ap_clients`, `rx_ok`, `rx_errors`, `last_error`, `fw`.
- HTTP: WPA2 AP `OVIS-1-<last6MAC>` (password from `secrets.h`, default in `config.h`), port 80,
  `/` status page, `/stream` MJPEG (`multipart/x-mixed-replace`). AP configured `max_connection=1`
  for a single client; no arm/fire HTTP endpoints exist.
- LED ring: 16× WS2812, color indicates boot/disarmed/armed/walking/trigger/estop/heartbeat fault,
  brightness hard-capped at 63/255 (24.7%).

## Build / flash (when a toolchain is available)

```bash
# Install PlatformIO Core (not installed in this repo build environment)
python3 -m pip install --user platformio
cd firmware/ovis_sentry
cp include/secrets.h.example include/secrets.h   # edit AP password (>=8 chars)
pio run                 # NOT RUN HERE: uncompiled source
pio run -t upload       # NOT RUN HERE: do not flash/attach blaster until bench checks
pio device monitor -b 115200
```

`platformio.ini` pins library dependencies as target versions
(`Adafruit PWM Servo Driver Library`, `ArduinoJson`, `Adafruit NeoPixel`); the ESP32 Arduino
platform/board config targets `esp32-s3-devkitc-1` / `qio_opi` PSRAM and may need adjustment for
the exact FNK0085 board revision. **No build was performed here**; any compile errors are
unverified source issues to fix with the real toolchain.

### Static-review caveats to check with the real toolchain / device

- **ArduinoJson (^7.0.4) parser behavior:** the Python reference rejects duplicate JSON keys and
trailing non-JSON data explicitly. The ArduinoJson-based firmware source relies on the library
for parsing; duplicate keys/whitespace variants/trailing input and numeric coercion (e.g. `1.0`,
string numbers) must be covered in the packet-corpus bench test. The forbidden-key scan runs
before field validation and unknown fields are rejected, so no network arm/fire path is added
either way. Do not treat the firmware parser as equivalent to the tested Python parser until
that bench test passes.
- **Adafruit_PWMServoDriver (^3.0.0) API and Wire behavior:** `ServoBank::begin()` calls
`Wire.begin(GPIO1, GPIO2)` before and after `pwm_.begin()` in case the library re-initialises
`Wire` with board-default pins, then calls `setOscillatorFrequency()`/`setPWMFreq()`. Confirm on
the installed library version that `begin()` compiles/returns as expected, that GPIO1/2 remain the
active I2C pins, and that the expander responds at 0x40 before attaching servos.
- **Camera API / board pin map / PSRAM:** `esp_camera.h` fields (`pin_sccb_sda/scl`, `grab_mode`,
`fb_location`) and the assumed Freenove FNK0085 DVP pin map are source assumptions, not verified
against the purchased board; check board revision and compile against the pinned ESP32 platform.
- **Blocking/streaming paths:** the MJPEG `/stream` handler loops in the HTTP server task while
its HTTP client is connected; `loop()` remains non-blocking for safety/UDP, but stack, memory,
Wi-Fi and timing behavior (including heartbeat timing under stream load) are unmeasured. There is
no task watchdog/brown-out recovery in source yet.
- **3.3 V PWM and supply supervision:** PCA9685 VCC=3.3 V means 3.3 V PWM high; verify purchased
  MG996R/SG90 accept it and add a verified level solution without weakening interlocks if not.
- **Telemetry framing:** `last_error` is truncated to 160 chars so frames stay within 1024 bytes
  in normal cases; measure real telemetry frame length on device.
- **microSD:** no card detection/disable is implemented in software — the slot must be physically
  left empty.

## Required bench tests before live firing / walking (all UNRUN)

1. Power with servo horns **removed**: verify 3.3 V logic, 5 V servo rail, fuse, E-stop cuts servo
   rail while ESP32 stays powered and reports ESTOP (GPIO39 LOW), ARM relay cuts trigger +5 V only,
   dividers keep GPIO38/39 ≤3.3 V and GPIO42 pulls up to ≤3.3 V, PCA9685 address 0x40 detected,
   all 9 channels respond.
2. Serial/flash: confirm AP SSID, boot token, MJPEG `/stream`, UDP 4210/4211 frame parsing,
   token/seq/CRC rejection, forbidden-key rejection at nested depth, telemetry 20 Hz.
3. Safety matrix: boot with ARM high stays disarmed; boot FIRE held does not fire; E-stop latch +
   release + ARM cycle; heartbeat >300 ms freezes aim/closes wings/disarms; reconnect without ARM
   cycle stays disarmed; one FIRE press = exactly one 250 ms pulse; hold never repeats; fire while
   walking allowed under physical FIRE rules only.
4. Endpoint calibration with horn/linkage removed: pan ±80°, tilt -10…+20°, wings closed/open,
   trigger rest/pull (verify mechanical release with power off), hips ±35° neutral marks, disc
   42.5° stroke and hard stops; then repeat with linkages and current logging.
5. Walking rough-frame gate with 1.3 kg dummy weight (see `docs/WALKING.md`): lift, current/asag,
   over-centre hold, forward/back/turn speed/angle, link-loss settle, E-stop mid-step, thermal.
6. Camera aim/FOV check through right eye slit (lens is set back ~20 mm; vignette may narrow FOV),
   and single-client AP behavior; keep microSD slot empty.

See `docs/SAFETY.md`, `docs/PROTOCOL.md`, `docs/CALIBRATION.md`, `hardware/wiring/wiring.md` and
`docs/OPEN_ISSUES.md` for the complete design and open caveats.
