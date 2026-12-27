# OVIS-1 power budget and electrical limits

> **Status:** engineering estimate/design only. No current, voltage, thermal, inrush or fuse
> measurement was made on physical hardware. Verify with a current-limited supply, current clamp
> and meter before connecting the ESP32, servos, motor driver, flywheels or dart feed. All numbers
> below are planning estimates, not verified measurements.

## 1. Three-supply architecture (mandatory for the twin-flywheel launcher)

```
Mains (outside printed enclosure)
  ├─ 5 V 5 A servo adapter → 5 A fuse → 2-pole latching NC E-STOP pole A → 5 V servo rail (+2200 µF)
  │     ├─ pan, tilt, 2 wings, 3 hips, belly disc (+5 V)
  │     ├─ PCA9685 V+ (optional)
  │     └─ physical ARM switch → ARM relay coil (coil fed only from E-stop-switched rail)
  │            pole A NO → feed/pusher MG996R +5 V only
  │            pole B NO → motor driver VM (+5 V motor power) only
  ├─ 5 V ≥6 A motor adapter → 6 A fuse → E-STOP pole B → 5 V motor rail (+1500 µF + motor caps)
  │     └─ ARM relay pole B NO → dual H-bridge/MOSFET driver VM → 2 counter-rotating brushed motors
  └─ Separate USB charger 5 V ≥2 A → ESP32-S3-WROOM CAM + PCA9685 VCC (3.3 V) + 74AHCT125 + LED ring
                                           GPIO47 → motor driver PWM/EN (3.3 V, 100 kΩ pulldown)

Single star ground at the pod: servo adapter 0 V, motor adapter 0 V, USB charger 0 V, PCA9685 GND,
motor driver GND, E-stop/relay returns and logic ground meet at one point (not daisy-chained
through signal wires).
```

- **2-pole E-stop cuts both high-current rails.** Pole A opens the servo rail; pole B opens the
  motor rail. The ESP32-S3 CAM, PCA9685 logic (VCC), motor-driver logic, LED ring and level shifter
  stay powered from the USB logic supply so firmware reports `ESTOP`. Use a latching twist-release
  E-stop with two NC contact blocks (or a ganged 2-pole NC unit). Each contact must be rated for
  its branch (≥5 A DC servo pole, ≥6 A DC motor pole; prefer ≥10 A DC contacts and verify the DC
  rating, not just AC). Pressing E-stop also removes servo-rail power from the ARM relay coil, so
  both ARM relay poles open.
- **ARM relay gates both launch loads in hardware.** A DPST-NO relay (or two 5 V relays with coils
  in parallel, each with a flyback diode) is energized only by the physical ARM switch from the
  E-stop-switched servo rail. Pole A switches +5 V to the feed/pusher MG996R only; pole B switches
  the E-stop-switched motor rail to the motor driver VM only. No ESP32 GPIO can energize the coil.
  Contact rating: pole A ≥3 A DC, pole B ≥6 A DC (prefer ≥10 A DC per pole; verify at 5 V DC).
  Pan/tilt/wings/hips/disc stay powered from the E-stop servo rail when ARM is off.
- **Firmware is not the only cut.** GPIO47 only drives the motor driver PWM/enable. If ARM is off,
  E-stop is pressed, a fuse opens or the ESP32 crashes, the motor driver VM and feed servo +5 V
  are unpowered. A 100 kΩ pulldown at the driver PWM input keeps it off while the pin is
  high-impedance at boot/reset; verify GPIO47 boot state on the real FNK0085 board.
- **All mains adapters stay outside the printed enclosure.**
- **microSD slot stays empty** (GPIO38/39 are ARM/E-stop sense).
- **PCA9685 VCC = 3.3 V** so PWM high ≈3.3 V. Verify purchased MG996R/SG90 accept 3.3 V PWM;
  PCA9685 V+ may be fed from the E-stop-switched 5 V servo rail (or left unconnected if servo
  +5 V is bused directly). Feed servo +5 V still comes only through ARM relay pole A NO contacts.

## 2. Current estimates

### Logic side (separate USB charger, 5 V ≥2 A)

| Load | Typical / peak (5 V) | Notes |
|---|---:|---|
| Freenove ESP32-S3-WROOM CAM (WiFi AP active + OV2640 JPEG) | 0.25–0.60 A peak | WiFi TX bursts; board regulator/camera; verify with USB meter |
| PCA9685 logic (VCC 3.3 V from board or supplied 3.3 V) | ~0.005–0.015 A | logic only; servo current is from V+ rail |
| Motor driver logic VCC | ~0.005–0.02 A | depends on driver board; verify 3.3 V compatibility |
| 74AHCT125 level shifter + passives | <0.01 A | LED data only |
| WS2812 ring 16 LEDs at ≤25% firmware cap | ≤0.24 A worst-case white | 16 × ~60 mA × 0.247 ≈ 237 mA; colors/pulse lower |
| **Logic total (planning)** | **~0.35–0.9 A** | USB charger ≥2 A gives ample headroom; verify camera + WiFi + LED peak |

### Servo side (5 V 5 A adapter → 5 A fuse → E-stop pole A)

| Servo group | Qty | Free-moving / working estimate | Worst-case stall estimate |
|---|---:|---:|---:|
| MG996R pan/tilt | 2 | ~0.5–0.9 A each while moving against light load | ~2.0–2.5 A each @5 V (datasheet-class estimate, verify) |
| MG996R hips | 3 | ~0.5–1.0 A each during swing | ~2.0–2.5 A each |
| MG996R belly disc | 1 | ~0.7–1.3 A while lifting 1.3 kg (linkage mechanical advantage) | ~2.0–2.5 A stall |
| SG90 wings | 2 | ~0.15–0.35 A each moving | ~0.7 A each stall-class |
| MG996R feed/pusher (via ARM relay pole A) | 1 | ~0.5–0.9 A only during the 250 ms feed pulse | ~2.0–2.5 A stall |
| **Total free-moving all moving** | 9 | **~3.7–6.8 A** (planning range) | — |
| **Worst-case simultaneous stall** | 9 | — | **> 15–18 A** |

**Worst-case all-servo stall is far above the 5 A adapter/fuse rating.** The design therefore
relies on: (a) never stalling all servos, (b) firmware staggering (disc alone, 100 ms hip stagger,
~100°/s hip slew, feed pulse only during launch), (c) mechanical hard stops/over-centre disc support
so the disc servo does not continuously hold the pod weight, (d) the 5 A fuse protecting the
rail/wiring and the adapter's own current limit. A sustained stall can blow the 5 A fuse, brown out
the rail, or reset servos; test current in every phase before final assembly. Do not raise the fuse
rating without re-rating the adapter, wires, E-stop contacts, relay contacts, PCA9685 V+ trace and
connectors.

### Motor side (5 V ≥6 A motor adapter → 6 A fuse → E-stop pole B)

| Load | Qty | Free-running / flywheel estimate | Worst-case start/stall estimate |
|---|---:|---:|---:|
| 130/180-class 5 V brushed DC motor with Ø26 × 9 mm flywheel | 2 | ~0.4–1.2 A each loaded at speed (estimate; strongly wheel/motor dependent) | ~1.5–2.5 A each stall/start at 5 V (verify) |
| **Pair total** | 2 | **~0.8–2.4 A** | **~3–5 A** (short inrush may be higher) |

- **Dedicated motor adapter:** 5 V, **≥6 A** external supply. The motor pair and driver are isolated
  from the servo rail so flywheel start/inrush and brush noise do not brown out the ESP32/PCA9685
  or cause servo resets. Verify real inrush with a current probe/clamp and a current-limited supply
  before trusting the 6 A estimate.
- **Motor fuse:** 6 A fast/medium-blow (or verified slow-blow) in the motor adapter positive lead
  upstream of E-stop pole B. Holder rated ≥6 A. Wire/fuse/E-stop/relay must all be rated ≥6 A DC.
- **Motor driver:** dual H-bridge or dual MOSFET driver rated for the **measured** pair stall/inrush,
  planning ≥2.5 A continuous per channel and ≥5 A peak total (verify). Many small dual H-bridges
  (e.g. TB6612FNG-class, ~1.2 A continuous/channel) may be marginal for these motors; choose and
  test a driver with adequate current rating and flyback protection. Counter-rotation is obtained by
  reversing one motor's leads/strapping; verify both wheel rims drive the dart along +Y.
- **Motor rail decoupling/noise:** 1000–2200 µF ≥10 V low-ESR bulk capacitor near the driver plus
  100 nF ceramic across each motor's terminals; twist motor leads and keep them away from I2C,
  servo signals and FIRE/ARM/E-stop sense wiring. Verify the driver's flyback/body diodes and add
  external Schottky diodes only if the chosen driver requires them.
- **Motor fuse is not separately sensed** in this baseline: a blown motor fuse stops both flywheel
  motors (the driver is unpowered), but GPIO39 still sees the servo rail and cannot distinguish it
  from a normal launch where wheels fail to spin. This is a documented open issue; optional future
  improvement is a divider from the E-stop-switched motor rail to spare GPIO14 with a matching
  firmware fault check. Do not rely on telemetry alone to detect a motor-fuse failure.

## 3. Adapter, fuse, capacitor and feeder sizing

- **Servo adapter:** 5 V, 5 A external; verify actual voltage at the pod under load, not just at
  the adapter. If bench measurements show excessive sag/reset under allowed walking steps, use a
  verified higher-current 5 V adapter of the same voltage (budget line `W09`) rather than
  exceeding the 5 A fuse.
- **Motor adapter:** 5 V, ≥6 A external, separate from the servo and USB supplies. Verify loaded
  voltage at the motor driver VM under simultaneous spin-up of both motors.
- **Servo fuse:** 5 A in the servo adapter positive lead, upstream of E-stop pole A, before any
  branch. Holder rated for the fuse/current. Keep spare 5 A fuses. A blown servo fuse removes
  servo/relay power and drops GPIO39 E-stop sense LOW (firmware reports/latches ESTOP; logic stays
  up).
- **Motor fuse:** 6 A in the motor adapter positive lead, upstream of E-stop pole B. Keep spare
  6 A fuses; never bypass. A blown motor fuse is not separately sensed in this baseline (see above).
- **Bulk capacitors:** **2200 µF ≥10 V low-ESR** across the E-stopped 5 V servo rail near servo
  distribution; **1000–2200 µF ≥10 V low-ESR** across the E-stopped 5 V motor rail near the driver;
  plus 100 nF ceramics at logic/level-shifter ICs and across each motor. Observe polarity; a
  capacitor can momentarily source large current into a short, so fuses remain mandatory.
- **Leash (walking):** the existing walking addendum carries a 1.5 m flexible 18 AWG pair for
  +5 V/0 V servo power. **With the twin-motor launcher, walking while launching also requires a
  second 18 AWG motor supply pair (or the motor adapter disconnected / launcher physically
  disabled while walking).** Do not share the 5 A servo pair for motor current. Plan a second
  18 AWG pair or keep walking as a launcher-disabled mode until the harness is re-rated/tested.
  Copper drop at 5 A over 1.5 m (two conductors, ~0.0205 Ω/m at 20 °C):
  `2 × 1.5 × 0.0205 × 5 ≈ 0.31 V` plus connector/fuse/E-stop contact drops. Measure at the pod;
  keep total drop acceptable for servos/motors and verify connector/crimp temperature. FIRE,
  ARM, E-stop and sense wires can be 22 AWG in the same leash with strain relief. The leash must
  not pull the pod: 1.5 m working radius, marked floor area only, never on a table.
- **Signal/control wiring:** 22 AWG for GPIO/PCA9685 signals, I2C, LED data, FIRE, ARM/E-stop
  divider sense and motor-driver PWM. Keep servo/motor high-current returns away from GPIO sense
  returns except at the single star ground point.
- **GPIO protection:** GPIO38/39 dividers 10 kΩ top / 15 kΩ bottom (1%) give ~3.0 V at 5.0 V and
  ~3.15 V at 5.25 V, safely ≤3.3 V; verify with a meter. GPIO41 drives only 74AHCT125 input; LED
  ring 5 V data comes from shifter output. GPIO42 FIRE button to GND with internal pull-up.
  GPIO47 drives only the motor-driver PWM input with a 100 kΩ pulldown; verify the driver input is
  3.3 V compatible and that GPIO47 has no boot glitch on the FNK0085 board.

## 4. Bench power tests still required (UNRUN)

1. Adapter no-load/loaded voltages for servo and motor supplies; rail voltage at pod/driver during
   disc lift, each hip swing, turn, pan+tilt, simultaneous flywheel spin-up and physical FIRE.
2. Current clamp per servo/phase, per motor during spin-up and loaded launch, and peak inrush with
   bulk capacitors; confirm 5 A servo and 6 A motor fuses do not blow in normal sequences, and
   document any stall that does. Verify motor-driver temperature under repeated launches.
3. E-stop under load opens **both** servo and motor rails while ESP32 remains up and telemetry
   reports ESTOP; ARM relay pole A cuts feed +5 V and pole B cuts motor VM; logic side uninterrupted;
   verify GPIO47 pulldown keeps motors off during reset/boot.
4. 1.5 m leash voltage drop at actual peaks; connector/crimp/wire temperature after 10 cycles and
   with 1.3 kg disc lift; verify walking launcher power arrangement if used.
5. Brown-out/reset test: worst allowed step + FIRE while walking; no ESP32 reset, no servo glitch,
   no unintended flywheel/feed motion; fuse/thermal touch-safe.
6. Flywheel/dart safety and performance tests (spin-up RPM/time, current, wheel temperature, dart
   speed/feed reliability, containment) remain **UNRUN** and must be done only with wheels guarded,
   eye protection and foam darts only.
