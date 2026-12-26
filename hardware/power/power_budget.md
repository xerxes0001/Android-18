# OVIS-1 power budget and electrical limits

> **Status:** engineering estimate only. No current measurement was made on physical hardware.
> All servo/adapter/fuse behaviour must be bench-measured with a current clamp/meter and dummy
> loads before attaching the final blaster/legs.

## 1. Two-supply architecture (mandatory)

```
Mains (outside printed enclosure)
  ├─ 5 V 5 A adapter → 5 A fuse → latching NC E-STOP → 5 V servo rail (+ 2200 µF bulk)
  │     ├─ PCA9685 V+ / servo +5 V: pan, tilt, 2 wings, 3 hips, belly disc
  │     └─ ARM switch → 5 V relay coil (coil fed only from E-stop-switched rail)
  │            └─ relay NO contacts → +5 V to TRIGGER MG996R ONLY
  └─ Separate USB charger (5 V ≥2 A) → ESP32-S3-WROOM CAM + PCA9685 VCC (3.3 V) + 74AHCT125 + LED ring

Single star ground at the pod: 0 V servo supply, 0 V USB charger, PCA9685 GND, E-stop/relay
return and logic ground meet at one point (not daisy-chained through signal wires).
```

- **E-stop cuts only the servo side.** The ESP32-S3 CAM, PCA9685 logic (VCC), LED ring and
  level shifter stay powered so the firmware reports `ESTOP`.
- **ARM cuts only the trigger MG996R +5 V** through relay NO contacts. Pan/tilt/wings/hips/disc
  stay powered from the E-stop rail (they must hold/stow).
- **All mains adapters are outside the printed enclosure.**
- **microSD slot stays empty** (GPIO38/39 are ARM/E-stop sense).
- **PCA9685 VCC = 3.3 V** so PWM high ≈3.3 V. Verify purchased MG996R/SG90 accept 3.3 V PWM;
  PCA9685 V+ may be fed from the E-stop-switched 5 V servo rail (or left unconnected if servo
  +5 V is bused directly); trigger +5 V still comes only through the ARM relay NO contacts.

## 2. Current estimates

### Logic side (separate USB charger, 5 V ≥2 A)

| Load | Typical / peak (5 V) | Notes |
|---|---:|---|
| Freenove ESP32-S3-WROOM CAM (WiFi AP active + OV2640 JPEG) | 0.25–0.60 A peak | WiFi TX bursts; board regulator/camera; verify with USB meter |
| PCA9685 logic (VCC 3.3 V from board or supplied 3.3 V) | ~0.005–0.015 A | logic only; servo current is from V+ rail |
| 74AHCT125 level shifter + passives | <0.01 A | LED data only |
| WS2812 ring 16 LEDs at ≤25% firmware cap | ≤0.24 A worst-case white | 16 × ~60 mA × 0.247 ≈ 237 mA; colors/pulse lower |
| **Logic total (planning)** | **~0.35–0.9 A** | USB charger ≥2 A gives ample headroom; verify camera + WiFi + LED peak |

### Servo side (5 V 5 A adapter → 5 A fuse → E-stop)

| Servo group | Qty | Free-moving / working estimate | Worst-case stall estimate |
|---|---:|---:|---:|
| MG996R pan/tilt | 2 | ~0.5–0.9 A each while moving against light load | ~2.0–2.5 A each @5 V (datasheet-class estimate, verify) |
| MG996R hips | 3 | ~0.5–1.0 A each during swing | ~2.0–2.5 A each |
| MG996R belly disc | 1 | ~0.7–1.3 A while lifting 1.3 kg (linkage mechanical advantage) | ~2.0–2.5 A stall |
| SG90 wings | 2 | ~0.15–0.35 A each moving | ~0.7 A each stall-class |
| MG996R trigger (via ARM relay) | 1 | ~0.5–0.9 A only during 250 ms pull | ~2.0–2.5 A stall |
| **Total free-moving all moving** | 9 | **~3.7–6.8 A** (planning range) | — |
| **Worst-case simultaneous stall** | 9 | — | **> 15–18 A** |

**Worst-case all-servo stall is far above the 5 A adapter/fuse rating.** The design therefore
relies on: (a) never stalling all servos, (b) firmware staggering (disc alone, 100 ms hip
stagger, ~100°/s hip slew), (c) mechanical hard stops/over-centre disc support so the disc servo
does not continuously hold the pod weight, (d) the 5 A fuse protecting the rail/wiring and the
adapter's own current limit. A sustained stall can blow the 5 A fuse, brown out the rail, or
reset servos; test current in every phase before final assembly. Do not raise the fuse rating
without re-rating the adapter, wires, E-stop, relay contacts, PCA9685 V+ trace and connectors.

## 3. Adapter, fuse, capacitor and feeder sizing

- **Servo adapter:** 5 V, 5 A external; verify actual voltage at the pod under load, not just at
  the adapter. If bench measurements show excessive sag/reset under allowed walking steps, use a
  verified higher-current 5 V adapter of the same voltage (budget line `W09`) rather than
  exceeding the 5 A fuse.
- **Fuse:** 5 A in the adapter positive lead, upstream of the E-stop and before any branch. Use a
  holder rated for the fuse/current. Keep spare 5 A fuses. A blown fuse removes servo power and
  drops GPIO39 E-stop sense LOW (firmware reports/latches ESTOP; controls/logic stay up).
- **Bulk capacitor:** **2200 µF ≥10 V low-ESR electrolytic across the E-stopped 5 V servo rail**
  near the servo distribution, plus 100 nF ceramics at logic/level-shifter ICs. Observe polarity;
  a capacitor can momentarily source large current into a short, so fuse remains mandatory.
- **Leash (walking):** 1.5 m flexible 18 AWG pair for +5 V and 0 V servo power. Copper drop at
  5 A over 1.5 m (two conductors, ~0.0205 Ω/m at 20 °C):
  `2 × 1.5 × 0.0205 × 5 ≈ 0.31 V` plus connector/fuse/E-stop contact drops. Measure at the pod
  with a meter; keep total drop acceptable for servos and verify connector/crimp temperature.
  FIRE and E-stop control wires can be 22 AWG in the same leash with strain relief; keep main
  5 V/0 V power pair 18 AWG. The leash must not pull the pod: 1.5 m working radius, marked floor
  area only, never on a table.
- **Signal/control wiring:** 22 AWG for GPIO/PCA9685 signals, I2C, LED data, FIRE, ARM/E-stop
  divider sense. Keep servo high-current return away from GPIO sense returns except at the single
  star ground point.
- **GPIO protection:** GPIO38/39 dividers 10 kΩ top / 15 kΩ bottom (1%) give 3.0 V at 5.0 V and
  3.15 V at 5.25 V, safely ≤3.3 V; verify with a meter. GPIO41 drives only 74AHCT125 input; LED
  ring 5 V data comes from shifter output. GPIO42 FIRE button to GND with internal pull-up.

## 4. Bench power tests still required (UNRUN)

1. Adapter no-load/loaded voltage; rail voltage at pod during disc lift, each hip swing, turn,
   pan+tilt, and physical FIRE during walking.
2. Current clamp per servo/phase and peak inrush with 2200 µF; confirm 5 A fuse does not blow in
   normal/10-step walking, and document any stall that does.
3. E-stop under load cuts servo rail while ESP32 remains up and telemetry reports ESTOP; ARM
   relay cuts trigger +5 V only; logic side uninterrupted.
4. 1.5 m leash voltage drop at 5 A / actual peak; connector/crimp/wire temperature after 10
   cycles and with 1.3 kg disc lift.
5. Brown-out/reset test: worst allowed step + FIRE while walking; no ESP32 reset, no servo
   glitch, no accidental fire; fuse/thermal touch-safe.
