# Opus 5.6 review — LCSC part picks for plant-light controller rev 6 (2026-12-27)

Reviewer: Claude Opus 5.6 (read-only, 24 turns). Staged for review: `BRIEF.md`,
`picks_table.md`, `candidates.md`,
`circuit_facts.md`, `verified_notes.md`, `pcb_bom.csv`, `pcb_README.md`.

## Verdict (as returned)

**Order the set as picked, with no mandatory part changes.** Clear four points first:
1. U1 pin mapping: contradiction between staged files (my `circuit_facts.md` typo said
   U1.5=VIN / OUT pin4). **Resolved:** pcbnew pad net dump confirms the board is the standard
   LM2596 pinout (1 VIN +24V, 2 SW, 3 GND tab, 4 FB=+5V_BUCK, 5 ON/OFF=GND). Facts file fixed.
2. F1 inrush: 570 µF hot-plug into 24 V gives I²t ≈ 0.164/R; 0.288 A²s at ~0.57 Ω loop —
   borderline. Keep 1.5 A slow-blow; always switch at the mains side; buy spare fuses.
3. C3 ESR not specified in the DB → bench check TP7 ripple (0.1 A and 0.6 A; replace if
   > ~150 mV p-p). Optional guaranteed part: Panasonic EEU-FR1E221 C178697 ($0.253).
4. Availability: C1/C6/KTP SS34 had jlcpcb.com links — **checked LCSC product pages exist**
   (C49304899, C55265425, C51883209), so they are orderable loose.

## Disposition

| Item | Verdict | Action |
|---|---|---|
| Resistors R1/R2/R3/R5/R6 (Basic UNI-ROYAL) | OK | keep |
| C2/C4/C10/C12 C49678 YAGEO Basic | OK | keep; optional hand-solder swap FOJAN C5137467 $0.004 |
| C5/C8 C15850 Samsung Basic | OK | keep; optional CCTC C5448891 $0.019 |
| C7/C11 C28323 Samsung 50V Basic | OK | keep (50 V for C11 25 V = improvement) |
| C1 C49304899 Econd | OK | keep (ripple ~0.25 A vs 640 mA; stock 324 → spares) |
| C3 C705354 CX 16V | OK, bench check | keep; optional Panasonic C178697 $0.253 if ESR certainty wanted |
| C6 C55265425 TOPAZ | OK | keep |
| D1/D2/D3/D5 C51883209 KTP SS34 | OK | keep; fallback Wild Goose C20622488 |
| D4 C7496832 TUOZHAN | OK | keep; check cathode/pad 1 |
| D6 C7466436 HXY SMBJ26A | OK | keep; clamp 42.1 V at 14.3 A fine; fit cathode to +24V |
| F1 C151143 Littelfuse 468 | OK | keep; mains-side switching + spares (see above) |
| L1 C216200 Sunltech | OK (thin margin) | keep: peak ~0.81–0.86 A at 0.6 A load vs 0.90 A IDC; worst case ~0.6 A load is unlikely (ESP32 ~0.35–0.4 A); reject 610/690 mA parts; SOREDE/Bourns only if you want margin |
| U1 C194349 HGSEMI | OK | keep; XBLW C41361398 $0.33 alternative; reject GREENMICRO (52 kHz) |
| U2 C719836 onsemi FAN3111ESX | OK, do not substitute | reject UMW C20623208 (pin4 = IN− on datasheet) and JSMSEMI C20606851 (pin4 unverified, 5 V min) |
| J6 jumper shunt | missing | add 2.54 mm jumper cap to the buy list |
| DNP R4/C9 | correct | exclude from BOM if uploading; KF301 verify 5.0 mm pitch |

## Math verified / checked here

- Per-board part cost $1.76 (passives $0.17, active/power $1.59); Basic→Extended passive
  swaps save ≈$0.08/board for hand-soldering.
- Reviewer's L1 calculation (0.41 A p-p ripple at 0.6 A load, peak ≈0.81 A, 0.86 A at −20 % L)
  accepted as worst case; the README's "<0.6 A peak" claim ignores ripple — noted for bench.
- Reviewer's F1 I²t checked: I²t = C·V²/(2R) = 0.164/R ✓.
- UMW vs onsemi FAN3111 pinning checked in the UMW datasheet text (pin 4 = IN).
- Littelfuse 468 = Slo-Blo (time-lag), 466 = fast-acting (Littelfuse pages); Sunltech SLH
  datasheet IDC 0.90 A / DCR 315 mΩ / 7.3×7.3×4.5 confirmed; LCSC availability checked.

## Raw review (as returned)

# Verdict: order the set as picked, with no mandatory part changes

Clear these four points first; the first two matter most:

1. **U1 pin mapping:** two staged files contradict each other.
2. **F1 inrush:** plugging in a live 24 V lead could blow the fuse.
3. **C3:** its ESR is not specified, so it needs a bench check.
4. **Availability:** three parts may not be sold on LCSC for hand-soldering.

I read all the staged files, including `pcb_bom.csv` and both JSON files. I couldn't open any vendor datasheet because downloads, web search and page fetch were all blocked by permissions. Figures come from your staged files, **[calc]** is my arithmetic, and **[mem]** is from memory, so check those before ordering.

## Resolve before ordering

**1. U1 pins.** `circuit_facts.md` says "U1.5=VIN" and "OUT pin4". The README layout implies 1 = VIN, 2 = SW, 3 = GND, 4 = FB, 5 = ON/OFF to GND, which is the standard LM2596 pinout [mem].
- The README is probably right and the facts file wrong, but that file claims pcbnew verification.
- Dump the U1 pad nets again. If the facts file is right, the board is wrong for every LM2596 listed.

**2. F1 inrush.** The JLC data lists 0.288 for the 046801.5NRHF, presumably its melting I²t in A²s.
- Charging C1 + C6 (570 µF) to 24 V gives I²t ≈ 0.164/R [calc]. That reaches 0.288 at about 0.57 Ω total loop resistance.
- I estimate the real loop at 0.3–0.5 Ω, or 0.33–0.55 A²s from a stiff source. The adapter's limited output capacitance reduces this, so it is borderline.
- **Always switch on at the mains side, never by plugging in a live 24 V lead**, and buy spare fuses.

**3. Availability.** C1, C6 and the KTP SS34 have only `jlcpcb.com/partdetail` links in the data. They may be JLC assembly stock only, which is my inference. Check that LCSC sells them loose.

## Line by line

| Ref | Verdict | Reason |
|---|---|---|
| R1, R2/R5, R3, R6 | **OK** | Dissipation is negligible, and 125 mW/150 V is ample. |
| C2, C4, C10, C12 (C49678) | **OK** | FOJAN C5137467 also works and saves $0.05 per board. |
| C5, C8 (C15850) | **OK** | 25 V X5R on 5 V leaves good margin after DC bias. |
| C7, C11 (C28323) | **OK** | 50 V in place of 25 V is an improvement. C7 loses maybe half its value at 24 V [mem], but C6 covers the bulk. |
| C1 (C49304899) | **OK** | Input ripple is about 0.25 A against 640 mA. Stock is only 324. |
| C3 (C705354) | **OK, bench check** | See below. |
| C6 (C55265425) | **OK** | PWM ripple is at most about 0.33 A [calc] against 1.386 A. "90 mΩ @100 Hz" is probably a mislabelled 100 kHz figure. |
| D1, D2, D3, D5 (C51883209) | **OK** | If unavailable, use Wild Goose C20622488 (+$0.002 each). |
| D4 (C7496832) | **OK** | Check the cathode mark; KiCad pad 1 is the cathode. |
| D6 (C7466436) | **OK** | Fit the cathode band to +24V. |
| F1 (C151143) | **OK, with point 2** | Correct time-lag type. |
| L1 (C216200) | **OK, thin margin** | See below. |
| U1 (C194349) | **OK, after point 1** | See below. |
| U2 (C719836) | **OK, do not substitute** | See below. |

## Your specific questions

**C1 vs Panasonic FR:** Adequate. The FR has lower ESR and longer life, but this load doesn't need it.

**C3:**
- Ripple current is about 0.12 A RMS [calc] against 315 mA, and 16 V instead of 10 V is fine.
- LM2596 instability is mainly a risk with *very low* ESR, which is unlikely here. The likelier problem is high ESR: at a guessed 0.35 Ω, ripple would be about 150 mV p-p.
- No staged alternative has a 100 kHz ESR figure, so none is demonstrably better.
- For more certainty, look for Panasonic EEU-FR1E221 (220 µF 25 V, 8 mm/3.5 mm [mem]). I have no LCSC number for it.

**L1:**
- The README's "peak inductor current < 0.6 A" is wrong because it ignores ripple. The same error affects its 40% margin claim for the Bourns.
- At 0.6 A load, ripple is about 0.41 A p-p and **peak is about 0.81 A**. With L at −20% it is about 0.86 A [calc], against a 0.90 A rating.
- This is acceptable because ESP32-C3 peaks are nearer 0.35–0.4 A [mem].
- Reject the 610 mA and 690 mA parts. SOREDE C53413460 (0.95 A) costs more for little gain.
- The body size matches. Compare the pads with the Sunltech land pattern, which I couldn't check.

**F1:**
- Total input current can reach about 0.82 A [calc], not the 0.3–0.6 A in `circuit_facts.md`. A 1.5 A fuse derated to 75% [mem] gives 1.13 A, so the rating is right.
- The JLC data does hint at fuse type: the fast-acting Littelfuse 466 shows 0.11, TA-I 0.098, and sailituo and TLC 0.17.
- **Lanson C182309** ($0.038) shows 0.47, higher than the Littelfuse. It is the only cheaper one worth pursuing, and only if its datasheet confirms time-lag.

**U1:**
- Keep HGSEMI. XBLW C41361398 is the cheapest plausible alternative, but $0.20 isn't worth the thinner documentation. TDSEMIC offers no advantage.
- Reject GREENMICRO C51820297. At 52 kHz, peak inductor current would be about 1.2 A [calc], above L1's rating.

**U2:**
- **Reject UMW C20623208.** If pin 4 is IN−, tying it to +3V3 holds the output low and the lamp never turns on.
- **Reject JSMSEMI C20606851.** Its pin 4 function is unverified, and its 5 V minimum supply leaves no margin on a nominal 5 V rail.

**D6:** The 42.1 V clamp applies at 14.3 A, and smaller surges clamp lower. LM2596 absolute maximum is 45 V on the TI part, with 40 V the operating limit [mem]; confirm this for HGSEMI. No cheaper option is better: YFW costs the same with no data.

**SS34:** Vf and surge are fine for D2 and D5. D5 dissipates roughly 0.4 W at full load.

**D4:** Expect about 0.5–0.9 mA and very roughly 50 mcd, which is visible indoors. No upgrade needed.

**Passives:** Basic status is irrelevant for hand-soldering. Only the 100 nF swap saves anything noticeable.

## Missing or wrong in the list

- **J6 shunt:** the 2.54 mm jumper cap isn't listed as owned or ordered.
- **Cost:** $1.76 per board adds up correctly, but LCSC minimum quantities and shipping will dominate a small order.
- **DNP:** R4 and C9 are correctly left out, but `pcb_bom.csv` still lists them, so exclude them if you upload it.
- **Terminals:** confirm your KF301 blocks are 5.0 mm pitch, not 5.08 mm.

## Bench checks

1. **Before fitting J6:** confirm TP7 is 4.8–5.2 V, using a current-limited supply.
2. **U1:** scope pin 2 for about 150 kHz. Reject the part if it is near 52 kHz.
3. **C3:** measure TP7 ripple at 0.1 A and 0.6 A. Replace C3 if it exceeds about 150 mV p-p or shows low-frequency oscillation.
4. **L1:** run 0.6 A for 30 minutes. Check for a triangular current waveform without a sharp upturn, and a rise under about 40 °C.
5. **F1:** run at full brightness for an hour, then do 10–20 mains-side power cycles and check that its resistance hasn't drifted.
6. **D6 and C6:** check that +24V stays below 26 V with the real adapter unloaded.

