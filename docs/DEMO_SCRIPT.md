# OVIS-1 — 3-minute demo script and backup-video plan

> **Status:** this is the intended script for the built machine. The CAD, firmware source, host software and tests exist in this repository, but the physical pod has not been built or run here. Rehearse the script on the assembled pod with a cleared range and a backstop before presenting it.

## Roles

- **Presenter A** — narrates, holds the 2 m stationary FIRE button (or the 1.5 m walking leash pendant if demonstrating walking on the floor), never points the muzzle at anyone.
- **Presenter B** — drives the laptop dashboard: mode, deploy/stow, target click; keeps one hand near the E-stop.
- **Range officer (can be Presenter B)** — confirms the backstop, the disarmed display state and that the table is clear.

## Pre-demo checklist (before the timer starts)

- [ ] Blaster unloaded for the tracking segment; foam darts are staged only for the final firing beat.
- [ ] Backstop at least 1.5 m behind the target board; muzzle below standing visitor face height; bystanders behind the firing line.
- [ ] E-stop released (twist/pull), ARM key **off**, FIRE button unplugged or held clear.
- [ ] 5 V servo supply and separate USB charger connected; star ground verified; 5 A fuse installed.
- [ ] Serial monitor or telemetry panel visible to Presenter B, showing boot state `DISARMED`.
- [ ] Dashboard audio volume set for the hall; webcam-only simulation loaded as the immediate fallback.
- [ ] Fit checks and bench safety tests signed off in [ASSEMBLY.md](ASSEMBLY.md) and [SAFETY.md](SAFETY.md).
- [ ] Walking is **not** demonstrated on the tabletop; if a built walking kit is shown, use only a marked flat floor area inside the 1.5 m leash radius as a separate segment.

## 0:00–0:25 — Hook and problem

> "This is OVIS-1, a 30-centimetre tabletop sentry pod. The hard part of a robot like this is not making the motor move — it is making the decision to move, and the decision to fire, obey a person and fail safe. Watch what happens when I take the network away, press the emergency stop, or simply hold the button."

Point to the three legs, the white egg shell, the closed shield wings and the twin dark eye slits.

## 0:25–0:55 — Boot disarmed and deploy

1. Presenter B powers the logic and servo supplies. Telemetry shows `DISARMED`, eye ring dim amber, wings closed.
2. Presenter B presses **Deploy**. Both wings open through their SG90s over about 0.5 s; the eye ring shifts to standby cyan. Presenter A notes the open width is about 210 mm.
3. Presenter A turns the physical **ARM** key on. The relay clicks, telemetry changes to armed, and the eye ring changes colour. No firing occurs.

Say: *"ARM is a physical key. It doesn't just tell the software; it energises the trigger servo through a relay. The network has no arm field and no fire field."*

## 0:55–1:35 — Person tracking

1. Presenter B opens the dashboard, selects **Track**, and stands in the camera view at 2–4 m indoors. The bounding box locks on the largest person; the pod pans and tilts smoothly within ±80° pan and −10°…+20° tilt.
2. Presenter B steps out of view. The pod holds aim for 2 s, then begins a slow scan and plays the original "target lost" chime/tone.
3. Presenter B clicks **Manual aim** and nudges pan/tilt to show the dead band (3 % of frame width) and smooth acceleration.
4. Presenter A presses the physical FIRE button now, with ARM still on but before the final beat? **Do not do this with a loaded blaster.** For a safe demonstration, keep the blaster unloaded and use only the telemetry fire count, or skip this button test during the show (it is covered in bench test 5). If demonstrating unloaded: one press increments the shot count once; holding the button does not repeat.

Say: *"The laptop can aim; it cannot fire. The trigger pull only happens on a new physical press while armed, and only for 250 milliseconds."*

## 1:35–2:10 — Safety interlocks on stage (unloaded)

1. **Heartbeat loss:** Presenter B chooses **Simulate link loss** (or stops the dashboard link task). After 300 ms telemetry shows `heartbeat_fault=true`/`link=false` and `state=DISARMED` (dashboard labels link lost): aim freezes, the eye ring changes, firing/walking are blocked.
2. Reconnect the link. The pod stays disarmed. Presenter A cycles ARM **off → on**; fresh heartbeat and the ARM edge are both required before it can arm again.
3. **E-stop:** Presenter B presses the latching E-stop. All servo power drops in hardware; the eye ring goes red; the ESP32 stays powered and telemetry reports `ESTOP`. Presenter B releases the E-stop; the pod does **not** re-arm. ARM must be cycled off→on again.

Say: *"The E-stop doesn't ask the software for permission. It breaks the 5 volt servo rail. The logic keeps running so the fault is visible and reported."*

## 2:10–2:40 — Firing beat (live, if permitted)

> Only proceed if the organisers permit foam darts, the backstop is in place, the muzzle is below face height and the front apron is removed.

1. Presenter A turns ARM **off**. With the pod stowed and pointed at the backstop, load one unmodified stock foam dart, confirm the muzzle has a clear path (front apron removed), and re-enter the firing lane.
2. Presenter B confirms the target board is in view with no people in the line of fire. Presenter A turns ARM **on**.
3. Presenter A presses the cabled FIRE button once. The trigger servo pulls for 250 ms and releases; one dart hits the target board; the shot counter increments once.
4. Presenter A holds the button to show that holding produces no second shot. Presenter A releases the button.

Say: *"One press, one pull, 250 milliseconds. The trigger linkage releases fully when power is removed, and the front apron is only a display cover — it is removed before any live shot."*

## 2:40–3:00 — Innovation and close

> "OVIS-1 is a complete engineering package, not just a shell: parametric CAD with a fit coupon, a single-board ESP32-S3 camera and servo controller, a laptop tracker with a webcam-only simulation mode, and a safety model we can run as tests. The design fits a 220-millimetre printer, targets under 600 grams of printed parts (PLA+ display + PETG structure) and plans inside the ₹8,000 cap for the stationary baseline. We have been explicit about what is tested in simulation and what still needs bench and range tests. Thank you — questions?"

## If something fails on stage (fallback)

1. **Blaster jams or trigger sticks:** Presenter B hits E-stop immediately, Presenter A turns ARM off and keeps the muzzle on the backstop. Do not troubleshoot live.
2. **Dashboard/camera drops:** Let the 300 ms heartbeat timeout do its job — show the frozen pod and `heartbeat_fault`/disarmed telemetry as a feature. Recover by cycling ARM off→on after reconnecting, or switch to backup video.
3. **Servo brown-out or fuse blows:** Power down both supplies; do not replace a fuse with a higher value. Switch to backup video.
4. **Any unsafe or ambiguous range condition:** Stop the demo. No dart is fired.

## Backup video plan (record before the event)

Record one continuous, unedited 3-minute take on the real assembled pod plus a 30-second "safety proof" clip, keep two copies (phone + laptop) and play from disk:

| Timecode | Shot | Must show |
|---|---|---|
| 0:00–0:20 | Slow orbit around boot-disarmed OVIS-1, telemetry visible | `DISARMED`, closed wings, amber eye |
| 0:20–0:45 | Deploy, wing open, ARM key on | Wing motion, relay click, armed state |
| 0:45–1:20 | Person tracking indoors and target-loss scan | Live video, bounding box, smooth gimbal, telemetry angles |
| 1:20–1:50 | Simulated link loss and recovery | `heartbeat_fault`/`link=false`/disarmed within 300 ms, no auto re-arm, manual ARM cycle |
| 1:50–2:10 | Latching E-stop while logic stays up | Servos dead, red eye, telemetry `ESTOP`; release does not re-arm |
| 2:10–2:40 | Unloaded one-press/one-pull and hold-does-not-repeat test, then a properly ranged single dart shot at the backstopped target (only if firing was approved and safely recorded) | 250 ms pull, single shot count, backstop |
| 2:40–3:00 | Title card with repo link, budget, limitations | OVIS-1, YantraUtsav '27, "original design — simulated checks labelled" |

Film vertical and horizontal versions if the competition screen orientation is unknown. Keep the recorded file name and checksum in the demo folder on the presentation laptop; do not rely on hall Wi-Fi.
