# OVIS-1 — troubleshooting

> Physical checks below are for the built machine. If smoke, heat, a burning smell, wheel rubbing/
> vibration, a jammed feed/pusher, a runaway motor or an uncontrolled servo occurs: press the
> latching 2-pole E-stop, switch ARM off, unplug **all three** 5 V supplies (servo, motor, USB) and
> keep the launcher pointed at the backstop. Wait for both flywheels to stop before reaching into
> the launcher bay. Do not re-power a device that has blown a fuse until the fault is found.

## First-line safety triage

| Symptom | Likely cause | Action |
|---|---|---|
| Pod will not arm after boot | Boot state is always disarmed; ARM sense low | Verify ARM key on, 2-pole relay clicks, GPIO38 divider ≈3.0 V at 5.0 V on the relay-switched feed +5 V rail (must never exceed 3.3 V), E-stop released, fresh heartbeat present, then cycle ARM off→on |
| Telemetry shows `ESTOP` even with mushroom released | E-stop pole A open, 5 A servo fuse blown, servo adapter off, GPIO39 divider/wiring open | Disconnect power; check 5 A servo fuse and servo adapter; measure 5 V after E-stop pole A and divider voltage at GPIO39 |
| Servo rail live but flywheels dead and feed still moves | 6 A motor fuse blown, E-stop pole B open, motor adapter off, ARM relay pole B/contact fault, motor driver fault | **Motor rail/fuse is not separately sensed** — telemetry may look normal. Power down, check 6 A fuse, motor adapter, E-stop pole B continuity and relay pole B; test driver with wheels removed/current-limited supply. Do not bypass fuses |
| Both flywheels and feed dead, but other servos move | ARM off, ARM relay coil/contact fault, relay not powered | ARM on; check relay click and switched +5 V at feed MG996R and at motor driver VM; verify 2-pole relay coil fed only via physical ARM switch and no GPIO can energize it |
| Link/heartbeat fault persists after reconnecting (`heartbeat_fault=true`, `link=false`, `DISARMED`) | No valid token/CRC/seq packets with `hb:true`, or ARM not cycled | Check AP join, token from serial, firewall/UDP 4210, seq increments monotonically; confirm fresh heartbeat, then ARM off→on |
| Servos twitch or ESP32 resets when panning/tilting or spinning flywheels | Rail sag/shared ground/noise or motor current coupling | Check single star ground, 2200 µF servo and 1500 µF motor bulk cap polarity, adapters and fuses, twisted motor leads with 100 nF across each motor, motor driver thermal/current; never power servos/motors from the ESP32 USB rail |
| All servos dead, but ESP32/WiFi/LEDs alive | PCA9685 not powered/outputting, I2C wiring, or microSD inserted | Check PCA VCC=3.3 V, V+ on E-stopped 5 V servo rail, I2C GPIO1 SDA/GPIO2 SCL, address 0x40, common GND; remove any microSD card (GPIO38/39 are SD_CMD/SD_CLK) |
| Pan or tilt moves wrong way / hits stops | Servo horn spline offset or limit tuning | Power down, re-centre horn at 0°; confirm firmware limits ±80° / −10…+20° in bench test before attaching shell |

## Launcher / feed mechanism

| Symptom | Checks and fixes |
|---|---|
| Flywheel motors do not spin on FIRE | Check ARM on, motor adapter/6 A fuse/E-stop pole B/relay pole B, driver VM and logic, GPIO47 PWM, 100 kΩ pulldown not shorted, driver PWM=0/255 direction/inversion. Test with **wheels removed** on a current-limited supply. Remember motor rail is not sensed |
| Motor driver hot, smell or fuse blows on spin-up | Stop use. Motor stall/inrush or driver undersized. Verify both motors turn freely without wheels, measure pair start/run current with current clamp, check driver rating ≥measured pair (planning ≥2.5 A continuous/ch, ≥5 A peak total), verify flyback protection and 100 nF motor caps; do not go above 6 A fuse without re-rating every component/wire |
| Only one motor runs / wheels not counter-rotating | Check one motor's leads/reversed driver output strapping, driver channel, motor tabs and 100 nF wiring. Verify wheel rims drive a foam dart along +Y; test direction with wheels removed before fitting flywheels |
| Wheels rub `launcher_mount`, wobble or vibrate | Power down and wait for stop. Check motor seating in Ø21.2 mm bores, wheel hub/set-screw/collet retention, concentricity/balance, Y63.5–72.5/Z205 position and 11.6 mm dry gap. Ream/align bores; reprint if warped; do not run with cracked/loose wheels; fit wheel guard |
| Feed/pusher does not advance dart or jams | Power off/dart unloaded; verify PCA ch2 signal, ARM-relay-switched +5 V at feed MG996R, rest 1500 µs/push 1050 µs endpoints, and pushrod/linkage travel aligns the dart into the wheel nip during the 250 ms pulse. Check U-channel rails ±6.8 mm inner/±8.3 outer and floor Z197.5–198.5 are smooth/snag-free, dart is undamaged 12.7 mm foam, and pusher retracts fully when unpowered. Adjust linkage/end stops; never power a jammed pusher against the wheels |
| Feed stays extended when ARM off/E-stop/boot | Do not use. Linkage must return to rest when feed MG996R +5 V is removed. Remove servo horn, add/adjust positive spring return or retracting geometry, verify pusher clears the dart/nip with power off |
| Dart jams or clips aperture/guard | Remove apron for live firing; verify dart channel Y0–100, front aperture ±39 mm and wheel outer width ±31.8 mm, plus physical guard/backstop. Do not launch damaged/hard-tipped darts; inspect wheel rims for foam debris |
| FIRE press does nothing | ARM off, heartbeat fault/link not fresh, `ESTOP`, motor/feed not powered, button held from before arming, debounce not satisfied, or launch already active (presses during active sequence ignored). Release, clear state, cycle ARM off→on, press once. Check GPIO42 pulls to GND when pressed |
| FIRE repeats while held / second launch during sequence | Firmware bug or noisy wiring: stop use. Verify only a released→pressed edge starts one latched spinup→feed→coast sequence; new presses during active sequence ignored; check ground loops and 30 ms debounce; serial-log accepted edges |
| Launch sequence wrong order/timing | Source timings are planning assumptions: spin-up 350 ms (motors only) → feed 250 ms (motors + pusher) → coast 150 ms (pusher rest, motors on) → idle off, total 750 ms; shots increment at feed start. Verify firmware source/telemetry (`launch_phase`, `flywheel_on`, `feed_active`, `launch_remaining_ms`) after compiling; tune only on bench and document changes |
| Motor fuse/rail loss suspected | Not separately sensed in baseline; inspect 6 A fuse, motor adapter, E-stop pole B, relay pole B and driver; consider optional future motor-rail divider to spare GPIO14 with firmware fault check |

## Mechanical

| Symptom | Checks and fixes |
|---|---|
| 608 bearing too tight or loose in pocket | Measure a print of the fit coupon first. Target pocket Ø22.15 × 7.1. Ream lightly for tight prints; if loose, reprint coupon with a 0.15 mm smaller pocket and update `cad/params.py`, never glue a bearing under load |
| MG996R body does not fit cradle/yoke | Servo cases vary; measure width/height/tab holes and update `cad/params.py`; reprint only the coupon and affected bracket |
| Wing rubs shell when opening | Check hinge pin alignment and SG90 horn neutral; open angle and hinge pivot are separate parameters; reprint only the wing or hinge arm after a CAD recheck |
| Wing open width off 210 mm | Adjust hinge angle / pivot in `cad/params.py` and rerun sweep check; mark target width at wing tips |
| Cradle feels nose-heavy / tilt servo strains | Weigh real launcher/motor/flywheel/camera parts; verify ~25 g steel trim ballast is present/secure in captive rear pocket and cradle COM is within 15 mm of tilt axis; recheck CAD/balance after changing motors/flywheels. Do not leave ballast loose |
| Pod tips or feels light at one leg | Confirm 200 g steel base plate is installed low in base drum and retained, all three legs seat flat; check COM/support margins in `verification.json` against 55 mm support inradius |
| Dart jams or launcher clipped against shell | Keep front apron removed for live firing; verify `launcher_mount`/wheel envelope clears shell/yoke front aperture at pan 0/tilt −10/0/+20 with unloaded launcher; inspect foam dart and wheel guard |
| ESP32 Wi-Fi poor or camera glitches | USB charger and antenna orientation; keep motor leads/camera FPC away from servo/motor power wires; use a 5 V ≥2 A logic charger; verify board antenna area is not covered by metal |

## Servo, motor driver and firmware

| Symptom | Checks and fixes |
|---|---|
| Servo jitter / buzz at rest | Ensure target is in dead band; add a small command deadband on firmware; verify separate 5 V servo supply/common star ground; check mechanical binding at horn; check PCA9685 50 Hz timing (servo pulses ~500–2500 µs) and 3.3 V PWM-high acceptance on purchased servo |
| Tilt clashes with shell or yoke | Never run after a clash. Turn ARM off; check limits in telemetry, horn spline centring and tilt axis heights. Check motors/flywheels/trim ballast retention; re-run CAD sweep |
| GPIO47/driver runs motors at boot/reset | Stop use. Check 100 kΩ pulldown at driver PWM input to star ground, verify GPIO47 boot state/strapping on FNK0085, driver PWM=0-off behaviour and motor driver VM only via ARM relay pole B. Do not rely on firmware alone |
| Camera stream not opening | Check WPA2 AP credentials and that only one MJPEG client is open; close other browser tabs; check `/status`; verify camera FPC fully seated and board has PSRAM model; keep microSD slot empty |
| Camera opens but dashboard shows no persons | MediaPipe/OpenCV installed in the Python environment used; lighting; person fully in frame; frame is 640×480; test webcam-only simulation mode |
| LED ring dark or flickering | 74AHCT125 powered from 5 V and OE low, GPIO41 to A input, Y output to ring DIN; verify 3.3 V→5 V level and common ground; brightness ≤25 % in firmware |
| Firmware will not build with PlatformIO | Pin versions in `platformio.ini`; platform and libraries were not compiled in this build environment. Use the exact pinned versions, a board definition for ESP32-S3-WROOM CAM with PSRAM, and USB/UART settings matching the purchased board |

## Software and network

| Symptom | Checks and fixes |
|---|---|
| Packets rejected (`BAD_TOKEN`, `BAD_CRC`, `STALE_SEQ`) | Copy boot token from serial; ensure no firewall/NAT rewrites; use matching protocol version; create one session object so seq increments monotonically |
| Track box jumps between people | Click/select the intended person; keep one person clearly in frame; check dead band; test detector thresholds on the actual laptop |
| Pod overshoots target | Reduce PD gains in `tracking.py`, verify latency from camera to servo, confirm dead band and speed limits applied; validate 1–2° servo play |
| Audio silent | WAV files exist in `software/audio/`; check playback tool available (`aplay`, `paplay`, `afplay` or PowerShell) and system volume; simulated tones may be non-spoken — see `software/README.md` |
| Webcam simulation will not start | Core package uses stdlib; real webcam mode needs OpenCV/MediaPipe from `software/requirements.txt`; use `--headless` synthetic mode to test without a camera |
| Dashboard cannot connect | Confirm laptop is joined to OVIS AP, ESP32 IP (usually 192.168.4.1), UDP 4210 open, token entered; telemetry port 4211 bound locally |
| Price/link missing in BOM | Deliberate: unverified prices and links are marked rather than invented. Verify current Indian supplier listings on the day of order and update `BOM.csv` with date and URL |

## Before asking for help

Collect: serial log from boot (token redacted), telemetry state/launch phase, which LEDs are lit,
E-stop/ARM/FIRE state, servo and motor rail voltages under load, 5 A/6 A fuse condition, motor
driver temperature, exact part/print that failed, and the command/output of the last test. Never
debug with a loaded launcher/dart, with wheels spinning, or with the pod armed.
