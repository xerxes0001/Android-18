# OVIS-1 budget — stationary baseline vs walking addendum

> **No prices or links in this repository were invented.** `BOM.csv` leaves every
> `verified_actual_price_inr` and `supplier_link` field blank/TBD with status
> `UNVERIFIED_PRICE`; the numeric values in the `planning_cap_inr_not_a_quote`
> column are **internal budget ceilings/allocations**, not market quotes. Fill in
> real Indian supplier quotes with date and link before purchasing. Do not treat
> the allocation as an achievable price.

## 1. Stationary baseline (Phase 1, twin-flywheel launcher)

| Budget bucket | Planning cap (INR, not a quote) | What it covers |
|---|---:|---|
| Electronics & lighting (S01, S06–S08, S23) | **2,580** | Freenove ESP32-S3-WROOM CAM FNK0085 w/ camera, PCA9685, WS2812 16-ring, 74AHCT125, dual H-bridge/MOSFET motor driver |
| Servos, bearing, turntable (S02–S05) | **1,530** | 3× MG996R (pan, tilt, feed/pusher), 2× SG90 wings, 1× 608ZZ, 80/55/8 lazy Susan |
| Launcher motors/flywheels (S21–S22) | **270** | 2× 5 V brushed DC motors, 2× Ø26×9 mm flywheels (printed or purchased) |
| Power & safety (S09–S17, S24–S25) | **1,270** | 5 V 5 A servo adapter, separate 5 V ≥6 A motor adapter, 5 V ≥2 A USB logic charger, 5 A servo fuse + holder, 6 A motor fuse + holder, latching 2-pole NC E-stop, 2-pole/DPST-NO ARM relay, ARM switch, 2200 µF servo + 1000–2200 µF motor bulk caps, passives/dividers/flyback/pulldown, physical FIRE button/cable |
| Trim ballast (S26) | **50** | ~25 g captive steel trim ballast for rear cradle pocket (COM balance) |
| Fabrication & hardware (S18–S20) | **1,410** | White PLA+, PETG (incl. `launcher_mount`/feed bridge/ballast box), fasteners/magnets/wire/braid/feet |
| **Stationary planned total (caps)** | **7,750** | sum of line caps in `BOM.csv` where `included_in_stationary_cap=yes` |
| **Reserve (not spent unless needed)** | **200** | price variance/replacement/consumables; reduced from earlier ₹1,200 to absorb launcher hardware inside the cap |
| **Planned + reserve** | **7,950** | **≤ ₹8,000 cap**, with ₹50 unallocated headroom |
| **Purchase cap** | **8,000** | brief limit |

**What is verified:** only arithmetic on the chosen planning caps:
`7750 + 200 = 7950 ≤ 8000` (buckets: 2580 + 1530 + 270 + 1270 + 50 + 1410 = 7750).
**What is NOT verified:** actual Indian supplier prices, stock, taxes/shipping, motor/flywheel
performance, electrical ratings or links — none were researched or invented here. A line item whose
real quote exceeds its planning cap must be balanced by reserve/headroom or a verified alternative;
if real quotes push the total above ₹8,000, the build is over cap until costs are reduced.

The stationary baseline uses the PCA9685 and includes it in the stationary cap (not hidden in the
walking delta) because the final firmware/CAD design uses the PCA9685 for all servos, including the
launcher feed/pusher MG996R on channel 2. The launcher additions are based on **planning assumptions**
(motor class, Ø26×9 mm flywheels, 12.7 mm dart, 350/250/150 ms sequence) — motor RPM/current,
flywheel material/retention, driver rating and feed linkage still require bench verification.

## 2. Walking addendum delta — explicit budget overage warning

The walking addendum adds at least:

- **4 × MG996R** (3 hip + 1 belly-disc) → total 7× MG996R + 2× SG90 = 9 servos
- **6 × 608ZZ** (2 per hip) → total 7 bearings including the tilt bearing
- 2 × Ø6×104 mm guide rods + crank/link pivot hardware
- Extra filament for walking base/legs/belly disc/bushings + rough rig/tray/pendant
- **1.5 m leash** with 18 AWG flexible servo power pair, physical FIRE/ARM/E-stop wiring,
  connectors, gland/strain relief, optional printed pendant; **a second 18 AWG motor-supply pair
  (or launcher-disabled walking mode)** is required in the twin-flywheel design if launching while
  walking — see `hardware/power/power_budget.md`
- Rough-frame test items: 1.3 kg dummy weight (owned/sealed bottles/steel) and scrap/wood or
  drafted rig brackets, plus spares/optional second adapters if keeping both builds complete

**Over-budget statement (required by the walking addendum):** these items are **not** in the
₹7,750 stationary planning cap, the ₹7,950 planned+reserve total, or the ₹8,000 purchase cap. Four
MG996R servos, six 608ZZ bearings, rods/hardware, a 1.5 m 18 AWG leash assembly (plus possible second
motor pair), extra filament and test-rig consumables **will very likely push the complete walking
build above the ₹8,000 cap under the original compact limits**. The repository does **not** hide
this in the stationary total and does **not** invent walking prices to pretend it fits. Until real
quotes are collected, the walking delta total is **UNKNOWN / TBD** and the complete walking build is
**UNCONFIRMED AGAINST ₹8,000 (likely over cap)**.

`BOM.csv` rows `W01`–`W09` have `phase=walking_delta`, `included_in_stationary_cap=no`, blank
planning caps and blank verified prices with status `UNVERIFIED_PRICE`.

### Options to control walking cost (no invented prices)

1. **Reuse/owned stock:** use already-owned MG996R/608ZZ/PCA9685/NeoPixel/wire/test weights where
   condition and dimensions are verified; record actual quantities bought.
2. **Build stationary first, defer walking** until quotes are known; single-step walking is
   additive mechanical/electronics work, not required for Phase 1 turret demonstration.
3. **Share/convert the pod:** transfer shell/cradle/base electronics onto the walking base and
   reuse the same servo adapter, motor adapter, USB charger, fuses, 2-pole E-stop and 2-pole ARM
   relay; only buy a second set if both stationary and walking pods must operate simultaneously.
4. **Verified lower-cost equivalents** only after checking torque, current, dimensions and
   safety: e.g. alternative metal-gear servo with confirmed spline/current, sourced bearings
   with measured 8×22×7 dimensions, scrap/draft rig material instead of final prints. Do not
   substitute a weaker servo, remove the 5 A/6 A fuses, or bypass the 2-pole E-stop/ARM relay to
   save cost.
5. **Scrounge the rough rig:** use scrap wood/acrylic for the 1.3 kg rough-frame gate and draft
   prints until the rig passes, then buy final PETG for walking legs.
6. **Use reserve only after quotes**, and only on safety-critical items (fuses, 2-pole E-stop,
   2-pole ARM relay, genuine high-current 18 AWG flexible cable, connectors rated for 5 A/6 A).
7. If measured walking current/voltage sag requires a larger 5 V adapter, that is an additional
   cost in `W09`; never raise the 5 A/6 A fuses to mask it without re-rating every component and
   wire. Optional motor-rail sense divider on GPIO14 is a possible future safety improvement, not
   currently in the baseline.

## 3. Price/link honesty rules used here

- No fabricated INR prices, fake supplier URLs, or fake "verified" statuses.
- `BOM.csv` columns: `planning_cap_inr_not_a_quote`, `verified_actual_price_inr`,
  `price_status`, `supplier_link`. Actual price/status/link remain blank/TBD until a real
  purchase quote is recorded with date.
- Printed-mass planning factors in `docs/MASS_REPORT.md` are estimates, not slicer results;
  filament cost depends on actual spool price and slicer mass.
- Motor/flywheel/electrical performance and cost assumptions are **unverified**; tune/measure
  before final purchase or firing.
