# OVIS-1 ESP32-S3-WROOM CAM firmware (source only)

> ## Verification status: **UNCOMPILED / UNFLASHED / UNBENCHED**
> This repository build host did **not** have PlatformIO or the ESP32-S3 toolchain installed,
> so the firmware was **not compiled, flashed, or run**. The source is a complete reference
> implementation of the required safety/protocol/launch/walking logic, but treat it as source to
> review and bench-test — not as proven firmware. The Python reference model in
> `software/ovis/controller_model.py` is the executable, tested safety specification.

## Project layout

```
firmware/ovis_sentry/
  platformio.ini
  include/
    config.h             pin map, PWM channels, calibration pulse defaults, limits, launch timings
    secrets.h.example    copy to secrets.h (gitignored) to override AP_PASSWORD
    protocol.h           OVIS1 CRC32 framing declarations, command struct, receiver API
    safety.h             controller/sequencer declarations and state (launch + walking)
    servos.h             PCA9685 bank declarations
  src/
    protocol.cpp         CRC32 framing, ArduinoJson validation, forbidden-key scan, seq/token
    safety.cpp           FIRE debounce, boot-disarmed ARM/E-stop/heartbeat state machine,
                         latched launch sequence, WalkSequencer
    servos.cpp           PCA9685 16-ch PWM wrapper, feed/wing/disc/hip mapping, hip slew,
                         GPIO47 motor-driver PWM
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
| Physical FIRE button | GPIO42 | button to GND, internal pull-up; pressed = LOW; debounced 30 ms; add 100 nF debounce cap near GPIO |
| ARM sense | GPIO38 | divider from **ARM-relay-switched feed MG996R +5 V rail** (relay pole A NO) → ≤3.3 V; also SD_CMD (SD empty) |
| E-stop sense | GPIO39 | divider (10 kΩ top / 15 kΩ bottom → 3.0 V at 5.0 V, 3.15 V at 5.25 V, safely ≤3.3 V) from **E-stop-switched 5 V servo rail**: released/rail live=HIGH, E-stop/blown servo fuse/broken wire=LOW=ESTOP; also SD_CLK (SD empty) |
| Motor driver PWM/EN | GPIO47 | 3.3 V logic to dual H-bridge/MOSFET driver; **100 kΩ pulldown** at driver input to star GND so reset/floating = off; verify GPIO47 boot state, driver PWM=0=off, current rating and thermal behavior |
| PCA9685 ch 0 | Pan MG996R | signal only; +5 V from E-stop-switched servo rail |
| PCA9685 ch 1 | Tilt MG996R | signal only; +5 V from E-stop-switched servo rail |
| PCA9685 ch 2 | **Feed/pusher MG996R** | signal only; **+5 V physically switched by ARM relay pole A NO only**; rest `1500 µs`, push `1050 µs` during 250 ms feed phase |
| PCA9685 ch 3 / 4 | Left / right wing SG90 | signal only; closed on boot/freeze; E-stop-switched +5 V |
| PCA9685 ch 5 | Front-left hip MG996R | Phase 2 walking; E-stop-switched +5 V |
| PCA9685 ch 6 | Front-right hip MG996R | Phase 2 walking; E-stop-switched +5 V |
| PCA9685 ch 7 | Rear hip MG996R | Phase 2 walking; E-stop-switched +5 V |
| PCA9685 ch 8 | Belly-disc MG996R | Phase 2 walking; E-stop-switched +5 V |
| PCA9685 ch 9–15 | unused | leave unconnected |
| Spare / test pads | GPIO14, GPIO21 | unused in firmware; GPIO14 candidate future motor-rail sense divider |
| microSD | **EMPTY / not initialized** | GPIO38/39 conflict; never insert a card for this build |

### Why PCA9685 replaced direct PWM / GPIO47 repurposed

The compact brief originally assigned direct PWM: pan GPIO1, tilt GPIO2, trigger/feed GPIO14,
left wing GPIO21, right wing GPIO47. Adding four walking servos (3 hips + disc) exhausts the
Freenove ESP32-S3-WROOM CAM's free GPIOs: camera DVP uses GPIO4–18 (SIOD 4, SIOC 5, VSYNC 6,
HREF 7, Y4 8, Y3 9, Y5 10, Y2 11, Y6 12, PCLK 13, XCLK 15, Y9 16, Y8 17, Y7 18), GPIO38/39 are
SD/ARM/E-stop, GPIO41/42 are LED/FIRE, GPIO48 is onboard WS2812, and GPIO0/3/45/46 are strapping
pins. Moving **all nine servo PWM signals** to one **PCA9685 at I2C 0x40 on GPIO1/2** frees the
GPIOs, avoids LEDC timer/channel conflicts with camera XCLK, and lets the direct safety inputs
(GPIO38/39/41/42) stay unchanged. **GPIO47 is now the twin-flywheel motor-driver PWM/EN output**
(not a spare); it drives no servo directly. `config.h` uses 3.3 V PCA9685 VCC so PWM logic high
is ≈3.3 V; verify on the bench that the purchased MG996R/SG90 accept 3.3 V PWM. PCA9685 V+
may be tied to the 5 V servo rail, but the **feed/pusher MG996R +5 V still goes through relay
pole A only**; motor driver VM goes through relay pole B only.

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

1. **Three external supplies, single star ground (all adapters outside printed pod):**
   - **Servo rail:** external 5 V **5 A** adapter → **5 A fuse** → latching **2-pole NC E-stop
     pole A** → 5 V servo rail (+2200 µF near rail) → PCA9685 servo V+ (pan/tilt/wings/hips/disc)
     and ARM relay coil through the physical ARM switch.
   - **Motor rail:** separate external 5 V **≥6 A** motor adapter → **6 A fuse** → **E-stop pole
     B** → 5 V motor rail (+1500 µF low-ESR bulk + 100 nF across each motor) → **2-pole/DPST-NO
     ARM relay pole B NO** → motor driver VM → two counter-rotating 5 V brushed motors (one
     output/lead reversed for counter-rotation).
   - **Logic:** separate USB charger 5 V **≥2 A** → ESP32-S3 CAM, PCA9685 VCC (3.3 V), motor-
     driver logic (verify board voltage), 74AHCT125 and LED ring.
   E-stop hardware cuts **both** servo and motor rails; logic stays powered and reports `ESTOP`.
   **Open issue: motor fuse/E-stop pole B/motor rail is not separately sensed** — verify physically;
   optional future motor-rail divider to spare GPIO14 plus firmware check.
2. **ARM hardware gate (2-pole):** ARM key/toggle feeds the **2-pole/DPST-NO relay coil** from the
   E-stop-switched servo rail (with flyback diode; no GPIO can energize it). Relay **pole A NO**
   switches +5 V to the **feed/pusher MG996R only**; **pole B NO** switches E-stop motor rail to
   **motor driver VM only**. ARM off → feed servo and driver VM unpowered; E-stop pressed →
   relay drops → both unpowered, and GPIO38 falls. Pan/tilt/wings/hips/disc remain powered from
   the E-stop servo rail until E-stop. Verify coil/contact ratings/current.
3. **3.3 V-only logic inputs:** GPIO38/39/42/47 never see 5 V directly. Use the resistor
   dividers / pull-ups as in `hardware/wiring/wiring.md` and the 100 kΩ GPIO47 pulldown to star
   ground; verify with a meter before connecting the ESP32.
4. **FIRE** is a physical normally-open pushbutton wired between GPIO42 and GND; GPIO42 uses its
   internal pull-up, so pressed reads LOW. Add a 100 nF capacitor GPIO42–GND near the ESP32 for
   contact debounce in addition to the 30 ms firmware debounce. **No network packet can arm,
   spin the flywheel motors, move the feed/pusher or launch.**
5. **E-stop sense** GPIO39: external divider from the **E-stop-switched 5 V servo rail** to
   ground (10 kΩ series + 15 kΩ lower, 1% resistors → 3.0 V at 5.0 V, 3.15 V at 5.25 V; verify
   GPIO39 never exceeds 3.3 V). Servo rail present → HIGH ≈3.0 V; E-stop pressed, blown 5 A servo
   fuse, or broken sense wire → LOW → firmware latches/reports ESTOP (fail-safe). The 15 kΩ lower
   resistor provides a defined LOW if the sense wire opens. **Note:** motor 6 A fuse/E-stop pole B
   loss does not change GPIO39.

GPIO38 is the **ARM-sense** input (relay-switched **feed +5 V rail** divided down), not a raw
switch contact. The controller requires seeing ARM sense **LOW while E-stop is released** (proving
the physical ARM path was off) before a later LOW→HIGH edge can arm. This prevents an E-stop
release with the ARM key still on from looking like a fresh arm edge. After boot, E-stop, or
heartbeat loss, cycle the physical ARM control off and back on with a fresh heartbeat and E-stop
released.

## Safety / launch / walking state machine (mirrors `software/ovis/controller_model.py`)

- **Boot:** all servos safe/rest (pan/tilt 0°, wings closed, **feed rest 1500 µs**, hips 0°, disc
  stowed), **motor PWM/driver off**, **DISARMED**, no heartbeat. A boot-time high ARM sense does
  not arm; require the ARM cycle. FIRE held at boot does not launch until released + new press.
- **Network command:** after CRC/token/seq validation, can only set `mode` (`stow`/`manual`/
  `track`), aim (`pan` ±80°, `tilt` −10…+20°), wings (`closed`/`open`), and in **manual** mode an
  edge-triggered `walk` request. Any JSON key `arm`, `fire`, `trigger` or `shoot` at any depth
  (case-insensitive after trim) is rejected before other validation. **No network arm/fire/launch
  path.**
- **Heartbeat:** a valid accepted command with `hb:true` refreshes the link timer. If >300 ms pass
  without a heartbeat: **abort any active launch immediately** (motor PWM off, feed rest 1500 µs),
  aim freezes at last commanded pulse, wings close, walking aborts/settles onto disc, controller
  disarms, and telemetry reports `heartbeat_fault=true`. Recovery requires fresh heartbeat **and**
  ARM off→on cycle; launch/walking do not resume automatically.
- **ARM:** `ARMED` only after a valid ARM off→on sense edge with fresh heartbeat, E-stop released,
  ARM cycle proven, and no fault. ARM off mid-launch/mid-step aborts launch immediately (hardware
  relay drops feed +5 V and driver VM) and settles walking.
- **E-stop:** hardware 2-pole switch cuts **both** servo and motor +5 V rails; firmware latches/
  reports `ESTOP` while logic stays up. Release + ARM cycle + fresh link required before motion;
  no auto re-arm. Over-centre disc hold under power loss is unverified.
- **FIRE / launch:** one released→pressed edge (30 ms debounce) while `ARMED` + fresh heartbeat +
  no E-stop/fault starts **one latched 750 ms sequence**:
  1. **spin-up 350 ms:** motor driver on/PWM spin both flywheels; feed/pusher stays at rest;
  2. **feed 250 ms:** motors stay on; PCA ch2 feed MG996R pushes (`1050 µs`) one foam dart into the
     spinning nip; **shot counter increments when feed starts**;
  3. **coast 150 ms:** feed/pusher returns to rest (`1500 µs`); motors keep spinning to clear dart;
  4. **idle:** motors off (PWM=0), feed rest.
  Holding FIRE never repeats; a **new press during an active sequence is ignored**; releasing
  during spin-up still completes the latched launch; E-stop/heartbeat loss/ARM loss aborts
  immediately (motors off, feed rest). If FIRE is held while arming, release is required before a
  new press can launch. A physical FIRE press is still evaluated during a manual walking step
  (allowed; current/thermal and second 18 AWG motor pair/launcher-disabled walking caveats in
  `docs/WALKING.md`/`hardware/power/power_budget.md`). Timings 350/250/150 ms are planning
  assumptions, tunable only after bench measurement.
- **Walking (`WalkSequencer`):**
  - Manual mode + `ARMED` + fresh link + no E-stop only. Tracking never moves legs or launches.
  - One fresh edge request = one step; while a step is active at most one direction is queued.
  - Phases: `idle → disc_down (250 ms) → swing_air (staggered hips) → disc_up (250 ms) →
    push (staggered hips) → idle`, plus `settled` / `recover_home` / `recover_up` paths.
  - Forward/back: front-right and front-left hips opposite signs (±35°), rear neutral; turn:
    all three hips same local sign (±35°) staggered 0/100/200 ms. Hip motion 350 ms, slew about
    100°/s; disc moves alone before/after hip motion.
  - `halt`, ARM off, E-stop, link loss or leaving manual mode mid-step → `settled`: freeze hips at
    current angles, keep/lower disc to support, clear queued request, abort any launch. E-stop
    physically cuts both rails, so the mechanical over-centre/hard-stop must hold disc pose.
  - Boot requires legs on neutral witness marks and disc retracted by hand (no homing switches);
    firmware does not auto-home or hot-move legs at boot.

## Protocol and telemetry

- Command frames: `OVIS1|<8 lowercase hex IEEE CRC32>|<compact JSON>\n` to **UDP 4210**.
  Required JSON fields: `v` (1), `seq` (uint32 wrap-aware strictly increasing per boot),
  `token` (16 lowercase hex, fresh per boot and printed on serial), `mode`, `pan`, `tilt`,
  `flaps` (`closed`/`open`), `hb` (bool); optional `walk` (`none`/`forward`/`back`/`turn_left`/
  `turn_right`/`halt`, default `none`). Max frame 1024 bytes. Unexpected fields rejected.
- Telemetry: CRC-framed compact JSON sent from **UDP 4211** to the last valid command sender's
  `IP:4211` at ~20 Hz. Includes `seq`, `ts_ms`, `token`, `boot_token`, `state`, `armed`,
  **`flywheel_on`, `feed_active`, `launch_phase`, `launch_remaining_ms`, `shots`,
  `fire_release_required`**, `estop`, `estop_latched`, `link`, `heartbeat_fault`, `freeze_aim`,
  `mode`, `pan`, `tilt`, `flaps`, `walk_state`, `walk_kind`, `walk_steps`, `walk_step_count`,
  `walk_disc_down`, `disc_down`, `walk_hip_targets`, `walk_hip_deg`, `walk_moving_hips`,
  `walk_stagger_ms`, `walk_manual_only`, `camera_ok`, `ap_clients`, `rx_ok`, `rx_errors`,
  `last_error`, `fw`.
- HTTP: WPA2 AP `OVIS-1-<last6MAC>` (password from `secrets.h`, default in `config.h`), port 80,
  `/` status page, `/stream` MJPEG (`multipart/x-mixed-replace`). AP configured `max_connection=1`
  for a single client; no arm/fire/launch HTTP endpoints exist.
- LED ring: 16× WS2812, color indicates boot/disarmed/armed/launch/estop/heartbeat fault/walking,
  brightness hard-capped at 63/255 (24.7%).

## Build / flash (when a toolchain is available)

```bash
# Install PlatformIO Core (not installed in this repo build environment)
python3 -m pip install --user platformio
cd firmware/ovis_sentry
cp include/secrets.h.example include/secrets.h   # edit AP password (>=8 chars)
pio run                 # NOT RUN HERE: uncompiled source
pio run -t upload       # NOT RUN HERE: do not flash/power launcher or attach wheels until bench checks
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
  before field validation and unknown fields are rejected, so no network arm/fire/launch path is
  added either way. Do not treat the firmware parser as equivalent to the tested Python parser
  until that bench test passes.
- **Adafruit_PWMServoDriver (^3.0.0) API and Wire behavior:** `ServoBank::begin()` calls
  `Wire.begin(GPIO1, GPIO2)` before and after `pwm_.begin()` in case the library re-initialises
  `Wire` with board-default pins, then calls `setOscillatorFrequency()`/`setPWMFreq()`. Confirm on
  the installed library version that `begin()` compiles/returns as expected, that GPIO1/2 remain
  the active I2C pins, and that the expander responds at 0x40 before attaching servos.
- **GPIO47 motor driver/boot state:** verify GPIO47 is not driven by boot ROM/strapping or any
  board peripheral, that the 100 kΩ pulldown holds the chosen driver PWM/EN input LOW while the
  ESP32 is unpowered/reset, that PWM=0 really stops both motors, and that the driver accepts
  3.3 V logic, has flyback protection/adequate rating (planning ≥2.5 A continuous/channel, ≥5 A
  peak total; many TB6612FNG-class boards are marginal) and acceptable temperature. Verify one
  motor lead/output is reversed for counter-rotation. **Unverified.**
- **Camera API / board pin map / PSRAM:** `esp_camera.h` fields (`pin_sccb_sda/scl`, `grab_mode`,
  `fb_location`) and the assumed Freenove FNK0085 DVP pin map are source assumptions, not verified
  against the purchased board; check board revision and compile against the pinned ESP32 platform.
- **Blocking/streaming paths:** the MJPEG `/stream` handler loops in the HTTP server task while
  its HTTP client is connected; `loop()` remains non-blocking for safety/UDP/launch timing, but
  stack, memory, Wi-Fi and timing behavior (including heartbeat and 750 ms launch phase timing
  under stream load) are unmeasured. There is no task watchdog/brown-out recovery in source yet.
- **3.3 V PWM and supply supervision:** PCA9685 VCC=3.3 V means 3.3 V PWM high; verify purchased
  MG996R/SG90 accept it and add a verified level solution without weakening interlocks if not.
  Motor fuse/E-stop pole B/motor rail is not separately sensed in source/hardware.
- **Telemetry framing:** `last_error` is truncated to 160 chars so frames stay within 1024 bytes
  in normal cases; measure real telemetry frame length on device.
- **microSD:** no card detection/disable is implemented in software — the slot must be physically
  left empty.

## Required bench tests before live launching / walking (all UNRUN)

1. **Power-off/electrical check (wheels/horns/linkages removed):** verify 5 A servo and 6 A motor
   fuse continuity, **2-pole E-stop cuts both servo and motor rails** while ESP32 stays powered
   and reports ESTOP (GPIO39 LOW), **2-pole ARM relay coil** only from E-stop rail via physical
   ARM switch, **pole A cuts feed MG996R +5 V only**, **pole B cuts motor driver VM only**,
   pan/tilt/wings/hips/disc stay on E-stop servo rail, GPIO38/39 dividers ≤3.3 V and GPIO42/47
   pull-ups/pulldown safe, GPIO47 LOW at reset, PCA9685 address 0x40 detected, all 9 channels
   respond. Confirm **motor fuse/pole B loss is not sensed** and understand the failure mode.
   Verify 3.3 V logic, 5 V servo and motor rails, 2200 µF/1500 µF/100 nF caps, single star ground.
2. **Motor driver/motor direction (wheels removed, current-limited supply):** confirm driver
   PWM=0 off and PWM on runs both motors, measure start/run current/driver temperature, verify
   one motor reversed for counter-rotation, then (behind a guard/eye protection) fit retained/
   balanced Ø26×9 mm flywheels and verify no rub/vibration. Never run loose/damaged wheels.
3. **Feed/pusher:** with horns/linkage off, verify ch2 rest `1500 µs`/push `1050 µs`; attach
   linkage with dart **unloaded** and motors unpowered/disconnected; verify pusher returns fully
   to rest when ARM off/E-stop/boot, smooth travel/padded stops, ≥2× torque margin against
   measured push force, no binding/stall. Only then test one foam dart at a time.
4. **Serial/flash:** confirm AP SSID, boot token, MJPEG `/stream`, UDP 4210/4211 frame parsing,
   token/seq/CRC rejection, forbidden-key rejection at nested depth, telemetry 20 Hz and new
   launch fields.
5. **Safety matrix (launcher unloaded first, then guarded foam-only):** boot with ARM high stays
   disarmed; boot FIRE held does not launch; E-stop latch + release + ARM cycle; heartbeat >300 ms
   aborts launch (motors off/feed rest) and freezes aim/closes wings/disarms; reconnect without
   ARM cycle stays disarmed; one FIRE press = one latched **350 ms spin-up → 250 ms feed → 150 ms
   coast → idle** sequence; shots increment at feed start; holding never repeats; new press during
   active sequence ignored; release during spin-up completes latched launch; E-stop/ARM loss/
   heartbeat loss abort immediately; fire during walking allowed under physical FIRE rules with
   current/thermal checked (separate 6 A motor rail/second 18 AWG pair or launcher-disabled until
   re-rated).
6. **Servo endpoint calibration (horns/linkages removed first):** pan ±80°, tilt −10…+20°, wings
   closed/open, feed rest/push, hips ±35° neutral marks, disc 42.5° stroke and hard stops; then
   repeat with linkages and current logging. Calibrate per `docs/CALIBRATION.md`.
7. **Walking rough-frame gate with 1.3 kg dummy weight** (see `docs/WALKING.md`): lift,
   current/sag, over-centre power-off hold, forward/back/turn speed/angle, link-loss settle,
   E-stop mid-step, thermal; use the second 18 AWG motor pair and separate 6 A rail if testing
   launch during walking.
8. **Camera aim/FOV check** through right eye slit (lens is set back ~20 mm; vignette may narrow
   FOV), camera-to-launcher offset calibration (legacy field names `camera_to_blaster_*` retained),
   single-client AP behavior; keep microSD slot empty.

See `docs/SAFETY.md`, `docs/PROTOCOL.md`, `docs/CALIBRATION.md`, `hardware/wiring/wiring.md` and
`docs/OPEN_ISSUES.md` for the complete design and open caveats. **Non-lethal foam darts only; no
metal/hard projectiles or real firearm parts.**
