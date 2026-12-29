# Findings

One finding per numbered entry. A finding without evidence is a hypothesis — keep it in
`PROJECT.md` until a capture proves it.

Format:

```
## F-001 · 2026-11-13 · <one-line claim>
Evidence: captures/<file>.csv, measurements.csv rows <n>-<m>
Confidence: high | medium | low
Detail: what was measured, under what settings, and what would falsify it.
```

---

## F-001 · 2026-12-23 · The stock dimmer output is a ~24.85 kHz switched waveform whose duty tracks the brightness level; full brightness is steady DC

Evidence: captures/20261223-2052_p1_ledout_L1_ch1.csv,
captures/20261223-2053_p1_ledout_L2_ch1.csv,
captures/20261223-2054_p1_ledout_L3_ch1.csv,
captures/20261223-2054_p1_ledout_L4_ch1.csv,
captures/20261223-2114_p1_ledout_L5_ch1.csv; measurements.csv rows 2-6
Confidence: high (after the level-label correction below)

Detail: LED panel connected as the load, CH1 across the control-box output (out+ to out−),
10x probe, 5 V/div, DC coupling. Levels are numbered from full brightness: L1 = full, L2 =
one minus press, L3 = two, L4 = three, L5 = four (true minimum). Duty was measured from 1 ms
frames at 5 MSa/s.

**Level-label correction (2026-12-23 review):** the first phase-1 run's captures labelled
L2, L3 and L4 were actually taken one level lower than the filename says: `..._L2...` is L3,
`..._L3...` is L4 and `..._L4...` is L5. The capture labelled L5 (`..._2114..._L5...`) is also
actual L5. The first dim press probably landed one step lower than the label assumed; the true
L2 LED output was never captured. Pin 12 duty and current strongly support the corrected
mapping (accepted by John; no recapture); see below and F-002/F-003. The filenames stay as
historical labels.

Corrected results:

- L1 (full): steady DC, mean 23.92 V, Vpp 0.8 V raw peak-to-peak (CSV V_low/V_high 23.9 / 24.1 V percentiles), no switching.
- L2: LED output not captured (pin 12 duty 79.6 %, current 0.5468 A; see F-002/F-003).
- L3: 24.84 kHz, duty 63.4 %, V_high 23.9 V, V_low 16.9 V, Vpp 7.0 V, mean 21.41 V.
- L4: 24.85 kHz, duty 43.5 %, V_high 23.9 V, V_low 16.7 V, Vpp 7.2 V, mean 19.92 V.
- L5: 24.85 / 24.84 kHz, duty 23.6 %, V_high 23.9 V / 23.7 V (two captures), V_low 16.7 V,
  Vpp 7.2 / 7.0 V, mean 18.55 / 18.51 V.

The two L5 captures are the same minimum state (rows 5 and 6). With the corrected labels the
output voltage duty is about 3.7 percentage points above the pin 12 duty at L3-L5
(63.4 vs 59.7 %, 43.5 vs 39.8 %, 23.6 vs 20.0 %), consistent with a simple chopping stage
with a finite turn-off delay; the power-stage topology is still unmeasured. Earlier claim
that the LED voltage waveform misses the fifth step was an artefact of comparing two L5
captures and is withdrawn. Duty was measured from 1 ms frames at 5 MSa/s (200 samples per
period); the 20 ms frames at 250 kSa/s only have 10 samples per period and are under-resolved
for duty.

Measurement note: with the LED panel disconnected the output reads a flat ~23.9 V DC at every
setting, so dimming is invisible until the panel is connected as the load. The open-circuit
captures are kept in ~/github/vdsscope/captures/plantlight_noload_on_*.h5.

## F-002 · 2026-12-23 · Pin 12 carries a 3.3 V logic PWM at 24.87 kHz; its duty is the brightness command: 100 % at full, then 79.6 / 59.7 / 39.8 / 20.0 % at L2-L5

Evidence: captures/20261223-2106_p2_dim_L1_ch1.csv,
captures/20261223-2107_p2_dim_L2_ch1.csv,
captures/20261223-2107_p2_dim_L3_ch1.csv,
captures/20261223-2107_p2_dim_L4_ch1.csv,
captures/20261223-2109_p2_dim_L5_ch1.csv; measurements.csv rows 7-11
Confidence: high

Detail: CH1 probe tip on pin 12, ground clip on pin 11 (IC GND), 10x probe, 1 V/div, DC
coupling; LED panel connected and powered. Levels are numbered from full: L1 = full, L2 = one
minus press, and so on. Duty was measured from 1 ms frames at 5 MSa/s.

- L1 (full): steady high, mean 3.42 V, range 3.32-3.52 V (V_low/V_high 3.32-3.52 V in the
  table are 5th/95th percentiles; raw min/max 3.28-3.56 V), no switching.
- L2: 24.87 kHz, duty 79.6 % high, 0.04-3.52 V.
- L3: 24.87 kHz, duty 59.7 % high, 0-3.48 V.
- L4: 24.87 kHz, duty 39.8 % high, 0-3.44 V.
- L5 (minimum): 24.87 kHz, duty 20.0 % high, 0-3.40 V, mean 0.70 V.

Pin 12 minimum is confirmed by `current_levels.csv`: a further minus press left the current at
0.1432 A. Edges are sub-microsecond on the 1 ms captures. Pin 12 and the LED output (F-001)
run at the same ~24.85 kHz; after the level-label correction their duties differ by about
3.7 percentage points at L3-L5, consistent with some extra output on-time; the exact
power-stage topology is not yet measured.

The earlier bench note (2026-07-13) recorded PWM max 2.32 V average and PWM min 0.47 V
average; those values are marked superseded and do not match these scope captures.

## F-003 · 2026-12-23 · Five distinct LED current levels: current scales with pin 12 duty (0.6648 to 0.1432 A)

Evidence: current_levels.csv rows 2-6; measurements.csv rows 7-11, 2-6; F-001, F-002
Confidence: high

Detail: LED panel connected as the load; OWON XDM1241 in DC current mode (DCI, auto 5 A
range, red lead in the 10 A socket, black in COM) in series with LED+. Current per level:
L1 0.6648 A, L2 0.5468 A, L3 0.4085 A, L4 0.2735 A, L5 0.1432 A. Ratios to full: 1.000,
0.823, 0.614, 0.411, 0.215, close to the pin 12 duty steps 1.00 / 0.796 / 0.597 / 0.398 /
0.200 (F-002). A further minus press at L5 kept the meter at 0.1432 A, so L5 is the true
minimum: five brightness levels.

The earlier claim that the LED voltage probe was blind to the fifth step came from the phase-1
label error in F-001 (both captures were actually L5). With corrected labels the LED output
voltage changes at each captured step; the true L2 output was not captured. LED current is
the independent measure that fixes five levels.
