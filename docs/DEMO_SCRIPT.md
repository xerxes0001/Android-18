# OVIS-1 — 3-minute demo script and backup-video plan

> **Status:** this is the intended script for the built machine. The CAD, firmware source, host
> software and tests exist in this repository, but the physical pod has not been built or run here.
> Rehearse the script on the assembled pod with a cleared range, a backstop, a wheel guard and eye
> protection before presenting it. **Non-lethal foam darts only.**

## Roles

- **Presenter A** — narrates, holds the 2 m stationary FIRE button (or the 1.5 m walking leash pendant if demonstrating walking on the floor), never points the launcher at anyone and keeps hands clear of the spinning flywheel nip.
- **Presenter B** — drives the laptop dashboard: mode, deploy/stow, target click; keeps one hand near the 2-pole E-stop.
- **Range officer (can be Presenter B)** — confirms the backstop, wheel guard/eye protection, disarmed display state and that the table/firing line is clear.

## Pre-demo checklist (before the timer starts)

- [ ] Launcher unloaded for the tracking segment; one undamaged foam dart is staged only for the final firing beat.
- [ ] Backstop at least 1.5 m behind the target board; launcher below standing visitor face height; bystanders behind the firing line; eye protection and wheel guard fitted. Never reach into the wheel nip while spinning.
- [ ] E-stop released (twist/pull), ARM key **off**, FIRE button unplugged or held clear.
- [ ] Three supplies connected and checked: 5 V 5 A servo adapter → 5 A fuse → E-stop pole A → 2200 µF; 5 V ≥6 A motor adapter → 6 A fuse → E-stop pole B → 1500 µF; separate USB 5 V ≥2 A logic charger; single star ground verified.
- [ ] Motor driver PWM pulldown / GPIO47 off-at-boot verified; motor driver and 2-pole/DPST-NO ARM relay ratings bench-verified; motor fuse/E-stop pole B unsensed caveat understood.
- [ ] Serial monitor or telemetry panel visible to Presenter B, showing boot state `DISARMED`.
- [ ] Dashboard audio volume set for the hall; webcam-only simulation loaded as the immediate fallback.
- [ ] Fit checks and bench safety tests signed off in [ASSEMBLY.md](ASSEMBLY.md), [CALIBRATION.md](CALIBRATION.md) and [SAFETY.md](SAFETY.md).
- [ ] Walking is **not** demonstrated on the tabletop; if a built walking kit is shown, use only a marked flat floor area inside the 1.5 m leash radius as a separate segment (and either use the second 18 AWG motor pair or keep walking launcher-disabled).

## 0:00–0:25 — Hook and problem

> "This is OVIS-1, a 30-centimetre tabletop sentry pod. The hard part of a robot like this is not making the motor move — it is making the decision to move, and the decision to launch a foam dart, obey a person and fail safe. Watch what happens when I take the network away, press the emergency stop, or simply hold the button."

Point to the three legs, the white egg shell, the closed shield wings and the twin dark eye slits.

## 0:25–0:55 — Boot disarmed and deploy

1. Presenter B powers the logic and supplies. Telemetry shows `DISARMED`, eye ring dim amber, wings closed, flywheel motors off, feed/pusher at rest. Note the motor driver VM and feed MG996R +5 V are still dead because ARM is off.
2. Presenter B presses **Deploy**. Both wings open through their SG90s over about 0.5 s; the eye ring shifts to standby cyan. Presenter A notes the open width is about 210 mm.
3. Presenter A turns the physical **ARM** key on. The 2-pole relay clicks, telemetry changes to armed, and the eye ring changes colour. No launch occurs; motors remain commanded off.

Say: *"ARM is a physical key. It doesn't just tell the software; it closes two relay poles — one for the feed servo's 5 volts, one for the flywheel motor driver's power. The network has no arm field and no fire field."*

## 0:55–1:35 — Person tracking

1. Presenter B opens the dashboard, selects **Track**, and stands in the camera view at 2–4 m indoors. The bounding box locks on the largest person; the pod pans and tilts smoothly within ±80° pan and −10°…+20° tilt.
2. Presenter B steps out of view. The pod holds aim for 2 s, then begins a slow scan and plays the original "target lost" chime/tone.
3. Presenter B clicks **Manual aim** and nudges pan/tilt to show the dead band (3 % of frame width) and smooth acceleration.
4. Presenter A presses the physical FIRE button now, with ARM on and **the launcher unloaded** (safe demo). One debounced press starts one launch sequence: 350 ms motor spin-up → 250 ms feed/pusher pulse → 150 ms coast → idle, and the shot counter increments once when the feed starts. Holding the button does not repeat; a new press during the sequence is ignored.

Say: *"The laptop can aim; it cannot fire. One new physical press runs one 750-millisecond latched sequence: spin the flywheels first, feed one dart only when they are spinning, let it clear, then stop."*

## 1:35–2:10 — Safety interlocks on stage (unloaded)

1. **Heartbeat loss:** Presenter B chooses **Simulate link loss** (or stops the dashboard link task). After 300 ms telemetry shows `heartbeat_fault=true`/`link=false` and `state=DISARMED` (dashboard labels link lost): any active launch aborts immediately (motors off, feed rest), aim freezes, the eye ring changes, and firing/walking are blocked.
2. Reconnect the link. The pod stays disarmed. Presenter A cycles ARM **off → on**; fresh heartbeat and the ARM edge are both required before it can arm again.
3. **E-stop:** Presenter B presses the latching E-stop. The 2-pole switch cuts **both** the servo +5 V rail and the motor +5 V rail in hardware; the eye ring goes red; the ESP32 stays powered and telemetry reports `ESTOP`. Wait for the flywheels to stop. Presenter B releases the E-stop; the pod does **not** re-arm. ARM must be cycled off→on again.

Say: *"The E-stop doesn't ask the software for permission. It opens both 5-volt high-current rails — servos and flywheels — while the logic keeps running so the fault is visible and reported."*

## 2:10–2:40 — Launch beat (live, if permitted)

> Only proceed if the organisers permit foam darts, the backstop is in place, the physical wheel guard and eye protection are fitted, the pod is below face height and the front apron is removed. Foam darts only; no metal or hard projectiles.

1. Presenter A turns ARM **off**. With the pod stowed and pointed at the backstop, load **one standard foam dart** into the U-channel guide up to the feed/pusher, confirm the front path is clear (apron removed, guard in place), and re-enter the firing lane.
2. Presenter B confirms the target board is in view with no people in the line of fire. Presenter A turns ARM **on**.
3. Presenter A presses the cabled FIRE button once. The motors spin up for 350 ms, the PCA9685 ch2 pusher advances the dart into the spinning flywheel nip for 250 ms, the pusher retracts while the wheels coast for 150 ms, then the motors stop. One foam dart leaves the launcher and the shot counter increments once at feed start.
4. Presenter A holds the button to show that holding produces no second launch. Presenter A releases the button. Keep hands clear of the wheel nip until both wheels are completely stopped.

Say: *"One press, one sequence, 750 milliseconds: spin up, feed, coast, stop. The feed servo and the motor driver only have power through the ARM relay, and the 2-pole E-stop cuts both rails in hardware. The front apron is display only — removed before any live shot — and the non-lethal flywheel nip stays guarded."*

## 2:40–3:00 — Innovation and close

> "OVIS-1 is a complete engineering package, not just a shell: parametric CAD with a fit coupon and printed launcher mount, a single-board ESP32-S3 camera and servo controller, a twin counter-rotating foam-dart flywheel launcher with two supplies plus logic, a laptop tracker with a webcam-only simulation mode, and a safety model we can run as tests. The design fits a 220-millimetre printer, targets under 600 grams of printed parts (PLA+ display + PETG structure) and plans inside the ₹8,000 cap for the stationary baseline. We have been explicit about what is tested in simulation and what still needs bench and range tests. Thank you — questions?"

## If something fails on stage (fallback)

1. **Dart jams, pusher sticks or wheel rubs:** Presenter B hits E-stop immediately (cuts both rails), Presenter A turns ARM off and keeps the launcher pointed at the backstop. Do not reach into the wheel bay or troubleshoot live; wait for wheels to stop.
2. **Dashboard/camera drops:** Let the 300 ms heartbeat timeout do its job — show the aborted launch/motor-off, frozen pod and `heartbeat_fault`/disarmed telemetry as a feature. Recover by cycling ARM off→on after reconnecting, or switch to backup video.
3. **Servo brown-out, motor driver heat or fuse blows:** Power down all adapters; do not replace a fuse with a higher value. Remember the motor fuse/rail is not separately sensed — if motors stop while telemetry stays normal, suspect the motor fuse/pole B/E-stop or driver; switch to backup video.
4. **Any unsafe or ambiguous range condition:** Stop the demo. No dart is launched.

## Backup video plan (record before the event)

Record one continuous, unedited 3-minute take on the real assembled pod plus a 30-second "safety proof" clip, keep two copies (phone + laptop) and play from disk:

| Timecode | Shot | Must show |
|---|---|---|
| 0:00–0:20 | Slow orbit around boot-disarmed OVIS-1, telemetry visible | `DISARMED`, closed wings, amber eye, motors off/feed rest |
| 0:20–0:45 | Deploy, wing open, ARM key on | Wing motion, 2-pole relay click, armed state, no motion |
| 0:45–1:20 | Person tracking indoors and target-loss scan | Live video, bounding box, smooth gimbal, telemetry angles |
| 1:20–1:50 | Simulated link loss and recovery | `heartbeat_fault`/`link=false`/disarmed within 300 ms, no auto re-arm, manual ARM cycle |
| 1:50–2:10 | Latching E-stop while logic stays up | Both rails dead, red eye, telemetry `ESTOP`; release does not re-arm |
| 2:10–2:40 | Unloaded one-press sequence timing test, then a properly ranged single foam-dart launch at the backstopped target (only if firing was approved and safely recorded) | 750 ms spin-up/feed/coast, single shot count at feed start, wheel guard/backstop |
| 2:40–3:00 | Title card with repo link, budget, limitations | OVIS-1, YantraUtsav '27, "original design — simulated checks labelled" |

Film vertical and horizontal versions if the competition screen orientation is unknown. Keep the recorded file name and checksum in the demo folder on the presentation laptop; do not rely on hall Wi-Fi.
