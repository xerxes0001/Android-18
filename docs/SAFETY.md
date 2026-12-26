# OVIS-1 safety case, interlocks and operating rules

> **Status:** safety design + Python reference-model tests + CAD checks only.
> The ESP32 firmware is **uncompiled/unflashed**, and **no physical safety test has been run**.
> Before any live firing or walking, complete the bench checks in this document, `firmware/README.md`,
> `docs/WALKING.md` and `docs/CALIBRATION.md`.

## 1. Intended use and hard limits

- **Stationary/foam-dart display turret only.** Use an unmodified **stock blaster** firing
  **stock foam darts only**; no projectiles, metal, pellets, paint, lasers, or modified blaster.
  A stock blaster’s mechanical safety remains intact; OVIS-1 only pulls/releases its trigger.
- **Loaded blaster envelope ≤ 140 × 45 × 90 mm and ≤ 200 g.** The CAD `blaster_envelope_…` is
  a bookkeeping envelope, not a claim that a purchased blaster fits/weighs this. Weigh and
  fit-check the actual blaster before installing it.
- **Remove the front petal apron for live firing.** It reaches down to ~Z25 over the front
  service aperture and is display-only; with it removed the muzzle path is clear in CAD, but
  physical clearance and the blaster’s actual muzzle must be verified. Never defeat the apron
  interlock/removal rule.
- **Never aim at people, eyes, pets or property.** Use a marked safe firing direction with a
  backstop and eye protection for operator/bystanders. Foam darts can still injure eyes.
- **Marked floor area only for walking:** 1.5 m leash radius, no table edges/stairs/traffic;
  walking on a table is prohibited. Keep hands, hair and cables clear of hips, crank, link,
  rods and guide bushings.
- **Two-supply architecture:** external 5 V 5 A adapter → **5 A fuse** → latching NC E-stop → servo
  rail; separate USB charger (5 V ≥2 A) for ESP32-S3 CAM, PCA9685 logic, 74AHCT125 and LED ring.
  All mains adapters stay **outside** the printed enclosure; all 0 V rails meet at one star
  ground. No mains voltage enters the printed pod.
- **Worst-case simultaneous servo stall > 5 A** (7× MG996R + 2× SG90 can exceed 15 A if all
  stall). The 5 A fuse/adapter protects the rail/wiring; it is **not** a guarantee that every
  stalled mechanism is safe. Never rely on servo torque to hold a hard stop; use the over-centre
  disc support and verify current/thermal behavior on the rough rig.

## 2. Safety requirements → implementation → verification matrix

| Requirement | Design implementation | Model/source proof | Physical status |
|---|---|---|---|
| Boot disarmed; servos at rest; wings closed; hips neutral; disc retracted | `SafetyController` initial state Disarmed; `ServoBank::setAllSafe`; boot doesn’t auto-home | Python tests for boot armed/high ARM and boot FIRE held | **UNRUN** on hardware |
| Network cannot arm or fire | Command schema only `v,seq,token,mode,pan,tilt,flaps,hb[,walk]`; no arm/fire builder params; any forbidden key (`arm`,`fire`,`trigger`,`shoot`) at any depth rejected; dashboard has no fire control | Protocol/controller/dashboard/sim tests | Bench packet tests **UNRUN** |
| Physical FIRE only; one new press = one 250 ms pull; holding never repeats | GPIO42 button to GND (pull-up); 30 ms debounce + 100 nF; `SafetyController` falling/rising stable edge only when Armed+fresh+no faults; 250 ms timer; `FIRE` held at arm requires release first | Controller fire-edge/hold/arm-held tests | Linkage/current/timing **UNRUN** |
| ARM hardware-cuts trigger servo +5 V only | Physical ARM switch feeds 5 V relay coil from E-stop-switched rail; relay NO contacts switch +5 V to trigger MG996R only; GPIO38 divider senses relay-switched rail | CAD/wiring reviewed; firmware requires ARM cycle | Relay/coil divider wiring **UNRUN** |
| Boot with ARM already on does not arm; E-stop release / heartbeat loss requires ARM off→on + fresh link | Firmware requires having observed GPIO38 LOW while E-stop released before accepting a HIGH edge; heartbeat must be fresh; Python model matches ARM-cycle rules | Controller tests (boot, estop, heartbeat, arm cycle) | Sense/divider/relay **UNRUN** |
| Latching NC E-stop cuts all servo power; logic stays powered and reports ESTOP | NC E-stop opens +5 V before servo rail/relay coil; separate USB keeps ESP32/PCA logic up; GPIO39 divider from E-stop-switched rail reads low when open/fuse blown | Python E-stop latch/release tests; wiring design | E-stop under load **UNRUN** |
| Heartbeat >300 ms loss: freeze aim, drop trigger, close wings, settle disc, disarm; blocks fire/walk until fresh link + ARM cycle | Link timer in `SafetyController`; `freezeAim` holds last pan/tilt pulse; wings closed; trigger inactive; `WalkSequencer` settles; requires re-arm + fresh link | Controller heartbeat tests, WalkSequencer link-loss tests | Bench timeout/reconnect **UNRUN** |
| Pan limits ±80°; tilt −10…+20° | Protocol validation + firmware clamps + servo pulse limits + CAD sweeps at limits | Protocol tests; CAD sweeps pass 0 overlap | Actual servo travel/end-stops **UNRUN** |
| Walking manual only, edge-triggered, tracking never moves legs | `walk` accepted only `mode=manual`; controller applies edge detection; `tracking.py`/detector have no walk command path; tests enforce | Software tests (no tracking→walk path; manual-only; one step/request) | Firmware/hardware walk **UNRUN** |
| Walking requires ARM+heartbeat+no E-stop/fault; ARM off/E-stop/link loss aborts and settles | `WalkSequencer` abortReq/settle; `walkActive` gate; E-stop hardware cuts power; over-centre holds disc pose | Walk tests (ARM off, E-stop, link loss, queued request clear, settle) | Mechanical support/lift **UNRUN** |
| Always supported on belly disc or all three feet, never two legs | Gait phases move legs only while disc is down; settle freezes hips + disc support; front pads rubber, rear smooth skid | CAD support/COM checks; reference gait model | Rough-rig 1.3 kg gate **UNRUN** |
| Over-centre/hard-stop carries 1.3 kg weight when disc down; power loss holds safely | Crank r≈22 mm, link ≈35 mm, disc travel 18 mm (8 mm contact +10 mm lift); hard stop/over-centre geometry + guide rods fixed to disc lugs; disc servo under-slung 20.7 mm below base | CAD disc stroke/collision checks; support/COM checks; **mechanical over-centre stability not physically measured** | Power-off hold test **UNRUN** |
| Disc hidden under Ø130 base, bottom ~8 mm above floor stowed, extends 18 mm | CAD verified Ø90, stowed bottom Z8, extended relative −10 mm; lifted world min 0, feet 10 mm | CAD geometry checks | Printed fit/lift **UNRUN** |
| Fit/print electrical/thermal safety | Fit coupon; PCA9685 channels; 18 AWG power; 22 AWG signals; 2200 µF; fuse; staggered starts/slew | CAD fit-bed checks; power estimate | All physical tests **UNRUN** |

## 3. Fire-control truth table (logic; hardware ARM gate also present)

| State / input | Trigger command | Notes |
|---|---|---|
| Boot, no heartbeat | never | Disarmed; `heartbeat_fault=true`; servos safe |
| Any network packet with `arm`/`fire`/`trigger`/`shoot` key | unchanged/rejected | Rejected at any depth, case-insensitive after trim |
| Boot ARM sense HIGH | disarmed | Must observe ARM path off then on |
| E-stop pressed/latched | never; hardware cuts servo rail | Logic reports `ESTOP`, stays powered |
| E-stop released, no ARM cycle | disarmed | Must observe ARM off then on with fresh link |
| Armed, heartbeat >300 ms loss | dropped immediately; disarmed | Aim freezes, wings close, walking settles; fresh link + ARM cycle required |
| Armed, fresh link, physical FIRE new press | **one** 250 ms pull then release | Holding does not repeat; FIRE held while arming forces release first |
| Armed, FIRE held from boot/arm | none until release + new press | `fire_release_required` telemetry |
| Armed, walking | allowed if fire rule satisfied | Manual aim updates remain accepted during a walk step; still physical FIRE only |
| Tracking or dashboard command | never | No code/protocol path to trigger; no fire control in dashboard |

## 4. Walking safety sequence

1. Operator places pod on flat, marked floor within 1.5 m leash, legs on neutral witness marks,
   disc retracted by hand (no homing/limit switches). Ensure area clear and backstop for firing.
2. Power logic via USB charger; power servo adapter through 5 A fuse and release E-stop.
   Confirm telemetry `DISARMED`, no heartbeat fault after dashboard link, microSD slot empty.
3. ARM physical key off→on with E-stop released and fresh heartbeat. Only then does telemetry
   show `ARMED`. Walking requires `mode=manual`.
4. Each deliberate walk command edge starts a step: disc lowers alone; while supported on disc,
   hips swing with 100 ms stagger; disc raises to settle onto all three feet; hips push/return
   while planted. The rear smooth foot skids; front rubber pads grip.
5. `halt`, ARM off, E-stop, heartbeat loss, or leaving manual mode aborts to `settled` (hips
   freeze, disc stays/lowers to support). E-stop physically kills all servo power; the mechanical
   over-centre/hard-stop must hold the disc-supported pose. **This hold is unverified until the
   rough rig with the 1.3 kg dummy passes.**
6. Recovery from any safety abort requires fresh heartbeat + physical ARM off→on cycle + a new
   deliberate walk request; the previous step never auto-resumes.
7. Before live firing: remove the front apron, confirm clear muzzle path/backstop, use stock
   blaster/darts and eye protection; keep physical FIRE under operator control; never fire while
   people/animals are in the line.

## 5. Mechanical/linkage safety checks (unrun)

- **Trigger release with power off:** the trigger mechanism must spring/linkage-return to the
  fully released state when the trigger MG996R is unpowered (ARM off/E-stop/boot). Adjust the
  pushrod/padded end stops and verify with the real blaster before any live dart. Torque margin:
  MG996R class ~9.4 kg·cm at 4.8 V is a **target**, not a guaranteed purchased-servo spec; measure
  trigger pull force × lever arm and keep ≥2× margin; verify no binding/stall.
- **Servo horns/stops:** calibrate with horns removed; never let pan/tilt/wings/hips/disc drive
  into hard stops; verify pulse endpoints don't over-travel mechanical limits. Keep fingers away
  from linkages during first powered moves.
- **Legs/hips/disc:** check 608ZZ seating, shaft retention, horn/coupler set screws, guide-rod
  engagement (23 mm stowed and extended per CAD), crank/link pivot retention, and that no wire/
  finger can be pinched. Walk on flat marked floor only; use the 1.3 kg rough-frame gate before
  printing/fitting final walking legs.
- **Loose-ballast:** 200 g steel base plate must be secured/retained so it cannot slide into
  servos/wires or fall out when lifted; optional cradle trim ballast must be captive.

## 6. Emergency response

- Press/twist **E-STOP** immediately for unexpected motion, binding, smoke, smell, heat, dart
  misfire or loss of control. E-stop physically cuts servo power; logic should remain up and
  report `ESTOP` (if logic is also down, remove power at the adapter).
- Unplug **both** adapters and disconnect the servo power fuse/leash before touching mechanism.
  Wait for servos/ESCs/wires to cool. Do not replace a blown fuse without finding the cause.
- For a walking tip/loss-of-support event, support the pod mechanically before touching wiring;
  clear people/objects; inspect over-centre stop, legs, bearings and crank/link before retry.
- Never bypass the fuse, E-stop, ARM relay, or forbidden-key/monitor checks to make a demo work.

## 7. Verification honesty

- **Software verified here:** Python stdlib unit tests prove the reference protocol/safety/fire/
  walking model and no-network-arm/fire path; see `software/tests/` and run output in README.
- **CAD/source verified here:** `cad/verification.json` status `PASS_CAD_SOURCE_VERIFIED` with
  0 failures for geometry/sweep/clearance/balance/targets; see `docs/MASS_REPORT.md`.
- **NOT verified here:** firmware compile/flash, any wiring/voltage/divider measurement, fuse/
  E-stop/relay hardware cut, FIRE linkage, current/thermal/sag, walking lift/gait/turn/1.3 kg rig,
  over-centre power-off hold, camera FOV through slit, printed fit/strength, actual blaster fit/
  weight/release, and any price. These remain open in `docs/OPEN_ISSUES.md`.
