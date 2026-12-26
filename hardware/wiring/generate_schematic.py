#!/usr/bin/env python3
"""Generate the OVIS-1 vector block schematic (SVG + PDF) with Matplotlib.

This is a system/safety wiring diagram, not a mains-construction drawing and
not a replacement for the detailed net list in wiring_table.csv.  Nothing in
the drawing was built or measured.  Run from the repo root:
    python3 hardware/wiring/generate_schematic.py
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle

OUT = Path(__file__).resolve().parent
BG = "#f7f8fa"
fig, ax = plt.subplots(figsize=(18, 12), dpi=160)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 180)
ax.set_ylim(0, 120)
ax.axis("off")

RED = "#c0392b"
BLK = "#111827"
ORG = "#d97706"
GRN = "#15803d"
YEL = "#ca8a04"
BLU = "#2563eb"
CYN = "#0891b2"
PUR = "#7c3aed"


def box(x, y, w, h, title, lines=None, fc="#ffffff", ec="#334155", title_color="#0f172a", lw=1.4, title_size=9.5, body_size=7.8):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=1.0",
                       fc=fc, ec=ec, lw=lw, zorder=2)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=title_size,
            fontweight="bold", color=title_color, zorder=3)
    if lines:
        for i, ln in enumerate(lines):
            ax.text(x + 1.5, y + h - 4.6 - i * 3.0, ln, ha="left", va="top", fontsize=body_size,
                    color="#1f2937", zorder=3)


def wire(pts, color=BLK, lw=1.7, ls="-", arrow=True, z=1):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=z)
    if arrow:
        x0, y0 = pts[-2]
        x1, y1 = pts[-1]
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=10,
                                     color=color, lw=lw, zorder=z, shrinkA=0, shrinkB=0))


def label(x, y, text, color="#111827", size=7.5, ha="center", weight="normal", bg="#f7f8fa"):
    ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color, fontweight=weight,
            zorder=6, bbox=dict(boxstyle="round,pad=0.15", fc=bg, ec="none", alpha=0.92))


# ---------- title ----------
ax.text(90, 117.5, "OVIS-1 — system, power and safety interlock schematic", ha="center", va="top",
        fontsize=17, fontweight="bold", color="#0f172a")
ax.text(90, 113.8, "Design/source only · NOT physically wired or tested · mains adapters outside printed enclosure · verify every net & divider ≤3.3 V before power-up",
        ha="center", va="top", fontsize=8.8, color="#475569")

# ---------- power chain left ----------
box(4, 97, 31, 11, "MAINS 230 V AC", ["External socket/plug", "keep outside enclosure"],
    fc="#fff7ed", ec="#b45309")
box(4, 80, 31, 12, "5 V 5 A adapter", ["Servo supply (external)", "verify voltage at pod"],
    fc="#fef2f2", ec=RED)
box(4, 64, 31, 11, "5 A fuse", ["inline/PCB holder", "upstream of E-stop"],
    fc="#fff1f2", ec="#9f1239")
box(4, 46, 31, 12, "LATCHING NC E-STOP", ["cuts +5 V servo rail only", "twist release; logic stays on"],
    fc="#fee2e2", ec="#991b1b")
box(4, 27, 31, 12, "5 V SERVO RAIL", ["+ 2200 µF ≥10 V bulk cap", "to star ground 0 V"],
    fc="#fef9c3", ec=YEL)
wire([(19.5, 97), (19.5, 92)], RED)
wire([(19.5, 80), (19.5, 75)], RED)
wire([(19.5, 64), (19.5, 58)], RED)
wire([(19.5, 46), (19.5, 39)], RED)
label(24, 96, "+5 V", RED)
label(24, 93.5, "L / N / PE → adapter", "#b45309", size=6.8)

# branch from servo rail to ARM relay/trigger and servo bus
box(48, 27, 34, 14, "ARM GATE (hardware)", ["E-stop rail → ARM key/toggle → 5 V relay coil (+ flyback diode)",
                                              "relay NO contacts switch +5 V → TRIGGER MG996R ONLY",
                                              "ARM off / E-stop → trigger unpowered"],
    fc="#eff6ff", ec=BLU)
wire([(35, 34), (48, 34)], RED)
label(41.5, 36.2, "E-stop-switched +5 V", RED, size=6.8)

box(4, 7, 39, 12, "PCA9685 V+ / servo +5 V bus", ["pan, tilt, 2× wings, 3× hips, belly disc", "signal grounds return to star ground"],
    fc="#fefce8", ec=YEL)
wire([(19.5, 27), (19.5, 19)], RED)
label(25, 23.5, "E-stopped +5 V", RED, size=6.8)

# ---------- USB charger / logic supply ----------
box(4, 65, 31, 10, "SEPARATE USB CHARGER", ["5 V ≥ 2 A (logic only)", "outside printed enclosure"],
    fc="#ecfeff", ec=CYN)
wire([(35, 70), (49, 70)], RED, lw=1.4)
label(41.5, 72.0, "+5 V logic", RED, size=6.8)

# ---------- ESP32 board center top ----------
box(50, 77, 56, 28, "Freenove ESP32-S3-WROOM CAM (FNK0085) — single board",
    ["USB charger 5 V → onboard regulator → 3.3 V logic",
     "Camera FPC: OV2640/OV5640 assumed DVP GPIO4–18 (verify FNK0085 schematic)",
     "WPA2 AP single client · MJPEG /stream · UDP command 4210 · telemetry 4211",
     "GPIO1 SDA / GPIO2 SCL → PCA9685 (3.3 V I2C, 0x40)",
     "GPIO41 LED ring data → 74AHCT125 → WS2812 ring (brightness ≤25%)",
     "GPIO42 FIRE (to GND, internal pull-up; 100 nF + 30 ms debounce)",
     "GPIO38 ARM sense · GPIO39 E-stop sense (3.3 V dividers)",
     "Spare/test pads: GPIO14, GPIO21, GPIO47 · microSD slot EMPTY (GPIO38/39)"],
    fc="#f0fdf4", ec="#166534", title_size=9.2, body_size=7.4)

# ---------- dividers / E-stop & ARM sense ----------
box(43, 52, 39, 17, "3.3 V SENSE DIVIDERS (1% resistors)",
    ["E-stop sense: E-stop-switched +5 V rail → 10 kΩ → GPIO39 → 15 kΩ → 0 V",
     "ARM sense: relay-switched trigger +5 V → 10 kΩ → GPIO38 → 15 kΩ → 0 V",
     "5.0 V → 3.0 V; 5.25 V → 3.15 V (≤3.3 V). E-stop/fuse/wire open → 0 V = ESTOP latched/reported",
     "microSD slot must remain physically EMPTY (SD_CMD GPIO38 / SD_CLK GPIO39)"],
    fc="#f5f3ff", ec=PUR, body_size=7.0)
wire([(19.5, 27), (38, 27), (38, 60.5), (43, 60.5)], PUR, lw=1.2)
label(38, 45.5, "servo rail sense", PUR, size=6.4)
# relay-switched trigger rail sense path schematic
wire([(82, 34), (90, 34), (90, 52)], PUR, lw=1.2)
label(91.5, 44, "trigger rail\nsense", PUR, size=6.2)
wire([(62, 52), (62, 77)], PUR, lw=1.2)
wire([(73.5, 52), (73.5, 77)], PUR, lw=1.2)
label(54, 51.2, "GPIO39", PUR, size=7)
label(67.5, 51.2, "GPIO38", PUR, size=7)

# ---------- trigger servo ----------
box(86, 22, 27, 16, "TRIGGER MG996R", ["+5 V only via ARM relay NO", "signal: PCA9685 ch2",
                                          "250 ms pull only on physical FIRE edge", "mechanical release with power off"],
    fc="#eff6ff", ec=BLU, body_size=7.2)
wire([(82, 31), (86, 31)], RED, lw=1.5)
label(84, 33, "+5 V", RED, size=6.4)

# ---------- FIRE button ----------
box(114, 52, 25, 17, "PHYSICAL FIRE BUTTON", ["Momentary NO: GPIO42 ↔ GND", "internal pull-up → pressed LOW",
                                                "100 nF cap + 30 ms debounce",
                                                "NO network arm/fire path"], fc="#fef2f2", ec=RED, body_size=7.0)
wire([(114, 60.5), (106, 60.5)], BLU, lw=1.3)
label(110, 62.4, "GPIO42", BLU, size=6.5)

# ---------- PCA9685 ----------
box(46, 4, 38, 21, "PCA9685 16-ch PWM · I2C 0x40",
    ["VCC = 3.3 V logic (not 5 V) · V+ = E-stopped 5 V servo rail",
     "ch0 pan · ch1 tilt · ch2 trigger · ch3 left wing · ch4 right wing",
     "ch5 front-left hip · ch6 front-right hip · ch7 rear hip · ch8 belly disc",
     "ch9–15 unused · 3.3 V PWM verify with servos · no channel power cut"],
    fc="#f0f9ff", ec="#0369a1", body_size=7.0)
wire([(78, 77), (78, 70), (41, 70), (41, 11), (46, 11)], YEL, lw=1.2)
label(47, 72, "SDA GPIO1 / SCL GPIO2 (3.3 V)", YEL, size=6.5)

# ---------- LEDs ----------
box(136, 78, 39, 24, "LEFT-EYE LED RING", ["16× WS2812 behind left slit", "GPIO41 → 74AHCT125 (5 V powered) → 330 Ω → DIN",
                                             "power from USB logic 5 V, not servo rail",
                                             "firmware hard cap 63/255 = 24.7% (≤25%)", "color codes state: boot/disarmed/armed/walk/trigger/estop"],
    fc="#fffbeb", ec="#a16207", body_size=7.0)
wire([(106, 89), (136, 89)], GRN, lw=1.3)
label(121, 91, "GPIO41 → 74AHCT125", GRN, size=6.5)

# ---------- servos right bottom ----------
box(136, 12, 39, 55, "SERVO OUTPUTS (9 total, walking config)",
    ["Stationary:",
     "  3× MG996R: pan, tilt, trigger",
     "  2× SG90: left wing, right wing",
     "Walking delta adds:",
     "  3× MG996R hips on vertical shafts in 2×608ZZ each",
     "  1× MG996R belly disc via crank r22 + link 35 mm",
     "  + 2 guide rods Ø6×104 mm fixed to disc lugs",
     "",
     "Power: E-stopped 5 V rail for pan, tilt, wings,",
     "hips, disc. Trigger +5 V via ARM relay NO only.",
     "Grounds: all 0 V return to ONE star ground.",
     "PCA9685 signals 22 AWG; 18 AWG servo power.",
     "", "WORST-CASE SIMULTANEOUS STALL > 5 A:",
     "fuse protects; stagger starts/slew; bench test."],
    fc="#f8fafc", ec="#334155", body_size=7.0)
wire([(84, 8), (136, 8)], ORG, lw=1.3)
label(110, 9.5, "ch0–ch8 PWM signals (22 AWG)", ORG, size=6.5)

# ---------- star ground ----------
box(50, 0.5, 90, 4.5, "SINGLE STAR GROUND (0 V)", None, fc="#e5e7eb", ec=BLK, title_size=8)
for x, lbl in [(55, "adapter 0 V"), (73, "USB charger 0 V"), (91, "PCA GND"), (109, "servo 0 V bus"), (127, "relay/diode + dividers")]:
    box(x, 0.8, 16, 3.0, lbl, None, fc="#f3f4f6", ec="#64748b", title_size=6.2)
# grounding lines from blocks
wire([(19.5, 27), (19.5, 3), (50, 3)], BLK, lw=1.6, arrow=False)
wire([(78, 4), (78, 0.5)], BLK, lw=1.4, arrow=False)
label(35, 4.0, "0 V reference / star ground bus", BLK, size=6.6)

# ---------- notes ----------
ax.text(4, 22.0, "Legend:", fontsize=8, fontweight="bold", color="#0f172a")
for i, (c, t) in enumerate([(RED, "+5 V power"), (BLK, "0 V / ground"), (PUR, "safety sense"), (YEL, "I2C / servo signals"), (GRN, "LED data")]):
    ax.plot([18 + i * 23, 22 + i * 23], [22, 22], color=c, lw=2.2)
    ax.text(23 + i * 23, 22, t, va="center", fontsize=6.8, color="#334155")
ax.text(4, 18.0, "Safety rules: boot DISARMED · no network arm/fire keys (forbidden keys rejected at any depth) · physical FIRE only · E-stop latches and cuts servo +5 V in hardware while logic stays powered · heartbeat >300 ms freezes aim/wings/trigger/walking until fresh link + ARM off→on cycle · trigger +5 V physically relay-gated by ARM.",
        fontsize=7.2, color="#7f1d1d", wrap=True)

for ext in ("svg", "pdf"):
    path = OUT / f"ovis1_schematic.{ext}"
    fig.savefig(path, bbox_inches="tight", facecolor=BG)
    print(f"wrote {path} ({path.stat().st_size} bytes)")
plt.close(fig)
