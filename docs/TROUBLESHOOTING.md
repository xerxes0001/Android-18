# OVIS-1 — troubleshooting

> Physical checks below are for the built machine. If smoke, heat, a burning smell, a jammed trigger or an uncontrolled servo occurs: press the latching E-stop, switch ARM off, unplug both 5 V supplies and keep the muzzle pointed at the backstop. Do not re-power a device that has blown a fuse until the fault is found.

## First-line safety triage

| Symptom | Likely cause | Action |
|---|---|---|
| Pod will not arm after boot | Boot state is always disarmed; ARM sense low | Verify ARM key on, relay clicks, GPIO38 divider ≈3.0 V at 5.0 V rail (must never exceed 3.3 V), fresh heartbeat present, then cycle ARM off→on |
| Telemetry shows `ESTOP` even with mushroom released | E-stop contacts open, fuse blown, 5 V adapter off, divider wiring open | Disconnect power; check 5 A fuse and adapter; measure 5 V after E-stop and divider voltage at GPIO39 |
| Link/heartbeat fault persists after reconnecting (`heartbeat_fault=true`, `link=false`, `DISARMED`) | No valid token/CRC/seq packets with `hb:true`, or ARM not cycled | Check AP join, token from serial, firewall/UDP 4210, seq increments monotonically; confirm fresh heartbeat, then ARM off→on |
| Servos twitch or ESP32 resets when panning/tilting | 5 V servo rail sag or shared ground missing | Check star ground, 2200 µF polarity, adapter current; measure rail under motion; never power servos from the ESP32 USB rail |
| All servos dead, but ESP32/WiFi/LEDs alive | PCA9685 not powered/outputting, I2C wiring, or microSD inserted | Check PCA VCC=3.3 V, V+ on E-stopped 5 V rail, I2C GPIO1 SDA/GPIO2 SCL, address 0x40, common GND; remove any microSD card (GPIO38/39 are SD_CMD/SD_CLK) |
| Only trigger servo dead, other servos move | ARM off, relay coil/contact fault, relay not powered | ARM on, check relay click and switched +5 V at trigger servo; verify relay module jumper/logic |
| Pan or tilt moves wrong way / hits stops | Servo horn spline offset or limit tuning | Power down, re-centre horn at 0°; confirm firmware limits ±80° / −10…+20° in bench test before attaching shell |

## Mechanical

| Symptom | Checks and fixes |
|---|---|
| 608 bearing too tight or loose in pocket | Measure a print of the fit coupon first. Target pocket Ø22.15 × 7.1. Ream lightly for tight prints; if loose, reprint coupon with a 0.15 mm smaller pocket and update `cad/params.py`, never glue a bearing under load |
| MG996R body does not fit cradle/yoke | Servo cases vary; measure width/height/tab holes and update `cad/params.py`; reprint only the coupon and affected bracket |
| Wing rubs shell when opening | Check hinge pin alignment and SG90 horn neutral; open angle and hinge pivot are separate parameters; reprint only the wing or hinge arm after a CAD recheck |
| Wing open width off 210 mm | Adjust hinge angle / pivot in `cad/params.py` and rerun sweep check; mark target width at wing tips |
| Trigger does not fully release with power off | Do not use. Linkage binds or end stop holds the trigger. Remove servo horn, ensure spring return pulls trigger fully back, enlarge padding clearance, re-test with empty blaster and power off |
| Dart jams or muzzle clipped | Keep front apron removed for live firing; verify blaster envelope and muzzle path in CAD and in physical sweep at pan 0, tilt −10/0/+20 with blaster unloaded; inspect foam dart condition |
| Pod tips or feels light at one leg | Confirm 200 g ballast is installed low in base drum and all three legs seat flat; check centre of mass in `verification.json` against 55 mm support inradius |
| ESP32 Wi-Fi poor or camera glitches | USB charger and antenna orientation; keep the camera FPC away from servo power wires; use a 5 V ≥2 A charger; verify the board antenna area is not covered by metal |

## Servo and firmware

| Symptom | Checks and fixes |
|---|---|
| Servo jitter / buzz at rest | Ensure target is in dead band; add a small command deadband on firmware; verify separate 5 V supply and common ground; check for mechanical binding at the horn. Check PCA9685 50 Hz timing (servo pulses ~500–2500 µs) and 3.3 V PWM-high acceptance on the purchased servo |
| Tilt clashes with shell or yoke | Never run after a clash. Turn ARM off; check limits in telemetry, horn spline centring and tilt axis heights. Move blaster/counterweight and re-run CAD sweep |
| FIRE press does nothing | ARM off, heartbeat fault/link not fresh, `ESTOP`, button held from before arming, or debounce not satisfied. Release button, clear state, cycle ARM off→on, press once. Check GPIO42 pulls to GND when pressed |
| FIRE repeats while held | Firmware bug or noisy wiring: stop use. Verify only a released→pressed edge triggers; check for ground loops and 30 ms debounce; serial-log accepted edges |
| Camera stream not opening | Check WPA2 AP credentials and that only one MJPEG client is open; close other browser tabs; check `/status`; verify camera FPC fully seated and board has PSRAM model; keep microSD slot empty |
| Camera opens but dashboard shows no persons | MediaPipe/OpenCV installed in the Python environment used; lighting; person fully in frame; frame is 640×480; test webcam-only simulation mode |
| LED ring dark or flickering | 74AHCT125 powered from 5 V and OE low, GPIO41 to A input, Y output to ring DIN; verify 3.3 V→5 V level and common ground; brightness ≤25 % in firmware |
| Firmware will not build with PlatformIO | Pin versions in `platformio.ini`; platform and libraries were not compiled in this build environment. Use the exact pinned versions, a board definition for ESP32-S3-WROOM CAM with PSRAM, and USB/UART settings matching the purchased board |

## Software and network

| Symptom | Checks and fixes |
|---|---|
| Packets rejected (`BAD_TOKEN`, `BAD_CRC`, `STALE_SEQ`) | Copy the boot token from serial; ensure no firewall/NAT rewrites; use matching protocol version; create one session object so seq increments monotonically |
| Track box jumps between people | Click/select the intended person; keep one person clearly in frame; check dead band; test detector thresholds on the actual laptop |
| Pod overshoots target | Reduce PD gains in `tracking.py`, verify latency from camera to servo, confirm dead band and speed limits are applied; validate 1–2° servo play |
| Audio silent | WAV files exist in `software/audio/`; check playback tool available (`aplay`, `paplay`, `afplay` or PowerShell) and system volume; simulated tones may be non-spoken — see `software/README.md` |
| Webcam simulation will not start | Core package uses stdlib; real webcam mode needs OpenCV/MediaPipe from `software/requirements.txt`; use `--headless` synthetic mode to test without a camera |
| Dashboard cannot connect | Confirm laptop is joined to the OVIS AP, ESP32 IP (usually 192.168.4.1), UDP 4210 open, token entered; telemetry port 4211 bound locally |
| Price/link missing in BOM | Deliberate: unverified prices and links are marked rather than invented. Verify current Indian supplier listings on the day of order and update `BOM.csv` with date and URL |

## Before asking for help

Collect: serial log from boot (token redacted), telemetry state, which LEDs are lit, E-stop/ARM/FIRE status, 5 V rail voltage under load, exact part/print that failed, and the command/output of the last test. Never debug with a loaded blaster or with the pod armed.
