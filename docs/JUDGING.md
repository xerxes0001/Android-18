# OVIS-1 — judging pack

This pack maps the exhibit to the YantraUtsav '27 marking scheme (working status 25, innovation
20, feasibility and implementation 20, presentation 15, problem statement 10, judges' Q&A 10) and
gives 15 likely judge questions with answer points. A one-page problem statement is in
[PROBLEM_STATEMENT.md](PROBLEM_STATEMENT.md); the timed demo is in [DEMO_SCRIPT.md](DEMO_SCRIPT.md).

> **Be honest at the table.** This repository was produced without a physical build, printer,
> PlatformIO toolchain or test range. The CAD/source checks (`cad/verification.json`,
> `PASS_CAD_SOURCE_VERIFIED`, 0 failures), host Python tests (94 tests, ~0.6 s) and the
> deterministic host showcase (`ovis.showcase`, 15/15 checks; `docs/SIMULATION.md`) are real run
> outputs; the firmware source is **uncompiled/unflashed** and no hardware interlock, firing,
> current or walking test has been run. Say "simulated", "source/CAD-verified" or "unrun" when
> that is what was done. Prices/links are unverified planning caps, not quotes.

## Rubric map

| Criterion | Marks | What earns them | Evidence in this repo |
|---|---:|---|---|
| Working status | 25 | A pod that boots disarmed, deploys, tracks a person, responds to the physical FIRE button only while armed, and fails safe on link loss/E-stop; Phase-2 manual walking on flat floor after rig gate | Uncompiled firmware source, host software, safety model, bench procedures; **physical build and commissioning still required** |
| Innovation | 20 | One-board camera/servo architecture with PCA9685; physical-only fire gate plus hardware ARM relay; twin-slit face from the received reference photo; printable egg-shell pod with removable petal apron; hidden-disc walking mechanism | [DESIGN.md](DESIGN.md), [SAFETY.md](SAFETY.md), [REFERENCE.md](REFERENCE.md), CAD |
| Feasibility & implementation | 20 | Parametric CAD with automated checks and fit coupon; explicit BOM limits and walking overage warning; pinned firmware dependencies; executable tests; clear open issues | `cad/`, `verification.json`, `BOM.csv`, `software/tests/`, [OPEN_ISSUES.md](OPEN_ISSUES.md) |
| Presentation | 15 | Clean white pod, visible eye ring, clear 3-minute narrative, labelled exhibits, backup video | Renders (`docs/gallery/`), [DEMO_SCRIPT.md](DEMO_SCRIPT.md), labelled assembly |
| Problem statement | 10 | Clear explanation of sensing → decision → actuation and fail-safe authority | [PROBLEM_STATEMENT.md](PROBLEM_STATEMENT.md) |
| Judges' Q&A | 10 | Precise answers on safety, torque, latency, budget and limits | Answers below |

## Block diagram

```
                        ┌──────────────────────────── laptop ────────────────────────────┐
                        │  webcam-only simulation mode (no turret)                       │
                        │  OV2640/OV5640 stream ──► MediaPipe "person" ──► PD tracking   │
                        │  manual aim / deploy / stow / manual walk   (dead band 3 %, 20 Hz)│
                        │  audio WAVs → laptop speaker       CSV/JSONL log (no face images)│
                        └───────────────┬───────────────────────────────▲────────────────┘
                         OVIS1 UDP 4210 │ pan/tilt/flaps/walk(manual)   │ telemetry 4211 @ 20 Hz
                         (+ token, seq, │ NO arm/fire fields            │ state, angles, ARM,
                          CRC32)        ▼                               │ E-stop, fire count, walk
┌────────────────────── Freenove ESP32-S3-WROOM CAM in base (FNK0085) ──┴──────────────────────┐
│  camera FPC → tilting cradle     WPA2 AP + single-client MJPEG    non-blocking safety model  │
│  protocol validator (CRC/token/seq, recursive forbidden-key reject)       WS2812 ring ≤25 %  │
│  direct pins: GPIO41 LED data (74AHCT125), GPIO42 FIRE (to GND), GPIO38 ARM sense ÷,        │
│               GPIO39 E-stop sense ÷; GPIO14/21/47 spare; microSD slot EMPTY (SD_CMD/SD_CLK) │
│  I2C GPIO1 SDA / GPIO2 SCL → PCA9685 (0x40) 16-ch PWM driver, 3.3 V logic                   │
│    ch0 pan │ ch1 tilt │ ch2 trigger │ ch3 L wing │ ch4 R wing │                              │
│    ch5 FL hip │ ch6 FR hip │ ch7 rear hip │ ch8 belly disc  (ch5–8 walking addendum only)    │
└───────┬─────────────────────────────────────────────────────────────────────┬────────────────┘
        │ PCA PWM signals to all 9 servos                                     │ direct safety inputs
        ▼                                                                     ▼
  pan/tilt/trigger MG996R, L/R wing SG90,           FIRE momentary NO button (GPIO42–GND)
  3 hip + 1 belly-disc MG996R (walking)             ARM sense divider from relay-switched trigger +5 V
                                                     E-stop sense divider from E-stop-switched servo +5 V
  ═════════════ E-stopped 5 V servo rail (+2200 µF) ═══════════════════════════════════════
        ▲                                         ▲
  5 V 5 A adapter → 5 A fuse → latching NC E-STOP ─┴─► mirror:
        │                                                ARM key → 5 V relay coil → NO contacts → trigger +5 V ONLY
        │                                                pan/tilt/wings/hips/disc stay on E-stop rail
  separate USB charger → ESP32-S3 CAM + PCA9685 VCC (3.3 V) + 74AHCT125 + WS2812 ring
  star ground at one point: servo adapter 0 V = USB charger 0 V = board PCA/divider/shifter GND
```

## 15 likely judge questions — short answers

1. **Why one board plus a PWM driver instead of the reference's three-board architecture?**
   The compact profile prioritises a 300 mm pod, low filament and an ₹8,000 stationary cap. One
   ESP32-S3-WROOM CAM has enough free GPIO for I2C, the LED ring and the physical safety inputs
   when the microSD slot is left empty. The addendum's four extra walking servos exhaust direct
   PWM/timer pins, so the final **stationary baseline also uses one PCA9685 over I2C** (all 9
   channels; PCA9685 is in the stationary BOM/cap), avoiding LEDC/camera-clock conflicts.

2. **How do you know nothing over Wi-Fi can fire?**
   The command schema has no arm or fire field; a packet containing `arm`, `fire`, `trigger` or
   `shoot` keys is rejected at any depth (host unit-tested; firmware source reviewed but
   uncompiled). Trigger power is gated by a physical ARM relay, and the trigger servo is only
   driven from a physical-button edge handler while armed with fresh link. The dashboard/network
   command builder has no fire/arm control. See `software/tests/`, `firmware/ovis_sentry/src/`.

3. **What happens if the Wi-Fi link drops?**
   If no accepted command with `hb:true` arrives for >300 ms, telemetry shows
   `heartbeat_fault=true`/`link=false`/`state=DISARMED`; firmware freezes aim (holds last pulses),
   closes wings, drops trigger, blocks fire and settles/aborts any walk step onto the disc. The
   dashboard may label this "link lost". Reconnection alone does not re-arm or resume: fresh
   heartbeat + physical ARM off→on cycle is required.

4. **What exactly does the emergency stop cut?**
   A latching normally-closed mushroom switch breaks +5 V to the **servo rail after the 5 A fuse**,
   removing power from all nine servos in hardware (trigger +5 V also drops because the ARM relay
   coil is fed from the E-stopped rail). The ESP32, PCA9685 logic, shifter and LEDs stay powered
   on the separate USB charger, so logic keeps running and reports `ESTOP` over telemetry.
   Releasing the E-stop does not re-arm; ARM must be cycled off→on with fresh heartbeat. Physical
   cut/under-load/current behavior is **unrun**.

5. **How does ARM differ from E-stop?**
   ARM is a key/toggle switch that feeds the trigger relay coil from the E-stop-switched rail.
   With ARM off, the trigger MG996R has no +5 V, while pan/tilt/wings/hips/disc can remain powered
   on the E-stop rail (logic disarms and prevents walking/firing). E-stop is the broader, latching
   all-servo hardware cut. The GPIO38 divider senses whether the relay-switched trigger rail is
   actually live, and firmware requires observing ARM LOW while E-stop is released before
   accepting an ARM HIGH edge.

6. **Why not let the software decide when to fire?**
   The safety case is human authority: a person holds the physical button, sees the target and
   owns the shot. Keeping the trigger out of the network protocol means a tracker bug, Wi-Fi
   spoof, or laptop crash cannot fire. One debounced release→press edge while armed + fresh link
   + no fault gives one 250 ms pull; holding cannot repeat; arming or booting while FIRE is held
   requires a release first.

7. **Could the trigger servo stall or hold the trigger down?**
   The mechanical design requires a padded pushrod/adjustable end stops, and the linkage must
   release fully when the trigger MG996R is unpowered (ARM off/E-stop/boot). Torque margin:
   estimate from **measured** trigger pull force × lever arm against the purchased servo's
   measured/ratable torque at 4.8–5 V, keeping **≥2×** margin (MG996R class ~9.4 kg·cm at 4.8 V is
   a class target, not a guaranteed spec). Trigger linkage geometry, release, force/travel and
   torque margin are **bench-test items not yet physically verified**; the 250 ms pulse is
   followed by a rest command.

8. **Why 5 V 5 A if nine servos can stall higher?**
   It is the brief's specified adapter and is protected by a 5 A fuse; realistic simultaneous
   motion peak is budgeted below 5 A, but worst-case simultaneous stall is estimated **>15–18 A**
   (7× MG996R + 2× SG90 plus mechanisms) and will blow/trip the 5 A protection. The power budget
   document says so, includes a 2200 µF bulk capacitor and requires bench current measurement;
   hip starts are staggered 100 ms (turns 0/100/200 ms) and slew-limited so the disc moves alone.
   Do not replace the fuse with a larger value; if measured peak requires it, use a verified
   higher-current 5 V supply (W09) within wiring/connector ratings.

9. **What stops the pod from tipping?**
   Three feet sit on a Ø220 mm circle, giving a support triangle inradius of 55 mm. The base drum
   holds the 200 g steel ballast plate (CAD mass 200.6 g) low down; CAD computes stationary/walking
   assembly COM inside the support triangle across modelled pan/tilt/flap poses, and in walking
   mode the Ø90 belly disc support polygon also contains the lifted COM. In walking, hips only
   move while the belly disc is down; the pod is always on the disc or all three feet, never on
   two legs. These are static geometric checks + an over-centre/hard-stop design intent — **not a
   physical tip or 1.3 kg power-off hold test**, which remains the mandatory rough-rig gate.

10. **How does the tilt cradle stay inside its limits and clear the shell?**
    The fixed PETG yoke holds an MG996R direct-coaxial on the right and a 608ZZ bearing on the
    left at Z=205 mm. Firmware clamps tilt to −10°…+20° and pan to ±80° with speed/acceleration
    limits. CAD envelope sweeps check the cradle, blaster reference, camera/LED/trigger references
    against shell, yoke, base, apron and wings at tilt −10/0/+20° and pan ±80° with zero
    collisions. Actual purchased blaster geometry/weight and wire service loops must be measured
    and rechecked; the camera lens sits ~20 mm behind the right slit, so FOV/vignette is unmeasured.

11. **How is the person tracked, and how do you avoid jitter?**
    The host detector uses MediaPipe "person" in optional mode (absent on this build host), picks
    the largest or operator-selected person, and uses a PD controller on bounding-box centre error
    with reference defaults: 3% frame-width dead band, rate limits 60°/s pan and 45°/s tilt, and
    target-loss behaviour that holds 2 s then slow-scans. Frame default is 640×480. Target is at
    least 10 fps and <300 ms glass-to-servo latency; these are **goals/unmeasured**. Webcam-only
    simulation exercises the logic without the turret; tracking has no walking API.

12. **What do you measure for the tracking goal, and what is still unknown?**
    Goal: stable detection of a standing person at 2–4 m indoors with roughly 1–2° servo play.
    Frame rate, latency, tracking stability, FOV through the eye slit and camera-to-blaster offset
    must be measured on the built pod + laptop; `docs/CALIBRATION.md` covers recording measured
    FOV/offsets. We report them when measured, not assumed.

13. **Why does the face have two eye slits, and how does the camera see through a slot?**
    The received reference photo shows a white ovoid pod with twin vertical dark slits. OVIS-1
    adapts that motif: the right slit (+X, robot's right) carries the OV2640/OV5640 camera lens and
    the left slit the WS2812 ring, both on the tilting cradle. The brief's original single front
    slot is documented as the parent idea; the twin-eye arrangement keeps the reference identity
    while giving the camera a defined slit. **Caveat:** the lens front is ~20 mm behind the shell
    inner front at the slit; effective FOV/vignette is unmeasured and listed as an open issue.

14. **Where is the original design and what about IP?**
    All geometry is parametric CadQuery written for OVIS-1, not derived from Valve's model, paid
    STLs or game audio. The name, shell, logo-free face, docs and synthesized sounds are original.
    The supplied briefs and reference photo are design inputs; the photo is included only as a
    labelled reference, not as a render or physical build photo.

15. **What is the weakest part of the project right now?**
    Physical verification. No part has been printed, the ESP32 firmware has not been compiled or
    flashed here, and no servo, relay, E-stop, current, firing, camera-FOV or walking test has
    run; the walking budget is likely over ₹8,000 and prices are unverified. First actions on
    receiving parts are the fit coupon, cryptic/board pin-map check, current-limited bench power
    with horns removed, bench safety matrix, then the rough four-servo/1.3 kg walking rig before
    final legs, and finally loaded mechanism/range tests as documented in
    [ASSEMBLY.md](ASSEMBLY.md), [SAFETY.md](SAFETY.md), [WALKING.md](WALKING.md).

## Numbers to memorise

| Quantity | Value |
|---|---|
| Overall height / shell | 300 ± 10 mm (CAD 300.0; 310 on disc) / nominal 150 W × 140 D × 170 H mm (finished CAD 150.12 × 130.74 × 170) |
| Shell wall / printed estimate | 2 mm / stationary 369.8 g, walking 405.64 g (planning factors, **not slicer**) |
| Feet circle / support inradius | Ø220 mm / 55 mm; rear foot at 270° (−Y) |
| Wing closed → open width | 162.3 mm bbox → 209.95 mm at 23.8° |
| Tilt axis | Z = 205 mm (75 mm above shell bottom) |
| Cradle outer width / COM from axis | 71 mm / 7.55 mm (≤15 mm) |
| Pan / tilt limits | ±80° / −10°…+20° |
| Pan / tilt reference speed, accel | 60°/s, 180°/s² / 45°/s, 135°/s² |
| Command / telemetry rate | 20 Hz UDP, ports 4210 / 4211 (WPA2 AP, single client, MJPEG) |
| Heartbeat timeout / trigger pulse / debounce | 300 ms / 250 ms / 30 ms |
| Tracking dead band / lost hold | 3% frame width / 2 s (reference defaults) |
| Servos | stationary 5 (3× MG996R + 2× SG90); walking 9 (7× MG996R + 2× SG90) via PCA9685 |
| Walking support | Ø90 belly disc, 18 mm stroke (8 mm contact + 10 mm lift), hidden under Ø130 base; never 2 legs |
| Fuse / bulk capacitor / logic supply | 5 A / 2200 µF / separate USB charger 5 V ≥2 A, star ground |
| Stationary budget caps + reserve | ₹6,650 + ₹1,200 = ₹7,850 ≤ ₹8,000 cap arithmetic only; **walking delta likely over cap** |
| Printed target / materials | Target <600 g printed estimate; white PLA+ shell/wings/apron/camera mount, PETG base/legs/turntable/yoke/cradle/walking mechanics, TPU walking pads |
