#!/usr/bin/env python3
"""Generate pcb/block-diagram.svg for the plant-light controller ESP32-C3 PCB (rev 5).

Render to PNG next to it (container has no inkscape/rsvg; cairosvg in a scratch venv works):
  python block-diagram.py
  python -c "import cairosvg; cairosvg.svg2png(url='block-diagram.svg', write_to='block-diagram.png', scale=1.5, background_color='#020617')"
Edit the rev-5 facts here when the schematic changes; keep it in sync with README.md.
"""
import html
import os

W, H = 1600, 1204
BG = "#020617"
INK = "#e2e8f0"
DIM = "#94a3b8"
DIM2 = "#64748b"
MONO = "JetBrains Mono, DejaVu Sans Mono, monospace"

COL = {
    "amber":  ("#fbbf24", "rgba(120,53,15,0.30)"),
    "emerald": ("#34d399", "rgba(6,78,59,0.30)"),
    "cyan":   ("#22d3ee", "rgba(8,51,68,0.35)"),
    "violet": ("#a78bfa", "rgba(76,29,149,0.30)"),
    "rose":   ("#fb7185", "rgba(136,19,55,0.30)"),
    "slate":  ("#94a3b8", "rgba(30,41,59,0.45)"),
    "orange": ("#fb923c", "rgba(251,146,60,0.25)"),
}

parts = []
warnings = []


def esc(s):
    return html.escape(s, quote=True)


def rect(x, y, w, h, fill, stroke, sw=1.2, rx=6, dash=None, opacity=None):
    a = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'
    if dash:
        a += f' stroke-dasharray="{dash}"'
    if opacity is not None:
        a += f' opacity="{opacity}"'
    a += "/>"
    parts.append(a)


def text(x, y, s, size=10, color=INK, bold=False, anchor="start", spacing=None):
    a = (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{color}"'
         f' text-anchor="{anchor}"')
    if bold:
        a += ' font-weight="bold"'
    if spacing:
        a += f' letter-spacing="{spacing}"'
    a += f">{esc(s)}</text>"
    parts.append(a)


def group(x, y, w, h, color, title):
    c, f = COL[color]
    rect(x, y, w, h, "rgba(2,6,23,0.55)", c, sw=1.2, rx=12, dash="8,4")
    text(x + 14, y + 24, title, size=12.5, color=c, bold=True, spacing=1.0)


def comp(x, y, w, h, color, title, lines, title_size=11.5, line_size=9.3, align_top=True):
    c, f = COL[color]
    rect(x, y, w, h, "#0f172a", c, sw=1.4, rx=6)
    rect(x, y, w, h, f, c, sw=0, rx=6, opacity=None)
    pad = 8 if title_size > 10 else 6
    ty = y + (title_size + 5 if align_top else h / 2)
    text(x + pad, ty, title, size=title_size, color=c, bold=True)
    ly = ty + line_size + 4
    for ln in lines:
        text(x + pad, ly, ln, size=line_size, color=INK)
        ly += line_size + 3
    # width guard
    est_t = len(title) * title_size * 0.60
    if est_t > w - 10:
        warnings.append(f"title overflow {w}px: {title!r} est {est_t:.0f}")
    for ln in lines:
        est = len(ln) * line_size * 0.60
        if est > w - 8:
            warnings.append(f"line overflow {w}px: {ln!r} est {est:.0f}")
    # height guard
    need = (ty - y) + len(lines) * (line_size + 3) + 3
    if need > h + 1:
        warnings.append(f"height overflow {h}px need {need:.0f}: {title!r}")


def arrow(pts, color="slate", dashed=False, sw=1.6, label=None, lx=None, ly=None,
          label_size=8.5, label_color=None):
    c = COL[color][0] if color in COL else color
    d = " ".join(("M" if i == 0 else "L") + f"{x},{y}" for i, (x, y) in enumerate(pts))
    dash = ' stroke-dasharray="5,4"' if dashed else ""
    # shorten last segment for the head
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    hl, hw = 8.0, 3.6
    bx, by = x2 - hl * math.cos(ang), y2 - hl * math.sin(ang)
    d = " ".join(("M" if i == 0 else "L") + f"{x},{y}" for i, (x, y) in enumerate(pts[:-1] + [(bx, by)]))
    parts.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}"{dash}/>')
    px, py = -math.sin(ang), math.cos(ang)
    tri = [(x2, y2), (bx + hw * px, by + hw * py), (bx - hw * px, by - hw * py)]
    pts_s = " ".join(f"{px_:.1f},{py_:.1f}" for px_, py_ in tri)
    parts.append(f'<polygon points="{pts_s}" fill="{c}"/>')
    if label:
        tx = lx if lx is not None else (x1 + x2) / 2
        ty = ly if ly is not None else (y1 + y2) / 2 - 5
        text(tx, ty, label, size=label_size, color=label_color or c, anchor="middle")


def dot(x, y, color):
    c = COL[color][0] if color in COL else color
    parts.append(f'<circle cx="{x}" cy="{y}" r="3.2" fill="{c}"/>')


# ------------------------------------------------------------------ canvas
parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
parts.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
parts.append('<defs><pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
             '<path d="M 40 0 L 0 0 0 40" fill="none" stroke="#1e293b" stroke-width="0.5"/></pattern></defs>')
parts.append(f'<rect width="{W}" height="{H}" fill="url(#grid)" opacity="0.55"/>')

# header
parts.append('<circle cx="46" cy="43" r="5" fill="#34d399"><animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/></circle>')
text(62, 49, "PLANT-LIGHT CONTROLLER — ESP32-C3 CUSTOM PCB", size=24, color=INK, bold=True)
text(62, 74, "rev 5 · 4 layers · 84 × 42 mm · 46 footprints · 29 nets · ERC 0/0 · DRC 0 errors / 0 unconnected · replaces the stock control box",
     size=10.5, color=DIM)
parts.append('<line x1="40" y1="92" x2="1560" y2="92" stroke="#1e293b" stroke-width="1"/>')

# ================================================================ G1 24V in
group(40, 104, 600, 240, "amber", "24 V INPUT & PROTECTION")
comp(56, 146, 150, 56, "amber", "J1 · KF301-2P", ["24 V DC in", "left edge"])
arrow([(206, 174), (236, 174)], "amber")
comp(236, 146, 160, 56, "amber", "F1 · 1.5 A fuse", ["Bel 0685T1500-01", "slow-blow 1206"])
arrow([(396, 174), (426, 174)], "amber")
comp(426, 146, 176, 56, "amber", "D5 · SS34", ["series diode", "reverse-polarity"])
comp(56, 220, 546, 46, "amber", "D6 SMBJ26A TVS · C1 100 µF 35 V · C2 100 nF",
     ["all across +24V ↔ GND"], title_size=10, line_size=9)
arrow([(514, 202), (514, 216)], "amber", dashed=True)
text(56, 292, "→ +24V rail: feeds U1 VIN (buck) and J2.1 (LED+ panel anode)", size=9.5, color=INK)
text(56, 308, "→ In2.Cu solid +24V plane (2878 mm²) distributes the rail", size=9.5, color=DIM)
text(56, 324, "→ F1 + D5 + TVS protect the whole board; fuse is the only series part", size=9.5, color=DIM)
# +24V out arrow into buck
arrow([(602, 174), (728, 174)], "amber", label="+24V", lx=665, ly=166)

# ================================================================ G2 buck
group(680, 104, 460, 240, "emerald", "5 V BUCK SUPPLY")
comp(696, 142, 168, 92, "emerald", "U1 · LM2596S-5",
     ["TO-263-5 buck, 40 V max", "VIN ← +24V", "ON/OFF → GND", "FB ← +5V_BUCK"], title_size=11, line_size=9)
arrow([(864, 176), (884, 176)], "emerald", label="SW", lx=874, ly=168, label_size=8)
comp(884, 142, 122, 92, "emerald", "L1 · 68 µH", ["Bourns", "SRR0745A-680M", "Isat 0.96 A", "DCR 0.30 Ω"],
     title_size=11, line_size=8.6)
arrow([(1006, 176), (1024, 176)], "emerald")
comp(1024, 142, 100, 92, "emerald", "C3 · 220 µF", ["C4 100 nF", "+5V_BUCK"], title_size=10.5, line_size=9)
comp(696, 246, 168, 44, "emerald", "D1 · SS34 catch", ["SW node → GND"], title_size=10, line_size=8.8)
arrow([(742, 234), (742, 246)], "emerald")
text(884, 260, "Hot loop compact: C1/C2 at U1 VIN,", size=9, color=DIM)
text(884, 274, "D1.1 5.3 mm & L1.1 5.2 mm from U1.SW", size=9, color=DIM)
text(696, 312, "Output +5V_BUCK: feeds U2 VDD, D3 (module OR-ing) and TP7", size=9.5, color=INK)
text(696, 328, "L1 sized for the ESP32 only: peak inductor current < 0.6 A", size=9.3, color=DIM)
arrow([(1124, 174), (1224, 174)], "emerald", label="+5V_BUCK", lx=1174, ly=166, label_size=8.2)

# ================================================================ G3 5V routing
group(1210, 104, 350, 240, "emerald", "5 V ROUTING & MODULE FEED")
comp(1226, 138, 318, 42, "emerald", "D3 · SS34 OR-ing", ["+5V_BUCK → +5V_MOD"], title_size=9.8, line_size=8.4)
arrow([(1385, 180), (1385, 190)], "emerald")
comp(1226, 190, 318, 38, "emerald", "C5 · 10 µF 25 V", ["on +5V_MOD"], title_size=9.6, line_size=8.4)
arrow([(1385, 228), (1385, 238)], "emerald")
comp(1226, 238, 318, 48, "emerald", "J6 · 2-pin jumper",
     ["fit = 24 V operation · REMOVE before USB-C"], title_size=10, line_size=8.6)
arrow([(1385, 286), (1385, 296)], "emerald")
comp(1226, 296, 318, 40, "emerald", "C8 · 100 nF → +5V_MODULE → J3.1", ["at the SuperMini 5V pin"],
     title_size=9.4, line_size=8.2)
# +5V_MODULE long wire to the module (G4)
arrow([(1385, 336), (1385, 362), (300, 362), (300, 420)], "cyan",
      label="+5V_MODULE  →  J3.1 (SuperMini 5V)", lx=830, ly=356, label_size=8.5)

# ================================================================ G4 MCU
group(40, 380, 600, 300, "cyan", "ESP32-C3 SuperMini MODULE (socketed)")
comp(56, 424, 280, 160, "cyan", "ESP32-C3 SuperMini",
     ["RISC-V · Wi-Fi / BLE · 3.3 V logic",
      "J3.1  5V  ← +5V_MODULE (via J6)",
      "J3.2  GND · J3.3  +3V3",
      "J3.4  GPIO4 → LEDC PWM out",
      "J3.5  GPIO3 · J3.7  GPIO1",
      "J3.8  GPIO0 · J4.6  GPIO10",
      "USB-C connector at top edge"],
     title_size=11.5, line_size=9.2)
comp(352, 424, 272, 46, "cyan", "GPIO4 · 24.87 kHz LEDC PWM", ["→ gate driver IN+ (R1 33 Ω)"],
     title_size=10, line_size=8.8)
comp(352, 480, 272, 58, "cyan", "J5 · 1×6 expansion header",
     ["+3V3 · GPIO0 · GPIO1", "GPIO3 · GPIO10 · GND"], title_size=10, line_size=8.8)
comp(352, 548, 272, 36, "cyan", "R3 1 kΩ + D4 green", ["+3V3 power indicator LED"],
     title_size=9.6, line_size=8.2)
arrow([(336, 447), (352, 447)], "cyan")
arrow([(624, 447), (696, 447)], "cyan", label="GPIO4", lx=660, ly=440, label_size=8.2)
text(56, 606, "Socket J3/J4: 2× 1×8 female headers · rows 15.24 mm · module 22.52 × 18 mm · pin 1 y=7 · USB up",
     size=9.3, color=INK)
text(56, 622, "Antenna keep-out: x 50.5–65.8 blocks pours+tracks+vias · x 65.8–69.0 pour-only",
     size=9.3, color=INK)
text(56, 638, "Used pins: J3.1 5V_MODULE · J3.2 GND · J3.3 +3V3 · J3.4 GPIO4 · J3.5 GPIO3 · J3.7 GPIO1 · J3.8 GPIO0 · J4.6 GPIO10",
     size=9.3, color=DIM)
text(56, 656, "All other socket pins no-connect (GPIO2 / 5–9 / 20–21 strapping, UART) · 3.3 V logic, not 5 V tolerant",
     size=9.3, color=DIM)

# ================================================================ G5 gate driver
group(680, 380, 480, 300, "violet", "GATE DRIVER — U2 FAN3111E")
comp(696, 424, 92, 52, "violet", "R1 · 33 Ω", ["GPIO4 series"], title_size=10.5, line_size=8.6)
arrow([(788, 450), (904, 450)], "violet")
dot(846, 450, "violet")
text(846, 442, "GATE_IN", size=8, color=COL["violet"][0], anchor="middle")
arrow([(846, 450), (846, 486)], "violet", sw=1.3)
comp(796, 486, 100, 40, "violet", "R5 · 10 kΩ", ["GATE_IN ↓ GND"], title_size=9.6, line_size=8.2)
comp(904, 424, 172, 118, "violet", "U2 · FAN3111E",
     ["SOT-23-5 · 1 A low-side driver",
      "3 IN+ ← GATE_IN",
      "5 OUT → GATE_DRV",
      "1 VDD ← +5V_BUCK",
      "4 XREF ← +3V3",
      "2 GND → In1.Cu plane"],
     title_size=11.5, line_size=9)
comp(1084, 438, 70, 46, "violet", "R6 · 4.7 Ω", ["gate series"], title_size=9.4, line_size=8.2)
arrow([(1076, 461), (1084, 461)], "violet")
arrow([(1154, 461), (1216, 461)], "violet", label="GATE", lx=1184, ly=454, label_size=8.2)
comp(696, 552, 172, 46, "violet", "C12 · 100 nF", ["U2.4 XREF decoupling"], title_size=9.6, line_size=8.4)
comp(904, 552, 172, 46, "violet", "C10 100 nF + C11 1 µF", ["U2.1 VDD decoupling"], title_size=9.6, line_size=8.4)
arrow([(990, 552), (990, 542)], "violet", sw=1.3)
text(696, 622, "XREF = +3V3 → thresholds 25–60 %: low ≤0.99 V, high ≥1.98 V (3.3 V GPIO margin)", size=9.2, color=INK)
text(696, 638, "Output ~5 V, 1.4 A peak; internal 100 kΩ pulldowns; out held low while VDD ramps", size=9.2, color=DIM)
text(696, 654, "R5 holds GATE_IN low while GPIO4 is high-Z at reset → Q1 off at power-up", size=9.2, color=DIM)

# ================================================================ G6 switch
group(1200, 380, 360, 300, "rose", "LED POWER SWITCH — Q1")
comp(1216, 424, 200, 122, "rose", "Q1 · IRLZ44N",
     ["TO-220-3 vertical N-MOSFET",
      "55 V · 47 A · logic-level",
      "Vgs(th) 1–2 V · Rds(on) ≤25 mΩ @5 V",
      "Qg 48 nC · Ciss 1700 pF",
      "1 G · 2 D (tab) · 3 S"],
     title_size=11.5, line_size=8.8)
comp(1216, 558, 122, 42, "rose", "R2 · 10 kΩ", ["gate ↓ GND"], title_size=9.6, line_size=8.2)
arrow([(1277, 558), (1277, 546)], "rose", sw=1.3)
text(1216, 620, "Drain (pin 2, tab) = LED_N → J2.2 (LED−)", size=9.3, color=INK)
text(1216, 636, "Source (pin 3) → In1.Cu GND plane", size=9.3, color=INK)
text(1216, 652, "Tab is the drain — do not ground a heatsink", size=9.3, color=DIM)
text(1216, 668, "Vertical body: allow ≥22 mm headroom · no heatsink", size=9.3, color=DIM)

# ================================================================ G7 LED loop
group(40, 706, 1520, 250, "rose", "LED OUTPUT & PROTECTION — low-side PWM loop")
comp(56, 750, 76, 44, "amber", "+24V", ["In2.Cu plane"], title_size=11, line_size=8.4)
arrow([(132, 772), (168, 772)], "amber")
comp(168, 744, 128, 56, "rose", "J2.1 · LED+", ["KF301-2P out"], title_size=10.5, line_size=8.6)
arrow([(296, 772), (336, 772)], "rose")
comp(336, 734, 224, 76, "rose", "LED PANEL (off-board)",
     ["SENCHIKER 20 W · 24 V DC", "0.665 A at full brightness"], title_size=11, line_size=9)
arrow([(560, 772), (596, 772)], "rose")
comp(596, 744, 132, 56, "rose", "J2.2 · LED−", ["= LED_N"], title_size=10.5, line_size=8.6)
arrow([(728, 772), (764, 772)], "rose")
comp(764, 744, 210, 56, "rose", "Q1 · D (pin 2 / tab) → S (pin 3)",
     ["drain = LED_N · source → GND"], title_size=9.8, line_size=8.6)
text(996, 760, "Across the loop (protection):", size=9.5, color=DIM)
comp(996, 770, 190, 56, "rose", "D2 · SS34 flyback", ["A = LED_N · K = +24V"], title_size=9.8, line_size=8.4)
comp(1196, 770, 160, 56, "rose", "C6 · 470 µF 35 V", ["+24V ↔ GND bulk"], title_size=9.8, line_size=8.4)
comp(1366, 770, 176, 56, "rose", "C7 · 1 µF 50 V", ["LED stage +24V↔GND"], title_size=9.8, line_size=8.4)
comp(56, 846, 300, 46, "rose", "R4 10 Ω + C9 1 nF  (DNP)",
     ["snubber LED_N → GND · fit only if drain rings"], title_size=9.6, line_size=8.2)
text(380, 862, "Dimming: low-side PWM at 24.87 kHz (ESPHome LEDC, 10-bit) · full = steady DC 23.92 V ·", size=9.3, color=INK)
text(380, 878, "dimmed = switching 16.7–23.9 V · stock levels: 100 / 79.6 / 59.7 / 39.8 / 20.0 % duty", size=9.3, color=DIM)
# loop closing note
text(996, 856, "Loop: +24V → J2.1 → LED panel → J2.2 → Q1 drain → Q1 source → GND plane", size=9.3, color=INK)
text(996, 872, "ESP32 measures nothing back: open-loop PWM (no current sense on rev 5)", size=9.3, color=DIM)
text(56, 918, "Stock box's five brightness steps map to GPIO4 duty 100 / 79.6 / 59.7 / 39.8 / 20.0 % (pin 12, stock IC) → calibrate in ESPHome", size=9.3, color=DIM)
text(56, 934, "LED current at those steps: 0.6648 / 0.5468 / 0.4085 / 0.2735 / 0.1432 A (OWON XDM1241, series with LED+)", size=9.3, color=DIM)

# ================================================================ G8 board/stackup
group(40, 980, 740, 176, "slate", "BOARD & STACK-UP")
text(56, 1022, "4 layers · 1.6 mm · 84 × 42 mm · 1 oz Cu · HASL · 46 footprints · 29 nets", size=9.6, color=INK)
text(56, 1040, "F.Cu   — components, power + signal routing (VIN / LED_N 1.0 mm, buck 0.8 mm)", size=9.3, color=INK)
text(56, 1056, "In1.Cu — solid /GND plane (2895 mm²)", size=9.3, color=INK)
text(56, 1072, "In2.Cu — solid /+24V plane (2878 mm²)", size=9.3, color=INK)
text(56, 1088, "B.Cu   — cross-under signals + FB return", size=9.3, color=INK)
text(56, 1112, "4× M3 NPTH (3.2 mm) at (4,4) (80,4) (4,38) (80,38) · 7×7 mm pour keep-outs", size=9.1, color=DIM)
text(56, 1128, "J1 left edge, wire entry left · J2 right edge · SuperMini USB-C top edge", size=9.1, color=DIM)
text(56, 1144, "Q1 vertical TO-220 ~19–20 mm above board → ≥22 mm enclosure headroom", size=9.1, color=DIM)

# ================================================================ G9 TP/connectors
group(800, 980, 760, 176, "slate", "TEST POINTS, CONNECTORS & POWER-UP")
text(816, 1022, "TP1 +24V · TP2 +5V_MODULE · TP3 +3V3 · TP4 GATE · TP5 GND · TP6 LED_N · TP7 5V_BUCK", size=9.4, color=INK)
text(816, 1038, "J1 24 V in · J2 LED out · J3/J4 SuperMini socket · J5 1×6 expansion · J6 5 V jumper", size=9.4, color=DIM)
text(816, 1058, "Power-up with J6 open: TP1 24 V · TP7 5 V · U2 VDD 5 V · TP4 ≈ 0 V", size=9.4, color=INK)
text(816, 1074, "(+3V3 and XREF stay 0 V — module unpowered). Power off, fit J6, then check:", size=9.2, color=DIM)
text(816, 1090, "TP2 5 V · TP3 3.3 V · U2 XREF 3.3 V · then panel on: TP4 0–5 V square wave", size=9.4, color=INK)
text(816, 1112, "Remove J6 before USB-C to the C3 — the module has no supply OR-ing", size=9.2, color=DIM)
text(816, 1128, "Tested? No — rev 5 fab outputs ready, bench checks before ordering/powering", size=9.2, color=DIM)
text(816, 1144, "Fab: 4-layer Gerbers (In1/In2), 81 PTH + 4 NPTH drills, BOM, pos, schematic PDF", size=9.2, color=DIM)

# footer
text(40, 1188, "plantlight_controller · rev 5 (2026-12-25) · source: pcb/README.md · block diagram generated from the rev-5 schematic/BOM",
     size=8.5, color=DIM2)

parts.append("</svg>")

out = "\n".join(parts)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "block-diagram.svg")
with open(dest, "w") as f:
    f.write(out)
print("SVG written:", dest, len(out), "bytes")
for w_ in warnings:
    print("WARN:", w_)
