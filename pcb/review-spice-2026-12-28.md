# Opus 5.6 review — SPICE simulations and results (2026-12-28)

Reviewer: Claude Opus 5.6 (`claude-opus-5-6`), read-only; staged for review
(netlists, models, runner, summary.json, report.pdf,
design netlist, bench data, parts list, datasheets).

**Status: applied 2026-12-28; report revision 2 regenerated and uploaded to Drive.** See the
disposition at the bottom of this file. The SPICE suite and report now contain the corrected
numbers; L1 startup current and C3 ESR remain bench checks, and F1 was changed to a Bel C1T 3 A
fuse for hot-plug safety.

# Review: plant-light rev-6 SPICE simulation

**Final verdict: ACCEPT WITH FIXES. The netlists match the board and nothing here forces a PCB change, but the L1 startup, efficiency, 5 V ripple/transient, fuse "OK" and LED_N probing conclusions must be corrected before the report is used for bring-up.**

I couldn't run ngspice or Python here, so nothing was re-simulated. My numbers are hand calculations from the netlists, `summary.json` and the local datasheets.

## Must fix

**1. The L1 startup peak of 1.061 A comes from an invented soft-start.**
- `plantlight_models.txt:41` ramps the reference over 2 ms, and the model has no current limit.
- The HGSEMI LM2596 datasheet specifies no soft-start. It gives a current limit of **3.6 / 4.8 / 6.9 A** (min/typ/max, p. 7).
- With 24 V applied, L1 ramps at about 0.33 A/µs, so it could reach about 4.8 A in roughly 15 µs, sooner once it saturates.
- A fast hot-plug could therefore drive L1 to the IC current limit. A slow adapter ramp would be much gentler.
- The suggested replacements don't help. They are rated 0.95 A and 0.96 A Isat, both below even the simulated 1.061 A. The Bourns part's 0.86 A Irms is also below the fitted part's 0.90 A.
- **Fix:** report the startup peak as "not predicted, bounded by the 3.6–6.9 A IC limit". Remove the inductor swap advice (`README.md:59-63`, report p. 1, 4 and 9). Re-simulate with no soft-start, a current limit and a saturating L1.

**2. The 85.5 % efficiency is a measurement-window error; the model's own figure is about 79 %.**
- `buck_full.cir:48` averages input current from 6.5 to 8 ms, while the 570 µF input bank is still discharging after the 6 ms step.
- The reported loss is 2.689 − 2.300 = 0.389 W. The model's own losses add up to about 0.60 W:

| Loss | W |
|---|---:|
| D3 | 0.19 |
| D1 | 0.145 |
| Iq | 0.094 |
| L1 DCR | 0.084 |
| D5 and source | 0.05 |
| Switch | 0.03 |

- Steady input current should be about 0.121 A, not 0.112 A. The missing 14 µC matches the roughly 24 mV the input bank still has to settle at 6.5 ms.
- The real figure will be lower still. The model uses 0.5 Ω (0.25 V at 0.5 A), but the real switch is a Darlington specified at 1.3 V typ at 3 A.
- **Fix:** extend the burst to at least 5 ms, measure the last 1 ms, and use average rather than minimum module voltage (`run_sims.py:46`).

**3. C3's ESR is unsupported, so the ripple, load-step and "well behaved loop" claims are too.**
- `buck_full.cir:29` assumes 0.10 Ω. The CX KM series is a general-purpose part with tan δ ≤ 0.18 at 120 Hz, which allows up to **1.09 Ω** at 120 Hz. No 100 kHz ESR is given.
- A few tenths of an ohm is plausible at 150 kHz. At 0.5 Ω, the 0.42 A step alone could cause a dip of up to about 0.2 V, against the reported 54 mV.
- The 19.5 mV ripple also depends on C5/C8 sharing the ripple current through D3. It does not apply with J6 open.
- The compensator (Kp 2.5, 300 Hz zero) is invented, so the simulation can't show that the real loop is stable.
- The 315 mA rating is also doubtful. The datasheet lists 213 mA for 220 µF/16 V (6.3×12); 315 mA is the 330 µF row.
- **Fix:** sweep ESR from 0.1 to 1 Ω and mark the verdict "pending bench". Fitting the already identified Panasonic C178697 (56 mΩ) for about $0.23 would be the best hardware change.

**4. The fuse "OK" verdicts and the 0.5 Ω rule are not safe.**
- The I²t integration itself is right. V²C/2R gives 0.66, 0.36 and 0.22 A²s, against 0.650, 0.357 and 0.220 simulated.
- However, 0.288 A²s is the **nominal melting** value, not a withstand rating.
- The crossing is at about **0.41 Ω**. The report says both "≤ 0.3 Ω" and "about 0.57 Ω" (p. 8).
- At 0.5 Ω, I²t is about 0.25 A²s, or 86 % of nominal melting. At 0.57 Ω it is 77 %. Neither leaves margin for tolerance or repeated plugging.
- From memory, Littelfuse guidance allows only about 20–50 % of melting I²t for repeated pulses. I couldn't verify this because their site refused the fetch.
- **Fix:** relabel 0.57 Ω "marginal, not for repeated use". Specify at least 1 Ω for occasional hot-plugging and about 2 Ω or more for routine use.

**5. The panel-ring bench check probes the wrong node.**
- The −14.5 V is `v(panelp,paneln)` (`driver_template.cir:39`), the voltage across the panel beyond the cable.
- LED_N/TP6 is the drain, which stays between about −0.01 V and +24.34 V in the simulation. Report p. 6 wrongly says "LED_N rings to −14.5 V".
- **Fix:** measure differentially at the panel terminals, using two probes and maths. Never put the probe ground on LED_N.

**6. The LM2596 absolute maximum is wrong for the fitted part.**
- `README.md:123,126-128` uses 45 V, which is TI's figure. HGSEMI lists **40 V absolute maximum** (p. 5).
- D6 clamps at up to 42.1 V at 14.3 A, so it does not fully protect U1. In the model, 40 V is reached at about 12 A.

## Should fix

1. **"Validated" panel model (report p. 6) is circular.** The 16.5 V and 11 Ω values were fitted to the same bench data, so current versus duty follows almost automatically. The +2.3 % at L1 is just 24.0 V and a rounded 11 Ω, where the fit gives 11.16 Ω. The bench data also came from the stock controller, not this board.
2. **The panel model contradicts the bench off-state.** The bench shows a 16.7–16.9 V plateau, while Figure 7 rings down towards 0–2 V. The 50 pF value is therefore probably far too small, and the −14.5 V ring is likely an artefact.
3. **The driver bench leaves out F1, D5 and source resistance.** It uses an ideal 24 V source, so C1/C6 do nothing. Including the drops gives about 0.62–0.64 A at full brightness, some 4–6 % below the stock 0.6648 A.
4. **The D5 surge comparison is invalid.** The 80 A rating is for an 8.3 ms half-sine, about 26.6 A²s. The 89.6 A pulse decays in about 0.14 ms and carries 0.65 A²s, about 2.4 % of that. The fuse is the weak part, not D5.
5. **The "24 V rail sags to 8.3 V" claim is wrong** (Figure 2, report p. 3). The rail is rising from 0 V. The 8.283 V is simply its value when the window opens at 0.1 ms (`buck_full.cir:49`), so `v24_min_steady` is misnamed.
6. **PWM frequency is misreported.** The report and Figure 1 say 24.87 kHz, but `run_sims.py:53-56` uses 40 µs, which is **25.00 kHz**. The duty values are correct and the effect is negligible.
7. **The Q1 gate rating is ±16 V, not ±20 V** (Infineon p. 1; report p. 5–6, `README.md:88`). The margin is still ample.
8. **SS34 capacitance is too low.** Cjo is 150 pF at zero bias, while KTP gives 450 pF at 4 V and roughly 1 nF or more near 0 V. This affects ringing, edges and switching loss.
9. **SW undershoot is not flagged.** The simulated −0.42 V exceeds HGSEMI's −0.3 V table limit. It is probably benign, since they recommend Schottkys with Vf < 0.5 V, but it should be noted.
10. **Averages are not time-weighted.** `run_sims.py:73,79` uses `.mean()` on solver timesteps, which can be uneven. My estimates agree with the LED currents to about 0.3 %, but Q1 power is more exposed. Use trapezoidal integration.

## Nits

- `README.md:20-21` gives SS34 Vf as about 0.45 V at 3 A; its own parameters give 0.50 V, which is consistent with KTP's 0.55 V max.
- Modelled gate charge is about 24 nC, not the 48 nC maximum quoted. Worst-case switching loss could roughly double and still be harmless.
- Report p. 1 quotes 19.6 mV ripple at 0.5 A; the value is 19.5 mV.
- Figure 9's caption says the fuse limit is passed at about 0.2 ms for 0.10 Ω. The plot shows about 0.05 ms; 0.2 ms is the 0.30 Ω case.
- Figure 4's caption says D1 clamps SW to the input rail. D1 only clamps the negative side.
- Report p. 9 calls 4.60 V "measured"; it is simulated.
- 0.220/0.288 rounds to 0.77, not 0.76.
- `RSRC` in `buck_full.cir:5` is unused, because line 8 hard-codes 0.3.
- The board README still lists the Bourns L1 and, in one place, a 10 V C3.

## What checks out

- **Connectivity:** all diode orientations, U1 and U2 pins, Q1, L1 (68 µH, 0.315 Ω, the correct Sunltech part), and the main capacitor and resistor values match the netlist. C12, D4/R3 and U2's exact decoupling are simplified without consequence.
- **Models:** Q1 on-resistance (24 mΩ), the TVS slope and the FAN3111E threshold are reasonable. Current sign conventions are correct.
- **Results:** apart from the nits above, the report tables match `summary.json`. L1 ripple (0.415 A) agrees with hand calculation.
- **Conclusions that hold:** Q1 runs cold, Vds has a large margin, gate drive is adequate, D3 drops about 0.3–0.4 V, and the 24 V lead should not be hot-plugged.

## Impact on the bench plan

1. Switch on at the mains side only.
2. Capture L1 current and SW at first power-up, expecting possible multi-amp pulses.
3. Check TP7 ripple and load step with J6 open and fitted, or fit the low-ESR C3 from the start.
4. Measure panel ringing across the panel, not at TP6.
5. Check that the 24 V rail stays well below 40 V.


## Disposition (2026-12-28, applied)

- **Must-fix 1 (soft-start / L1):** LM2596 model now has no soft-start and a cycle-by-cycle
  current limit (3.6/4.8/6.9 A; default 4.8 A typ) plus anti-windup; L1 is a saturating 68 µH
  model (knee 1.0 A, 10 µH above; assumption). Re-simulated: L1 startup peak 5.085 A typ
  (4.03 / 6.99 A at min/max ILIM), 4.5–7.8x IDC, for ~0.25 ms; output startup max 5.013 V.
  The report now reports this as a bench flag, removes the false drop-in advice and recommends
  capturing L1 current/SW at first power-up (higher-Isat part needs a larger footprint). The
  L1 hardware change is left as an open bench decision (not changed).
- **Must-fix 2 (efficiency):** burst extended to 5 ms; heavy window 10–11 ms; module power uses
  average module voltage; time-weighted averages. Efficiency is **77.8%** (2.94 W in, 2.29 W
  module), matching the review estimate (~79%).
- **Must-fix 3 (C3 ESR):** ESR swept 0.056 / 0.1 / 0.3 / 0.5 / 1.0 Ω and reported; ripple
  14.9–38.1 mV at 0.5 A (idle 12.9–63.4 mV), load-step min 4.949–4.900 V; C3 ripple rating
  corrected to 285 mA (8×12 mm, 120 Hz); verdicts marked pending bench; low-ESR Panasonic
  C178697 (56 mΩ) recommended (not fitted).
- **Must-fix 4 (fuse):** F1 changed to **Bel Fuse 0685T3000-01, C1T 3 A slow-blow, 1206,
  63 V, nominal melting I²t 1.64 A²s (LCSC C5456894)**; board/schematic/BOM/parts list/README
  updated (same 1206 footprint). Worst inrush 0.647 A²s at 0.1 Ω = 39% of nominal melting
  (inside the 50% repeat-pulse guideline), 22% at 0.3 Ω; hot-plug safe. D5 surge comparison
  corrected: 80 A IFSM is an 8.3 ms half-sine (26.6 A²s); 0.647 A²s pulse is 2.4% of it.
- **Must-fix 5 (panel probe):** report now says measure the panel differentially across its
  terminals, never ground on LED_N; panel capacitance changed to 15 nF + 5 Ω fitted to the
  bench 16.7–16.9 V plateau / 63.4% duty; the −14.5 V ring artefact is gone; Q1 Vds max 19.3 V
  in the fitted model; snubber drops it to 16.9 V (optional).
- **Must-fix 6 (LM2596 abs max):** docs/report use HGSEMI 40 V absolute maximum (not TI 45 V)
  and note D6 clamp up to 42.1 V does not fully protect U1; keep rail well below 40 V.
- **Should-fix items:** panel model is explicitly described as fitted to the stock bench and
  circular, not independent validation; driver bench includes the board input chain
  (D5, 3 A F1, 0.3 Ω + 1 µH) — LED currents 0.622–0.129 A are 6.5–9.7% below stock bench;
  PWM period corrected to 40.2 µs (24.87 kHz); Q1 VGS ±16 V corrected everywhere; “V24 sags to
  8.3 V” replaced with the rail rising from 0 V (8.1 V at 0.1 ms, 23.6 V by ~1.5 ms);
  SS34 Cjo raised 150 pF → 450 pF (N raised to give Vf 0.55 V @3 A); Cgd 560 pF → 1.04 nF
  (~Qgd 25 nC); SW undershoot −0.62 V flagged vs HGSEMI −0.3 V table limit; averages are
  trapezoidal; nits fixed (19.5→20.2 mV values, 0.77→0.39/0.22 wording, Fig 9 caption, Fig 4
  D1 wording, “measured” → simulated, RSRC now used, board README L1/C3 updated).
- **Validation:** ERC 0 / 0; DRC 0 errors / 0 unconnected / 0 parity, 6 TestPoint lib warnings;
  BOM/schematic PDF/PNG regenerated; report revision 2 uploaded in place to Drive (same file ID).
