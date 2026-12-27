# OVIS-1 safety case, interlocks and operating rules

> **Status:** safety design + Python reference-model tests + CAD source checks only.
> The ESP32 firmware is **uncompiled/unflashed/unbenched**, and **no physical safety test has been run**.
> Before any live motor spin-up, feed, firing or walking, complete the bench checks in this document,
> `firmware/README.md`, `hardware/wiring/wiring.md`, `hardware/power/power_budget.md`,
> `docs/WALKING.md` and `docs/CALIBRATION.md`.

## 1. Intended use and hard limits

- **Stationary/foam-dart display turret only, using a non-lethal foam dart/pellet launcher.**
  The design is a **twin counter-rotating 5 V brushed-motor flywheel launcher**: two Ø26 × 9 mm
  flywheels spin on either side of a single-foam-dart channel and launch the dart by rim friction
  along +Y. **No metal projectiles, ball bearings, stones, paint, lasers, real firearm parts,
  modified blasters or any lethal/less-lethal projectile are permitted.** Use standard
  unmodified foam darts only (planning envelope Ø12.7 × 72 mm; do not use hard-tipped or damaged darts).
- **The stock blaster is not part of this design.** The cradle-bridge MG996R is now a **feed/pusher**
  (PCA9685 ch2), not a trigger pull, and the `launcher_mount` / twin motors / flywheels are printed
  or purchased launcher parts. Motor model/RPM, flywheel material/retention, dart compression,
  feed linkage and launch performance are **planning assumptions**, not measured results.
- **Spinning-wheel and pinch hazards:** flywheels store energy and form a powered nip at X=0,
  Z205 mm. Keep fingers, hair, loose clothing, cables and tools away from the launcher while
  powered. **A physical guard/containment around the wheel bay and eye protection are required
  before any live dart test**; the CAD `launcher_mount` encloses the wheel sides/back but is not a
  projectile/finger guard. Verify wheel retention (hub/set screws/press fit) and balance before
  high-speed spinning; never run with cracked, loose or rubbing wheels.
- **Remove the front petal apron for live firing.** It reaches down to ~Z25 over the front service
  aperture and is display-only; with it removed the front path is clear in CAD (dart channel Y0–100,
  wheel outer half-width 31.8 mm inside ±39 mm aperture), but physical clearance, guard and muzzle
  path must be verified with the real assembly. Never fire with the apron fitted or without a
  backstop.
- **Never aim at people, eyes, pets or property.** Use a marked safe firing direction with a
  backstop and eye protection for operator/bystanders. Foam darts can still injure eyes.
- **Marked floor area only for walking:** 1.5 m leash radius, no table edges/stairs/traffic;
  walking on a table is prohibited. Keep hands, hair and cables clear of hips, crank, link, rods,
  guide bushings and the spinning launcher. Walking while the twin-motor launcher is armed/firing
  requires the second 18 AWG motor-power pair (or keep walking launcher-disabled) until the leash
  harness is re-rated and tested — see `hardware/power/power_budget.md`.
- **Three-supply architecture (mandatory):**
  - **Servo rail:** external 5 V **5 A** adapter → **5 A servo fuse** → latching **2-pole NC E-stop
    pole A** → 5 V servo rail (+2200 µF). Powers pan, tilt, wings, hips, belly disc, PCA9685 V+ if
    used, and the ARM relay coil via the physical ARM switch.
  - **Motor rail:** separate external 5 V **≥6 A** motor adapter → **6 A motor fuse** → **E-stop pole
    B** → 5 V motor rail (+1500 µF bulk plus 100 nF across each motor) → **ARM relay pole B NO** →
    dual H-bridge/MOSFET motor driver VM → two brushed motors (one reversed for counter-rotation).
  - **Logic:** separate USB charger 5 V **≥2 A** → ESP32-S3 CAM, PCA9685 VCC (3.3 V), motor-driver
    logic (verify board voltage), 74AHCT125 and LED ring. Logic stays up during E-stop so `ESTOP` is
    reported.
  - All mains adapters stay **outside** the printed enclosure; all 0 V rails meet at **one star
    ground**. No mains voltage enters the printed pod.
- **ARM relay (2-pole/DPST-NO or two relays with coils in parallel):** coil is fed only from the
  E-stop-switched servo rail through the **physical ARM switch**; no ESP32 GPIO can energize it.
  Pole A NO switches +5 V to the **feed/pusher MG996R only**; pole B NO switches the E-stop motor
  rail to the **motor driver VM only**. Both poles open on ARM off or E-stop.
- **Motor PWM:** GPIO47 → driver PWM/EN (3.3 V logic, 100 kΩ pulldown to star so reset/floating =
  off). GPIO47 boot state and driver `PWM=0 = off`, current rating, 3.3 V compatibility and thermal
  behavior are **unverified**.
- **Motor fuse/E-stop pole B is not separately sensed** in this baseline. A blown motor fuse or
  open E-stop pole B disables both flywheel motors, but GPIO39 still sees the E-stop-switched servo
  rail and cannot tell that failure from "wheels failed to spin"; the feed servo still pulses if
  armed/fired. This is a documented open issue; optional future improvement is a divider from the
  motor rail to spare GPIO14 plus firmware fault check. Do not rely on telemetry to detect a
  motor-fuse failure.
- **Worst-case simultaneous servo stall > 5 A** (7× MG996R + 2× SG90 can exceed 15 A if all stall),
  and flywheel start/inrush may be high. The 5 A servo and 6 A motor fuses/adapters protect the
  rails/wiring; they are **not** a guarantee that every stalled mechanism is safe. Never rely on
  servo torque to hold a hard stop (use the over-centre disc support) and verify current/thermal
  behavior on the bench/rough rig.

## 2. Safety requirements → implementation → verification matrix

| Requirement | Design implementation | Model/source proof | Physical status |
|---|---|---|---|
| Boot disarmed; servos at rest; wings closed; hips neutral; disc retracted; motors/feed off | `SafetyController` initial Disarmed; `ServoBank::setAllSafe`; motor PWM 0; feed rest; boot does not auto-home | Python tests for boot disarmed, boot with ARM sense high, boot with FIRE held | **UNRUN** on hardware |
| Network cannot arm, spin motors or fire | Command schema only `v,seq,token,mode,pan,tilt,flaps,hb[,walk]`; no arm/fire builder params; any forbidden key (`arm`,`fire`,`trigger`,`shoot`) at any depth rejected; dashboard has no fire/launch control | Protocol/controller/dashboard/sim tests | Bench packet tests **UNRUN** |
| Physical FIRE only; one new press = one latched launch sequence; holding never repeats; press during active sequence ignored | GPIO42 button to GND (pull-up); 30 ms debounce + 100 nF; `SafetyController` stable edge only when Armed + fresh heartbeat + E-stop released/fault-free; latched phases **spinup 350 ms (motors only) → feed 250 ms (motors + ch2 pusher) → coast 150 ms (pusher rest, motors spinning) → idle (motors off)**, total 750 ms; shots increment when feed starts; release during spinup still completes latched launch | Controller fire-edge/hold/arm-held/phase-timing/ignore-during-launch tests; showcase `physical_fire` phase order | Motors/flywheels/feed linkage/current/timing **UNRUN** |
| ARM hardware-cuts feed +5 V and motor driver VM (two poles); other servos stay on E-stop rail | Physical ARM switch feeds 5 V relay coil from E-stop-switched rail; pole A NO switches feed/pusher MG996R +5 V only; pole B NO switches motor-driver VM only; GPIO38 divider senses relay-switched feed rail | CAD/wiring reviewed; firmware requires ARM off→on cycle | Relay/coil/contact rating and divider wiring **UNRUN** |
| Boot with ARM already on does not arm; E-stop release / heartbeat loss requires ARM off→on + fresh link | Firmware requires having observed GPIO38 LOW while E-stop released before accepting a HIGH edge; heartbeat must be fresh; Python model matches ARM-cycle rules | Controller tests (boot, estop, heartbeat, arm cycle) | Sense/divider/relay **UNRUN** |
| Latching 2-pole NC E-stop cuts BOTH high-current rails; logic stays powered and reports ESTOP | Pole A opens servo +5 V before servo rail/relay coil; pole B opens motor +5 V before driver VM; separate USB keeps ESP32/PCA logic/motor-driver logic up; GPIO39 divider from E-stop-switched servo rail reads low when open/servo fuse blown | Python E-stop latch/release + launch-abort tests; wiring design | E-stop under load, both poles, **UNRUN**; motor branch not sensed |
| Heartbeat >300 ms loss: abort launch immediately (motors off, feed rest), freeze aim, close wings, settle disc, disarm; blocks fire/walk until fresh link + ARM cycle | Link timer in `SafetyController`; `freezeAim` holds last pan/tilt pulse; wings closed; motor PWM 0; feed rest; `WalkSequencer` settles; requires re-arm + fresh link | Controller heartbeat and launch-abort tests, WalkSequencer link-loss tests | Bench timeout/reconnect **UNRUN** |
| ARM loss/E-stop during active launch aborts immediately; no auto-rearm/resume | Launch phase state machine aborts on fault; hardware relay/E-stop drops motor VM and feed +5 V; firmware requires ARM off→on + fresh link | Controller abort tests; wiring design | Hardware abort timing **UNRUN** |
| Pan limits ±80°; tilt −10…+20° | Protocol validation + firmware clamps + servo pulse limits + CAD sweeps at limits (including launcher_mount, motors, flywheels, trim ballast) | Protocol tests; CAD sweeps pass 0 overlap | Actual servo travel/end-stops **UNRUN** |
| Walking manual only, edge-triggered, tracking never moves legs | `walk` accepted only `mode=manual`; controller applies edge detection; `tracking.py`/detector have no walk command path; tests enforce | Software tests (no tracking→walk path; manual-only; one step/request) | Firmware/hardware walk **UNRUN** |
| Walking requires ARM+heartbeat+no E-stop/fault; ARM off/E-stop/link loss aborts and settles | `WalkSequencer` abortReq/settle; `walkActive` gate; E-stop hardware cuts both +5 V rails; over-centre holds disc pose | Walk tests (ARM off, E-stop, link loss, queued request clear, settle) | Mechanical support/lift **UNRUN** |
| Always supported on belly disc or all three feet, never two legs | Gait phases move legs only while disc is down; settle freezes hips + disc support; front pads rubber, rear smooth skid | CAD support/COM checks; reference gait model | Rough-rig 1.3 kg gate **UNRUN** |
| Over-centre/hard-stop carries 1.3 kg weight when disc down; power loss holds safely | Crank r≈22 mm, link ≈35 mm, disc travel 18 mm (8 mm contact +10 mm lift); hard stop/over-centre geometry + guide rods fixed to disc lugs; disc servo under-slung 20.7 mm below base | CAD disc stroke/collision checks; support/COM checks; **mechanical over-centre stability not physically measured** | Power-off hold test **UNRUN** |
| Disc hidden under Ø130 base, bottom ~8 mm above floor stowed, extends 18 mm | CAD verified Ø90, stowed bottom Z8, extended relative −10 mm; lifted world min 0, feet 10 mm | CAD geometry checks | Printed fit/lift **UNRUN** |
| Fit/print electrical/thermal safety | Fit coupon; PCA9685 channels; 18 AWG power; 22 AWG signals; 2200 µF servo + 1500 µF motor bulk; 5 A servo / 6 A motor fuses; 2-pole E-stop/ARM relay; staggered starts/slew | CAD fit-bed checks; power estimate | All physical tests **UNRUN** |

## 3. Launch/fire-control truth table (logic; hardware ARM/E-stop gates also present)

| State / input | Launch command | Notes |
|---|---|---|
| Boot, no heartbeat | never | Disarmed; `heartbeat_fault=true`; motors off, feed rest, servos safe |
| Any network packet with `arm`/`fire`/`trigger`/`shoot` key | unchanged/rejected | Rejected at any depth, case-insensitive after trim; no network arm/spin/feed path |
| Boot ARM sense HIGH | disarmed | Must observe ARM path off then on |
| E-stop pressed/latched | never; hardware cuts both servo and motor rails | Logic reports `ESTOP`, stays powered; GPIO39 servo-rail sense low; motor rail not sensed |
| E-stop released, no ARM cycle | disarmed | Must observe ARM off then on with fresh link |
| Armed, heartbeat >300 ms loss | abort launch immediately; disarmed | Motors off, feed rest, aim freezes, wings close, walking settles; fresh link + ARM cycle required |
| Armed, fresh link, no fault, physical FIRE new press | **one latched sequence**: spinup 350 ms → feed 250 ms → coast 150 ms → idle (750 ms total) | Holding does not repeat; new presses during active sequence ignored; release during spinup still completes latched launch; shots increment at feed-phase start |
| Armed, FIRE held from boot/arm | none until release + new press | `fire_release_required` telemetry |
| Armed, walking | allowed if fire rule satisfied | Manual aim updates remain accepted during a walk step; still physical FIRE only; leash/motor-supply check required |
| Tracking or dashboard command | never | No code/protocol path to spin motors/feed/fire; no launch control in dashboard |
| Motor fuse/E-stop pole B open | motors dead; feed may still pulse if armed/FIRE pressed | **Not separately sensed** in baseline; open issue for optional GPIO14 motor-rail sense |

## 4. Walking safety sequence

1. Operator places pod on flat, marked floor within 1.5 m leash, legs on neutral witness marks,
   disc retracted by hand (no homing/limit switches). Ensure area clear and a backstop for firing;
   keep launcher guarded/pointed away from people. If walking the twin-flywheel launcher, use the
   second 18 AWG motor supply pair or keep the motor adapter disconnected/launcher disabled until
   the harness is re-rated/tested.
2. Power logic via USB charger; power servo adapter through 5 A fuse and release 2-pole E-stop
   pole A; if launching while walking, power motor adapter through 6 A fuse and E-stop pole B.
   Confirm telemetry `DISARMED`, no heartbeat fault after dashboard link, microSD slot empty.
3. ARM physical key off→on with E-stop released and fresh heartbeat. Only then does telemetry
   show `ARMED`. Walking requires `mode=manual`. ARM relay pole A feeds the feed MG996R and pole B
   feeds motor driver VM; pan/tilt/wings/hips/disc stay powered from the E-stop servo rail.
4. Each deliberate walk command edge starts a step: disc lowers alone; while supported on disc,
   hips swing with 100 ms stagger; disc raises to settle onto all three feet; hips push/return
   while planted. The rear smooth foot skids; front rubber pads grip.
5. `halt`, ARM off, E-stop, heartbeat loss, or leaving manual mode aborts to `settled` (hips
   freeze, disc stays/lowers to support). E-stop physically kills **both** +5 V rails; the
   mechanical over-centre/hard-stop must hold the disc-supported pose. **This hold is unverified
   until the rough rig with the 1.3 kg dummy passes.**
6. Recovery from any safety abort requires fresh heartbeat + physical ARM off→on cycle + a new
   deliberate walk request; the previous step never auto-resumes.
7. Before live firing: remove the front apron, fit the physical wheel guard/eye protection,
   confirm clear muzzle path/backstop, use standard foam darts only; keep physical FIRE under
   operator control; never fire while people/animals are in the line.

## 5. Mechanical/linkage safety checks (unrun)

- **Feed/pusher release with power off:** the feed MG996R +5 V is unpowered whenever ARM is off,
  E-stop is pressed or logic is off. The pusher/linkage must return to the rest position (clear of
  the dart and spinning nip) when unpowered; design a positive return/spring or geometry that
  retracts it and verify **with motors unpowered and dart unloaded** before fitting flywheels.
  Adjust pushrod length/padded end stops; verify no binding/stall during the 250 ms feed pulse and
  that the pusher cannot jam a dart against the wheels. Torque margin: MG996R class ~9.4 kg·cm at
  4.8 V is a **target**, not a guaranteed purchased-servo spec; measure feed force × lever arm and
  keep ≥2× margin; verify current during pulse.
- **Flywheel/motor retention and guard:** wheels Ø26 × 9 mm at X±18.8 mm, Y63.5–72.5 mm, Z205 mm;
  dry gap 11.6 mm (planned 1.1 mm compression on a 12.7 mm foam dart). Verify wheel hub/set
  screws/press fit cannot loosen, wheels run true/balanced, and no wheel/rub interference in
  `launcher_mount`; keep wheel guard/containment in place for powered tests. Check both motors run
  counter-rotating so rims drive the dart +Y. Verify driver current/thermal and motor/flywheel
  temperature. **RPM, nip force, dart speed, containment and launch reliability are UNRUN.**
- **Motor driver/current:** verify the chosen dual H-bridge/MOSFET driver meets measured pair
  stall/inrush (planning ≥2.5 A continuous/channel, ≥5 A peak total; many TB6612FNG-class boards
  are marginal), accepts 3.3 V PWM, has flyback protection, and PWM=0 really stops both motors.
  Confirm 100 kΩ pulldown holds driver PWM low at boot/reset. Bench-test with **wheels removed**
  and a current-limited motor supply first; fit flywheels only behind a guard with eye protection.
- **Servo horns/stops:** calibrate with horns removed; never let pan/tilt/wings/hips/disc drive
  into hard stops; verify pulse endpoints don't over-travel mechanical limits. Keep fingers away
  from linkages and spinning wheels during first powered moves.
- **Legs/hips/disc:** check 608ZZ seating, shaft retention, horn/coupler set screws, guide-rod
  engagement (23 mm stowed and extended per CAD), crank/link pivot retention, and that no wire/
  finger can be pinched. Walk on flat marked floor only; use the 1.3 kg rough-frame gate before
  printing/fitting final walking legs.
- **Loose ballast:** the 200 g steel base plate must be secured/retained so it cannot slide into
  servos/wires or fall out when lifted; the **captive ~25 g cradle trim ballast** (rear pocket at
  `TRIM_BALLAST_ZONE=(-22,22,-52,-44,197,206)`) must be covered/retained so it cannot become a
  projectile or shift, and the real cradle COM must be weighed/verified within 15 mm of the tilt
  axis.

## 6. Emergency response

- Press/twist **E-STOP** immediately for unexpected motion, flywheel rubbing/vibration, binding,
  smoke, smell, heat, dart jam/misfire or loss of control. E-stop physically cuts both servo and
  motor +5 V rails; logic should remain up and report `ESTOP` (if logic is also down, remove power
  at all adapters). Wait for both flywheels to stop before reaching into the launcher.
- Unplug **all three** adapters (servo, motor, USB) and disconnect fuses/leash before touching
  mechanism. Wait for servos, motors, driver, wheels and wires to cool. Do not replace a blown fuse
  without finding the cause; never substitute a higher-value fuse.
- For a walking tip/loss-of-support event, support the pod mechanically before touching wiring;
  clear people/objects; inspect over-centre stop, legs, bearings, crank/link and launcher guard
  before retry.
- Never bypass the fuses, 2-pole E-stop, 2-pole ARM relay, wheel guard or forbidden-key/monitor
  checks to make a demo work. Never operate without a backstop and eye protection.

## 7. Verification honesty

- **Software verified here:** 95 Python stdlib unit tests prove the reference protocol/safety/
  launch-sequence/walking model and no-network-arm/fire path; `ovis.showcase` passes 15/15 host
  simulation checks; see `software/tests/` and `docs/SIMULATION.md`. This does **not** prove
  firmware or hardware.
- **CAD/source verified here (after final rebuild):** `cad/verification.json` status
  `PASS_CAD_SOURCE_VERIFIED` with 0 failures and 18/18 targets true for geometry/sweep/clearance/
  balance/launcher-pinch checks; 25 watertight/bed-fit STLs and 25 per-part STEP files; see
  `docs/MASS_REPORT.md`.
- **NOT verified here:** firmware compile/flash, any wiring/voltage/divider measurement, 5 A/6 A
  fuse or 2-pole E-stop/ARM relay hardware cut, motor-driver rating/heat/GPIO47 boot state, motor
  RPM/current/inrush, flywheel balance/retention/guard, feed linkage release/force, current/thermal/
  sag, walking lift/gait/turn/1.3 kg rig, over-centre power-off hold, camera FOV through slit,
  printed fit/strength, actual foam-dart compression/speed/accuracy, and any physical price.
  These remain open in `docs/OPEN_ISSUES.md`.
