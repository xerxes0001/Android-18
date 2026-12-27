#!/usr/bin/env python3
"""Generate the OVIS-1 vector block schematic (SVG + PDF) with Matplotlib.

This is a system/safety wiring diagram, not a mains-construction drawing and
not a replacement for the detailed net list in wiring_table.csv.  It shows the
twin counter-rotating flywheel launcher architecture: separate servo/motor
adapters, 2-pole latching NC E-stop cutting both +5 V rails, 2-pole ARM relay
gating feed MG996R +5 V and motor driver VM, GPIO47 motor PWM, GPIO38/39 sense
dividers, physical FIRE, PCA9685 channels and the separate USB logic supply.
Nothing in the drawing was built or measured; ratings/timing are planning
assumptions.  Run from the repo root:
    python3 hardware/wiring/generate_schematic.py
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(__file__).resolve().parent
BG = "#f7f8fa"
fig, ax = plt.subplots(figsize=(20, 14), dpi=150)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 200)
ax.set_ylim(0, 140)
ax.axis("off")

RED = "#c0392b"
BLK = "#111827"
ORG = "#d97706"
GRN = "#15803d"
YEL = "#b45309"
BLU = "#2563eb"
CYN = "#0e7490"
PUR = "#7c3aed"
GREY = "#475569"


def box(x, y, w, h, title, lines=None, fc="#ffffff", ec="#334155",
        title_color="#0f172a", lw=1.4, title_size=9.5, body_size=7.7,
        align="center"):
    p = FancyBboxPatch((x, y), w, h,
                       boxstyle="round,pad=0.25,rounding_size=1.0",
                       fc=fc, ec=ec, lw=lw, zorder=2)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h - 1.5, title, ha="center", va="top",
            fontsize=title_size, fontweight="bold", color=title_color, zorder=3)
    if lines:
        body = "\n".join(lines)
        if align == "center":
            ax.text(x + w / 2, y + h - 4.6, body, ha="center", va="top",
                    fontsize=body_size, color=BLK, linespacing=1.28, zorder=3)
        else:
            ax.text(x + 1.2, y + h - 4.4, body, ha="left", va="top",
                    fontsize=body_size, color=BLK, linespacing=1.25, zorder=3)
    return p


def arrow(x1, y1, x2, y2, color=BLK, lw=1.5, style="-|>", ls="-", ms=10, rad=0.0):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                        mutation_scale=ms, lw=lw, color=color, zorder=1,
                        linestyle=ls,
                        connectionstyle=f"arc3,rad={rad}")
    ax.add_patch(a)


def label(x, y, text, color=BLK, size=7.3, ha="center", va="center", weight="normal"):
    ax.text(x, y, text, color=color, fontsize=size, ha=ha, va=va,
            fontweight=weight, zorder=4,
            bbox=dict(boxstyle="round,pad=0.16", fc=BG, ec="none", alpha=0.88))


# Title / honesty banner
ax.text(100, 136.5, "OVIS-1 — planned twin-flywheel launcher wiring & safety interlocks",
        ha="center", va="center", fontsize=16.5, fontweight="bold", color=BLK)
ax.text(100, 132.6,
        "DESIGN ONLY — UNBUILT / UNMEASURED. Not a mains drawing. All timing, current, fuse, relay and driver ratings are planning assumptions (see power_budget.md).",
        ha="center", va="center", fontsize=8.8, color=RED, fontweight="bold")
ax.text(100, 128.8,
        "Scope: non-lethal foam dart/pellet only. Physical FIRE/ARM only; boot disarmed; latching 2-pole E-stop cuts BOTH +5 V rails; logic stays powered from separate USB charger.",
        ha="center", va="center", fontsize=8.2, color=GREY)

# ---------------- Supplies (left column) ----------------
box(3, 100, 27, 19, "USB logic supply",
    ["External 5 V ≥2 A charger", "ESP32-S3-WROOM CAM", "PCA9685 VCC = 3.3 V", "74AHCT125 + WS2812 ring", "motor-driver logic VCC (verify)", "Logic stays up on E-stop"],
    fc="#eef6ff", ec=BLU)
box(3, 66, 27, 23, "5 V 5 A SERVO adapter",
    ["External mains adapter", "outside enclosure", "→ 5 A servo fuse", "→ E-STOP pole A (NC)", "→ 5 V servo rail", "2200 µF ≥10 V bulk"],
    fc="#fef2f2", ec=RED)
box(3, 30, 27, 23, "5 V ≥6 A MOTOR adapter",
    ["External mains adapter", "outside enclosure", "→ 6 A motor fuse", "→ E-STOP pole B (NC)", "→ 5 V motor rail", "1500 µF ≥10 V + 100 nF/motor"],
    fc="#fff7ed", ec=ORG)

# ---------------- Fuses + E-stop ----------------
box(36, 108, 22, 11, "5 A servo fuse",
    ["inline/PCB holder ≥5 A", "spares; never bypass"], fc="#fff5f5", ec=RED, title_size=8.7)
box(36, 86, 22, 11, "6 A motor fuse",
    ["NOT separately sensed", "open issue: GPIO14 option"], fc="#fff7ed", ec=ORG, title_size=8.7)
arrow(30, 109.5, 36, 113.5, RED)
arrow(30, 76.5, 36, 91.5, ORG)

box(64, 84, 23, 37, "2-POLE LATCHING\nNC E-STOP",
    ["Twist-release, ganged", "pole A: cuts servo +5 V", "pole B: cuts motor +5 V",
     "0 V returns continuous", "logic stays powered", "CONTACTS: ≥6 A DC each", "(prefer ≥10 A DC; verify)"],
    fc="#fdecec", ec=RED, title_size=9.0, lw=1.8)
ax.text(75.5, 82.0, "E-stop release ≠ re-arm", ha="center", fontsize=7.2,
        color=RED, style="italic")
arrow(58, 113.0, 64, 111.0, RED)
arrow(58, 91.5, 64, 94.0, ORG)

# ---------------- 5 V rails + ARM relay ----------------
box(94, 104, 37, 17, "5 V SERVO RAIL (E-stop pole A)",
    ["2200 µF bulk across rail", "pan, tilt, wings, hips, disc", "PCA9685 V+ (optional)",
     "+ relay coil via ARM switch", "FEED MG996R only via relay pole A"],
    fc="#fef2f2", ec=RED, title_size=8.8, body_size=7.4)
box(94, 72, 37, 17, "5 V MOTOR RAIL (E-stop pole B)",
    ["1500 µF bulk near driver", "+ 100 nF across each motor",
     "→ ARM relay pole B NO → driver VM", "NEVER powered when ARM off/E-stop", "motor fuse loss NOT sensed"],
    fc="#fff7ed", ec=ORG, title_size=8.8, body_size=7.4)
arrow(87, 111.0, 94, 113.0, RED)
arrow(87, 94.0, 94, 84.0, ORG)

box(94, 38, 37, 27, "ARM RELAY — 2-POLE / DPST-NO",
    ["Coil: 5 V only from E-stop servo rail", "via physical ARM switch (no GPIO!)",
     "flyback diode across coil", "pole A NO → feed MG996R +5 V",
     "pole B NO → motor driver VM", "CONTACTS: ≥10 A DC/pole planning", "verify DC rating & both poles"],
    fc="#f5f3ff", ec=PUR, title_size=9.0, lw=1.7)

# ARM switch + coil representation
box(143, 109, 20, 15, "ARM SWITCH",
    ["physical key/toggle", "breaks/energizes", "relay coil +5 V", "boot/E-stop resets", "require off→on edge"],
    fc="#f5f3ff", ec=PUR, title_size=8.7, body_size=7.2)
arrow(131, 112.0, 143, 115.5, PUR)
arrow(153, 109.0, 153, 84.0, PUR, rad=0.0, ls="--")
label(162, 99, "coil path\nfrom servo rail\nvia ARM switch\n+ flyback diode", PUR, 7.0)
arrow(131, 56.0, 143, 92.0, PUR, rad=-0.25, ls="--")
arrow(131, 48.0, 148, 78.0, ORG, rad=-0.15)

# ---------------- Feed servo and motor driver / motors ----------------
box(158, 86, 36, 17, "FEED / PUSHER MG996R",
    ["+5 V ONLY via ARM relay pole A NO", "signal: PCA9685 ch2 (22 AWG)",
     "rest 1500 µs / push 1050 µs", "push during 250 ms feed phase only", "linkage & feed geometry UNVERIFIED"],
    fc="#ecfdf5", ec=GRN, title_size=8.8, body_size=7.3)
arrow(131, 63.0, 158, 93.0, PUR, rad=-0.15, ls="--")
label(144.5, 84.0, "pole A NO\nswitched +5 V", GRN, 7.0)

box(158, 44, 36, 25, "DUAL H-BRIDGE / MOSFET DRIVER",
    ["VM: +5 V ONLY via ARM relay pole B NO", "PWM/EN: ESP32 GPIO47 (3.3 V logic)",
     "100 kΩ pulldown at PWM input = off at boot", "rating: measured pair stall/inrush",
     "plan ≥2.5 A cont/ch, ≥5 A peak total", "verify driver logic VCC/3.3 V PWM; heat test"],
    fc="#fff7ed", ec=ORG, title_size=8.7, body_size=7.2)
arrow(131, 51.0, 158, 53.0, ORG, rad=-0.1)
label(144.5, 49.0, "pole B NO\nARM-switched motor +5 V", ORG, 7.0)

box(146, 13, 27, 20, "LEFT MOTOR + FLYWHEEL",
    ["5 V brushed DC (130/180 class)", "Ø26 × 9 mm wheel (planning)",
     "driver OUT1 → left motor", "100 nF across motor terminals", "wheel center X -18.8 mm"],
    fc="#f0fdf4", ec=GRN, title_size=8.5, body_size=7.1)
box(178, 13, 19, 20, "RIGHT MOTOR\n+ FLYWHEEL",
    ["leads REVERSED", "for counter-rotation", "Ø26 × 9 mm",
     "100 nF across motor", "rims drive dart +Y"],
    fc="#f0fdf4", ec=GRN, title_size=8.1, body_size=7.0)
arrow(170, 44.0, 160, 33.0, RED)
arrow(182, 44.0, 187, 33.0, RED)
label(177, 39.0, "OUT2 reversed", RED, 6.8)

# ---------------- PCA9685 + ESP32 + safety sense ----------------
box(36, 36, 29, 39, "PCA9685 16-ch PWM",
    ["I2C addr 0x40; VCC 3.3 V", "V+ = E-stop 5 V servo rail (optional)",
     "ch0 PAN MG996R", "ch1 TILT MG996R", "ch2 FEED/PUSHER MG996R  ←",
     "ch3 LEFT WING SG90", "ch4 RIGHT WING SG90", "ch5 FL HIP MG996R (walking)",
     "ch6 FR HIP MG996R (walking)", "ch7 REAR HIP MG996R (walking)",
     "ch8 BELLY DISC MG996R (walking)", "ch9–15 unused"],
    fc="#eef2ff", ec="#4f46e5", title_size=9.0, body_size=6.9, align="left")
arrow(30, 80.0, 36, 63.0, RED, rad=-0.1)
label(31.5, 70.0, "+5 V\nE-stop rail", RED, 6.7)

box(103, 2, 36, 28, "ESP32-S3-WROOM CAM (FNK0085)",
    ["USB 5 V ≥2 A logic; boot DISARMED",
     "GPIO1 SDA / GPIO2 SCL → PCA9685",
     "GPIO41 → 74AHCT125 → WS2812 ring",
     "GPIO42 ← physical FIRE to GND + 100 nF",
     "GPIO47 → motor driver PWM/EN (3.3 V, 100 k pulldown)",
     "GPIO38 ← 10k/15k from ARM-switched feed +5 V",
     "GPIO39 ← 10k/15k from E-stop-switched servo rail",
     "GPIO14/21 spare; microSD EMPTY", "no network arm/fire path"],
    fc="#eef6ff", ec=BLU, title_size=8.7, body_size=6.8, align="left")
# I2C and LED arrows
arrow(78, 57.0, 103, 20.0, GRN, rad=-0.12)
label(89, 33.0, "I2C SDA/SCL\n(3.3 V)", GRN, 6.8)
box(73, 16, 25, 13, "74AHCT125 + WS2812",
    ["GPIO41 → level shifter", "→ 330 Ω → ring DIN", "5 V logic supply; ≤24.7%"],
    fc="#ecfeff", ec=CYN, title_size=7.8, body_size=6.8)
arrow(103, 12.0, 98, 18.0, GRN, rad=-0.1)

# FIRE pendant
box(70, 2, 25, 11, "PHYSICAL FIRE ONLY",
    ["momentary NO: GPIO42–GND", "30 ms debounce + 100 nF", "hold never repeats"],
    fc="#eff6ff", ec=BLU, title_size=7.9, body_size=6.8)
arrow(95, 8.0, 103, 8.0, BLU)
arrow(165, 60.0, 139, 14.0, ORG, rad=0.1)
label(157, 27.0, "GPIO47\nPWM/EN", ORG, 6.8)

# sense arrows
arrow(94, 108.0, 128, 23.0, PUR, rad=0.16, ls="--")
label(122, 64.0, "10k/15k divider\n→ GPIO38 ARM sense\n(relay-switched feed +5 V)", PUR, 6.8)
arrow(79, 104.0, 110, 26.0, RED, rad=-0.28, ls="--")
label(65, 30.0, "10k/15k divider → GPIO39\nE-STOP sense (servo rail)", RED, 6.8)

# Star ground bar + notes
box(3, 4, 22, 19, "SINGLE STAR GROUND",
    ["servo 0 V + motor 0 V", "USB logic 0 V", "PCA9685 GND + driver GND",
     "servo 0 V bus", "relay coil/flyback return", "divider bottoms + LED/FIRE return",
     "PWM pulldown return"],
    fc="#f8fafc", ec=GREY, title_size=8.2, body_size=6.7)

# Launcher sequence / safety summary strip
ax.text(3, 33.2,
        "Launcher sequence per debounced physical FIRE edge (planning; tune & verify on hardware):  "
        "spin-up 350 ms (motors only)  →  feed pulse 250 ms (motors + ch2 pusher)  →  retract/coast 150 ms (pusher rest, motors spinning)  →  idle (motors off).",
        fontsize=7.9, color=BLK, ha="left", va="center", fontweight="bold")
ax.text(3, 30.2,
        "E-stop, heartbeat loss >300 ms or ARM loss aborts immediately.  No network arm/fire; network rejects arm/fire/trigger/shoot keys.  Motor driver VM and feed servo +5 V are hardware-gated by the 2-pole ARM relay.  "
        "Motor fuse/E-stop pole B is not separately sensed (open issue).  Verify all nets/ratings with a meter and current-limited supply before connecting parts.",
        fontsize=7.3, color=GREY, ha="left", va="center")

ax.text(198, 1.0, "Generated by hardware/wiring/generate_schematic.py — source/design only; see wiring_table.csv for all 69 nets",
        ha="right", va="bottom", fontsize=6.8, color=GREY)

fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
fig.savefig(OUT / "ovis1_schematic.svg", facecolor=BG)
fig.savefig(OUT / "ovis1_schematic.pdf", facecolor=BG)
plt.close(fig)
print("wrote", OUT / "ovis1_schematic.svg", "and", OUT / "ovis1_schematic.pdf")
