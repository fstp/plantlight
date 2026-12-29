#!/usr/bin/env python3
"""Build the plant-light rev-6 SPICE simulation report PDF (A4)."""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import StyleSheet1, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, Image, PageBreak, KeepTogether, NextPageTemplate,
                                PageBreakIfNotEmpty)
from reportlab.pdfgen import canvas
from PIL import Image as PILImage

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
OUT = HERE / "plantlight-rev6-spice-simulation-report-2026-12-28.pdf"

# ---------------------------------------------------------------- fonts
F = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("DJV", f"{F}/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DJV-B", f"{F}/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DJV-M", f"{F}/DejaVuSansMono.ttf"))
pdfmetrics.registerFontFamily("DJV", normal="DJV", bold="DJV-B", italic="DJV", boldItalic="DJV-B")

NAVY = colors.HexColor("#0f2137")
BLUE = colors.HexColor("#1f5fa8")
ORANGE = colors.HexColor("#c2680a")
GREEN = colors.HexColor("#166534")
RED = colors.HexColor("#b91c1c")
DARK = colors.HexColor("#111827")
BODY = colors.HexColor("#1f2937")
MUTED = colors.HexColor("#5b6777")
LIGHT = colors.HexColor("#e2e8f0")
PALE_BLUE = colors.HexColor("#eef4fb")
PALE_GREEN = colors.HexColor("#f0fdf4")
PALE_RED = colors.HexColor("#fef2f2")
PALE_AMBER = colors.HexColor("#fffbeb")
WHITE = colors.white

PAGE_W, PAGE_H = A4
M = 17 * mm
CONTENT_W = PAGE_W - 2 * M

# ---------------------------------------------------------------- styles
ss = StyleSheet1()
ss.add(ParagraphStyle("Body", fontName="DJV", fontSize=9.1, leading=13.0, textColor=BODY,
                      spaceAfter=4.2, alignment=TA_LEFT))
ss.add(ParagraphStyle("BodyJust", parent=ss["Body"], alignment=TA_JUSTIFY))
ss.add(ParagraphStyle("Lead", parent=ss["Body"], fontSize=9.7, leading=14.2, textColor=DARK,
                      spaceAfter=6))
ss.add(ParagraphStyle("H1", fontName="DJV-B", fontSize=15.5, leading=18.5, textColor=NAVY,
                      spaceBefore=2, spaceAfter=5))
ss.add(ParagraphStyle("H2", fontName="DJV-B", fontSize=11.2, leading=14, textColor=BLUE,
                      spaceBefore=7, spaceAfter=3))
ss.add(ParagraphStyle("H3", fontName="DJV-B", fontSize=9.6, leading=12.5, textColor=DARK,
                      spaceBefore=6, spaceAfter=2.5))
ss.add(ParagraphStyle("Caption", fontName="DJV", fontSize=7.75, leading=10.4, textColor=MUTED,
                      spaceAfter=7, alignment=TA_LEFT))
ss.add(ParagraphStyle("Small", fontName="DJV", fontSize=7.8, leading=10.4, textColor=MUTED))
ss.add(ParagraphStyle("Bullet", parent=ss["Body"], leftIndent=11, bulletIndent=0,
                      spaceAfter=3.4, bulletFontName="DJV", bulletFontSize=9.1))
ss.add(ParagraphStyle("BulletSmall", parent=ss["Bullet"], fontSize=8.4, leading=11.8, spaceAfter=2.4))
ss.add(ParagraphStyle("Cell", fontName="DJV", fontSize=7.85, leading=10.1, textColor=BODY))
ss.add(ParagraphStyle("CellR", parent=ss["Cell"], alignment=TA_RIGHT))
ss.add(ParagraphStyle("CellC", parent=ss["Cell"], alignment=TA_CENTER))
ss.add(ParagraphStyle("Head", fontName="DJV-B", fontSize=7.7, leading=9.7, textColor=WHITE))
ss.add(ParagraphStyle("HeadC", parent=ss["Head"], alignment=TA_CENTER))
ss.add(ParagraphStyle("CardStatus", fontName="DJV-B", fontSize=8.0, leading=10, spaceAfter=4))
ss.add(ParagraphStyle("CardBig", fontName="DJV-B", fontSize=12.2, leading=14.4, textColor=DARK, spaceAfter=3))
ss.add(ParagraphStyle("CardDetail", fontName="DJV", fontSize=7.7, leading=10.1, textColor=BODY))
ss.add(ParagraphStyle("Callout", fontName="DJV", fontSize=8.6, leading=12.0, textColor=BODY))
ss.add(ParagraphStyle("Code", fontName="DJV-M", fontSize=7.9, leading=10.8, textColor=DARK))

def P(text, style="Body"):
    return Paragraph(text, ss[style] if isinstance(style, str) else style)

def bullets(items, style="Bullet"):
    return [Paragraph(t, ss[style], bulletText="•") for t in items]

def V(text):
    return text.replace("&", "&amp;")

def table(rows, widths, header=True, zebra=True, align=None, header_bg=NAVY, font_size=None,
          pad_top=3.4, pad_bot=3.4, first_col_bold=False):
    """rows: list of lists of str (first row header if header=True)."""
    cell_style = ss["Cell"]
    if font_size:
        cs = ParagraphStyle("tmpc", parent=ss["Cell"], fontSize=font_size, leading=font_size*1.32)
        hs = ParagraphStyle("tmph", parent=ss["Head"], fontSize=font_size-0.05, leading=font_size*1.26)
    else:
        cs, hs = ss["Cell"], ss["Head"]
    data = []
    for ri, row in enumerate(rows):
        out = []
        for ci, txt in enumerate(row):
            stl = hs if (header and ri == 0) else cs
            if align and ri >= 1 and align[ci] == "r":
                stl = ParagraphStyle("tmpcr", parent=stl, alignment=TA_RIGHT)
            elif align and ri >= 1 and align[ci] == "c":
                stl = ParagraphStyle("tmpcc", parent=stl, alignment=TA_CENTER)
            if header and ri == 0 and align and align[ci] == "c":
                stl = ParagraphStyle("tmphc", parent=hs, alignment=TA_CENTER)
            if header and ri == 0 and align and align[ci] == "r":
                stl = ParagraphStyle("tmphr", parent=hs, alignment=TA_RIGHT)
            out.append(Paragraph(txt if isinstance(txt, str) else str(txt), stl))
        data.append(out)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    style = [
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 4.2),
        ("RIGHTPADDING", (0,0), (-1,-1), 4.2),
        ("TOPPADDING", (0,0), (-1,-1), pad_top),
        ("BOTTOMPADDING", (0,0), (-1,-1), pad_bot),
        ("LINEBELOW", (0,0), (-1,-1), 0.35, colors.HexColor("#d7dee8")),
    ]
    if header:
        style += [("BACKGROUND", (0,0), (-1,0), header_bg),
                  ("TOPPADDING", (0,0), (-1,0), 4.4),
                  ("BOTTOMPADDING", (0,0), (-1,0), 4.4)]
    if zebra:
        for r in range(1 if header else 0, len(rows)):
            if (r % 2 == 0):
                style.append(("BACKGROUND", (0,r), (-1,r), colors.HexColor("#f6f8fb")))
    if first_col_bold:
        for r in range(1 if header else 0, len(rows)):
            style.append(("FONTNAME", (0,r), (0,r), "DJV-B"))
    t.setStyle(TableStyle(style))
    return t

def figure(fname, caption, width_mm=168, gap_before=2):
    p = FIG / fname
    w, h = PILImage.open(p).size
    wpt = width_mm * mm
    hpt = wpt * h / w
    img = Image(str(p), width=wpt, height=hpt)
    img.hAlign = "CENTER"
    return KeepTogether([Spacer(1, gap_before), img, Spacer(1, 2.2), P(caption, "Caption")])

def callout(text, bg=PALE_BLUE, border=BLUE, width=CONTENT_W):
    t = Table([[P(text, "Callout")]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), bg),
        ("LINEBEFORE", (0,0), (0,-1), 3.0, border),
        ("BOX", (0,0), (-1,-1), 0.35, colors.HexColor("#d7dee8")),
        ("LEFTPADDING", (0,0), (-1,-1), 8), ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING", (0,0), (-1,-1), 6), ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    return t

# ---------------------------------------------------------------- page decoration
def draw_cover(c, doc):
    c.saveState()
    c.setFillColor(NAVY)
    c.rect(0, PAGE_H - 104*mm, PAGE_W, 104*mm, fill=1, stroke=0)
    c.setFillColor(BLUE)
    c.rect(0, PAGE_H - 105.6*mm, PAGE_W, 1.6*mm, fill=1, stroke=0)
    # small orange accent
    c.setFillColor(colors.HexColor("#d97706"))
    c.rect(M, PAGE_H - 92*mm, 28*mm, 1.2*mm, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#fbbf24"))
    c.setFont("DJV-B", 8.2)
    c.drawString(M, PAGE_H - 18*mm, "SPICE SIMULATION REPORT")
    c.setFillColor(WHITE)
    c.setFont("DJV-B", 26.0)
    c.drawString(M, PAGE_H - 37*mm, "Plant-light controller rev 6")
    c.setFillColor(colors.HexColor("#b8d4ee"))
    c.setFont("DJV", 14.6)
    c.drawString(M, PAGE_H - 51*mm, "24 V to 5 V buck  ·  gate drive and 20 W LED panel  ·  hot-plug inrush")
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setFont("DJV", 8.6)
    c.drawString(M, PAGE_H - 65*mm, "ngspice 44.2  ·  28 December 2026  ·  Revision 2 after Opus 5.6 review  ·  F1: Bel C1T 3 A")
    c.setFont("DJV", 8.2)
    c.drawString(M, PAGE_H - 76*mm, "plantlight_controller rev 6  ·  4-layer ESP32-C3 OLED carrier  ·  PCB 84 x 42 mm  ·  29 nets")
    c.restoreState()

def draw_header_footer(c, doc):
    # header
    c.saveState()
    if c.getPageNumber() > 1:
        c.setStrokeColor(LIGHT); c.setLineWidth(0.6)
        c.line(M, PAGE_H - 17.5*mm, PAGE_W - M, PAGE_H - 17.5*mm)
        c.setFillColor(MUTED); c.setFont("DJV", 7.3)
        c.drawString(M, PAGE_H - 15.2*mm, "Plant-light controller rev 6  ·  SPICE simulation report")
        c.drawRightString(PAGE_W - M, PAGE_H - 15.2*mm, "28 December 2026  ·  ngspice 44.2")
    c.restoreState()

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []
    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()
    def save(self):
        total = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            if self._pageNumber > 1:
                self.setStrokeColor(LIGHT); self.setLineWidth(0.5)
                self.line(M, 12.5*mm, PAGE_W - M, 12.5*mm)
                self.setFillColor(MUTED); self.setFont("DJV", 7.2)
                self.drawString(M, 8.8*mm, "Generated from pcb/sim/ (run_sims.py + results/summary.json). Models are behavioural, not silicon models.")
                self.drawRightString(PAGE_W - M, 8.8*mm, f"Page {self._pageNumber} of {total}")
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

# ---------------------------------------------------------------- story
story = []
story.append(Spacer(1, 89*mm))
story.append(P("Executive summary", "H1"))
story.append(P("This is the revised simulation of the rev-6 controller after the Opus 5.6 review: the LM2596 model now has no soft-start and includes its 3.6 / 4.8 / 6.9 A current limit, L1 is a saturating 68 µH model, the buck heavy-load window is measured after a 5 ms burst, C3 ESR is swept, the driver includes the board input chain and the panel capacitance is fitted to the bench plateau. F1 has been changed to a Bel Fuse C1T 3 A slow-blow (1.64 A²s) for hot-plug safety.", "Lead"))

def card(status, status_color, bg, border, big, detail):
    inner = Table([[P(status, ParagraphStyle("cs", parent=ss["CardStatus"], textColor=status_color))],
                   [P(big, "CardBig")],
                   [P(detail, "CardDetail")]], colWidths=[52.0*mm])
    inner.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), bg),
        ("LINEABOVE", (0,0), (-1,0), 3.0, border),
        ("BOX", (0,0), (-1,-1), 0.35, colors.HexColor("#d7dee8")),
        ("LEFTPADDING", (0,0), (-1,-1), 6), ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("TOPPADDING", (0,0), (-1,-1), 3.5), ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
    ]))
    return inner

cards = Table([[
    card("BUCK · PASS", GREEN, PALE_GREEN, colors.HexColor("#16a34a"),
         "+5V_BUCK 5.000 V",
         "20.2 mV ripple at 0.5 A<br/>77.8% efficiency · 150 kHz<br/>L1 startup 5.09 A (limit)"),
    card("GATE DRIVE · PASS", BLUE, PALE_BLUE, colors.HexColor("#2563eb"),
         "Vds 19.3 V vs 55 V",
         "PWM 6.5–9.7% below stock bench<br/>input-chain drop included<br/>Vgs 5.0 V · Q1 8–13 mW"),
    card("HOT-PLUG · SAFE", GREEN, PALE_GREEN, colors.HexColor("#16a34a"),
         "F1 I²t 1.64 A²s",
         "worst inrush 0.647 A²s = 39%<br/>of nominal melting at 0.1 Ω<br/>new Bel C1T 3 A 1206 fuse"),
]], colWidths=[57.0*mm, 57.0*mm, 57.0*mm], hAlign="LEFT")
cards.setStyle(TableStyle([("LEFTPADDING", (0,0), (-1,-1), 0), ("RIGHTPADDING", (0,0), (-1,-1), 2.5),
                           ("TOPPADDING", (0,0), (-1,-1), 0), ("BOTTOMPADDING", (0,0), (-1,-1), 0),
                           ("VALIGN", (0,0), (-1,-1), "TOP")]))
story.append(Spacer(1, 3*mm))
story.append(cards)
story.append(Spacer(1, 4.5*mm))
story.append(P("What the revised simulations show", "H2"))
for b in bullets([
    "<b>Buck and module rail.</b> +5V_BUCK regulates 5.000 V with 20.2 mV pp ripple at 0.5 A (C3 ESR 0.1 Ω) and recovers from the 5 ms 0.5 A burst with a 51 mV dip and 39 mV overshoot. Efficiency at 0.5 A is 77.8% (2.94 W in, 2.29 W module); the earlier 85.5% was a window error. D3 drops about 0.42 V: +5V_MODULE 4.66 V idle, 4.58 V at 0.5 A.",
    "<b>Startup current is set by the LM2596 current limit, not a soft-start.</b> The HGSEMI LM2596 has none; its current limit is 3.6 / 4.8 / 6.9 A, giving L1 peaks of 4.03 / 5.09 / 6.99 A, far above L1's 0.90 A IDC. Capture L1 current at first power-up and check temperature/saturation; a higher-Isat 68 µH part needs a larger footprint.",
    "<b>C3 ESR is the open buck sensitivity.</b> The CX KM part has no 100 kHz ESR spec (tan δ 0.18 allows ~1.1 Ω at 120 Hz). Sweeping 0.056 to 1.0 Ω moves ripple 12.9 to 63.4 mV and the load-step dip 4.949 to 4.900 V. Fitting a low-ESR C3 (Panasonic C178697, 56 mΩ) is recommended; verify TP7.",
    "<b>Gate drive, Q1 and panel.</b> With the board input chain (D5, F1, 0.3 Ω + 1 µH) the LED currents are 0.622 / 0.498 / 0.376 / 0.255 / 0.129 A, 6.5–9.7% below the stock bench: the input-drop cost plus the panel model fit. Q1 Vds peaks 19.3 V vs 55 V, Vgs 4.995 V, Q1 8–13 mW; panel off plateau 16.4 V matches bench 16.7–16.9 V and there is no negative ring.",
    "<b>Hot-plug and F1.</b> F1 is now Bel Fuse 0685T3000-01 C1T 3 A slow-blow (1206, 63 V, nominal melting 1.64 A²s). Worst inrush at 0.1 Ω is 0.647 A²s, 39% of nominal melting (inside the 50% repeat-pulse guideline); at 0.3 Ω 22%. The old 1.5 A Littelfuse 468 (0.288 A²s) could open. Hot-plugging is safe; at 0.1 Ω peak 89.4 A carries only 0.647 A²s, 2.4% of D5's 26.6 A²s surge rating.",
], "BulletSmall"):
    story.append(b)
story.append(PageBreak())

# ---------------------------------------------------------------- section 1
story.append(P("1  Scope, test benches and models", "H1"))
story.append(P("The rev-6 schematic was split into three independent netlists: the 24 V to 5 V buck and module rail, the gate drive and LED panel, and the hot-plug inrush. Models are behavioural and calibrated to the chosen parts or the bench data; this revision applies the Opus 5.6 review corrections and adds the saturating L1, the buck current limit, the ESR sweep and the fitted panel capacitance.", "BodyJust"))
story.append(figure("fig01_testbench.png", "<b>Figure 1.</b> The three SPICE test benches. A: complete 24 V to 5 V buck with the 3 A F1, D5/D6 protection, current-limited LM2596, saturating L1, D3 module feed and a 5 ms 0.5 A ESP32 burst. B: GPIO4 PWM at 24.87 kHz through FAN3111E into Q1 and the 20 W panel model, with the board input chain and D2 flyback. C: 24 V hot-plug step into the input bulk network swept over source resistance.", width_mm=135))
story.append(P("Table 1. Simulation test benches", "H3"))
rows = [
    ["Test bench", "Netlist", "What was simulated", "Window / sweep"],
    ["Buck and module rail", "buck_full.cir", "24 V via 0.3 Ω + 1 µH + 50 mΩ (F1 3 A), D5 SS34, D6 SMBJ26A, C1 100 µF + C6 470 µF, LM2596S-5.0 (150 kHz, no soft-start, current limit 4.8 A typ), saturating L1 68 µH, D1 SS34, C3 220 µF (ESR swept), D3 SS34, C5/C8 10 µF, module 0.08 A + 0.5 A burst for 5 ms.", "16 ms; startup 0–4 ms, burst 6–11 ms, heavy window 10–11 ms; ESR 0.056–1 Ω"],
    ["Gate drive and panel", "driver_template.cir", "24 V via 1 µH + 0.35 Ω + D5 SS34 into C1/C6; GPIO4 3.3 V at 24.87 kHz via R1/R5 into FAN3111E, R6/R2 into IRLZ44N, 20 W panel (16.5 V + 11 Ω, 15 nF + 5 Ω fitted) on 2 µH cable, D2 SS34 flyback; DNP R4/C9 checked at L3.", "2.5 ms; five PWM levels 100 to 20%; L3 switching detail"],
    ["Hot-plug inrush and fuse", "inrush_fuse.cir", "24 V via Rsrc + 1 µH + 50 mΩ, D5 SS34 (1 mΩ shunt), D6 SMBJ26A, C1+C6+C2+C7 ≈ 570 µF, 0.35 A load; I(D5)² integrated; F1 Bel C1T 3 A, nominal melting 1.64 A²s.", "Rsrc 0.10 to 2.00 Ω; I²t at 1 ms"],
]
story.append(table(rows, [27*mm, 29*mm, 82*mm, 38*mm], font_size=6.8, pad_top=2.0, pad_bot=2.0))
story.append(Spacer(1, 4*mm))
story.append(P("Model assumptions and limits", "H2"))
mrows = [
    ["Subsystem", "Model and calibration", "Limitation to keep in mind"],
    ["LM2596S-5.0", "Fixed 5 V, 150 kHz PWM, no soft-start, switch current limit 3.6/4.8/6.9 A (default 4.8 A typ), Ron 0.5 Ω, 4 mA Iq; PI Kp 2.5 with ~300 Hz zero and anti-windup.", "Compensation is assumed (real internal comp not documented), so loop stability is not proven; no cycle-by-cycle delay model."],
    ["L1 68 µH", "Sunltech SLH0704S680MTT, DCR 0.315 Ω, IDC 0.90 A. Saturating model: linear 68 µH to 1.0 A, 10 µH incremental above the knee.", "Datasheet gives no saturation curve; knee and post-knee inductance are assumptions. Startup peak is set by the LM2596 current limit, not by L1."],
    ["FAN3111E", "Comparator at 0.5 x XREF (VIL 0.99 V, VIH 1.98 V), 5 Ω totem-pole, 5 V VDD.", "No hysteresis or delay; thresholds fixed at 50% XREF."],
    ["IRLZ44N", "Vto 1.7 V, Kp 15 A/V², Rd/Rs 2 mΩ, Cgs 1.55 nF, Cgd 1.04 nF (Qgd ≈25 nC), body diode.", "Qg modelled ~33 nC vs 48 nC max; no temperature dependence, no Coss or stray drain inductance."],
    ["SS34 / SMBJ26A", "SS34: N=1.15 so Vf ≈0.55 V at 3 A; Cjo 450 pF (KTP typical at 4 V); Rs 30 mΩ. SMBJ26A: Bv 28.9 V, Rs 0.90 Ω, Cjo 200 pF.", "Zero-bias Cjo is higher than 450 pF; TVS is a simplified single diode."],
    ["20 W LED panel", "16.5 V knee + 11 Ω, 15 nF + 5 Ω fitted to the bench 16.7–16.9 V off-state plateau and L3 voltage duty; 2 µH cabling.", "Fitted to the same stock bench data it is compared with (not independent); panel internals unknown."],
    ["C3 ESR and passives", "C3 ESR swept 0.056 / 0.1 / 0.3 / 0.5 / 1.0 Ω; C1 0.24 Ω, C6 0.078 Ω, 2 x 1 µH leads, 50 mΩ fuse.", "CX KM gives tan δ ≤0.18 at 120 Hz (no 100 kHz ESR); temperature and ageing not modelled."],
]
story.append(table(mrows, [22*mm, 82*mm, 72*mm], font_size=6.8, pad_top=2.0, pad_bot=2.0))
story.append(PageBreak())

# ---------------------------------------------------------------- section 2 buck
story.append(P("2  24 V to 5 V buck and module rail", "H1"))
story.append(P("The input is protected by F1 (now Bel C1T 3 A), D5 and D6 and buffered by C1 (100 µF 50 V) and C6 (470 µF 50 V). An LM2596S-5.0 buck runs at 150 kHz with a saturating L1 68 µH, D1 SS34 and C3 220 µF 16 V (ESR 0.1 Ω baseline, swept separately). The ESP32-C3 SuperMini sits behind D3 SS34 on +5V_MODULE with C5 and C8 10 µF. The load is 0.08 A idle with a 5 ms, 0.5 A burst at 6 ms to mimic a WiFi transmit event; the heavy-load window is the last 1 ms (10 to 11 ms).", "BodyJust"))
story.append(figure("fig02_buck_startup.png", "<b>Figure 2.</b> Startup with no soft-start. Top: +5V_BUCK reaches 5 V fast and peaks at 5.013 V while V24 rises from 0 V (8.1 V at 0.1 ms during C1/C6 charge, 23.6 V by ~1.5 ms). Bottom: L1 current detail. The 5.085 A peak is set by the LM2596 typical 4.8 A current limit (4.03 to 6.99 A for the 3.6 to 6.9 A min/max limits), far above L1's 0.90 A IDC.", width_mm=150))
story.append(figure("fig03_buck_step.png", "<b>Figure 3.</b> 5 ms module burst at 6 to 11 ms. Top: +5V_BUCK dips to 4.949 V (−51 mV) and overshoots to 5.039 V (+39 mV) on release. Bottom: +5V_MODULE falls from 4.656 V idle to a 4.578 V minimum because of the D3 SS34 series drop. The heavy-load values are measured in the settled last 1 ms.", width_mm=145))
story.append(PageBreak())

story.append(P("2  24 V to 5 V buck and module rail (continued)", "H1"))
story.append(figure("fig04_buck_ripple.png", "<b>Figure 4.</b> Steady state at 0.5 A over 38 µs (about six switching cycles), C3 ESR 0.1 Ω. +5V_BUCK ripple is 20.2 mV peak-to-peak at 150 kHz; L1 current averages 0.501 A with 0.420 A peak-to-peak. The SW node swings from −0.62 V to 23.82 V; D1 catches the negative side, and the −0.62 V transient is below the HGSEMI −0.3 V table limit and should be checked on the bench.", width_mm=118))
story.append(P("Table 2. Buck and module rail results (C3 ESR 0.1 Ω)", "H3"))
brows = [
    ["Quantity", "Simulated", "Reference / rating", "Verdict"],
    ["+5V_BUCK average (0.08 A)", "5.0000 V", "5.0 V fixed output", "Centred"],
    ["+5V_BUCK ripple (0.08 / 0.5 A)", "20.3 / 20.2 mV pp", "0.4% of 5 V", "Low; ESR-dependent"],
    ["Switching frequency", "150.0 kHz", "150 kHz nominal", "As designed"],
    ["Startup maximum", "5.013 V", "+13 mV (0.26%)", "No overshoot problem"],
    ["Load step 0.08 to 0.5 A", "4.949 V min / 5.039 V max", "−51 mV / +39 mV", "Smooth recovery"],
    ["Efficiency at 0.5 A", "77.8% (2.94 W in, 2.29 W module)", "Settled window 10–11 ms", "See text"],
    ["+5V_MODULE idle / 0.5 A", "4.656 V / 4.578 V min", "D3 drop ≈0.42 V", "See text"],
    ["L1 current, 0.5 A load", "0.501 A avg, 0.718 A max", "L1 IDC 0.90 A", "0.80 x IDC"],
    ["L1 current, startup", "5.085 A max at 0.26 ms", "L1 IDC 0.90 A", "<font color='#b91c1c'><b>Flag: 5.6 x IDC</b></font>"],
    ["D1 current, 0.5 A load", "0.718 A max", "SS34 3 A average", "0.24 x"],
    ["C3 current, 0.5 A load", "62.9 mA RMS, −120 / +92 mA pk", "285 mA at 120 Hz (8x12 mm)", "0.22 x RMS"],
    ["Input rail after 2 ms", "23.61–23.69 V", "24 V nominal", "Steady"],
    ["SW node", "−0.62 to 23.82 V", "HGSEMI VOUTPUT min −0.3 V", "Check on bench"],
]
story.append(table(brows, [39*mm, 47*mm, 50*mm, 40*mm], font_size=6.5,
                   align=["l", "l", "l", "c"], pad_top=1.5, pad_bot=1.5))
story.append(Spacer(1, 3*mm))
story.append(P("C3 ESR sensitivity", "H2"))
erows = [
    ["C3 ESR (Ω)", "Ripple at 0.5 A (mV pp)", "Load step min (V)", "Load step max (V)", "Verdict"],
    ["0.056 (low-ESR option)", "14.9", "4.949", "5.036", "Best; recommended"],
    ["0.10 (baseline)", "20.2", "4.949", "5.039", "OK if ESR really ≤0.1 Ω"],
    ["0.30", "30.0", "4.934", "5.057", "Acceptable"],
    ["0.50", "33.4", "4.918", "5.066", "Ripple 50 mV idle"],
    ["1.00", "38.1", "4.900", "5.074", "Ripple 63 mV idle; pending bench"],
]
story.append(table(erows, [34*mm, 37*mm, 32*mm, 32*mm, 41*mm], font_size=6.5,
                   align=["c", "c", "c", "c", "l"], pad_top=1.5, pad_bot=1.5))
story.append(Spacer(1, 2.5*mm))
for b in bullets([
    "<b>The 5 V loop regulates and recovers; the efficiency figure is now honest.</b> 77.8% at 0.5 A follows from 2.94 W input and 2.29 W module powers measured in the settled last 1 ms; the earlier 85.5% included input-cap discharge after the step. Losses are D1/D3, LM2596 quiescent current and L1 DCR.",
    "<b>L1 startup is the open hardware flag.</b> No soft-start: the 4.8 A typical current limit sets a 5.085 A peak (4.03–6.99 A for the min/max limits), 4.5–7.8 x L1's 0.90 A IDC for about 0.25 ms. Capture L1 current/SW at first power-up and check temperature; a higher-Isat 68 µH part needs a larger footprint than 7.3 mm.",
    "<b>C3 ESR determines ripple and load-step margin.</b> CX KM ESR is unknown (up to ~1 Ω); the sweep stays stable, but at 1 Ω ripple is 63 mV and the step dip 100 mV. Fit the Panasonic C178697 (56 mΩ) and bench-check TP7.",
], "BulletSmall"):
    story.append(b)
story.append(PageBreak())

# ---------------------------------------------------------------- section 3 driver
story.append(P("3  Gate drive, Q1 and LED panel PWM", "H1"))
story.append(P("GPIO4 drives the FAN3111E through R1 33 Ω with R5 10 k to ground; the driver runs from +5V_BUCK with XREF at 3.3 V and drives Q1 through R6 4.7 Ω and R2 10 k. The 20 W panel is modelled as a 16.5 V knee plus 11 Ω with 15 nF + 5 Ω fitted to the bench plateau; it is fed through the board input path (1 µH, 0.3 Ω, 50 mΩ fuse, D5 SS34, C1/C6), so the simulation now includes the voltage drop the actual board will see. The PWM period is 40.2 µs (24.87 kHz) matching the bench duties.", "BodyJust"))
story.append(figure("fig05_driver_current.png", "<b>Figure 5.</b> Average LED current against PWM duty. The line is the rev-6 board simulation (board input chain included); circles are the stock-controller bench currents. All five points are 6.5 to 9.7% lower than the stock bench, consistent with the D5/F1/source drop and the panel model being fitted to the stock data, not independent validation.", width_mm=155))
story.append(figure("fig06_driver_edges.png", "<b>Figure 6.</b> Switching edges at L3 (59.7% duty, 24.87 kHz). Turn-on: gate rise 80 ns, Vds fall 19 ns. Turn-off: gate fall 183 ns, Vds rise 79 ns. Vds peaks at 19.3 V against the IRLZ44N 55 V rating; Vgs undershoot −2.3 V is inside the ±16 V gate rating. Gate charge is modelled at ~33 nC (Cgs 1.55 nF + Cgd 1.04 nF) vs 48 nC max.", width_mm=150))
story.append(PageBreak())

story.append(P("3  Gate drive, Q1 and LED panel PWM (continued)", "H1"))
story.append(figure("fig07_driver_ring.png", "<b>Figure 7.</b> One switching cycle at L3 with the fitted panel model. The panel voltage stays at 16.4 to 24.1 V (bench plateau 16.7–16.9 V, high 23.9 V) and shows no negative ring; the earlier −14.5 V ring was an artefact of the 50 pF panel capacitance. Q1 Vds peaks at 19.3 V; the DNP snubber R4/C9 reduces it to 16.9 V but is not needed. Measure panel ringing differentially across the panel terminals (two probes plus math), never with the probe ground on LED_N.", width_mm=150))
story.append(P("Table 3. Gate drive, Q1 and panel results", "H3"))
drows = [
    ["Quantity", "Simulated", "Reference / rating", "Verdict"],
    ["Q1 gate voltage on / off", "4.995 V / 0 V", "IRLZ44N Vgs(th) 1.0–2.0 V; logic level", "Fully enhanced"],
    ["FAN3111E IN+ high", "3.283 V max", "VIL 0.99 V, VIH 1.98 V (XREF 3.3 V)", "≥1.3 V margin"],
    ["Average LED current", "0.622 / 0.498 / 0.376 / 0.255 / 0.129 A", "Stock bench 0.665 / 0.547 / 0.409 / 0.274 / 0.143 A", "6.5 to 9.7% below"],
    ["Gate current peak (source / sink)", "+0.47 / −0.46 A", "FAN3111E output stage at 5 V", "Within drive"],
    ["Gate rise / fall (10 to 90%)", "80 ns / 183 ns", "Switching-speed check", "Clean edges"],
    ["Vds fall / rise (10 to 90%)", "19 ns / 79 ns", "Q1 switching loss", "Low loss"],
    ["Q1 Vds maximum", "19.3 V", "IRLZ44N 55 V", "0.35 x rating"],
    ["Q1 Vgs minimum", "−2.3 V", "Gate ±16 V", "Safe"],
    ["Q1 dissipation", "8 to 13 mW", "TO-220, no heatsink", "Cold"],
    ["Panel off / on voltage", "16.4 V / 24.1 V", "Bench 16.7–16.9 V / 23.9 V", "Matches"],
    ["DNP snubber at L3", "Vds 16.9 V vs 19.3 V", "Optional; fit only if bench rings", "Not needed"],
]
story.append(table(drows, [43*mm, 47*mm, 52*mm, 34*mm], font_size=7.1,
                   align=["l", "l", "l", "c"], pad_top=2.4, pad_bot=2.4))
story.append(Spacer(1, 3*mm))
for b in bullets([
    "<b>Driver and MOSFET are comfortable.</b> The FAN3111E converts 3.3 V GPIO to 4.995 V Vgs with 1.3 V input margin; Q1 is fully enhanced, dissipates 8 to 13 mW and sees 19.3 V against a 55 V rating. Gate fall 183 ns is the gate-charge-limited value with the updated Cgd model; still fast at 25 kHz and the switching loss is small.",
    "<b>The LED current prediction is below the stock bench by design.</b> D5, F1 and the 0.3 Ω + 1 µH source drop about 0.5 to 0.7 V; the panel model is fitted to the stock controller's bench data, so the 6.5 to 9.7% lower current is the new board's input-drop cost, not a free calibration check. Measure full-brightness LED current on the real board; if it matters, the panel's 20 W rating leaves headroom.",
    "<b>Panel ringing is not an issue in the fitted model.</b> With 15 nF + 5 Ω the off-state plateau matches the bench and there is no negative ring; the earlier −14.5 V was an artefact of 50 pF. Scope the panel differentially to confirm; fit R4/C9 or add a reverse diode only if the real board rings when measured across the panel.",
], "BulletSmall"):
    story.append(b)
story.append(PageBreak())

# ---------------------------------------------------------------- section 4 inrush
story.append(P("4  Hot-plug inrush and F1 fuse I²t", "H1"))
story.append(P("A 24 V hot-plug step was applied through a swept source resistance Rsrc, a 1 µH lead and the 50 mΩ fuse resistance (Bel C1T 3 A cold resistance 0.050 Ω) into D5 SS34, D6 SMBJ26A and the 570 µF input bank (C1 100 µF, C6 470 µF, plus C2 and C7), with a 0.35 A downstream load. The current through D5 is integrated in simulation to give I²t at 1 ms, compared with the 1.64 A²s nominal melting I²t of the new F1 (Bel Fuse 0685T3000-01, C1T 3 A slow-blow, 1206, 63 V).", "BodyJust"))
story.append(figure("fig08_inrush_limits.png", "<b>Figure 8.</b> Peak inrush current (top) and I²t at 1 ms (bottom) against total source resistance. The bottom panel shows the 1.64 A²s nominal melting rating of the new 3 A Bel C1T fuse and the 50% repeat-pulse guideline (0.82 A²s). Every source resistance from 0.10 to 2.00 Ω stays below half the nominal melting I²t; the worst case at 0.1 Ω is 0.647 A²s (39%).", width_mm=128))
story.append(figure("fig09_inrush_wave.png", "<b>Figure 9.</b> Inrush current on a log scale (top) and cumulative I²t (bottom) for the three critical source resistances. All three stay below the 0.82 A²s repeat-pulse guideline and the 1.64 A²s nominal melting rating; 0.10 Ω reaches 0.647 A²s and 0.30 Ω reaches 0.355 A²s by 1 ms. The peak at 0.1 Ω is 89.4 A, but its short pulse carries only 0.647 A²s, 2.4% of D5's 26.6 A²s surge rating.", width_mm=128))
story.append(PageBreak())

story.append(P("4  Hot-plug inrush and F1 fuse I²t (continued)", "H1"))
story.append(P("Table 4. Inrush results with the new Bel C1T 3 A fuse (nominal melting 1.64 A²s)", "H3"))
irows = [
    ["Rsrc (Ω)", "Peak I(D5)", "I²t at 1 ms", "% of 1.64 A²s", "Verdict"],
    ["0.10", "89.4 A", "0.647 A²s", "39%", "<font color='#166534'><b>Safe (below 50% guideline)</b></font>"],
    ["0.30", "51.3 A", "0.355 A²s", "22%", "<font color='#166534'><b>Safe</b></font>"],
    ["0.57", "32.4 A", "0.220 A²s", "13%", "<font color='#166534'><b>Safe</b></font>"],
    ["1.00", "20.4 A", "0.132 A²s", "8%", "<font color='#166534'><b>Safe</b></font>"],
    ["2.00", "10.9 A", "0.059 A²s", "4%", "<font color='#166534'><b>Safe</b></font>"],
]
story.append(table(irows, [18*mm, 28*mm, 30*mm, 28*mm, 72*mm], font_size=8.0,
                   align=["c", "c", "c", "c", "l"], pad_top=3.2, pad_bot=3.2))
story.append(Spacer(1, 3*mm))
for b in bullets([
    "<b>F1 change:</b> Bel Fuse 0685T3000-01, C1T series, 3 A slow-blow, 1206, 63 V, nominal cold resistance 0.050 Ω, nominal melting I²t 1.64 A²s (LCSC C5456894). Same 1206 footprint; value/LCSC/datasheet updated on the board and schematic.",
    "<b>Hot-plug is safe at every swept source resistance.</b> The worst case at 0.10 Ω is 0.647 A²s, 39% of nominal melting and inside the 50% repeat-pulse guideline; at 0.3 Ω it is 22% and at 0.57 Ω 13%. The old 1.5 A Littelfuse 468 (0.288 A²s) would have been over its rating at 0.1 to 0.3 Ω.",
    "<b>D5 surge is not the limit.</b> The SS34 80 A IFSM is an 8.3 ms half-sine rating (26.6 A²s); the 0.647 A²s hot-plug pulse is 2.4% of that, so the fuse, not D5, was the weak part. Peak current is not comparable to the 8.3 ms surge figure.",
    "<b>For routine repeated hot-plugging prefer ≥0.3 Ω total source resistance</b> (22% of nominal melting) and keep spare fuses; switching on at the mains remains the cleanest practice. Steady-state load is about 0.82 A worst case against a 3 A fuse (≤34% of rating), so the 3 A part still protects the input and D5.",
], "BulletSmall"):
    story.append(b)
story.append(Spacer(1, 2.5*mm))
story.append(callout("<b>Bench rule:</b> with the Bel C1T 3 A fuse, hot-plugging the 24 V lead is within the fuse's repeat-pulse I²t guideline even at 0.1 Ω source resistance. Keep the 24 V supply below the HGSEMI 40 V absolute maximum (D6 clamps at up to 42 V, so it does not fully protect U1 against a large surge).", bg=PALE_GREEN, border=GREEN))
story.append(PageBreak())

# ---------------------------------------------------------------- section 5 conclusions
story.append(P("5  Conclusions and recommended actions", "H1"))
story.append(P("The rev-6 board is electrically sound as designed after the review corrections and the F1 change. The buck, gate drive and panel meet their targets; the two remaining open items are bench checks (L1 startup current/temperature and C3 ESR/recommended low-ESR part) rather than circuit failures.", "BodyJust"))
story.append(P("Table 5. Findings and actions", "H3"))
crows = [
    ["Priority", "Finding", "Action"],
    ["<b>Done</b>", "F1 changed to Bel Fuse 0685T3000-01 C1T 3 A slow-blow (1.64 A²s, 1206, 63 V). Worst inrush 0.647 A²s = 39% of nominal melting at 0.1 Ω; all Rsrc values inside the 50% repeat-pulse guideline.", "Board, schematic, BOM, LCSC/datasheet properties and parts list updated. Hot-plugging is safe; prefer ≥0.3 Ω for routine repeated plugging."],
    ["<b>Medium</b>", "L1 startup peak is 5.09 A (4.03–6.99 A for the 3.6–6.9 A current limits), 4.5–7.8 x its 0.90 A IDC, for ~0.25 ms; the saturating model assumes a 10 µH post-knee inductance.", "Capture L1 current and SW at first power-up and check L1 temperature. If saturation/heating is unacceptable, a higher-Isat 68 µH part needs a larger footprint (PCB change)."],
    ["<b>Medium</b>", "C3 ESR unknown (CX KM tan δ 0.18 allows ~1.1 Ω at 120 Hz). Ripple 12.9–63.4 mV and load-step dip 4.900–4.949 V over ESR 0.056–1 Ω.", "Fit the Panasonic C178697 56 mΩ (or equivalent low-ESR 220 µF 25 V+) and measure TP7 ripple/load step on the bench."],
    ["<b>Low</b>", "Simulated LED current is 6.5–9.7% below the stock bench because D5/F1/source drop is now included; panel model is fitted to stock bench data.", "Measure full-brightness LED current on the real board; 20 W panel has headroom. No design change required."],
    ["<b>Low</b>", "SW node undershoot −0.62 V transient vs HGSEMI VOUTPUT −0.3 V table limit; D6 clamps up to 42.1 V vs LM2596 40 V absolute maximum (HGSEMI, not 45 V).", "Scope SW at L3 and the 24 V rail during plug-in; keep the rail well below 40 V. Schottky D1/D5 are the recommended parts."],
    ["<b>Info</b>", "Gate drive/Q1/panel: Vgs 4.995 V, Vds max 19.3 V (55 V FET), Q1 8–13 mW, panel 16.4–24.1 V matching bench, no negative ring; snubber drops Vds to 16.9 V if ever needed.", "No design change needed for these subsystems."],
]
story.append(table(crows, [17*mm, 78*mm, 81*mm], font_size=7.5, pad_top=2.9, pad_bot=2.9))
story.append(Spacer(1, 3.5*mm))
story.append(P("Bench checklist before sign-off", "H2"))
for b in bullets([
    "Power-up on the real 24 V supply with a current probe on L1 or a thermal check: expect startup pulses set by the LM2596 current limit (up to 6.9 A worst case), lasting ~0.25 ms; confirm L1 does not overheat and the 5 V rail stays near 5.0 V.",
    "Fit the low-ESR C3 and measure TP7 ripple and load step with J6 fitted; check SW node at L3 for the −0.6 V undershoot and confirm it is benign.",
    "Measure the panel voltage differentially across the panel terminals (two probes + math) at L3 and L5; never put the probe ground on LED_N. Confirm the 16.4–24.1 V plateau and no excessive ringing.",
    "Check the 24 V rail stays well below 40 V during plug-in and load steps; verify F1 survives repeated hot-plugs at the chosen source resistance and keep spare Bel C1T 3 A fuses.",
], "BulletSmall"):
    story.append(b)
story.append(P("Model limitations", "H2"))
story.append(P("These are behavioural models, not silicon models. The LM2596 compensation is assumed with anti-windup, so loop stability is not proven; the L1 saturation knee is an assumption because the datasheet gives no curve; the panel capacitance/damping is fitted to stock bench data and the bench comparison is not independent; C3 ESR is swept because it is unknown; temperature, tolerance and ageing are not modelled. The bench checks above settle the remaining model-dependent items.", "BodyJust"))
story.append(P("Reproduce", "H2"))
story.append(P("All netlists, models, the runner and the summary JSON live in <font name='DJV-M' size='8'>pcb/sim/</font>. The figures and this report were generated from the same run:", "Body"))
code = "cd pcb/sim\npython3 run_sims.py              # writes results/summary.json and waveforms\npython3 report/make_figures.py   # regenerates the nine figures\npython3 report/build_report.py   # rebuilds this PDF"
ct = Table([[Paragraph(code.replace("\n", "<br/>"), ss["Code"])]], colWidths=[CONTENT_W])
ct.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#f1f5f9")),
                        ("BOX", (0,0), (-1,-1), 0.35, colors.HexColor("#cbd5e1")),
                        ("LEFTPADDING", (0,0), (-1,-1), 8), ("RIGHTPADDING", (0,0), (-1,-1), 8),
                        ("TOPPADDING", (0,0), (-1,-1), 6), ("BOTTOMPADDING", (0,0), (-1,-1), 6)]))
story.append(ct)
story.append(Spacer(1, 2.5*mm))

# ---------------------------------------------------------------- build
def build():
    from reportlab.platypus import SimpleDocTemplate
    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=M, rightMargin=M,
                            topMargin=22*mm, bottomMargin=18*mm,
                            title="Plant-light controller rev 6: SPICE simulation report",
                            author="Hermes Agent", subject="SPICE verification of the plant-light rev-6 controller")
    doc.build(story, onFirstPage=draw_cover, onLaterPages=draw_header_footer, canvasmaker=NumberedCanvas)
    print("wrote", OUT)

if __name__ == "__main__":
    build()
