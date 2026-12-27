# OVIS-1 — judging pack

This pack maps the exhibit to the YantraUtsav '27 marking scheme (working status 25, innovation
20, feasibility and implementation 20, presentation 15, problem statement 10, judges' Q&A 10) and
gives 15 likely judge questions with answer points. A one-page problem statement is in
[PROBLEM_STATEMENT.md](PROBLEM_STATEMENT.md); the timed demo is in [DEMO_SCRIPT.md](DEMO_SCRIPT.md).

> **Be honest at the table.** This repository was produced without a physical build, printer,
> PlatformIO toolchain or test range. The CAD/source checks (`cad/verification.json`,
> `PASS_CAD_SOURCE_VERIFIED`, 0 failures, 18/18 targets; 25 STLs/STEPs), host Python tests
> (**95 tests**, all passing) and deterministic host showcase (`ovis.showcase`, 15/15 checks;
> `docs/SIMULATION.md`) are real run outputs; the firmware source is **uncompiled/unflashed/
> unbenched** and no hardware interlock, motor/flywheel spin-up, feed, firing, current, thermal or
> walking test has been run. Say "simulated", "source/CAD-verified" or "unrun" when that is what
> was done. Prices/links are unverified planning caps, not quotes. **Non-lethal foam darts only.**

## Rubric map

| Criterion | Marks | What earns them | Evidence in this repo |
|---|---:|---|---|
| Working status | 25 | A pod that boots disarmed, deploys, tracks a person, responds to the physical FIRE button only while armed, launches a foam dart with twin counter-rotating flywheel motors + feed/pusher, and fails safe on link loss/E-stop; Phase-2 manual walking on flat floor after rig gate | Uncompiled firmware source, host software, safety/launch model, CAD, bench procedures; **physical build and commissioning still required** |
| Innovation | 20 | One-board camera/servo architecture with PCA9685 plus GPIO47 twin-flywheel launcher; physical-only fire gate with hardware 2-pole ARM relay and 2-pole E-stop; twin-slit face from the received reference photo; printable egg-shell pod with removable petal apron; hidden-disc walking mechanism | [DESIGN.md](DESIGN.md), [SAFETY.md](SAFETY.md), [REFERENCE.md](REFERENCE.md), CAD |
| Feasibility & implementation | 20 | Parametric CAD with automated checks and fit coupon; explicit BOM limits, stationary ₹7,950 cap arithmetic and walking overage warning; pinned firmware dependencies; executable tests; clear open issues | `cad/`, `verification.json`, `BOM.csv`, `software/tests/`, [OPEN_ISSUES.md](OPEN_ISSUES.md) |
| Presentation | 15 | Clean white pod, visible eye ring, clear 3-minute narrative, labelled exhibits, backup video | Renders (`docs/gallery/`, 11 images incl. `launcher_fit.png`), [DEMO_SCRIPT.md](DEMO_SCRIPT.md), labelled assembly |
| Problem statement | 10 | Clear explanation of sensing → decision → actuation and fail-safe authority | [PROBLEM_STATEMENT.md](PROBLEM_STATEMENT.md) |
| Judges' Q&A | 10 | Precise answers on safety, launcher/feed, torque, latency, budget and limits | Answers below |

## Block diagram

```
                        ┌──────────────────────────── laptop ────────────────────────────┐
                        │  webcam-only simulation mode (no turret)                       │
                        │  OV2640/OV5640 stream ──► MediaPipe "person" ──► PD tracking   │
                        │  manual aim / deploy / stow / manual walk   (dead band 3 %, 20 Hz)│
                        │  audio WAVs → laptop speaker       CSV/JSONL log (no face images)│
                        └───────────────┬───────────────────────────────▲────────────────┘
                         OVIS1 UDP 4210 │ pan/tilt/flaps/walk(manual)   │ telemetry 4211 @ 20 Hz
                         (+ token, seq, │ NO arm/fire/launch fields     │ state, angles, ARM,
                          CRC32)        ▼                               │ E-stop, launch phase, shots, walk
┌────────────────────── Freenove ESP32-S3-WROOM CAM in base (FNK0085) ──┴──────────────────────┐
│  camera FPC → tilting cradle     WPA2 AP + single-client MJPEG    non-blocking safety model  │
│  protocol validator (CRC/token/seq, recursive forbidden-key reject)       WS2812 ring ≤25 %  │
│  direct pins: GPIO41 LED data (74AHCT125), GPIO42 FIRE (to GND), GPIO38 ARM sense ÷,        │
│               GPIO39 E-stop sense ÷; GPIO47 motor-driver PWM/EN (100 kΩ pulldown);           │
│               GPIO14/21 spare; microSD slot EMPTY (GPIO38/39 = SD_CMD/SD_CLK)               │
│  I2C GPIO1 SDA / GPIO2 SCL → PCA9685 (0x40) 16-ch PWM driver, 3.3 V logic                   │
│    ch0 pan │ ch1 tilt │ ch2 feed/pusher │ ch3 L wing │ ch4 R wing │                         │
│    ch5 FL hip │ ch6 FR hip │ ch7 rear hip │ ch8 belly disc  (ch5–8 walking addendum only)    │
└───────┬───────────────────────────────────────────────┬──────────────────────┬─────────────┘
        │ PCA PWM signals to all 9 servos               │ GPIO47 PWM/EN        │ safety inputs
        ▼                                               ▼                      ▼
  pan/tilt/feed MG996R, L/R wing SG90,       dual H-bridge/MOSFET      FIRE momentary NO button
  3 hip + 1 belly-disc MG996R (walking)      driver (≥2.5 A/ch, ≥5 A   ARM sense divider from
                                              peak planning) → 2× 5 V    relay-switched feed +5 V
                                              brushed flywheel motors    E-stop sense divider from
                                              (Ø26×9 mm flywheels at     E-stop-switched servo rail
                                              X±18.8, dry gap 11.6 mm)
  ═════════ 5 V servo rail (+2200 µF) ═══════   ══════ 5 V motor rail (+1500 µF + 100 nF/motor) ══════
        ▲                                                 ▲
  5 V 5 A adapter → 5 A fuse → 2-pole NC E-STOP pole A   5 V ≥6 A adapter → 6 A fuse → E-STOP pole B
        │                                                 │
  ARM key → 2-pole/DPST-NO relay coil (from E-stop rail, flyback diode; NO GPIO can energize)
        ├─ pole A NO → feed MG996R +5 V ONLY             └─ pole B NO → motor driver VM ONLY
        └─ pan/tilt/wings/hips/disc stay on E-stop servo rail
  separate USB 5 V ≥2 A charger → ESP32-S3 CAM + PCA9685 VCC (3.3 V) + driver logic + 74AHCT125 + ring
  star ground at one point: servo adapter 0 V = motor adapter 0 V = USB 0 V = board/PCA/driver/divider GND
```

## 15 likely judge questions — short answers

1. **Why one board plus a PWM driver instead of the reference's three-board architecture?**
   The compact profile prioritises a 300 mm pod, low filament and an ₹8,000 stationary cap. One
   ESP32-S3-WROOM CAM has enough free GPIO for I2C, the LED ring, physical safety inputs and the
   **GPIO47 motor-driver PWM** when the microSD slot is left empty. The addendum's four extra
   walking servos exhaust direct PWM/timer pins, so the final **stationary baseline also uses one
   PCA9685 over I2C** (all 9 channels; ch2 = feed/pusher; PCA9685 is in the stationary BOM/cap),
   avoiding LEDC/camera-clock conflicts.

2. **How do you know nothing over Wi-Fi can fire?**
   The command schema has no arm or fire/launch field; a packet containing `arm`, `fire`, `trigger`
   or `shoot` keys is rejected at any depth (host unit-tested; firmware source reviewed but
   uncompiled). The feed MG996R and motor-driver VM are gated by a physical **2-pole ARM relay**;
   the motor driver is only commanded from the physical-button edge handler while armed with
   fresh link, and the feed servo is powered only through relay pole A. The dashboard/network
   command builder has no fire/arm/launch control. See `software/tests/`,
   `firmware/ovis_sentry/src/`.

3. **What happens if the Wi-Fi link drops?**
   If no accepted command with `hb:true` arrives for >300 ms, telemetry shows
   `heartbeat_fault=true`/`link=false`/`state=DISARMED`; firmware aborts any active launch
   immediately (motors off, feed rest), freezes aim (holds last pulses), closes wings, blocks
   fire/walk and settles/aborts any walk step onto the disc. The dashboard may label this
   "link lost". Reconnection alone does not re-arm or resume: fresh heartbeat + physical ARM
   off→on cycle is required.

4. **What exactly does the emergency stop cut?**
   A latching **2-pole normally-closed** mushroom switch breaks both high-current rails in
   hardware: **pole A** removes +5 V from the servo rail after the 5 A fuse (all nine servos,
   including the feed MG996R whose relay coil and pole A feed also drop), and **pole B** removes
   +5 V from the motor rail after the 6 A fuse (motor driver VM, stopping both flywheels). The
   ESP32, PCA9685 logic, motor-driver logic, shifter and LEDs stay powered on the separate USB
   charger, so logic keeps running and reports `ESTOP` over telemetry. Releasing the E-stop does
   not re-arm; ARM must be cycled off→on with fresh heartbeat. **Open issue:** the motor fuse/
   E-stop pole B/motor rail is **not separately sensed**, so a blown motor fuse/open pole B leaves
   GPIO39 seeing the servo rail while feed could still pulse. Physical cut/under-load/current/
   thermal behavior is **unrun**.

5. **How does ARM differ from E-stop?**
   ARM is a key/toggle switch that feeds the coil of a **2-pole/DPST-NO relay** from the
   E-stop-switched servo rail (with flyback diode; no GPIO can energize it). With ARM off, relay
   **pole A** cuts +5 V to the feed/pusher MG996R and **pole B** cuts motor-driver VM, while
   pan/tilt/wings/hips/disc remain powered on the E-stop rail (logic disarms and prevents
   walking/launching). E-stop is the broader, latching hardware cut of both servo and motor rails.
   The GPIO38 divider senses the relay-switched feed +5 V rail, and firmware requires observing
   ARM LOW while E-stop is released before accepting a HIGH edge.

6. **Why not let the software decide when to fire?**
   The safety case is human authority: a person holds the physical button, sees the target and
   owns the shot. Keeping launch out of the network protocol means a tracker bug, Wi-Fi spoof or
   laptop crash cannot spin the flywheels or feed a dart. One debounced release→press edge while
   armed + fresh link + no fault starts **one latched 750 ms sequence: spin-up 350 ms (motors
   only) → feed pulse 250 ms (motors + PCA ch2 pusher) → coast 150 ms (pusher rest, motors on) →
   idle (motors off)**. The shot counter increments when feed starts. Holding cannot repeat;
   new presses during an active sequence are ignored; release during spin-up still completes the
   latched launch; booting/arming with FIRE held requires release first. E-stop/heartbeat/ARM
   loss aborts immediately.

7. **Could the feed servo stall/jam or a flywheel hurt someone?**
   The feed/pusher is an MG996R on PCA ch2; the mechanical design requires a padded pushrod/
   adjustable end stops with positive return so it advances one foam dart into the spinning nip
   and **releases fully when unpowered** (ARM off/E-stop/boot). Torque margin: measured feed force
   × lever arm against the purchased servo's measured/rated torque at 4.8–5 V, keeping **≥2×**
   margin (MG996R class ~9.4 kg·cm is a class target, not guaranteed spec). Feed linkage geometry,
   release, force/travel and torque are **bench-test items not yet physically verified**. The
   twin Ø26×9 mm flywheels form a powered pinch nip at X=0, Z205: design requires a **physical
   wheel guard/containment, eye protection and backstop**, verified hub/retention/balance, and
   testing first with wheels removed on a current-limited supply. Motor RPM/current/driver
   rating, wheel guard and launch behavior are **unrun**; **foam darts only, no metal/hard
   projectiles**.

8. **Why separate 5 A servo and 6 A motor supplies if servos can stall higher?**
   The brief's 5 V 5 A adapter serves the **servo rail** through a 5 A fuse and 2-pole E-stop pole
   A with 2200 µF; realistic simultaneous servo motion peak is budgeted below 5 A, but worst-case
   simultaneous stall is estimated **>15–18 A** (7× MG996R + 2× SG90 plus mechanisms) and will
   blow/trip the 5 A protection. The flywheel motors get a **separate 5 V ≥6 A adapter through a
   6 A fuse and E-stop pole B**, 1500 µF motor bulk + 100 nF/motor, and ARM relay pole B, keeping
   motor inrush/noise off the servo rail. Do not replace either fuse with a larger value; if
   measured peak requires it, use verified higher-current supplies within wiring/connector/driver
   ratings. Walk-only testing first; **second 18 AWG motor pair or launcher-disabled walking**
   until the leash harness is re-rated/tested.

9. **What stops the pod from tipping?**
   Three feet sit on a Ø220 mm circle, giving a support triangle inradius of 55 mm. The base drum
   holds the 200 g steel ballast plate (CAD mass 200.6 g) low down, and a captive ~24.9 g steel
   trim ballast keeps the cradle-group COM **11.52 mm** from the tilt axis (≤15 mm target). Final
   CAD COM is stationary `[3.38, −2.0, 139.22]` mm with **51.07 mm** support-triangle margin,
   walking `[2.44, −0.37, 118.48]` mm with **52.7 mm** margin, and lifted walking COM inside the
   Ø90 disc support with **42.54 mm** margin. In walking, hips only move while the belly disc is
   down; the pod is always on the disc or all three feet, never on two legs. These are static
   geometric checks + an over-centre/hard-stop design intent — **not a physical tip, weighed COM
   or 1.3 kg power-off hold test**, which remains the mandatory rough-rig gate.

10. **How does the tilt cradle stay inside its limits and clear the shell?**
    The fixed PETG yoke holds an MG996R direct-coaxial on the right and a 608ZZ bearing on the
    left at Z=205 mm. Firmware clamps tilt to −10°…+20° and pan to ±80° with speed/acceleration
    limits. CAD envelope sweeps check the cradle, printed PETG `launcher_mount`, feed servo, two
    Ø20×22 mm motor envelopes, two Ø26×9 mm flywheels, trim ballast and camera/LED references
    against shell, yoke, base, apron and wings at tilt −10/0/+20° and pan ±80° with zero
    collisions. Launcher planning geometry: firing axis +Y at X=0, Z205; flywheels at X±18.8,
    Y63.5–72.5, Z205; **11.6 mm dry gap / planned 1.1 mm compression on a 12.7×72 mm foam dart**;
    wheel outer ±31.8 mm inside ±39 mm aperture (7.2 mm side margin); dart channel overlaps zero
    (14 printed/20 ref pairs). Actual purchased motors/flywheels, hub retention, **physical wheel
    guard/containment**, feed linkage and wire service loops must be measured/rechecked; the
    camera lens sits ~20 mm behind the right slit, so FOV/vignette is unmeasured.

11. **How is the person tracked, and how do you avoid jitter?**
    The host detector uses MediaPipe "person" in optional mode (absent on this build host), picks
    the largest or operator-selected person, and uses a PD controller on bounding-box centre error
    with reference defaults: 3% frame-width dead band, rate limits 60°/s pan and 45°/s tilt, and
    target-loss behaviour that holds 2 s then slow-scans. Frame default is 640×480. Target is at
    least 10 fps and <300 ms glass-to-servo latency; these are **goals/unmeasured**. Webcam-only
    simulation exercises the logic without the turret; tracking has no walking or launch API.

12. **What do you measure for the tracking goal, and what is still unknown?**
    Goal: stable detection of a standing person at 2–4 m indoors with roughly 1–2° servo play.
    Frame rate, latency, tracking stability, FOV through the eye slit and **camera-to-launcher
    aim offsets** (calibration JSON retains legacy field names `camera_to_blaster_pan_deg`/
    `camera_to_blaster_tilt_deg` for compatibility) must be measured on the built pod + laptop;
    `docs/CALIBRATION.md` covers recording measured FOV/offsets. Foam-dart grouping/speed/accuracy
    vs aim is also unrun; we report measured numbers, not assumptions.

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
    flashed here, and no servo, motor/flywheel/driver, relay, E-stop, current, feed/launch, camera-
    FOV or walking test has run; the walking budget is likely over ₹8,000 and prices are
    unverified. First actions on receiving parts are the fit coupon and `launcher_mount`/motor/
    dart dry-fit, compile/pin-map/GPIO47 boot-state check, current-limited bench power with horns/
    linkages and **wheels removed**, 2-pole E-stop/ARM relay and sense-divider verification, feed-
    only release/travel test, guarded flywheel/feed sequence with foam darts only at a backstopped
    range, then the rough four-servo/1.3 kg walking rig before final legs. See
    [ASSEMBLY.md](ASSEMBLY.md), [SAFETY.md](SAFETY.md), [WALKING.md](WALKING.md).

## Numbers to memorise

| Quantity | Value |
|---|---|
| Overall height / shell | 300 ± 10 mm (CAD 300.0; 310 on disc) / nominal 150 W × 140 D × 170 H mm (finished CAD 150.12 × 130.74 × 170) |
| Shell wall / printed estimate | 2 mm / stationary **382.34 g** (PLA+ 78.25 + PETG 304.09), walking **418.19 g** (PLA+ 78.25 + PETG 335.87 + TPU 4.06); planning factors, **not slicer** |
| Total CAD mass / COM margin | stationary 930.85 g, COM `[3.38,−2.0,139.22]`, triangle margin 51.07 mm; walking 1304.69 g, COM `[2.44,−0.37,118.48]`, margin 52.7 mm; disc margin 42.54 mm |
| Feet circle / support inradius | Ø220 mm / 55 mm; rear foot at 270° (−Y) |
| Wing closed → open width | 162.3 mm bbox → 209.95 mm at 23.8° |
| Tilt axis | Z = 205 mm (75 mm above shell bottom) |
| Cradle outer width / mass / COM from axis / trim | 71 mm / 265.01 g / **11.52 mm** (≤15 mm) / **24.9 g** steel trim ballast in captive rear pocket |
| Launcher | 2× counter-rotating 5 V brushed motors (planning Ø20×22 mm), Ø26×9 mm flywheels at X±18.8, Y63.5–72.5, Z205; **11.6 mm dry gap / 1.1 mm planned foam-dart compression**; foam dart 12.7×72 mm; PCA ch2 feed/pusher rest 1500 µs/push 1050 µs; printed PETG `launcher_mount` 20.66 cm³/12.6 g est. |
| Pan / tilt limits | ±80° / −10°…+20° |
| Pan / tilt reference speed, accel | 60°/s, 180°/s² / 45°/s, 135°/s² |
| Command / telemetry rate | 20 Hz UDP, ports 4210 / 4211 (WPA2 AP, single client, MJPEG) |
| Heartbeat timeout / launch sequence / debounce | 300 ms / 750 ms total: spin-up 350 ms → feed 250 ms → coast 150 ms / 30 ms |
| Tracking dead band / lost hold | 3% frame width / 2 s (reference defaults) |
| Servos / motors | stationary 5 servos (3× MG996R pan/tilt/feed + 2× SG90) + 2 brushed flywheel motors; walking 9 servos (7× MG996R + 2× SG90) + 2 motors, all servos via PCA9685 |
| Walking support | Ø90 belly disc, 18 mm stroke (8 mm contact + 10 mm lift), hidden under Ø130 base; never 2 legs |
| Power / protection | three supplies: 5 V 5 A servo → 5 A fuse → 2-pole E-stop pole A; 5 V ≥6 A motor → 6 A fuse → E-stop pole B; USB logic 5 V ≥2 A; 2-pole ARM relay gates feed +5 V and driver VM; 2200 µF servo + 1500 µF motor bulk; motor rail not separately sensed |
| Stationary budget caps + reserve | BOM S01–S26: **₹7,750 + ₹200 = ₹7,950 ≤ ₹8,000** (₹50 headroom; arithmetic only); **walking delta W01–W09 likely over cap**, prices blank/unverified |
| Printed target / materials | Target <600 g printed estimate; **25 STLs** (PLA+ shell/wings/apron/camera mount; PETG base/turntable/yoke/cradle/`launcher_mount`/legs/walking mechanics; TPU walking pads). Mounted flywheels are purchased/reference envelopes (BOM S22 allows verified printed/purchased wheels; no flywheel STL supplied) |
