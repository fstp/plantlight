# SPICE simulations — plant-light controller rev 6 (2026-12-28, rev 2 after Opus 5.6 review)

Tool: **ngspice 44.2** (installed locally at `/opt/data/tools/ngspice`, wrapper `/opt/data/tools/bin/ngspice`). Reproduce with:

```sh
cd pcb/sim && python3 run_sims.py         # writes results/summary.json + waveforms
python3 report/make_figures.py            # regenerates the nine figures
python3 report/build_report.py            # rebuilds the 9-page PDF report
```

Files: `models/plantlight_models.lib`, `buck_full.cir`, `driver_template.cir` (instanced by
`run_sims.py` for the five PWM levels), `inrush_fuse.cir` (Rs sweep), `run_sims.py`,
`results/` (summary JSON, per-case CSVs/CIRs), `report/` (figures, scripts and the PDF).
Report: `report/plantlight-rev6-spice-simulation-report-2026-12-28.pdf`.

## What changed in rev 2 (Opus 5.6 review fixes)

- LM2596 model: **no soft-start** (HGSEMI LM2596 has none), cycle-by-cycle switch current
  limit **3.6 / 4.8 / 6.9 A** min/typ/max, default ILIM=4.8 A; PI compensation with
  anti-windup. Ron 0.5 Ω, 4 mA Iq.
- L1: saturating behavioural model, 68 µH / 0.315 Ω up to a 1.0 A knee, then 10 µH
  incremental (datasheet has no saturation curve; assumption).
- Buck load burst is 5 ms long (6–11 ms); heavy-load values are measured in the last 1 ms
  (10–11 ms), time-weighted (trapezoidal), module power uses average module voltage.
- C3 ESR swept 0.056 / 0.1 / 0.3 / 0.5 / 1.0 Ω; baseline 0.1 Ω.
- Driver bench includes the board input chain (0.3 Ω + 1 µH + 50 mΩ fuse + D5 SS34 + C1/C6),
  PWM period 40.2 µs (24.87 kHz), Cgs 1.55 nF + Cgd 1.04 nF, panel 15 nF + 5 Ω fitted to the
  bench 16.7–16.9 V plateau and 63.4% voltage duty; 2.5 ms settled runs.
- Averages use trapezoidal time weighting; Vds edge times use local 10/90% levels.
- F1 changed to **Bel Fuse 0685T3000-01 (C1T 3 A slow-blow, 1206, 63 V, nominal melting
  I²t 1.64 A²s, cold resistance 0.050 Ω, LCSC C5456894)**.

## Models and calibration

- **SS34**: N=1.15 so Vf ≈ 0.55 V at 3 A (KTP max); Is 0.8 µA, Rs 30 mΩ, Cjo 450 pF
  (KTP typical at 4 V; zero-bias higher, so ringing is still under-modelled), Tt 5 ns.
- **SMBJ26A**: Bv 28.9 V, Rs 0.90 Ω, Cjo 200 pF, Ibv 1 mA.
- **IRLZ44N**: Vto 1.7 V, Kp 15 A/V², Rd/Rs 2 mΩ (Rds ≈ 24 mΩ at Vgs 5 V); Cgs 1.55 nF,
  Cgd 1.04 nF (~Qgd 25 nC); body diode. Qg modelled ~33 nC vs 48 nC max.
- **20 W LED panel**: 16.5 V knee + 11 Ω, 15 nF + 5 Ω fitted to the bench plateau/duty;
  2 µH cabling (two 1 µH leads). Fitted to the same stock bench it is compared with.
- **FAN3111E**: comparator at 0.5 × XREF (VIL 0.99 V, VIH 1.98 V for XREF 3.3 V), 5 Ω
  totem-pole output, 5 V VDD; no hysteresis/delay.
- **LM2596S-5.0**: behavioural fixed 5 V, 150 kHz PWM, no soft-start, switch current limit
  ILIM=4.8 A typ (Bdrop clamp), Ron 0.5 Ω, 4 mA Iq, PI Kp 2.5 with ~300 Hz zero and
  anti-windup. Compensation is assumed; loop stability is not proven.
- **L1**: Sunltech SLH0704S680MTT 68 µH, DCR 0.315 Ω, IDC 0.90 A; saturating model knee
  1.0 A → 10 µH incremental (assumption; datasheet gives only IDC).
- **Wiring/caps**: 1 µH input lead, 0.3 Ω source, 50 mΩ fuse, C1 0.24 Ω, C6 0.078 Ω,
  C3 ESR swept.

## Result 1 — 24 V → 5 V buck / module rail (`buck_full.cir`)

24 V through 0.3 Ω + 1 µH + 50 mΩ, D5 SS34, D6 SMBJ26A; C1 100 µF + C6 470 µF; LM2596
(150 kHz, current limit 4.8 A typ); saturating L1 68 µH; D1 SS34; C3 220 µF (ESR 0.1 Ω
baseline) + C4/C10/C11; D3 SS34 → +5V_MOD; C5/C8 10 µF; module load 0.08 A idle plus a
0.5 A burst 6–11 ms; simulated 16 ms. Heavy window = 10–11 ms.

| Quantity | Value |
|---|---:|
| +5V_BUCK average (0.08 A) | **5.0000 V** |
| +5V_BUCK ripple (0.08 / 0.5 A) | **20.3 / 20.2 mV pp** at ESR 0.1 Ω |
| Switching frequency | **150.0 kHz** |
| Startup maximum | **5.013 V** (+13 mV, no overshoot problem) |
| Load step 0.08 → 0.5 A at 6 ms | min **4.949 V** (−51 mV); release max **5.039 V** (+39 mV at 11 ms) |
| +5V_MODULE idle / 0.5 A | 4.656 V / **4.578 V min** (avg 4.583 V), D3 drop ≈0.42 V |
| L1 current at 0.5 A | 0.501 A avg, **0.718 A max**, 0.420 A pp |
| L1 current at startup | **5.085 A max** at 0.26 ms; 4.03 / 6.99 A for ILIM 3.6 / 6.9 A — **4.5–7.8 x IDC** |
| D1 current at 0.5 A | 0.718 A max (3 A part) |
| C3 current at 0.5 A | 62.9 mA RMS, −120 / +92 mA pk (285 mA @120 Hz, 8×12 mm) |
| Efficiency at 0.5 A | **77.8%** (2.94 W in → 2.29 W module) |
| Input rail | 8.1 V at 0.1 ms while C1/C6 charge; 23.61–23.69 V after 2 ms |
| SW node | −0.62 V … 23.82 V (HGSEMI VOUTPUT min −0.3 V: check on bench) |

C3 ESR sweep (0.5 A ripple / load-step min / max):

| ESR | Ripple (mV pp) | Step min (V) | Step max (V) |
|---:|---:|---:|---:|
| 0.056 Ω | 14.9 | 4.949 | 5.036 |
| 0.10 Ω | 20.2 | 4.949 | 5.039 |
| 0.30 Ω | 30.0 | 4.934 | 5.057 |
| 0.50 Ω | 33.4 | 4.918 | 5.066 |
| 1.00 Ω | 38.1 | 4.900 | 5.074 |

Notes: the 77.8 % figure uses settled input/module averages over 10–11 ms; the previous
85.5 % was a window error. **The L1 startup peak is the IC current limit, not a soft-start**;
the 68 µH / 0.90 A IDC part is stressed at power-up (5.085 A typ, 4.03–6.99 A across the
current-limit range, about 0.25 ms). Capture L1 current/SW on first power-up and check L1
temperature; a higher-Isat 68 µH part needs a larger footprint than 7.3 mm. C3 ESR is the
open sensitivity: fitting a low-ESR part (e.g. Panasonic C178697, 56 mΩ) is recommended and
the verdict on ripple/load step is pending bench with the fitted C3.

## Result 2 — gate drive + Q1 + LED panel PWM (`driver_template.cir`)

Board input path (1 µH, 0.35 Ω total, 50 mΩ fuse, D5 SS34, C1/C6) → 24 V rail; GPIO4 3.3 V
at **24.87 kHz** (period 40.2 µs) through R1 33 Ω/R5 10 k into FAN3111E (5 V, XREF 3.3 V) →
R6 4.7 Ω/R2 10 k → IRLZ44N with Cgs 1.55 nF + Cgd 1.04 nF; panel 16.5 V + 11 Ω, 15 nF + 5 Ω
on 2 µH cable; D2 SS34 flyback; DNP R4/C9 comparison at L3. Runs 2.5 ms, measured 2.0–2.4 ms.

| PWM level (duty) | Sim avg LED current | Stock bench (2026-12-23) | Error |
|---|---:|---:|---:|
| L1 full (100 %) | 0.622 A | 0.6648 A | −6.5 % |
| L2 (79.6 %) | 0.498 A | 0.5468 A | −8.9 % |
| L3 (59.7 %) | 0.376 A | 0.4085 A | −8.0 % |
| L4 (39.8 %) | 0.255 A | 0.2735 A | −6.9 % |
| L5 (20.0 %) | 0.129 A | 0.1432 A | −9.7 % |

The simulation now includes the board input drop (D5/F1/source, about 0.5–0.7 V); the bench
was the stock controller. The panel model is fitted to the same stock bench data, so the
6.5–9.7 % lower current is the new board's input-drop cost, not an independent validation.

| Quantity | Value |
|---|---:|
| Gate voltage on / off | **4.995 V** / 0 V |
| IN+ high / low | 3.283 V max / 0 V; thresholds 0.99 V (VIL max) / 1.98 V (VIH max) → ≥1.3 V margin |
| Gate current peak (source / sink) | +0.47 / −0.46 A |
| Gate rise / fall (10–90 %) | 80 ns / 183 ns |
| Vds fall / rise (local 10–90 %) | 19 ns / 79 ns |
| Q1 Vds maximum | **19.3 V** — 55 V device, 0.35 x rating |
| Q1 Vgs minimum | −2.3 V (gate ±16 V rating) |
| Q1 dissipation | 8–13 mW |
| Panel off / on voltage | 16.4 V / 24.1 V (bench 16.7–16.9 V / 23.9 V) |
| Snubber R4/C9 at L3 | Vds max 16.9 V vs 19.3 V; optional, not needed |

**Verdict:** gate drive, Q1 and panel work as designed. The previous −14.5 V panel ring was
an artefact of the 50 pF panel capacitance; with the fitted 15 nF + 5 Ω model the panel sits
at the bench plateau and there is no negative ring. Probe the panel **differentially across
its terminals** (two probes + maths), never with the probe ground on LED_N. D2 remains the
flyback clamp if the panel is disconnected or rings above +24 V.

## Result 3 — hot-plug inrush and F1 fuse I²t (`inrush_fuse.cir`)

24 V step through Rsrc + 1 µH + 50 mΩ fuse (Bel C1T 3 A cold resistance 0.050 Ω), D5 SS34,
C1+C6+C2+C7 (≈ 570 µF), 0.35 A load. Q = ∫I(D5)² dt in simulation; **F1 = Bel Fuse
0685T3000-01 C1T 3 A slow-blow (1206, 63 V), nominal melting I²t 1.64 A²s**, LCSC C5456894.

| Rsrc (Ω) | Peak I(D5) | I²t (1 ms) | % of 1.64 A²s | Verdict |
|---:|---:|---:|---:|---|
| 0.10 | 89.4 A | 0.647 A²s | 39 % | Safe (below 50 % guideline) |
| 0.30 | 51.3 A | 0.355 A²s | 22 % | Safe |
| 0.57 | 32.4 A | 0.220 A²s | 13 % | Safe |
| 1.00 | 20.4 A | 0.132 A²s | 8 % | Safe |
| 2.00 | 10.9 A | 0.059 A²s | 4 % | Safe |

**Verdict:** with the Bel C1T 3 A fuse, hot-plugging the 24 V lead is safe at every swept
source resistance: the worst case (0.1 Ω) is 0.647 A²s = 39 % of nominal melting, inside
the 50 % repeat-pulse guideline. The old Littelfuse 046801.5NRHF 1.5 A (0.288 A²s) would
have been over its rating at 0.1–0.3 Ω. The 89.4 A peak at 0.1 Ω is not a D5 problem: the
KTP SS34 80 A IFSM is an 8.3 ms half-sine (≈26.6 A²s) and the 0.647 A²s pulse is 2.4 % of
that. Prefer ≥0.3 Ω total source resistance for routine repeated hot-plugging; steady-state
worst-case input 0.82 A is 27 % of the 3 A fuse rating.

## Static checks / ratings

- LM2596 VIN: HGSEMI absolute maximum **40 V** (not TI's 45 V); VOUTPUT min −0.3 V, current
  limit 3.6/4.8/6.9 A, 150 kHz, no soft-start. D6 SMBJ26A clamps up to 42.1 V at 14.3 A,
  so it does not fully protect U1 against a large surge; keep the 24 V rail well below 40 V.
- FAN3111E VDD 5 V (4.5–18 V), XREF 3.3 V (2–5 V), E-variant pinning matched.
- IRLZ44N: Vds 55 V, Vgs ±16 V, 47 A, Qg 48 nC max; Q1 cold.
- SS34: 40 V 3 A SMA, IFSM 80 A (8.3 ms half-sine), Vf max 0.55 V @3 A.
- L1: 68 µH ≥ 33 µH, 0.315 Ω, IDC 0.90 A; startup current-limit peak 4.03–6.99 A.
- C1/C6 50 V, C3 16 V; C3 ESR unknown (CX KM tan δ 0.18 at 120 Hz), swept 0.056–1 Ω.
- F1: Bel Fuse 0685T3000-01 C1T 3 A slow-blow 63 V 1206, nominal melting 1.64 A²s.

## Limitations

Behavioural models, not transistor-level silicon models. The LM2596 compensation is assumed
with anti-windup, so loop stability is not proven; cycle-by-cycle current-limit delay is not
modelled. The L1 saturation knee/post-knee inductance are assumptions (no datasheet curve).
The panel capacitance/damping and knee/R are fitted to stock bench data (the bench comparison
is not independent). C3 ESR is unknown and swept; SS34 zero-bias capacitance is higher than
the 450 pF model; temperature, tolerance and ageing are not modelled. The bench checks in
the report (L1 startup current/temperature, C3 low-ESR fit and TP7 ripple, differential
panel voltage, 24 V rail below 40 V) settle the remaining model-dependent items.
