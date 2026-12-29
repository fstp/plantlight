# Measurements and circuit model: stock plant-light dimmer

Date: 2026-12-23 · Bench: burken · Scope: Owon VDS1022I (CH1, 10x probe) · Meter: Owon XDM1241

This document pulls the phase 1 and phase 2 measurements into one place and explains what
they show and how the stock circuit is believed to work. The raw numbers are in
`measurements.csv` (scope captures) and `current_levels.csv` (series current), with the
numbered claims in `FINDINGS.md` (F-001 to F-003).

## TL;DR

- The stock controller dims the LED panel with a **PWM signal at about 24.87 kHz**, not with
  an analog current setpoint and not with a low-frequency envelope.
- Pin 12 of the unmarked controller IC is a **3.3 V logic PWM output**: steady high at full
  brightness, then 79.6 / 59.7 / 39.8 / 20.0 % duty at the four dim steps.
- The LED panel is switched at about **24.85 kHz** by the power stage. Loaded, full
  brightness is steady DC (23.92 V mean, 0.6648 A). In the dimmed states the panel voltage
  moves between about 16.7 and 23.9 V, and the LED current scales with the command duty:
  **0.6648 / 0.5468 / 0.4085 / 0.2735 / 0.1432 A**.
- There are **five brightness levels** (L1 full to L5 minimum). The lowest step halves the
  current from 0.2735 A to 0.1432 A.
- **Level-label correction (2026-12-23 review):** the first phase-1 run's LED output captures
  labelled L2, L3 and L4 were actually taken at L3, L4 and L5; the capture labelled L5 is
  also L5. The real L2 LED output was not captured. Pin 12 duty and LED current strongly
  support the mapping (accepted by John; no recapture was done). Everything below uses the
  corrected levels; the original filenames keep their historical labels and are mapped in
  the evidence index.
- The exact power-stage topology has not been traced yet. Pin 12 clearly drives a switching
  stage; the gate/switch node between the IC and the LED output has not been measured.

## Bench setup and measurement methods

| Measurement | Connection and settings |
|---|---|
| LED output voltage (phase 1) | CH1 probe tip on out+, ground clip on out−, LED panel connected as the load. `range=50v, probe=10, coupling=DC, offset=0.25` → 5 V/div, DC coupling. L1 is a 20 ms frame at 250 kSa/s (steady DC); the dimmed captures (actual L3-L5) are 1 ms frames at 5 MSa/s. |
| Pin 12 command (phase 2) | CH1 probe tip on pin 12, ground clip on pin 11 (IC GND), LED panel connected and powered. `range=10v, probe=10, coupling=DC, offset=0.5` → 1 V/div, DC coupling. 1 ms frames at 5 MSa/s for L2-L5; 20 ms for the steady L1 state. |
| LED current | Owon XDM1241, DCI, auto 5 A range, red lead in the 10 A socket, black in COM, meter in series with LED+ (break the wire: red probe to board out+, black probe to panel +). Values are average DC current. |

Levels are numbered from full brightness downward: **L1 = full, L2 = one minus press,
L3 = two, L4 = three, L5 = four (minimum)**. The minimum was confirmed by a further minus
press that left the current at 0.1432 A (`current_levels.csv` notes).

Duty in the tables is the analyzer's edge-timed high time divided by period (edges at the
mid level, not a fraction-of-samples count). `V_low` and `V_high` in `measurements.csv` are
the analyzer's 5th and 95th percentile levels. Mean values below are computed from the cited
1 ms CSV files (L1 from its 20 ms CSV). The 20 ms frames at 250 kSa/s only have 10 samples per
25 kHz period, so duty is always read from the 1 ms frames (200 samples per period).

Two setup facts that matter for reproducing this:

- With the LED panel **disconnected** the output reads a flat ~23.9 V DC at every setting; the
  dimming only appears when the panel is connected as the load. Open-circuit captures are in
  `~/github/vdsscope/captures/plantlight_noload_on_*.h5`.
- With the controller **off** the open output floats and the scope shows a 50 Hz trapezoid
  (mains pickup), not a circuit signal. Those captures are
  `~/github/vdsscope/captures/plantlight_off*.h5`.

## Results

### LED output across the panel (F-001, corrected levels)

| Level | Pin 12 command duty | LED output frequency | LED output voltage duty | V_low | V_high | Mean V | LED current |
|---|---:|---:|---:|---:|---:|---:|---:|
| L1 full | 100 % (steady high) | no switching | 100 % | 23.9 V (noise) | 24.1 V (noise) | 23.92 V | 0.6648 A |
| L2 | 79.6 % | not captured | not captured | — | — | — | 0.5468 A |
| L3 | 59.7 % | 24.84 kHz | 63.4 % | 16.9 V | 23.9 V | 21.41 V | 0.4085 A |
| L4 | 39.8 % | 24.85 kHz | 43.5 % | 16.7 V | 23.9 V | 19.92 V | 0.2735 A |
| L5 minimum | 20.0 % | 24.85 / 24.84 kHz | 23.6 % | 16.7 V | 23.9 V / 23.7 V | 18.55 V / 18.51 V | 0.1432 A |

The L5 row has two captures of the same minimum state (rows 5 and 6 of `measurements.csv`):
16.7-23.9 V mean 18.55 V and 16.7-23.7 V mean 18.51 V. The true L2 LED output capture does not
exist; the L2 brightness is established only by pin 12 duty and the current meter.

### Pin 12 command (F-002)

| Level | Frequency | Duty high | V_low | V_high | Mean |
|---|---:|---:|---:|---:|---:|
| L1 full | none | 100 % (steady high) | 3.32 V | 3.52 V | 3.42 V |
| L2 | 24.87 kHz | 79.6 % | 0.04 V | 3.52 V | 2.70 V |
| L3 | 24.87 kHz | 59.7 % | 0 V | 3.48 V | 2.02 V |
| L4 | 24.87 kHz | 39.8 % | 0 V | 3.44 V | 1.36 V |
| L5 minimum | 24.87 kHz | 20.0 % | 0 V | 3.40 V | 0.70 V |

Pin 12 is a 3.3 V logic signal with sub-microsecond edges.

### LED current (F-003)

| Level | Current (XDM1241) | Ratio to L1 | Pin 12 duty ratio |
|---|---:|---:|---:|
| L1 full | 0.6648 A | 1.000 | 1.00 |
| L2 | 0.5468 A | 0.823 | 0.796 |
| L3 | 0.4085 A | 0.614 | 0.597 |
| L4 | 0.2735 A | 0.411 | 0.398 |
| L5 minimum | 0.1432 A | 0.215 | 0.200 |

At full brightness the steady output is 23.92 V mean × 0.6648 A = about 15.9 W.

## What the data shows

1. **The brightness command is digital PWM.** Pin 12 is 3.3 V logic, rises and falls in under
   a microsecond, and runs at 24.87 kHz. Its duty is the brightness setting: 100 % at full,
   then four steps of about 20 percentage points down to 20 %.
2. **The output stage is switching, at the same frequency.** With the panel connected, the
   LED voltage switches at 24.84-24.85 kHz whenever the controller is dimmed. There is no
   separate low-frequency dimming envelope and no slow analog ramp on the output. The high
   level stays at about 23.9 V (the adapter rail); the low level sits at about 16.7 V rather
   than 0 V.
3. **LED current sets brightness and tracks the command duty.** Current falls almost
   proportionally to the pin 12 duty (ratios 1.000 / 0.823 / 0.614 / 0.411 / 0.215 vs duty
   ratios 1.00 / 0.796 / 0.597 / 0.398 / 0.200). The small positive offset is consistent with
   the output switch's extra on-time visible in the voltage duty (see next point), not a
   separate dimming mechanism.
4. **The voltage duty is a few points higher than pin 12 duty.** With the corrected levels,
   the LED output voltage duty is about 3.7 percentage points above pin 12 duty at L3-L5
   (63.4 vs 59.7 %, 43.5 vs 39.8 %, 23.6 vs 20.0 %), which is about 1.5 µs of extra on-time
   per 40.2 µs period. That is consistent with a simple chopping output stage with a finite
   turn-off delay; it does not prove a more complex stage. The power-stage topology remains
   unmeasured.
5. **The earlier "voltage misses the last step" claim is withdrawn.** It came from comparing
   L4 with L5 when both captures were actually L5 (the first dim press probably landed one
   step lower than the label assumed). With corrected labels the voltage waveform changes at
   every captured step, and there is no evidence that the voltage probe misses a brightness
   step.
   The real L2 output voltage was never captured; expected about 83 % voltage duty if the
   +3.7 point offset holds, but that is an estimate, not a measurement.
6. **Full brightness is continuous DC.** At L1 pin 12 is steady high and the output is steady
   23.92 V into the panel, 0.6648 A. The controller only starts switching when a dim level is
   selected.

## How the circuit works (working model)

```
 24 V adapter ──┬── HT7533-1 LDO ── 3.3 V ── IC pin 4 (Vcc)
                │
                └── power stage ── out+ ── LED panel ── out− ── return through power stage
                         ▲
                         │ control (unmeasured node between IC and power switch)
                   IC pin 12: 24.87 kHz, 3.3 V PWM
                   duty 100 / 79.6 / 59.7 / 39.8 / 20.0 %

 IC pin 5, 6 ── crystal       IC pin 11 ── GND       buttons S1-S4 ── IC
```

Signal flow, as far as the measurements establish it:

1. The 24 V adapter feeds the control board and the LED load path. The HT7533-1 LDO makes
   3.3 V (pin 4) for the unmarked controller IC; pins 5/6 go to the crystal and pin 11 is IC
   ground. The four tactile buttons (power, plus, minus, timer 6/12/16) connect to the IC.
2. The IC reads the buttons and holds the selected brightness level. Its output on pin 12 is
   a 3.3 V, 24.87 kHz PWM.
3. Pin 12 drives a power switching stage. When the stage is on, the LED panel sees the 24 V
   rail; the panel voltage rises toward 23.9 V. When it is off, the panel voltage falls only
   to about 16.7 V, near the lower conduction knee of the LED string (this is an inference
   from the waveform; the panel's internal circuitry is not yet mapped), so the measured LED
   voltage is a 16.7-23.9 V switched waveform rather than a 0-24 V square wave. The LED
   current is average-scaled by the command duty.
4. At full brightness pin 12 is held high; the power stage stays on and the panel gets steady
   DC (23.92 V, 0.6648 A). At each dim step the IC lowers the duty by about 20 points, and
   the LED current falls in proportion.
5. What is still **inferred, not measured**: which transistor/MOSFET is the power switch,
   whether pin 12 drives its gate directly or through a level shifter, whether the stage is a
   low-side chopper or a buck/freewheel topology, and the exact waveform of the LED current.
   Capturing the node between pin 12 and the power stage (and the switch itself) would settle
   the topology.

### What this means for the ESP32 replacement

- The signal the ESP32 must reproduce is the pin 12 command: **24.87 kHz, 3.3 V logic PWM**,
  with duties 100 / 79.6 / 59.7 / 39.8 / 20.0 % for L1-L5. Full brightness is steady high.
- The simplest phase 3 hookup is to remove the stock IC and drive the node that pin 12 used
  to drive with the ESP32 LEDC output (through the same series resistor, if one is present).
  Verify the input threshold/load on that node first; do not assume the ESP32 should drive
  the panel directly until the power-stage topology is known.
- **Isolate first:** never drive the pin 12 node while the stock IC is still connected to it.
- **Pull-down:** once the node is traced, add about 10 kΩ to ground (high = on; a floating
  node during reset or boot could turn the light on).
- **Power:** do not power the ESP32 from pin 4; the HT7533-1 is a 100 mA LDO and Wi-Fi peaks
  exceed it. Power the ESP32 from USB (during bring-up) and join its GND to pin 11. Sequence
  the power so the ESP32 is running with its output low before the 24 V adapter is applied,
  and make sure the node cannot back-feed an unpowered ESP32.
- **Firmware before wiring:** `firmware/pwm_sweep` is now set for the ESP32-C3 SuperMini
  (`esp32-c3-devkitm-1`, `LED_PIN=4`), boots at 0 % duty and returns to 0 % after a sweep.
  `kLevels` is still empty; add the five measured duties once phase 3 starts.
- **Pin choice:** the target is the **ESP32-C3 SuperMini** (GPIO0-21, 3.3 V logic). Avoid
  strapping pins GPIO2, GPIO8 and GPIO9 (GPIO8 also drives the onboard LED, GPIO9 is BOOT),
  USB-C pins GPIO18/19 and UART0 GPIO20/21; GPIO4 is the first choice, and GPIO3, 5, 6, 7, 10
  are also free. The ESP32-S3-DevKitC-1-N16R8 is still owned as a fallback; it has no GPIO25.
- Check 100 % duty on the scope to confirm it is really steady high.
- Removing the stock IC also removes the stock buttons and timer; the ESP32 must read the
  buttons (or replace them) and implement the timer if those functions are still wanted.

## Evidence index

| Capture (filename keeps original label) | Actual level | What it contains |
|---|---|---|
| `captures/20261223-2052_p1_ledout_L1_ch1.csv` | L1 | steady DC, mean 23.92 V (`measurements.csv` row 2) |
| `captures/20261223-2053_p1_ledout_L2_ch1.csv` | **L3** | 24.84 kHz, 63.4 % duty, mean 21.41 V (row 3; old label one low) |
| `captures/20261223-2054_p1_ledout_L3_ch1.csv` | **L4** | 24.85 kHz, 43.5 % duty, mean 19.92 V (row 4; old label one low) |
| `captures/20261223-2054_p1_ledout_L4_ch1.csv` | **L5** | 24.85 kHz, 23.6 % duty, mean 18.55 V (row 5; old label one low) |
| `captures/20261223-2114_p1_ledout_L5_ch1.csv` | L5 | duplicate L5 capture, 24.84 kHz, 23.6 % duty, mean 18.51 V (row 6; the row 5 capture at the same state is 24.85 kHz) |
| `captures/20261223-2106_p2_dim_L1_ch1.csv` | L1 | pin 12 steady high, 3.42 V mean (row 7) |
| `captures/20261223-2107_p2_dim_L2_ch1.csv` | L2 | pin 12, 24.87 kHz, 79.6 % (row 8) |
| `captures/20261223-2107_p2_dim_L3_ch1.csv` | L3 | pin 12, 24.87 kHz, 59.7 % (row 9) |
| `captures/20261223-2107_p2_dim_L4_ch1.csv` | L4 | pin 12, 24.87 kHz, 39.8 % (row 10) |
| `captures/20261223-2109_p2_dim_L5_ch1.csv` | L5 | pin 12, 24.87 kHz, 20.0 % (row 11) |
| `current_levels.csv` | — | meter readings 0.6648 / 0.5468 / 0.4085 / 0.2735 / 0.1432 A (rows 2-6) |
| `FINDINGS.md` | — | F-001 (LED output, corrected), F-002 (pin 12), F-003 (current) |
| `hardware/wiring.md` | — | board pinout, signal map and ESP32 hookup notes |
| `docs/scope-notes.md` | — | capture conventions and the pitfalls hit during this session |

The true L2 LED output has no capture. The L2 estimate of ~83 % voltage duty in the text is
labelled as an estimate; do not cite it as a measurement.

Re-analysis command (stdlib, works anywhere):

```bash
python3 scripts/analyze_capture.py captures/20261223-2107_p2_dim_L2_ch1.csv \
  --timebase 1e-4 --volt-div 1
```

Original HDF5 captures from the Owon toolkit live on burken in
`~/github/vdsscope/captures/plantlight_*` (20 ms and 1 ms pairs per level, plus the
off/unloaded captures).

## Open questions

1. Trace the node between IC pin 12 and the power stage: is it a MOSFET gate directly, a
   level-shifted gate, or a driver IC input? Capture it per level.
2. Identify the power switch and its topology (low-side chopper / buck / other) and whether
   current feedback goes back to the IC.
3. Measure the LED string itself: forward voltage at a known current, rated current, connector
   pinout. This would explain the 16.7 V low plateau and the LED current waveform.
4. Re-capture the missing L2 LED output in a clean run of all five levels; expected around
   83 % voltage duty if the +3.7 point offset holds (estimate only).
5. Check the timer behaviour (6/12/16 h) and what pin 12 does when the timer switches off.
6. Confirm the ESP32-C3 GPIO4 choice and level compatibility with the pin 12 destination node
   before removing the stock IC (phase 3).
