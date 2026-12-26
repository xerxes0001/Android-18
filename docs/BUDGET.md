# OVIS-1 budget — stationary baseline vs walking addendum

> **No prices or links in this repository were invented.** `BOM.csv` leaves every
> `verified_actual_price_inr` and `supplier_link` field blank/TBD with status
> `UNVERIFIED_PRICE`; the numeric values in the `planning_cap_inr_not_a_quote`
> column are **internal budget ceilings/allocations**, not market quotes. Fill in
> real Indian supplier quotes with date and link before purchasing. Do not treat
> the allocation as an achievable price.

## 1. Stationary baseline (Phase 1)

| Budget bucket | Planning cap (INR, not a quote) | What it covers |
|---|---:|---|
| Electronics & lighting (S01, S06–S08) | **2,360** | Freenove ESP32-S3-WROOM CAM FNK0085 w/ camera, PCA9685, WS2812 16-ring, 74AHCT125 |
| Servos, bearing, turntable (S02–S05) | **1,530** | 3× MG996R, 2× SG90, 1× 608ZZ, 80/55/8 lazy Susan |
| Power & safety (S09–S17) | **1,290** | 5 V 5 A adapter, separate USB charger, 5 A fuse + holder, latching NC E-stop, 5 V ARM relay, ARM switch, 2200 µF cap, passives, physical FIRE button/cable |
| Fabrication & hardware (S18–S20) | **1,370** | White PLA+, PETG, fasteners/magnets/wire/braid/feet |
| **Stationary planned total (caps)** | **6,650** | sum of line caps in `BOM.csv` where `included_in_stationary_cap=yes` |
| **Reserve (not spent unless needed)** | **1,200** | price variance, replacement/consumables, fit-coupon mistakes, extra filament/fasteners |
| **Planned + reserve** | **7,850** | **≤ ₹8,000 cap**, with ₹150 unallocated headroom |
| **Purchase cap** | **8,000** | brief limit |

**What is verified:** only arithmetic on the chosen planning caps: `6650 + 1200 = 7850 ≤ 8000`.
**What is NOT verified:** actual Indian supplier prices, stock, taxes/shipping, or links — none
were researched or invented here. A line item whose real quote exceeds its planning cap must be
balanced by reserve/headroom or a verified alternative; if real quotes push the total above
₹8,000, the build is over cap until costs are reduced.

The stationary baseline uses the PCA9685 and includes it in the stationary cap (not hidden in
the walking delta) because the final firmware/CAD design uses the PCA9685 for all servos.

## 2. Walking addendum delta — explicit budget overage warning

The walking addendum adds at least:

- **4 × MG996R** (3 hip + 1 belly-disc) → total 7× MG996R + 2× SG90 = 9 servos
- **6 × 608ZZ** (2 per hip) → total 7 bearings including the tilt bearing
- 2 × Ø6×104 mm guide rods + crank/link pivot hardware
- Extra filament for walking base/legs/belly disc/bushings + rough rig/tray/pendant
- **1.5 m leash** with 18 AWG flexible servo power pair, physical FIRE wiring, E-stop wiring,
  connectors, gland/strain relief, optional printed pendant
- Rough-frame test items: 1.3 kg dummy weight (owned/sealed bottles/steel) and scrap/wood or
  drafted rig brackets, plus spares/optional second adapter if keeping both builds complete

**Over-budget statement (required by the walking addendum):** these items are **not** in the
₹6,650 stationary planning cap, the ₹7,850 planned+reserve total, or the ₹8,000 purchase cap. Four MG996R servos, six 608ZZ bearings, rods/hardware, a 1.5 m
18 AWG leash assembly, extra filament and test-rig consumables **will very likely push the
complete walking build above the ₹8,000 cap under the original compact limits**. The repository
does **not** hide this in the stationary total and does **not** invent walking prices to pretend
it fits. Until real quotes are collected, the walking delta total is **UNKNOWN / TBD** and the
complete walking build is **UNCONFIRMED AGAINST ₹8,000 (likely over cap)**.

`BOM.csv` rows `W01`–`W09` have `phase=walking_delta`, `included_in_stationary_cap=no`, blank
planning caps and blank verified prices with status `UNVERIFIED_PRICE`.

### Options to control walking cost (no invented prices)

1. **Reuse/owned stock:** use already-owned MG996R/608ZZ/Arduino-era PCA9685/NeoPixel/wire/test
   weights where condition and dimensions are verified; record actual quantities bought.
2. **Build stationary first, defer walking** until quotes are known; single-step walking is
   additive mechanical/electronics work, not required for Phase 1 turret demonstration.
3. **Share/convert the pod:** transfer shell/cradle/base electronics onto the walking base and
   reuse the same 5 V 5 A adapter, USB charger, fuse, E-stop and relay; only buy a second set if
   both stationary and walking pods must operate simultaneously.
4. **Verified lower-cost equivalents** only after checking torque, current, dimensions and
   safety: e.g. alternative metal-gear servo with confirmed spline/current, sourced bearings
   with measured 8×22×7 dimensions, scrap/draft rig material instead of final prints. Do not
   substitute a weaker servo or remove the 5 A fuse/ARM relay/E-stop to save cost.
5. **Scrounge the rough rig:** use scrap wood/acrylic for the 1.3 kg rough-frame gate and draft
   prints until the rig passes, then buy final PETG for walking legs.
6. **Use reserve only after quotes**, and only on safety-critical items (fuse, E-stop, relay,
   genuine high-current 18 AWG flexible cable, connectors rated for 5 A).
7. If the measured walking current/voltage sag requires a larger 5 V adapter, that is an
   additional cost in `W09`; never raise the 5 A fuse to mask it without re-rating every
   component and wire.

## 3. Price/link honesty rules used here

- No fabricated INR prices, fake supplier URLs, or fake "verified" statuses.
- `BOM.csv` columns: `planning_cap_inr_not_a_quote`, `verified_actual_price_inr`,
  `price_status`, `supplier_link`. Actual price/status/link remain blank/TBD until a real
  purchase quote is recorded with date.
- Printed-mass planning factors in `docs/MASS_REPORT.md` are estimates, not slicer results;
  filament cost depends on actual spool price and slicer mass.
- Walking targets and any statement about cost fit are **not verified**.
