# OVIS-1 wireless protocol

Implementation:

- Tested Python reference: `software/ovis/protocol.py` (stdlib only; stdlib `unittest` suite).
- Firmware source: `firmware/ovis_sentry/include/protocol.h`, `src/protocol.cpp` (ArduinoJson-based;
  **UNCOMPILED/UNFLASHED** in this repo build). The two implementations target the same wire format;
  a cross-check on real hardware is still required.

## 1. Transport and framing

- Wi-Fi: ESP32-S3-WROOM CAM exposes a **WPA2 AP** (`OVIS-1-<last6MAC>` by default, password from
  `secrets.h`/config, single client `max_connection=1`). No station/STA mode, no cloud service.
- **Commands:** UDP to ESP32 port **4210**. One command per datagram, max **1024 bytes**.
- **Telemetry:** UDP from ESP32 port **4211** to the last valid sender IP, destination port
  **4211**, ~20 Hz (50 ms period).
- **Camera:** HTTP port 80 on the AP: `/` status page, `/stream` MJPEG
  (`multipart/x-mixed-replace; boundary=ovis1frame` firmware; read-only, no arm/fire controls).

### Frame layout

```
OVIS1|<crc32hex>|<compact-json>\n
```

- ASCII literal `OVIS1`, then `|`, then **8 lowercase hex** digits of IEEE CRC32, then `|`, then
  exact JSON bytes, then exactly one terminating LF (`0x0A`).
- Maximum total frame length 1024 bytes including LF.
- Body (everything before the final LF) must not contain CR/LF or extra `|` fields. Magic must
  be exactly `OVIS1`; CRC field exactly 8 lowercase hex `[0-9a-f]`.
- **CRC32:** standard IEEE 802.3/zlib CRC32 (init `0xFFFFFFFF`, reflected polynomial `0xEDB88320`,
  final XOR `0xFFFFFFFF`) over the **exact JSON bytes only** (not magic/pipes/newline). Python:
  `f"{zlib.crc32(json_bytes) & 0xFFFFFFFF:08x}"`. Firmware uses the same bitwise implementation.
- JSON must be a single compact JSON object; unknown keys are rejected by both the Python
  reference and firmware source, and forbidden-key scan happens first. The Python reference
  rejects duplicate keys and trailing data explicitly; ArduinoJson on-device duplicate/trailing
  behavior is a source-review/bench item (see `docs/OPEN_ISSUES.md`) and does not add a network
  arm/fire path. JSON `NaN`/`Infinity` are rejected; Python `compact_json` emits sorted keys with
  `,`/`:` separators and UTF-8.

### Example command (tested in Python)

```
OVIS1|6770bab5|{"flaps":"open","hb":true,"mode":"manual","pan":15.0,"seq":1,"tilt":5.0,"token":"0123456789abcdef","v":1,"walk":"forward"}
```

The LF terminator is appended by `encode_frame`; the example above shows the complete datagram
with trailing newline. Token `0123456789abcdef` is an example; real tokens are random per boot.

## 2. Command JSON

Required fields: `v`, `seq`, `token`, `mode`, `pan`, `tilt`, `flaps`, `hb`.
Optional field: `walk` (default `"none"`).

| Field | Type | Range / values | Notes |
|---|---|---|---|
| `v` | int | exactly `1` | Protocol version |
| `seq` | uint32 int | 0…4294967295 | Strictly increasing wrap-aware per boot; duplicate/stale rejected |
| `token` | string | 16 lowercase hex `[0-9a-f]{16}` | Fresh random boot token, printed on serial and telemetry; command must match |
| `mode` | string | `stow` / `manual` / `track` | `stow` sets aim 0/0, wings closed; walking only in `manual` |
| `pan` | number | −80.0 … +80.0° | finite; firmware clamps too |
| `tilt` | number | −10.0 … +20.0° | finite; firmware clamps too |
| `flaps` | string | `closed` / `open` | Wings closed on boot/freeze/E-stop |
| `hb` | bool | true/false | `true` refreshes the 300 ms link heartbeat on an accepted command |
| `walk` | string (optional) | `none` / `forward` / `back` / `turn_left` / `turn_right` / `halt` | Manual-only edge-triggered mobility request; default `none` |

**Forbidden keys:** any JSON object key whose trimmed, lower-cased form is `arm`, `fire`,
`trigger`, or `shoot` is rejected **at any nesting depth** (inside objects or arrays) before
field validation. There is intentionally **no** builder parameter or controller method for
network arm/fire/shoot; `build_command_json` never emits these keys. Extra/unknown fields are
also rejected so no undocumented command channel can be added accidentally.

### Validation order (Python & firmware intent)

1. Datagram length/final LF/no embedded CR/LF/pipe; magic; 8 lowercase CRC hex; CRC matches.
2. JSON parses to an object with valid syntax/types; forbidden-key recursive scan.
3. Required fields present, no extra fields; types/ranges: `v=1`, `seq` uint32 integer, token
   format, mode, finite pan/tilt in limits, flaps enum, `hb` bool, optional walk enum.
4. Stateful receiver checks **token equality** (constant-time compare in Python) and
   **sequence strictly newer** than last accepted (uint32 wrap-aware: accepted if
   `0 < (seq - last) mod 2^32 < 2^31`). Rejected frames do not update `last_seq`.

Rejections are ignored for control; firmware increments `rx_errors` and reports `last_error` in
telemetry. No partial application occurs.

## 3. Safety semantics of accepted commands

- Accepted commands may only change `mode`, aim `pan`/`tilt`, `flaps`, and in manual mode a
  **fresh edge** of `walk` direction/`halt`. They cannot arm, fire, spin the flywheel motors,
  move the feed/pusher servo, or bypass E-stop/heartbeat/ARM state.
- A valid command with `hb:true` refreshes heartbeat. It does not arm by itself; physical ARM
  off→on cycle is still required.
- **Edge-triggered walk:** a direction request starts one step only when previous accepted walk
  state was not that direction; while a step is active, at most one direction is queued.
  `halt` aborts/settles. Leaving `manual`, ARM off, E-stop, link loss, or abort clears queue and
  settles; no auto-resume.
- **Heartbeat timeout >300 ms:** telemetry `heartbeat_fault=true`, `link=false`, aim frozen
  (`pan`/`tilt` null in telemetry; servo holds last pulse), wings closed, flywheel motors off,
  feed/pusher rest, walking settles, disarmed; any active launch aborts immediately; reconnect
  alone does not arm/resume. Fresh heartbeat + ARM off→on cycle required.
- Tracking never sends walk commands; detection/tracking modules have no walk or launch/fire path.

## 4. Telemetry JSON

Telemetry uses the same `OVIS1|crc32|json\n` framing (payload is compact JSON object sent at
~20 Hz to sender IP:4211). Example minimal frame:

```
OVIS1|c7f47f26|{"seq":7,"state":"DISARMED","token":"0123456789abcdef","v":1}
```

Reference parser `protocol.parse_telemetry` verifies framing/JSON/object; telemetry is
informational, not safety authority.

Fields emitted by planned firmware (uncompiled source) and/or simulator:

| Field | Meaning |
|---|---|
| `v`, `seq`, `ts_ms`, `token`, `boot_token`, `fw` | version, telemetry counter, uptime ms, boot token, firmware version string |
| `state`, `armed`, `estop`, `estop_latched` | `DISARMED`/`ARMED`/`ESTOP`; logic states |
| `flywheel_on`, `feed_active`, `launch_phase`, `launch_remaining_ms` | twin-flywheel launch sequence status: `launch_phase` is `idle`/`spinup`/`feed`/`coast`; `flywheel_on` true during spinup 350 ms + feed 250 ms + coast 150 ms; `feed_active` true only during feed 250 ms; remaining time in phase/sequence per firmware source (uncompiled; verify semantics on hardware) |
| `shots`, `fire_release_required` | shot counter (increments when feed phase starts) and held-FIRE release requirement |
| `link`, `heartbeat_fault`, `freeze_aim` | heartbeat freshness/fault and aim freeze |
| `mode`, `pan`, `tilt`, `flaps` | current network-requested mode/aim/flaps (`pan`/`tilt` null when frozen) |
| `walk_state`, `walk_kind`, `walk_steps`/`walk_step_count` | gait phase (`idle`, `disc_down`, `swing_air`, `disc_up`, `push`, `settled`, `recover_home`, `recover_up`), active direction, completed steps |
| `walk_disc_down` and alias `disc_down` | belly disc support target |
| `walk_hip_targets` and alias `walk_hip_deg` | `{front_right, front_left, rear}` target degrees |
| `walk_moving_hips`, `walk_stagger_ms`, `walk_manual_only` | active hip names, 100 ms stagger, manual-only flag |
| `camera_ok`, `ap_clients`, `rx_ok`, `rx_errors`, `last_error` | firmware diagnostics (firmware source only) |

The Python simulator also emits related fields (`walk_hip_deg`, `disc_down`, `walk_hip_targets`,
`walk_moving_hips`, etc.); tests cover descriptive names and the convenience aliases. Firmware
telemetry includes both `walk_steps`/`walk_step_count` and `walk_hip_targets`/`walk_hip_deg` plus
`walk_disc_down`/`disc_down`.

## 5. Protocol tests (run in this repo, host Python only)

Run:

```bash
PYTHONPATH=software python3 -m unittest discover -s software/tests -v
```

Coverage includes CRC/frame round trips, corrupted CRC/truncation/bad magic, token generation/
mismatch, sequence wrap/duplicate/stale, ranges/enums, forbidden keys at top level and nested
objects/lists, case/whitespace variants, telemetry parsing, no network arm/fire/launch path,
one-press FIRE latched launch-sequence rules (spinup/feed/coast, hold no-repeat, press-while-active
ignored, abort on E-stop/heartbeat/ARM loss), heartbeat/E-stop/ARM cycles, walking edge/stagger/
abort/settle/no tracking→walk path. The suite currently has **95 tests** (all passing on the host).

**Not verified:** firmware protocol parser compile/behavior on ESP32, UDP socket/Wi-Fi timing,
MJPEG stream, drop/latency, or 20 Hz telemetry on hardware. All are unrun.
