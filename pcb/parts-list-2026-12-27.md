# LCSC part picks — plant-light controller rev 6 (cheapest that work, 2026-12-27)

Selected from the JLCPCB Tools parts database (2026-12-21 snapshot, 842,112 parts) and
reviewed by Opus 5.6 (`review-parts-2026-12-27.md`): verdict "order the set as picked, no
mandatory part changes", with the bench checks and caveats below.

Prices are LCSC unit price at qty 5 (USD); stock from the same snapshot. Basic parts avoid
JLCPCB's feeder loading fee (~US$3 per unique Extended part) if JLC assembles. The board is
a hand-solder build, so per-unit price is what matters here — the cheapest-Extended swaps
below save ~$0.08/board if ordering loose parts.

| Refs | Value | LCSC | Part | Package | Lib | $/pc | Stock | Note |
|---|---|---|---|---|---|---|---|---|
| R1 | 33Ω 0805 1% | C17634 | UNI-ROYAL(Uniroyal Elec) 0805W8F330JT5E | 0805 | Basic | 0.005 | 786519 | UNI-ROYAL ±1% 125mW |
| R2,R5 | 10kΩ 0805 1% | C17414 | UNI-ROYAL(Uniroyal Elec) 0805W8F1002T5E | 0805 | Basic | 0.003 | 36653926 | UNI-ROYAL ±1% 125mW |
| R3 | 1kΩ 0805 1% | C17513 | UNI-ROYAL(Uniroyal Elec) 0805W8F1001T5E | 0805 | Basic | 0.003 | 32707779 | UNI-ROYAL ±1% 125mW |
| R6 | 4.7Ω 0805 1% | C17675 | UNI-ROYAL(Uniroyal Elec) 0805W8F470KT5E | 0805 | Basic | 0.005 | 264311 | UNI-ROYAL ±1% 125mW |
| C2,C4,C10,C12 | 100nF 50V X7R 0805 | C49678 | YAGEO CC0805KRX7R9BB104 | 0805 | Basic | 0.017 | 13475045 | YAGEO X7R ±10% |
| C5,C8 | 10µF 25V X5R 0805 | C15850 | Samsung Electro-Mechanics CL21A106KAYNNNE | 0805 | Basic | 0.022 | 8260745 | Samsung X5R ±10% |
| C7,C11 | 1µF 50V X7R 0805 | C28323 | Samsung Electro-Mechanics CL21B105KBFNNNE | 0805 | Basic | 0.021 | 3797908 | Samsung X7R ±10% (50V covers C7 & C11) |
| C1 | 100µF 50V D8 P3.5 | C54350333 | Guangdong TOPAZ ELEC ELR1H101K081200Y | Plugin,D8xL12mm | Extended | 0.029 | 511 | 50 V (Pinscope review 2026-12-28); 240mΩ@100kHz, 560mA@100kHz, ±10% |
| C3 | 220µF 16V D8 P3.5 | C705354 | CX(Dongguan Chengxing Elec) KM227M016F12T35VH2FP0 | Plugin,D8xL12mm | Extended | 0.028 | 478 | 16V, 285mA@120Hz (8×12), 2000h@105°C (ESR not in DB; tan δ 0.18 → sweep/bench check) |
| C6 | 470µF 50V D10 P5.0 | C55265418 | Guangdong TOPAZ ELEC ELJ1H471M101600Y | Plugin,D10xL16mm | Extended | 0.066 | 1482 | 50 V (Pinscope review 2026-12-28); 78mΩ@100kHz, 1.5A@100kHz, 7000h@105°C, D10×16 |
| D1,D2,D3,D5 | SS34 SMA | C51883209 | KTP SS34(KTP) | SMA | Extended | 0.020 | 42007 | 3A 40V SMA, Vf 0.55 V max @3 A (KTP datasheet), 80A surge |
| D4 | green LED 0805 | C7496832 | TUOZHAN F.0805.00004/P2-0805G2TS2-08T-002 | 0805 | Extended | 0.006 | 288374 | 2.4–2.8V, 5mA, 350mcd, 518–524nm |
| D6 | SMBJ26A SMB | C7466436 | HXY MOSFET SMBJ26A | SMB(DO-214AA) | Extended | 0.029 | 1051 | 26V, 600W uni, 14.3A |
| F1 | 3A slow-blow 1206 | C5456894 | Bel Fuse 0685T3000-01 | 1206 | Extended | 0.443 | 4558 | Bel C1T 3 A slow-blow 63 V, nominal melting I²t 1.64 A²s, cold R 0.050 Ω (changed 2026-12-28 for hot-plug safety) |
| L1 | 68µH 7.3×7.3×4.5 | C216200 | Sunltech Tech SLH0704S680MTT | SMD,7.3x7.3mm | Extended | 0.138 | 11529 | 68µH ±20%, 315mΩ, IDC 0.90A, shielded |
| U1 | LM2596S-5.0 TO-263-5 | C194349 | HGSEMI LM2596S-5.0/TR | TO-263-5 | Extended | 0.534 | 41661 | HGSEMI 150kHz 3A 5V, VIN 5–40V |
| U2 | FAN3111E SOT-23-5 | C719836 | onsemi FAN3111ESX | SOT-23-5 | Extended | 0.619 | 2083 | onsemi, XREF pin 4, 1.4A peak |

Per board: **$1.80** in parts (passives ≈ $0.20, active/power/THT ≈ $1.60). C1/C6 changed to 50 V on
2026-12-28 after the Pinscope review; the board `LCSC` fields were updated to C54350333 / C55265418.

These LCSC numbers are written into the board as a hidden `LCSC` field on the 26 fitted
footprints (2026-12-28) — JLCPCB Tools reads them for the BOM; owned connectors/Q1, TP pads and
DNP R4/C9 are left unassigned.

**Owned, not ordered:** Q1 IRLZ44N (TO-220), J1/J2 KF301-2P terminals, J3/J4 1×8 female
sockets, J5 1×6 + J6 1×2 male headers, TP1–TP7 bare pads. **DNP, do not fit:** R4 10 Ω,
C9 1 nF — leave them off the BOM if uploading for assembly.
**Still to source:** J6 2.54 mm jumper shunt (not in the JLCPCB library; shopping list had
"buy 2").

## Cheapest hand-solder swaps (Extended passives; ~$0.08/board less)

| Refs | Instead of | Use | $/pc | Note |
|---|---|---|---|---|
| C2,C4,C10,C12 | C49678 $0.017 | FOJAN C5137467 (100nF 50V X7R 0805) | 0.004 | 5.9M stock; biggest saving |
| C5,C8 | C15850 $0.022 | CCTC C5448891 (10µF 25V X5R 0805) | 0.019 | 877k stock |
| C7,C11 | C28323 $0.021 | CCTC C879294 (1µF 50V X7R 0805) | 0.014 | 172k stock |
| R1/R6 | C17634/C17675 | FOJAN C2907258 (33Ω) / C2933459 (4.7Ω) | 0.003 | ±1% |
| R2,R5 | C17414 | FOJAN C2907219 (10kΩ) | 0.002 | ±1% |
| R3 | C17513 | FOJAN C2907232 (1kΩ) | 0.002 | ±1% |

## Review notes / caveats (Opus 5.6; verified where possible)

- **U1 pin map:** board verified with pcbnew: pin1 = +24V (VIN), pin2 = BUCK_SW, pin3 = GND
  (tab), pin4 = FB = +5V_BUCK, pin5 = ON/OFF = GND — standard LM2596 pinout. Keep HGSEMI;
  XBLW C41361398 ($0.33) is the cheapest plausible alternative but thinner documentation;
  reject GREENMICRO C51820297 (DB says 52 kHz, LM2576-like; peak inductor current too high).
- **F1 inrush (updated 2026-12-28):** SPICE (inrush_fuse.cir) gives I²t 0.647 A²s at
  Rsrc 0.1 Ω (worst case) and 0.355 A²s at 0.3 Ω. F1 is now **Bel Fuse 0685T3000-01
  (C1T 3 A slow-blow, 63 V, 1206, LCSC C5456894, nominal melting I²t 1.64 A²s)**. Worst
  inrush is 39% of nominal melting (inside the 50% repeat-pulse guideline); hot-plugging is
  safe at every swept source resistance. Prefer ≥0.3 Ω total source resistance for routine
  repeated hot-plugging; keep spare fuses. Steady-state 0.82 A worst-case is 27% of the 3 A
  rating. The previous Littelfuse 468 1.5 A (0.288 A²s) could open on a stiff source.
- **C3 (LM2596 output cap):** SPICE ripple current 62.9 mA RMS vs 285 mA (8×12 mm) rating,
  16 V fine, but the DB gives no ESR (tan δ 0.18 allows ~1.1 Ω at 120 Hz). ESR sweep
  0.056–1 Ω moves ripple 12.9–63.4 mV and the load-step dip 4.900–4.949 V. Fit the
  low-ESR Panasonic C178697 (56 mΩ) and bench-check TP7 at 0.1 A and 0.6 A. Guaranteed-spec option: Panasonic EEU-FR1E221 **C178697**
  (220 µF 25 V, D8×11.5, 56 mΩ@100 kHz, 950 mA, 6000 h@105 °C, $0.253, 496 stock) — 9× the
  price but only +$0.23/board.
- **L1 (updated after SPICE):** steady 0.5 A load peak is 0.718 A vs IDC 0.90 A, but the
  LM2596 has no soft-start and its current limit (3.6/4.8/6.9 A) drives a **4.03–6.99 A
  startup peak** (5.085 A typ) for ~0.25 ms — 4.5–7.8× the 0.90 A IDC. Bench-capture L1
  current/SW at first power-up and check L1 temperature; a higher-Isat 68 µH part needs a
  larger footprint than 7.3 mm. Footprint: pads 2.2×1.5 mm at 4.9 mm gap vs Sunltech
  recommended land (~2.0–2.2 wide, ~5.4 mm gap) — pads overlap the leads, hand-solder OK.
- **U2 FAN3111E:** do not substitute. UMW C20623208 ($0.17) datasheet shows pin 4 = IN− (the
  FAN3111C dual-input pinning) — with pin 4 on +3V3 the output would stay low; JSMSEMI
  C20606851 has unverified pin 4 and 5 V minimum supply. onsemi C719836 is the part.
- **SS34 / D6 / D4:** KTP SS34 fine (fallback Wild Goose C20622488 +$0.002); D6 42.1 V clamp
  at 14.3 A (HGSEMI LM2596 absolute max is 40 V, not TI 45 V; keep rail well below 40 V); D4 ~50 mcd at 0.5–0.9 mA visible
  indoors; check cathode band / pad 1 orientation on D4 and D6.
- **Availability:** LCSC sells C49304899, C55265425 and C51883209 loose (product pages exist);
  C49304899 stock is only 324 — order spares.
- **BOM hygiene:** exclude DNP R4/C9 from an uploaded BOM; confirm KF301 terminals are 5.0 mm
  pitch (not 5.08).

## Bench checks after assembly

1. Before fitting J6: TP7 = 4.8–5.2 V on a current-limited supply.
2. Scope U1 pin 2: ~150 kHz — reject the part if near 52 kHz.
3. C3: TP7 ripple at 0.1 A and 0.6 A — replace if > ~150 mV p-p or oscillating.
4. L1: capture startup current on first power-up (expect current-limit pulses up to 4–7 A, ~0.25 ms) and check temperature; then 0.6 A for 30 min.
5. F1 (Bel C1T 3 A): full brightness 1 h, then repeated hot-plugs at the chosen source resistance; check fuse resistance stable.
6. D6/C6: +24V stays below 26 V with the real adapter unloaded.
