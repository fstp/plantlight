# Plant-light controller PCB (KiCad 10) — rev 6, 4 layers, ESP32-C3 SuperMini OLED socket

Custom controller board for the plant light: **ESP32-C3 SuperMini as a socketed module** on a
carrier that also carries the 24 V→5 V supply, a **FAN3111E gate driver** and the LED power
switch. Replaces the stock inline control box entirely ("full controller", confirmed by John
2026-12-24). Working copy on burken: `~/github/plantlight/pcb/plantlight_controller/`.

**Status (2026-12-25, rev 5):** 4-layer board with the FAN3111E gate driver, Q1 IRLZ44N, and
the Opus 5.6 rev-4 review fixes applied: J6 moved outside the module, R5 10 kΩ GATE_IN
pull-down and R6 4.7 Ω gate series resistor added, antenna keep-out split so the main area
blocks tracks/vias, GPIO1/GPIO0/GPIO4 rerouted out of it, Q1 moved 2.1 mm away from the
antenna, TP6 moved to the bottom edge, C10/C11 swapped so the 100 nF is closest to U2, and
the +3V3 branch rerouted. Schematic ERC 0 / 0; DRC **0 errors, 0 unconnected, 0 schematic
parity**; 6 warnings remain, all `lib_footprint_mismatch` on the TestPoint footprints
(cosmetic). 46 footprints, 29 nets, 176 track segments, 37 vias (all 0.6/0.3). **Addendum
2026-12-27:** Opus 5.6 +5V_BUCK width review applied — the C10/C11 → U2.1 decoupling loop
widened from 0.15 to 0.40 mm (see the addendum under Opus 5.6 reviews); DRC still 0 errors /
0 unconnected; fab outputs in `fab/` regenerated for this rev. Not yet built or bench-tested —
the bench checks in [Bench checks before powering](#bench-checks-before-powering) are still
required before ordering.

**Rev 6 (2026-12-27) — ESP32-C3 SuperMini OLED socket re-target; Opus 5.6 review fixes applied.**
The module John is actually using is the **0.42" OLED SuperMini** variant: 24.9 × 20.5 mm PCB,
17.78 mm (0.7 in) row spacing, 2 × 8 pins, pin 1 (5V) 2.2 mm from the USB-end PCB edge,
ceramic antenna between BOOT/RST at the far end. J3/J4 were moved to row x = 68.51 / 50.73
with pin 1 at y = 3.2 (module outline x 49.37–69.87, y 1.0–26.0), the socket pin map was
remapped (schematic commit `45468ab`; J5.2/J5.3 swapped so J5.2 = GPIO1, J5.3 = GPIO0), the
antenna keep-out re-sized to x 52.5–66.0, y 21.6–27.5 (all-block) plus a pour-only surround
x 49.37–69.87, C5, D3, R3, D4 moved to clear the new rows, and C8 moved to (54.0, 3.6)
(10 µF) beside the 5V pin J4.1. All moved-net copper (GPIO0/1/3/4/10, +3V3, +5V_MOD,
+5V_MODULE) was re-routed (see the Rev 6 section below); ERC 0/0, DRC **0 errors, 0
unconnected, 0 schematic parity**, 6 `lib_footprint_mismatch` warnings (unchanged baseline);
fab regenerated. 46 footprints, 29 nets, 188 track segments, 40 vias; planes 2854.7/2837.5 mm².

**Addendum 2026-12-28 — Pinscope datasheet review (5 findings triaged, `pinscope-review-2026-12-28.md`) applied:** C1 and C6 bumped from 35 V to **50 V** (C54350333 100 µF 50 V D8×12, C55265418 470 µF 50 V D10×16) to meet the LM2596 1.5 × VIN (36 V) recommendation; D6 symbol changed from the bidirectional `Device:D_TVS` to the unidirectional `Device:D_Zener` symbol (pin 1 = K on +24 V, pin 2 = A on GND — physical pads unchanged); netlist unchanged, ERC 0 / 0, DRC 0 errors / 0 unconnected / 0 parity (6 TestPoint lib warnings), BOM and schematic PDF regenerated. **Datasheet properties (2026-12-28):** every real part
(35 refs) now carries a datasheet URL in its KiCad `Datasheet` property (schematic symbols and
board footprints); bare TP pads/mounting holes stay blank. Opus 5.6 verified the links
(`review-datasheets-2026-12-28.md`): the SS34 diodes use the KTP SS34 SMA sheet, and the C3
value text was corrected from 10 V to 16 V to match the fitted part.

**Addendum 2026-12-28 — Opus 5.6 SPICE review applied and F1 changed for hot-plug safety.**
The SPICE suite was corrected per `review-spice-2026-12-28.md`: LM2596 model now has no
soft-start and includes its 3.6/4.8/6.9 A switch current limit, L1 is a saturating 68 µH
model, the buck 0.5 A burst lasts 5 ms and heavy-load figures are measured in the settled
last 1 ms (efficiency 77.8%, not 85.5%), C3 ESR is swept 0.056–1 Ω, the driver includes the
board input chain (D5/F1/0.3 Ω + 1 µH) and 24.87 kHz PWM, and the panel model uses 15 nF + 5 Ω
fitted to the bench plateau (no negative ring). **F1 changed to Bel Fuse 0685T3000-01
(C1T 3 A slow-blow, 1206, 63 V, nominal melting I²t 1.64 A²s, LCSC C5456894)**; same 1206
footprint, value/LCSC/datasheet updated on board and schematic, BOM and schematic PDF/PNG
regenerated, ERC 0/0, DRC 0 errors / 0 unconnected / 0 parity (6 TestPoint lib warnings).
Hot-plug inrush is now 0.647 A²s worst case at 0.1 Ω (39% of nominal melting, inside the
50% repeat-pulse guideline), so hot-plugging is safe; prefer ≥0.3 Ω for routine repeated
plugging. Open items: L1 startup current-limit pulses 4.03–6.99 A vs 0.90 A IDC (bench
capture/temperature check; higher-Isat part needs a larger footprint), and C3 ESR unknown
(fit low-ESR Panasonic C178697 56 mΩ and bench-check TP7). Full results and figures in
`pcb/sim/report/plantlight-rev6-spice-simulation-report-2026-12-28.pdf`.

## What the board does

Block diagram of all components and nets: `block-diagram.png` (vector: `block-diagram.svg`,
generator `block-diagram.py` → run it, then rasterise with cairosvg).

```
24 V adapter ─ J1 ─ F1 3 A C1T ─ VIN_F ─ D5 SS34 ─ +24V ─┬─ U1 LM2596S-5 ─ L1 68 uH ─ +5V_BUCK ─ D3 SS34 ─ +5V_MOD ─ J6 ─ +5V_MODULE ─ J4.1 (SuperMini 5V)
                                                        │        │ FB                    C3/C4, C5, C8
                                                        │        └─ D1 SS34 catch, C1/C2
                                                        ├─ J2.1 (LED+) ── LED panel ── J2.2 (LED− / LED_N)
                                                        │                                 │
                                                        │                               Q1 IRLZ44N drain (pin 2; TO-220 tab = drain)
                                                        │                               gate ← GATE ← R6 4.7R ← GATE_DRV ← U2 FAN3111E OUT (5)
                                                        │                               source → GND, R2 10k gate pull-down
                                                        │                               U2 IN+ ← GATE_IN ← R1 33R ← GPIO4 (J3.7); R5 10k GATE_IN→GND
                                                        │                               U2 VDD ← +5V_BUCK (C10 100 nF + C11 1 uF)
                                                        │                               U2 XREF ← +3V3 (C12 100 nF)
                                                        └─ D2 SS34 flyback (A=LED_N, K=+24V), C6 470 uF 50 V, C7 1 uF, D6 SMBJ26A TVS
```

- **Input:** J1 (KF301-2P, left edge, wire entry facing left) 24 V in → F1 3 A slow-blow (Bel C1T, 1.64 A²s)
  1206 → **D5 SS34 series reverse-polarity diode** → `+24V`; **D6 SMBJ26A TVS** across
  `+24V`/GND; C1 100 µF/50 V + C2 100 nF.
- **5 V supply:** U1 LM2596S-5 (TO-263-5), L1 68 µH **Sunltech SLH0704S680MTT** (LCSC C216200, 7.3 × 7.3 × 4.5 mm, DCR 0.315 Ω, IDC 0.90 A; no saturation curve in the datasheet — see SPICE review: startup current-limit pulses are 4.03–6.99 A), D1 SS34 catch, C3 220 µF/16 V, C4 100 nF, FB tied to `+5V_BUCK`,
  /ON/OFF tied to GND.
- **Module supply jumper:** D3 SS34 OR-ing → `+5V_MOD` (C5 10 µF/25 V) → **J6 2-pin jumper** →
  `+5V_MODULE` → J4.1 (C8 10 µF beside it). J6 sits **outside the module footprint at the
  top-right corner (72.5, 2.6)**, reachable with the SuperMini plugged in (rev 5). Fit J6 for
  normal 24 V operation; **remove J6 before connecting USB-C to the SuperMini** (the module
  has no supply OR-ing and the 5 V pin can back-feed the USB host). Flash with 24 V off, or
  with J6 removed.
- **Module socket (rev 6, OLED variant):** two 1×8 2.54 mm female headers, J4 (left row) at
  x = 50.73 and J3 (right row) at x = 68.51, pin 1 at y = 3.2, USB end toward the top board
  edge ("USB" and "5V" silkscreen marks). Row spacing **17.78 mm** (0.7 in), module PCB
  24.9 × 20.5 mm (measured by John 2026-12-27: USB-edge→pin-1 = 2.2 mm, edge-to-edge 24.9 mm,
  hole-to-hole 17.8 mm); module outline on the board is x 49.37–69.87, y 1.0–26.0. Pin order,
  USB up: **left (J4)** 5V, G, 3V3, 20, 21, 2, 1, 0; **right (J3)** 10, 9, 8, 7, 6, 5, 4, 3.
  Used: J4.1 +5V_MODULE, J4.2 GND, J4.3 +3V3, J4.7 GPIO1, J4.8 GPIO0, J3.1 GPIO10,
  J3.7 GPIO4, J3.8 GPIO3; all other pins no-connect (GPIO 2/5–9/20/21 strapping, UART or the
  OLED I²C on GPIO5/6). Verify the print on your actual module before soldering. **Antenna
  keep-out:** the ceramic antenna sits between the BOOT/RST buttons at the far end; copper
  pours are blocked on all layers over x 49.37–69.87, y 21.6–27.5 (`ANTENNA_KEEPOUT_POUR`,
  pour-only) and tracks/vias/pours are blocked over the central part x 52.5–66.0, y 21.6–27.5
  (`ANTENNA_KEEPOUT`) — the edge strips of the pour-only zone let socket pins escape.
- **Power switch:** Q1 **IRLZ44N** (TO-220-3 vertical; 55 V, 47 A, logic-level, Vgs(th) 1–2 V,
  Rds(on) ≤25 mΩ at Vgs = 5 V, Qg 48 nC, Ciss 1700 pF; from John's inventory, ALLECIN 10-pack
  ordered on Amazon.se Nov 2025), driven by **U2 FAN3111E** (SOT-23-5, 1 A low-side gate driver,
  up to ~0.9 A source at 5 V VDD): GPIO4 → R1 33 Ω series input resistor → `GATE_IN` → U2.3
  IN+; **R5 10 kΩ** pulls GATE_IN to GND (added rev 5); U2.5 OUT → `GATE_DRV` → **R6 4.7 Ω**
  series gate resistor → `GATE` → Q1 gate; R2 10 kΩ pulls the gate down when the driver is
  unpowered (24 V off, USB only). U2.1 VDD on **+5V_BUCK** with local **C10 100 nF** closest
  to U2.1/U2.2 and **C11 1 µF** beside it (swapped rev 5; both values in the BOM); U2.2 GND to
  the In1.Cu plane; U2.4 XREF on **+3V3** with C12 100 nF, which sets the input thresholds to
  25/30 % VXREF low (≤0.99 V) and 50/60 % VXREF high (≥1.98 V worst case) so the 3.3 V GPIO has
  good margin while the output drives the gate to ~5 V. The FAN3111E has internal 100 kΩ
  pull-downs on IN+ and XREF; output is held low during VDD/XREF ramp, so Q1 stays off at
  power-up and when only USB is connected. At 25 kHz the 48 nC gate charge averages ~1.2 mA;
  the 5 V driver output charges it in ~100 ns. Source pin 3 GND (PTH, direct to In1.Cu plane),
  drain pin 2 `LED_N`; the TO-220 mounting tab is internally the drain — **do not ground it**.
  At the panel current (0.665 A) conduction is ~11 mW and switching ~7 mW, so no heatsink is
  needed. D2 SS34 across the panel (A=LED_N, K=+24V), C6 470 µF/50 V bulk (+24V/GND), C7 1 µF/50 V (+24V/GND). DNP snubber **R4 10 Ω +
  C9 1 nF** below Q1 (LED_N→GND); `DNP` is set on the board and schematic footprints and they
  are excluded from the position file — fit only if the drain rings above ~30 V.
- **Indicators / expansion:** R3 1 kΩ + D4 green LED (0805) on +3V3; J5 1×6 header at
  bottom-left (`J5: 3V3 1 0 3 10 G` silkscreen legend, rev 6 order): +3V3, **GPIO1**, **GPIO0**,
  GPIO3, GPIO10, GND (J5.2/J5.3 swapped from rev 5).
- **Test points:** labelled on silkscreen: TP1 +24V, TP2 +5V_MODULE, TP3 +3V3, TP4 GATE,
  TP5 GND, TP6 LED_N, TP7 5V_BUCK (all 1.5 mm THT pads).
- **Mechanics:** board 84 × 42 mm, **4 layers**, 1.6 mm; 4 × M3 NPTH holes (3.2 mm) at (4,4),
  (80,4), (4,38), (80,38) with 7 × 7 mm copper-pour keep-outs; J1 wire entry on the left edge
  (pins y 25.5/30.5), J2 entry on the right edge (pins y 24/19), SuperMini USB-C toward the top
  edge. **Q1 is a vertical TO-220** standing ~18–20 mm above the board (package 14.2–16.5 mm
  plus lead stand-off; footprint courtyard 53.85–64.43 × 33.15–38.15 mm, origin 56.6,36.6) —
  allow **≥22 mm** headroom in the enclosure; no heatsink fitted. Q1 courtyard is 5.65 mm below
  the antenna keep-out edge (y 27.5); a Wi-Fi range check is still on the bench list.

## Board / routing facts (rev 5 — historical; current rev-6 routing is in the Rev 6 section)

- **4-layer stack:** `F.Cu` (components, power and signal), `In1.Cu` solid **/GND plane**
  (zone `GND_PLANE`, 2895.4 mm² filled), `In2.Cu` solid **/+24V plane** (zone `24V_PLANE`,
  2877.5 mm² filled), `B.Cu` (cross-under signals, FB return). Both inner layers are KiCad
  "power" type; zones 0.25 mm clearance / 0.25 mm min width, thermal reliefs on THT pads.
  Keep-out rule areas (zone fill blocked, all copper layers): `ANTENNA_KEEPOUT`
  (50.5,21.8)–(69.0,26.9) and `H1..H4_KEEPOUT` 7×7 mm at the mounting holes. `ANTENNA_KEEPOUT`
  (x50.5–65.8) blocks tracks and vias as well as pours; the right strip x65.8–69.0
  (`ANTENNA_KEEPOUT_POUR`) blocks pours only for the J3.7/J3.8 socket pin exits.
- **Placement rework:** compact buck hot loop — U1 at (33,15.5), L1 pad 1 5.2 mm from U1.2,
  D1.1 5.3 mm from U1.2 (single F.Cu node, no vias), C2 across U1.1, C1 beside it, C3/C4 at
  the L1 output; Q1, D2, C6, C7, R4, C9 cluster in the bottom-right corner; C8 beside J3.1 (rev 5; rev 6 moved C8 to 54.0,3.6), J6
  at the top-right outside the module footprint; J1 rotated 270° so its wire entry faces the
  left edge; LED stage and J5 moved clear of the module antenna area.
- **Plane connections:** 0.6/0.3 mm stitching vias + short stubs at every SMD GND and +24V
  pad; **8 thermal vias in the U1 tab** (GND); THT GND/+24V pads (including Q1 source pin 3
  and C6/C7/terminal grounds) connect directly to the planes; Q1's PTH gate/drain pads carry
  plane clearance holes through In1/In2.
- **Rev 5 — review fixes (Opus 5.6 rev-4 review):** J6 moved from under the module to
  (72.5,2.6) top-right outside the module footprint (+5V_MOD 0.6 mm along y=2.6 to its pin 1,
  +5V_MODULE 0.6 mm to J3.1/C8, 0.4 mm to TP2). **R5 10 kΩ** at (47.0,30.0): pad 1 GATE_IN to
  the existing GATE_IN track at (47.7,31.7), pad 2 GND to via (48.0,28.8). **R6 4.7 Ω** at
  (54.8,32.0): U2.5 → GATE_DRV 0.4 mm → R6.1; R6.2 → GATE 0.4 mm to Q1.1 and a 0.15 mm branch
  to R2.1 via (50.5,35.2)→(53.6,35.2)→Q1.1 (avoiding the R2 GND stub, which moved to via
  (53.4,34.0)). **Q1 moved down 2.1 mm** to (56.6,36.6) (pads G 56.6,36.6 / D 59.14,36.6 /
  S 61.68,36.6); LED_N 1.0 mm runs up x=59.14 to y=31.6 then across to D2.2; branch 0.4 mm to
  R4.1; **TP6 moved** to (52.5,40.5) (ref hidden, LED_N silk at 49.6,41.0) with a 0.3 mm link
  to R4.1; old 0.15 mm B.Cu TP6 stub/via removed. **C10/C11 values swapped** (C10 100 nF at
  the closer position, C11 1 µF further). **Antenna keep-out split:** `ANTENNA_KEEPOUT` now
  x50.5–65.8, y21.8–26.9 with tracks and vias **not allowed**; the remaining strip
  x65.8–69.0, y21.8–26.9 (`ANTENNA_KEEPOUT_POUR`) blocks pours only so the J3.7/J3.8 socket
  pins can escape. GPIO4 rerouted on F.Cu at x=69.3/72.9 and y=27.3 outside the keep-out;
  GPIO0/GPIO1 exit on F.Cu to vias at (71.0,24.78)/(71.8,22.24), then B.Cu columns and rows
  y=27.7/28.2 below the keep-out to J5.2/J5.3. +3V3 branch rerouted B.Cu y=34.5 → via
  (32.0,34.5) → F.Cu (30,30.5) to J5.1. TP2 silk relabelled +5V_MODULE. Board statistics:
  46 footprints, 29 nets, 176 segments, 37 vias; planes 2895.4/2877.5 mm². ERC 0/0, DRC 0
  errors / 0 unconnected / 0 parity / 6 TestPoint lib warnings.
- **Rev 4 — Q1 IRLZ44N:** old TO-252 AOD4184A footprint removed; new
  `Package_TO_SOT_THT:TO-220-3_Vertical` at (56.6,34.5), rot 0: pin 1 GATE (56.6,34.5),
  pin 2 LED_N (59.14,34.5), pin 3 GND (61.68,34.5), drill 1.1 mm; Q1 ref at (56.8,29.8).
  LED_N hand-routed and locked: 1.0 mm from Q1.2 down/right/up via (64.8,37.3)→(64.8,33.3)→
  (66.5,31.6)→(69.0,31.6)→(71.2,30.4)→D2.2 (72.1,29.4); 0.6 mm branch from (59.14,37.3) to
  R4.1 (56.0,39.4); 0.3 mm link to the existing TP6 via at (55.14,38.38) (B.Cu path to TP6
  kept); D2.2→J2.2 (78,19) 1.0 mm kept. GATE 0.4 mm re-routed to the new pin 1:
  U2.5 (48.14,32.55) → (55.0,32.55) → 45° → (56.6,34.15) → (56.6,34.5), with the 0.3 mm branch
  to R2.1 and the FR TP4 path kept. Old Q1 drain/GND stubs removed (GND track 54.3→53.3 kept
  for C12; via at 57.4,35.6 removed). DRC clean after refill.
- **Driver placement and routing (rev 3, updated rev 5):** U2 FAN3111E at (47.0,33.5),
  C10 100 nF (47.0,36.5, closest), C11 1 µF (47.0,38.7), C12 100 nF (51.3,36.5), R1 33 Ω at
  (51.5,30) as the GPIO4 series input resistor; R2 10 kΩ at (51.5,34) as the gate pull-down;
  R5 10 kΩ at (47.0,30) GATE_IN pulldown; R6 4.7 Ω at (54.8,32) gate series resistor;
  TP4 GATE at (43.5,40.2). U2.2, C10.2, C11.2 and C12.2 have locked GND vias (0.6/0.3) + stubs
  to the In1.Cu plane. The old direct-drive GATE loop (R1.2 → Q1 gate) was removed; R1.2 now
  ends at U2.3 on /GATE_IN.
- **Hand-routed + locked power copper (F.Cu unless noted):** VIN/VIN_F 1.0 mm; BUCK_SW 0.8 mm
  (0.6 mm branch to D1); +5V_BUCK 0.8 mm trunk to D3, 0.5 mm branches to C4/TP7, FB 0.25 mm
  from U1.4 via to C3.1 on **B.Cu**; +5V_MOD/+5V_MODULE 0.6 mm (0.4 mm branches; rev 6: +5V_MOD 0.4 mm, +5V_MODULE 0.3–0.4 mm); +3V3 0.3–0.4
  mm; LED_N 1.0 mm (0.6 mm snubber branch); LED_A/SNUBBER 0.3 mm.
- **FreeRouting 2.5.0** (Java jar) routes the low-current signals on the 4-layer DSN/SES flow:
  GPIO0, GPIO1, GPIO3, GPIO10, GPIO4, GATE_IN, TP4→GATE, XREF/C12→+3V3 and the +5V_BUCK feed
  to U2 VDD (0.15 mm; local C10/C11 supply the gate-charge pulses, DC current is ~1 mA so the
  thin feed is harmless). The locked power copper and plane zones are preserved (104 imported
  tracks + 4 vias in the rev-3 job). Final rev-4 board: 197 track segments, 35 vias (all
  0.6/0.3).
- **DRC/ERC:** ERC 0 errors / 0 warnings; DRC 0 errors, 0 unconnected, 0 schematic parity;
  7 warnings `lib_footprint_mismatch` on TP1–TP7 (TestPoint copies; cosmetic). Silkscreen
  overlaps, edge-clearance and silk-over-copper warnings cleared (ref fields moved/hidden
  where needed, new refs U2/C10/C11/C12/R2/TP6/Q1 placed clear, labels checked).

## Opus 5.6 reviews (2026-12-24)

### Review 1 — pre-layout schematic (applied, board routed rev 1 → rejected)

Verdict: wiring correct (no swapped pins / reversed diodes); not ready for layout until the
must-fix items were closed. All were applied: J6 2-pin 5 V/USB jumper, D5 SS34 reverse-polarity
diode, D6 SMBJ26A TVS, C7 1 µF at the switch, C8 100 nF at J3.1, DNP snubber R4/C9, R1 33 Ω
(decision: direct 3.3 V gate drive kept; a 5 V driver or 2.5 V-spec FET is the upgrade if the
scope shows slow edges), L1 value 68 µH, F1 = Bel Fuse C1T 1.5 A (0685T1500-01) 1206
slow-blow, C5 10 µF/25 V, D4 0805, TP5–TP7 added, SuperMini pin order confirmed.

### Review 2 — post-layout, rev 1 routed 2-layer board (verdict: not order-ready)

The rev-1 FreeRouting board was rejected despite DRC clean because /GND SMD pads sat on
0.15 mm tracks (single GND via), Q1.3 was over an unfilled B.Cu pour wedge, the buck hot loop
was spread over 36 mm/two layers, and J6/C8/R4/C9/TP positions plus silkscreen were wrong.
Disposition in rev 2:

| Review 2 finding | Rev 2 fix |
|---|---|
| 1. /GND SMD pads on 0.15 mm tracks, one GND via | **4-layer board**: solid In1.Cu GND plane; 0.6/0.3 vias + stubs at every SMD GND pad; 8 thermal vias in U1 tab; 2 at Q1 source; THT GND direct to plane. No GND net tracks needed for current (remaining 0.15 mm GND segments are the SES bridge stubs). |
| 2. B.Cu pour wedge under Q1 / no ground under LED return | Planes are inner layers → continuous under Q1, U1 and the LED return; B.Cu is only signal cross-unders. In2.Cu carries +24V from D5/U1 to J2/C6 directly. |
| 3. Buck hot loop spread out | Re-placed: L1.1 5.2 mm and D1.1 5.3 mm from U1.2 on one F.Cu SW node (no vias); C2 directly across U1.1/GND; C1 beside; C3/C4 at L1.2; FB from C3.1 to U1.4 on B.Cu. |
| 4. LED− isolation + SuperMini measurement still open | **Still open — bench measurements before ordering** (below). |
| 5. One terminal block faces inward | J1 set to rotation 270 (wire entry faces left edge); J2 rotation 90 (entry right). |
| 6. Module silks / reversed insertion | Added "USB" at the top edge and "5V" at J3.1; J3/J4 refs beside the sockets; module orientation follows the socket silks. |
| 7. Silkscreen gaps | Added J1/J2 polarity/function text, J6 "REMOVE FOR USB" note, J5 pin legend, TP1–TP7 net labels; moved/hid overlapping ref fields; C3 ref no longer by D1. |
| 8. +5V path long 0.15 mm | J6/C8 moved next to J3.1; +5V_MOD/+5V_MODULE 0.6 mm, +5V_BUCK 0.8 mm. |
| 9. C8 not at the pin | C8 placed at (64.0,7.8), pad 1 3.6 mm from J3.1, pad 2 via to GND beside it. |
| 10. 24V/LED tracks 0.4 mm thin | 1.0 mm for VIN, VIN_F, LED_N; 0.8 mm BUCK_SW/+5V_BUCK; +24V is now a whole inner plane. |
| 11. R4/C9 snubber far from Q1 | R4/C9 directly below the Q1 tab, branch routed from the tab; DNP. |
| 12. No antenna keep-out | `ANTENNA_KEEPOUT` rule area blocks copper pours on all 4 layers under the module's far end (x 50.5–69.0, y 21.8–26.9). GPIO0/GPIO1 exit pads J3.7/J3.8 inside that rectangle (pins cannot move); their short F.Cu exits under the antenna are the only traces there. |
| 13. L1 part not chosen | **Bourns SRR0745A-680M** (68 µH, 7.3×7.3×4.5 mm, DCR 0.30 Ω, Irms 0.86 A, Isat 0.96 A) — matches the footprint; buck load is only the ESP32 (peak < 0.6 A) so 0.96 A Isat is ~40 % margin. A ≥2 A Isat 68 µH part needs a 10–12 mm footprint. |
| 14. Bench check 3 order impossible with J6 open | Corrected below: J6 open → TP1/TP7; power off, fit J6 → TP2/TP3. |
| 15. Mounting-hole copper keep-outs | H1–H4 7×7 mm copper-pour keep-outs added (3.5 mm from hole centre). |
| 16. R4/C9 DNP attribute | DNP set on R4/C9 footprints; excluded from position file (`--exclude-dnp`). Schematic keeps the parts as DNP notes. |
| 17. D6 symbol bidirectional vs unidirectional SMBJ26A | **Still drawn with the bidirectional D_TVS symbol**; value SMBJ26A, footprint polarity correct (pad 1 = cathode on +24V). Cosmetic schematic nit, not changed. |
| 18. C4 far from C3 | C4 moved to (42.0,2.5), next to C3/D3/TP7. |
| 19. BOM MPNs / title block | Key MPNs added below; schematic title block still blank. |
| 20. Documentation corrections | This README: pour no longer called reinforcement (whole GND plane), no-connect list says 2/5–9/20/21, 3.7-point offset described as LED *voltage* duty vs pin 12; `driver-stage.md` remains the older bench note (superseded by this PCB); board is 84.00 × 42.00 mm (outline line width excluded). |

### Rev 3 — gate driver added (2026-12-25)

Direct 3.3 V GPIO drive of Q1 was left in rev 2 as a measured-load trade-off. John asked to plan
for a gate driver right away, so U2 **FAN3111E** (SOT-23-5) was added instead of waiting for
scope results: VDD on +5V_BUCK (C10 1 µF + C11 100 nF), XREF on +3V3 (C12 100 nF), IN+ from
GPIO4 via R1 33 Ω, OUT → GATE → Q1 gate, R2 10 kΩ gate pull-down retained, TP4 moved to
(43.5,40.2). GATE is hand-routed 0.4 mm (branch to R2.1 0.3 mm); GND vias + stubs at U2.2,
C10.2, C11.2, C12.2; low-current signals re-routed with FreeRouting 2.5.0; +3V3 branch and
+5V_BUCK feed completed/merged; DRC 0 errors / 0 unconnected / 0 parity, ERC 0/0. Gate drive
now has ~5 V Vgs, 1.4 A peak and ns-scale edges vs ~0.7 V threshold margin before; R4/C9
snubber remains DNP.

### Rev 4 — Q1 swapped to IRLZ44N (2026-12-25)

John pointed out he already has IRLZ44N MOSFETs in his inventory (ALLECIN 10-pack, Amazon.se
Nov 2025). It is a better fit than the AOD4184A: 55 V vs 40 V rating, logic-level Vgs(th)
1–2 V, Rds(on) ≤25 mΩ at Vgs 5 V (35 mΩ at 4 V), 47 A, Qg 48 nC, Ciss 1700 pF, TO-220. The
FAN3111E drives it fully at 5 V (1.2 mA average gate current at 25 kHz; ~35 ns charge time at
1.4 A peak), conduction at 0.665 A is ~11 mW and switching ~7 mW, so no heatsink is needed.
TO-220-3_Vertical footprint replaces the TO-252 DPAK at the same slot (56.6,34.5), courtyard
53.85–64.43 × 31.06–36.04 mm; the old Q1 GND stub/via was removed, Q1.3 GND now connects
directly through the In1.Cu plane, and LED_N/GATE were hand re-routed (1.0 mm and 0.4 mm) as
detailed above. Schematic value/footprint updated; ERC 0/0, DRC 0 errors / 0 unconnected /
0 parity / 7 TestPoint lib warnings. Fab regenerated (79 PTH holes incl 3 × 1.1 mm Q1 pins;
BOM/pos/schematic PDF/PNG updated). Mechanical note: Q1 stands ~18–20 mm above the board and its
tab is the drain (LED_N potential) — do not ground a heatsink.

### Rev 5 — Opus 5.6 review of rev 4 and fixes applied (2026-12-25)

Opus 5.6 reviewed the rev-4 schematic, netlist, board, renders, fab and prior review responses.
Verdict: not order-ready. Disposition:

- **J6 under the module (must-fix)** — confirmed: vertical 2-pin header at (60,4.5) under the
  SuperMini USB end. Moved outside the module footprint to (72.5,2.6) top-right; +5V_MOD and
  +5V_MODULE re-routed; “J6: REMOVE FOR USB” note moved beside it.
- **Bench checks still open (must-fix before ordering)** — LED− isolation, actual SuperMini pin
  order/row spacing/USB end, KF301 fit. Still user bench tasks; corrected check sequence (J6
  open: TP1/TP7 and U2 VDD = 5 V, TP4 = 0 V; J6 fitted: XREF 3.3 V, TP2, TP3).
- **Antenna keep-out only blocked pours** — split into a track/via-blocking main area
  (x50.5–65.8) and a pour-only strip (x65.8–69.0) for J3.7/J3.8 escapes; GPIO1/GPIO0/GPIO4
  rerouted out of it.
- **Q1 close to the antenna** — moved 2.1 mm down (origin 56.6,36.6), increasing body-to-keep-out
  clearance from 4.1 to 6.2 mm; a full move to the R4/C9 row was not possible without moving the
  snubber. Wi-Fi range check remains on the bench list.
- **U2 decoupling** — C10/C11 values swapped so the 100 nF is the closer cap; the 0.15 mm
  +5V_BUCK feed and its tap at the feedback via were left unchanged after checking the current
  (~1.2 mA average, ~0.1 mV drop on the shared 0.25 mm FB trace vs the LM2596 4 % FB tolerance).
- **No gate series resistor / GATE_IN pulldown** — added R6 4.7 Ω between U2.5 and Q1 gate and
  R5 10 kΩ from GATE_IN to GND.
- **Reviewer claim S2 (USB-only 3.3 V on XREF/IN+ with VDD off)** — rejected after checking the
  FAN3111E datasheet: absolute maximum is XREF ≤ 5.5 V and IN+ ≤ VXREF + 0.3 V (not
  VDD-referenced); 3.3 V on both with VDD = 0 is within ratings and output stays low.
- **Docs/minor** — bench check 3 sequence corrected, XREF VIH worst case 1.98 V, Q1 height
  ≥22 mm, TP2 silk now +5V_MODULE, R4/C9 DNP flags set in schematic too, C3 MPN note corrected,
  copper weight documented, `driver-stage.md` marked superseded, title block filled, TP6 moved
  near Q1/R4 (old long B.Cu stub removed). D6 symbol nit left as a cosmetic item.

### Rev 5 addendum — +5V_BUCK trace-width review (2026-12-27)

Opus 5.6 reviewed the +5V_BUCK net after John asked why the rail is thick in places and thin in
others (`review-5v-buck-2026-12-27.md`). Verdict: works as-is — widths follow branch current
(0.80 mm trunk 2.0 A ampacity vs 0.53 A peak; 0.50 mm C4/TP7; 0.25 mm FB+U2 chain at 2 mA;
0.15 mm U2 VDD feed at 2 mA, C10/C11 local reservoir). Correction recorded: the LM2596S-5 FB
pin regulates at 5.0 V and draws the internal divider current (~0.5 mA, not nA).

- **Applied should-fix:** C10/C11 → U2.1 widened **0.15 → 0.40 mm** F.Cu (the gate-pulse
  decoupling loop, ~21 mΩ/4–5 nH at 0.15 mm): new route (45.862,32.55) → (43.85,32.55) →
  (43.85,34.39) → (45.962,36.5); the 0.15 mm feed now ends at (43.85,32.9248) joining that
  vertical; C10.1–C11.1 widened to 0.40 mm. DRC re-run: 0 errors, 0 unconnected, 0 parity,
  6 lib_footprint_mismatch warnings (unchanged); fab regenerated.
- **Not changed (nits):** 2 µm +5V_MOD stub inside C5's pad; a separate U2 feed from C3 (FB
  shared-path error is <0.1 mV); 0.25 mm FB route.

### Rev 6 — ESP32-C3 SuperMini OLED socket re-target (2026-12-27, incl. Opus 5.6 review fixes)

John confirmed the module he will fit is the **0.42" OLED SuperMini** (photos + calipers:
24.9 × 20.5 mm, rows 17.78 mm, pin-1 2.2 mm from the USB PCB edge, ceramic antenna between the
BOOT/RST buttons at the far end). Opus 5.6 reviewed the routed board the same day
(`review-6-2026-12-27.md`); its must-fix and should-fix findings were applied in the same pass
(listed at the end of this section).

- **Socket move:** J3 → (68.51, 3.2), J4 → (50.73, 3.2) (rows 17.78 mm apart, centre x 59.62
  unchanged so the enclosure USB slot stays valid); module outline x 49.37–69.87, y 1.0–26.0.
- **Pin remap (schematic `45468ab` + board):** J4.1 +5V_MODULE, J4.2 GND, J4.3 +3V3,
  J4.7 GPIO1, J4.8 GPIO0; J3.1 GPIO10, J3.7 GPIO4, J3.8 GPIO3; J4.4–6 and J3.2–6 no-connect
  (`unconnected-(…)` nets match the schematic netlist). **J5.2 ↔ J5.3 swapped** (J5.2 = GPIO1,
  J5.3 = GPIO0; silkscreen legend `J5: 3V3 1 0 3 10 G` at x 39) so the two left-socket
  diagonals don't cross.
- **Moved parts:** C5 → (47.7, 2.5); D3 → (44.0, 12.0) (pads 46.5,12.0 +5V_MOD / 41.5,12.0
  +5V_BUCK); R3 → (71.5, 15.0); D4 → (71.5, 19.5); C8 → (54.0, 3.6) with value 10 µF 25 V
  (was 100 nF at (64.0, 7.8)). GND returns moved with them: C5.2 → via (46.35, 1.2);
  D4.1 → via (72.9, 20.52); C8.2 → via (55.2, 2.56).
- **Antenna keep-out** for the new module end: `ANTENNA_KEEPOUT` x 52.5–66.0, y 21.6–27.5
  (tracks, vias, pours blocked); `ANTENNA_KEEPOUT_POUR` x 49.37–69.87, y 21.6–27.5 (pours
  only) so pins can still escape along both edge strips. The y 27.5 edge pulls both planes
  ~1.9 mm back from the ceramic antenna's far end.
- **Re-routed copper** (all rev-5 copper of the affected nets deleted first; low-current nets
  placed with a small 0.1 mm grid router and then hand-cleaned/DRC-checked):
  - **+3V3** — kept the bottom U2.4/C12.1/J5.1 cluster (via 48.22,33.63 → B.Cu y 34.5 → via
    32,34.5 → F.Cu → J5.1); B.Cu from the cluster up x 48.7 to J4.3 (THT), B.Cu y 8.3 east
    to TP3 (72.2,8.5), straight down x 72.2 to via (72.2,13.0), F.Cu stub to R3.1 (71.5,14).
    0.3 mm, 3 vias.
  - **+5V_MOD** — C5.1 (47.7,3.54) → F.Cu to D3.1 (46.5,12.0); C5.1 → via (47.7,4.6) → B.Cu
    x 47.7 down to y 1.2 → B.Cu y 1.2 along the top edge (under the module USB end) to
    (70.0,1.2) → (72.5,2.6) J6.1. 0.4 mm, 1 via.
  - **+5V_MODULE** — TP2 → F.Cu diagonal to J4.1 (0.3 mm); C8.1 stub 0.4 mm to that diagonal
    at (54.0,6.5); J6.2 (72.5,5.14) → F.Cu (70.6,7.0) → pad gap y 7.0 across the J3 column
    → (65.4,8.8) → (63.5,10.5) → TP2 (61.5,11.5). 0.3–0.4 mm.
  - **GPIO0 / GPIO1** — F.Cu diagonals J4.8 (50.73,20.98) → J5.3 (35.08,30.5) and J4.7
    (50.73,18.44) → J5.2 (32.54,30.5), 0.15 mm.
  - **GPIO3** — F.Cu from J3.8 (68.51,20.98) along y 21.0 (above the keep-out) to x 52.1,
    around the keep-out corner (52.1,21.0) → (52.0,21.5) → (51.1,22.2) → (45.9,22.2), then
    diagonal to J5.4 (37.62,30.5). 0.15 mm.
  - **GPIO4** — F.Cu from J3.7 (68.51,18.44) → (68.5,19.2) → (69.6,20.3) → strip x 69.7 down
    to y 24.7 → (66.5,27.9) → y 27.9 west to (52.3,27.9) → (51.4,28.8) → R1.1 (50.5,30).
    0.15 mm — runs below the extended keep-out, clear of C7, D2 and the +24V via (58.9,29.0).
  - **GPIO10** — F.Cu from J3.1 (68.51,3.2) → (67.5,4.3) → (67.3,5.7) → (65.2,7.8) →
    (62.8,7.8) → (62.8,8.5) → via (61.1,10.2); B.Cu (60.4,10.9) → (60.4,12.7) → (52.0,21.1)
    → (52.0,21.5) → (51.3,22.2) → (50.2,22.2) → via (49.5,22.9); F.Cu (47.8,22.9) → J5.5
    (40.16,30.5). 0.15 mm, 2 vias.
  - **+5V_BUCK** — D3.2 moved: 0.8 mm F.Cu (40.6,6.5) → (41.5,7.4) → (41.5,12.0) with a
    0.5 mm tap (41.5,7.4) → (42,5.4) keeping the C4/TP7 chain. **LED_A** one 0.3 mm link
    (71.5,16) → (71.5,18.475).
  - 0.15 mm (signals), 0.3–0.4 mm (+3V3 / module 5 V), 0.8 mm (buck input). 40 vias (0.6/0.3),
    188 segments total.
- **Opus 5.6 review (`review-6-2026-12-27.md`) — findings applied:**
  - *must-fix*: "5V" silkscreen label was still at (75.5,7.5) by J6/J3 — moved to (50.73,1.05)
    above J4.1 (5V is now J4.1); README bench step warns that a 180°-reversed module would put
    GPIO3 on +5V, GPIO4 on GND and GPIO5 on +3V3.
  - *should-fix*: antenna keep-out extended y 26.0 → 27.5 and GPIO4's horizontal run moved
    from y 26.5 to y 27.9 (see above); C8 moved beside J4.1 and changed to 10 µF; "J6: REMOVE
    FOR USB" split into two lines at (78.5,9.5)/(78.5,10.8) clear of the module body; title
    blocks rev "6", date 2026-12-27, "REV 6" silk at (14,40.6); README corrections.
  - *nits applied*: C5.2 GND via → (46.35,1.2) and +5V_MOD B.Cu straightened (no hump);
    GPIO3/GPIO10/+3V3 micro-jogs and corner staircases cleaned; D4 ref → (71.5,23.3); J5 legend
    shifted off via (32,34.5); second +24V via (28.55,26.0) on the D5 feed; C3/C4 ref spacing
    and module corner ticks left as-is; LED− isolation bench measurement still open.
- **Checks:** ERC 0 violations; DRC 0 errors, 0 unconnected, 0 schematic parity, 6
  `lib_footprint_mismatch` warnings (baseline); planes refilled (GND 2854.7 mm²,
  +24V 2837.5 mm²); fab, BOM, pos, drill report, schematic PDF regenerated (84 PTH incl.
  40 × 0.3 mm vias; 4 NPTH).
- **Enclosure:** rev-6 re-check done 2026-12-27 (D4 sight hole moved 70.8 → 71.5; USB slot,
  J1/J2 windows and J6 window unchanged). Bench checks below still apply.

## BOM (hand-solder build; MPNs where chosen)

| Ref | Value | MPN | Footprint | Notes |
|---|---|---|---|---|
| U1 | LM2596S-5 | LM2596S-5 (e.g. Texas Instruments / HTC) | Package_TO_SOT_SMD:TO-263-5_TabPin3 | 5 V 3 A buck, 40 V max input; tab = pin 3 GND |
| U2 | FAN3111E | **FAN3111ESX** (onsemi; Fairchild legacy) | Package_TO_SOT_SMD:SOT-23-5 | 1 A low-side gate driver, 4.5–18 V VDD, XREF-referenced 3.3 V input, 1.4 A peak, internal 100 k pulldowns |
| L1 | 68 µH | **Sunltech SLH0704S680MTT** (LCSC C216200) | Inductor_SMD:L_7.3x7.3_H4.5 | 7.3×7.3×4.5 mm, DCR 0.315 Ω, IDC 0.90 A; startup current-limit peak 4.0–7.0 A (bench check) |
| D1, D2, D3, D5 | SS34 | SS34 (e.g. MDD/onsemi SS34 SMA) | Diode_SMD:D_SMA_Handsoldering | 40 V 3 A Schottky, SMA (DO-214AC) |
| D6 | SMBJ26A | HXY SMBJ26A (LCSC C7466436) | Diode_SMD:D_SMB_Handsoldering | 600 W TVS, 26 V standoff; unidirectional symbol (`Device:D_Zener`), pad 1 = cathode to +24 V |
| Q1 | IRLZ44N | **IRLZ44NPBF** (Infineon; 10-pc ALLECIN pack from John's inventory) | Package_TO_SOT_THT:TO-220-3_Vertical | 55 V 47 A logic-level N-MOSFET, Vgs(th) 1–2 V, Rds(on) ≤25 mΩ @5 V, Qg 48 nC; pin 1 G, 2 D (tab), 3 S |
| F1 | Bel C1T 3 A | **Bel Fuse 0685T3000-01** (LCSC C5456894) | Fuse:Fuse_1206_3216Metric_Pad1.42x1.75mm_HandSolder | 3 A, 63 V slow-blow, 1206, nominal melting I²t 1.64 A²s; changed 2026-12-28 for hot-plug safety |
| C1 | 100 µF 50 V | TOPAZ ELR1H101K081200Y (LCSC C54350333) | Capacitor_THT:CP_Radial_D8.0mm_P3.50mm | low-ESR (240 mΩ, 560 mA@100 kHz), 50 V per Pinscope 1.5×24 V note |
| C2 | 100 nF 50 V | generic X7R 0805 | C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | at U1 VIN |
| C3 | 220 µF 16 V | low-ESR radial, **8 mm dia / 3.5 mm pitch** (match the footprint; EEU-FR1A221 is 6.3 mm / 2.5 mm and does not fit) | CP_Radial_D8.0mm_P3.50mm | low-ESR (LM2596 needs ESR) |
| C4 | 100 nF 50 V | generic X7R 0805 | 0805 hand-solder | buck output |
| C5 | 10 µF 25 V | generic X7R/X5R 0805 | 0805 hand-solder | +5V_MOD before jumper |
| C6 | 470 µF 50 V | TOPAZ ELJ1H471M101600Y (LCSC C55265418) | CP_Radial_D10.0mm_P5.00mm | low-ESR 78 mΩ, 1.5 A@100 kHz, D10×16; bulk +24V/GND |
| C7 | 1 µF 50 V | generic X7R 0805 | 0805 hand-solder | LED stage |
| C8 | 10 µF 25 V | generic X7R/X5R 0805 | 0805 hand-solder | 5 V module pin decoupling, beside J4.1 (moved rev 6) |
| C10 | 100 nF 50 V | generic X7R 0805 | 0805 hand-solder | U2 VDD high-frequency decoupling, closest to U2.1/U2.2 (swapped rev 5) |
| C11 | 1 µF 25 V | generic X7R/X5R 0805 | 0805 hand-solder | U2 VDD bulk decoupling (swapped rev 5) |
| C12 | 100 nF 50 V | generic X7R 0805 | 0805 hand-solder | U2 XREF decoupling |
| C9 | 1 nF 100 V (DNP) | do not fit | 0805 hand-solder | snubber |
| R1 | 33 Ω | 0805 1% | R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | GPIO4 → U2 IN+ series input resistor |
| R2 | 10 kΩ | 0805 | 0805 | Q1 gate pull-down (off when driver unpowered) |
| R5 | 10 kΩ | 0805 | 0805 hand-solder | GATE_IN pull-down to GND (added rev 5) |
| R6 | 4.7 Ω | 0805 1% | 0805 hand-solder | U2.5 → Q1 gate series resistor (added rev 5; 4.7–10 Ω range) |
| R3 | 1 kΩ | 0805 | 0805 | power LED |
| R4 | 10 Ω (DNP) | do not fit | 0805 | snubber |
| D4 | green | 0805 LED | LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder | 3V3 power LED |
| J1, J2 | KF301-2P | MaiXu MX126-5.0-02P (or owned KF301, verify 5.0/5.08 pitch) | TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm | 24 V in, LED out |
| J3, J4 | 1×8 socket | 2.54 mm female header 1×8 | Connector_PinSocket_2.54mm:PinSocket_1x08_P2.54mm_Vertical | SuperMini socket rows |
| J5 | 1×6 header | 2.54 mm male header 1×6 | PinHeader_1x06_P2.54mm_Vertical | expansion |
| J6 | 1×2 header | 2.54 mm male header 1×2 + jumper | PinHeader_1x02_P2.54mm_Vertical | 5 V jumper (fit for 24 V use) |
| TP1–TP7 | test points | TestPoint_THTPad_D1.5mm_Drill0.7mm | TestPoint:TestPoint_THTPad_D1.5mm_Drill0.7mm | 1.5 mm THT pads |

Note: project-local `sym-lib-table` / `fp-lib-table` carry absolute paths into burken's
extracted KiCad bundle (`/home/fstp/opt/kicad-10.0.3/share/kicad/...`).

## Fab outputs (`fab/`, rev 6)

- `gerbers/` + `plantlight_controller-gerbers.zip` — **4-layer** Gerbers (F.Cu, **In1.Cu,
  In2.Cu**, B.Cu, masks, silks, Edge.Cuts), PTH (84 holes: 40 × 0.3 mm vias, 7 × 0.7 mm test
  points, 4 × 0.8 mm C1/C3, 26 × 1.0 mm sockets/headers/C6, 3 × 1.1 mm Q1 TO-220, 4 × 1.3 mm
  terminals) and NPTH (4 × 3.2 mm) Excellon drills, `.gbrjob` — upload the zip to JLCPCB.
- `plantlight_controller-bom.csv`, `plantlight_controller-pos.csv` (DNP excluded),
  `drill-report.txt`, `plantlight_controller-schematic.pdf`, all regenerated for rev 6
  (pos carries Q1 as TO-220 IRLZ44N plus R5/R6; BOM updated, TP6 included in BOM).
- JLCPCB order: **4 layers**, 84 × 42 mm, 1.6 mm, HASL, **1 oz (35 µm) copper on all four
  layers** per the generated `.gbrjob`; min trace 0.15 mm, min via 0.3 mm drill / 0.6 mm pad.
  4-layer fabrication; hand-solder build (0805 + TO-220/TO-263 + THT). SMT assembly not set up.

## Bench checks before powering

1. **LED− isolation:** with the stock box out and panel unplugged, measure LED− to 24 V− and to
   chassis. Near 0 Ω rules out low-side chopping — use the carrier variant (drive the stock
   pin-12 node) instead.
2. Check the OLED SuperMini fits the rev-6 socket: pin order printed on the board, 17.78 mm
   row spacing, pin-1 2.2 mm from the USB PCB edge, USB end toward the top edge (silk "USB",
   "5V" above J4.1); check KF301 blocks fit the 5.0 mm footprint. **Never insert the module
   rotated 180°** — a reversed module would put GPIO3 on +5V (J4.1), GPIO4 on GND and GPIO5
   on +3V3.
3. First power-up on the bench supply with current limit, **J6 open**: check TP1 = 24 V, TP7 =
   5 V (+5V_BUCK), U2 VDD (pin 1) ≈ 5 V and TP4 (GATE) ≈ 0 V. With J6 open the module is
   unpowered, so +3V3 and XREF are 0 V — that is expected. Power off, fit J6, then check TP2 =
   5 V, TP3 = 3V3 and U2 XREF (pin 4) ≈ 3.3 V; then attach the LED panel and scope Q1 drain
   (TP6/LED_N) and gate (TP4 should be a 0–~5 V square wave with sub-0.2 µs edges). Check Q1
   pinout/insertion (TO-220: 1 G, 2 D, 3 S; tab = drain) and headroom for the vertical body
   (≥22 mm). Also check Wi-Fi range with the panel wired (Q1 courtyard sits 5.65 mm from the
   antenna keep-out edge).
4. Remove J6 before any USB connection to the C3; never feed the 5 V pin from USB and 24 V at
   once.
5. Do not fit R4/C9 unless drain ringing requires it (then choose values that keep Vds < 32 V).

## Open items

- Bench-check items above; ESPHome still needs a max-on timeout, and `zero_means_zero: true`
  if `min_power` is used; recalibrate the five brightness levels (stock LED *voltage* duty
  tracked current ~3.7 points above pin-12 duty).
- Enclosure (`enclosure/`) is the rev-6 PCB case (`enclosure.py` + `PlantLight_PCB_Enclosure.FCStd`): 104 × 52 × 39 mm, board on 4 M3 bosses, J1/J2 wall windows centred on the terminal courtyards, USB-C slot in the top wall, zip-tie floor slots, lid vents + J6 window + LED hole + 13 × 10 mm OLED viewing window. Rev 6 re-check done 2026-12-27 (D4 sight hole moved 70.8 → 71.5); second Opus 5.6 review (`enclosure/review-oled-2026-12-27.md`) fixed the mirrored handedness (exported X = 94 − x_board; USB slot x 34.38, J1 right / J2 left), enlarged the OLED window from 10 × 6 to 13 × 10 at board (59.62, 15.3), corrected the lid print orientation and notched the lip corners; final Opus 5.6 pass (`enclosure/review-final-2026-12-27.md`) added the Ø3 BOOT/RST poke holes (board 53.5/24.1, 66.0/24.1) with engraved 0.6 mm "B"/"R" labels. Before printing still measure `socket_h`, the module's actual glass position and the button centres; see `enclosure/README.md`.
- Optional refinements: R6 4.7 Ω is fitted; if the drain rings, fit R4/C9 (to keep Vds < 32 V)
  or increase R6 to 10 Ω; ≥2 A Isat 68 µH inductor if the buck load grows beyond the ESP32
  (needs a 10–12 mm footprint re-layout); change D6 to a unidirectional TVS symbol;
  `driver-stage.md` is superseded by this PCB. Done 2026-12-27: C10/C11 → U2.1 decoupling
  loop widened from 0.15 mm to 0.40 mm (Opus 5.6 review in `review-5v-buck-2026-12-27.md`).
- PCB rev 4 (4-layer, FAN3111E driver, IRLZ44N TO-220) is preserved in git history; rev 3
  (FAN3111E + AOD4184A DPAK), rev 2 at `66cd8d4`; rev 1 (2-layer) at `ca89a3c`. Fab outputs
  were regenerated for rev 6 (2026-12-27).

## Regenerate

```sh
K=~/opt/kicad-root/bin/kicad-cli
$K sch erc --format json -o /tmp/erc.json plantlight_controller.kicad_sch
$K pcb drc --format json -o /tmp/drc.json plantlight_controller.kicad_pcb
$K pcb export gerbers -o fab/gerbers --layers "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts" --subtract-soldermask --check-zones plantlight_controller.kicad_pcb
$K pcb export drill -o fab/gerbers --excellon-separate-th --generate-report --report-path fab/drill-report.txt plantlight_controller.kicad_pcb
$K pcb export pos -o fab/plantlight_controller-pos.csv --format csv --units mm --side both --exclude-dnp plantlight_controller.kicad_pcb
$K pcb render --side top --width 1800 --height 1000 --quality high --floor -o /tmp/board_top.png plantlight_controller.kicad_pcb
```

Schematic render: `schematic.png` (KiCad 10.0.3, 2400 px).
