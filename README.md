# Plant-light controller → ESP32

Reverse-engineer the dimmer of a 20 W LED grow light and replace its stock controller with an
ESP32-C3 running ESPHome. The repository holds the bench measurements and circuit model, the
ESPHome / Home Assistant config, a custom 4-layer controller PCB (KiCad 10), a 3D-printable
enclosure (FreeCAD) and a SPICE verification suite.

The light is a **SENCHIKER 20 W, 24 V DC** floor-standing grow light with five brightness
levels and a 6/12/16 h timer. Its inline control box is built around an unmarked controller
IC. Probing the board showed that **pin 12 of that IC is a 3.3 V logic PWM at 24.87 kHz whose
duty cycle is the brightness command** (100 % at full, then 79.6 / 59.7 / 39.8 / 20.0 %), and
that the LED current follows it (0.6648 → 0.1432 A). An ESP32-C3 SuperMini can generate that
signal on GPIO4 with its LEDC peripheral, so the whole stock control box can be replaced by a
small carrier board: 24 V → 5 V buck, gate driver, low-side MOSFET, socketed ESP32-C3. ESPHome
then exposes the light to Home Assistant as `light.plant_light` with software brightness,
fades and (later) schedules.

![Working model of the plant-light dimmer: measured pin 12 path and inferred power stage](docs/circuit-working-model.png)

*Working model of the stock circuit (Figure 4 of the PWM guide): the 24 V adapter feeds the
control board; pin 12 outputs a 3.3 V, 24.87 kHz PWM whose duty is the brightness command; the
dashed control path to the switching stage and the stage's internal topology are inferred.*

## Results at a glance

Measured 2026-12-23 with an Owon VDS1022I scope and an Owon XDM1241 meter, LED panel connected
as the load. Levels count down from full brightness (L1 full … L5 minimum).

| Level | Pin 12 command (3.3 V logic) | LED output across the panel | LED current |
|---|---|---|---|
| L1 full | steady high (100 %) | steady DC, 23.92 V mean, no switching | 0.6648 A |
| L2 | 24.87 kHz, 79.6 % | not captured (see `FINDINGS.md` F-001) | 0.5468 A |
| L3 | 24.87 kHz, 59.7 % | 24.84 kHz, 63.4 % duty, 16.9–23.9 V | 0.4085 A |
| L4 | 24.87 kHz, 39.8 % | 24.85 kHz, 43.5 % duty, 16.7–23.9 V | 0.2735 A |
| L5 min | 24.87 kHz, 20.0 % | 24.85 kHz, 23.6 % duty, 16.7–23.9 V | 0.1432 A |

Full brightness is 23.92 V × 0.6648 A ≈ 15.9 W into the panel. The dimmed output switches at
the same ~24.85 kHz as the command; its voltage duty sits about 3.7 points above the pin 12
duty, consistent with a chopping stage with a short turn-off delay. The exact power-stage
topology (transistor, gate node) was not traced because the stock box is replaced entirely.
Details, evidence and the level-label correction for the phase-1 captures are in
[`docs/measurements-and-circuit.md`](docs/measurements-and-circuit.md) and
[`FINDINGS.md`](FINDINGS.md).

## What is in this repository

- **Measurements** — raw scope captures (`captures/`), the measurement index
  (`measurements.csv`), LED current per level (`current_levels.csv`) and evidence-backed
  findings (`FINDINGS.md`)
- **A PWM guide** — [`docs/pwm-guide.pdf`](docs/pwm-guide.pdf): 14 illustrated pages on PWM,
  the measured circuit and ESP32 dimmer code
- **ESPHome + Home Assistant** — [`esphome/plant-light.yaml`](esphome/plant-light.yaml):
  ESP32-C3 GPIO4 LEDC at the stock 24.87 kHz, gamma 2.2, 1 s fade, `ALWAYS_OFF` at boot,
  OLED status display on the module's internal I²C
- **Controller PCB, rev 6** — [`pcb/plantlight_controller/`](pcb/plantlight_controller):
  KiCad 10 project, 4-layer 84 × 42 mm board, LM2596S-5 buck, FAN3111E gate driver, IRLZ44N
  switch, socketed ESP32-C3 SuperMini (0.42" OLED variant), JLCPCB fab outputs and BOM
- **SPICE verification** — [`pcb/sim/`](pcb/sim): ngspice suite plus a 9-page report
  ([PDF](pcb/sim/report/plantlight-rev6-spice-simulation-report-2026-12-28.pdf)) covering the
  buck, gate drive, LED PWM and hot-plug inrush
- **Enclosure** — [`enclosure/`](enclosure): parametric FreeCAD case for the rev-6 PCB, plus
  the generator script for base and lid
- **Bench firmware** — [`firmware/pwm_sweep/`](firmware/pwm_sweep): PlatformIO Arduino PWM
  generator for scope tests without Home Assistant

## Schematic and board layout (rev 6)

![Controller schematic, rev 6](pcb/plantlight_controller/schematic.png)

*Schematic (KiCad 10, rev 6): 24 V input and protection, LM2596S-5 buck, FAN3111E gate driver,
IRLZ44N low-side switch, ESP32-C3 SuperMini sockets, test points.*

![Controller PCB layout, rev 6](pcb/plantlight_controller/layout.png)

*PCB layout, top view: red = front copper (F.Cu), blue = back copper (B.Cu), yellow =
silkscreen. The full 4-layer stack also has two internal planes (GND and +24 V) not shown here.*

## Repository layout

```
PROJECT.md                 working log: phases, hypotheses, next actions
FINDINGS.md                numbered, evidence-backed conclusions (F-001 … F-003)
measurements.csv           index of every scope capture (one row per capture)
current_levels.csv         LED current at the five stock levels
captures/                  raw scope exports (CSV), immutable, never edited
hardware/                  the light, board pinout, signal map, wiring rules
docs/                      measurement write-up, PWM guide (PDF), scope notes
esphome/                   ESPHome + Home Assistant config and deployment notes
firmware/pwm_sweep/        PlatformIO ESP32 bench PWM generator
pcb/                       KiCad 10 controller board + fab outputs, BOM, block diagram
pcb/sim/                   ngspice simulation suite, results and report
enclosure/                 parametric FreeCAD enclosure (base + lid)
scripts/                   capture analysis (Python 3 stdlib only)
notes/                     dated bench-session logs
```

## Quick start (no hardware needed)

```bash
git clone https://github.com/fstp/plantlight.git
cd plantlight

# Analyse a committed scope capture (stdlib Python only)
python3 scripts/analyze_capture.py captures/20261223-2107_p2_dim_L2_ch1.csv \
    --timebase 1e-4 --volt-div 1

# Prove the analysis toolchain without hardware: write a synthetic capture, then analyse it
python3 scripts/make_test_capture.py /tmp/test.csv
python3 scripts/analyze_capture.py /tmp/test.csv
```

The first command prints the phase-2 pin-12 measurement as JSON: 24.87 kHz, 79.6 % duty,
0.04–3.52 V. `analyze_capture.py` also reports rise/fall times and warns when a trace is
under-sampled.

### Run the SPICE simulation suite

```bash
cd pcb/sim
python3 run_sims.py               # ngspice 44+ and numpy; about 1.5 minutes
python3 report/make_figures.py    # regenerate the figures (matplotlib)
python3 report/build_report.py    # rebuild the PDF report (reportlab, pillow)
```

`run_sims.py` writes `results/summary.json` (its waveforms go to `/tmp` during the run); the
committed `summary.json` is the output of the current netlists. It calls the ngspice binary
named by `$NGSPICE` (the script's default is a local build path); set the variable to your
own ngspice if different.

### Regenerate the PCB block diagram

The README's circuit figure (`docs/circuit-working-model.png`) is extracted from the PWM guide.
The older rev-5 PCB overview (`pcb/block-diagram.svg`/`.png`) can be rebuilt with:

```bash
python3 pcb/block-diagram.py                      # writes pcb/block-diagram.svg
python3 -c "import cairosvg; cairosvg.svg2png(url='pcb/block-diagram.svg', \
    write_to='pcb/block-diagram.png', scale=1.5, background_color='#020617')"
```

### Read the guide

[`docs/pwm-guide.pdf`](docs/pwm-guide.pdf) explains what PWM is, how duty and frequency act
on an LED load, the measured stock circuit and how the ESP32 reproduces it.

## Building the hardware

### Controller PCB (rev 6)

The board replaces the stock control box completely: 24 V in → fuse, reverse-polarity diode,
TVS, LM2596S-5 buck to 5 V, ESP32-C3 SuperMini on two 1×8 sockets, FAN3111E gate driver and
IRLZ44N low-side switch for the LED panel. Status: **ERC 0/0, DRC 0 errors / 0 unconnected /
0 parity; designed and simulated, not yet ordered or built.**

- Project: [`pcb/plantlight_controller/`](pcb/plantlight_controller)
- Order files: [`pcb/plantlight_controller/fab/plantlight_controller-gerbers.zip`](pcb/plantlight_controller/fab/plantlight_controller-gerbers.zip)
  — 4 layers, 84 × 42 mm, 1.6 mm, HASL, 1 oz copper on all layers, min trace 0.15 mm, min via
  0.3 mm drill / 0.6 mm pad
- BOM and position files: `pcb/plantlight_controller/fab/plantlight_controller-bom.csv`,
  `plantlight_controller-pos.csv` (hand-solder build; 0805, TO-220, TO-263 and through-hole)
- Design notes, revision history, BOM with MPNs and the **bench checks required before
  powering**: [`pcb/README.md`](pcb/README.md)
- Schematic and layout: [`schematic.png`](pcb/plantlight_controller/schematic.png),
  [`layout.png`](pcb/plantlight_controller/layout.png) (see [above](#schematic-and-board-layout-rev-6);
  PDFs in `fab/`)

Do not power the board before working through the bench checks in `pcb/README.md`, and never
insert the ESP32-C3 module rotated 180° (it would put GPIO3 on +5 V, GPIO4 on GND and GPIO5 on
+3V3).

### Enclosure

Parametric two-part case for the rev-6 PCB (outer 104 × 52 × 39 mm, four M3 bosses, USB-C slot,
J1/J2 terminal windows, vent slots, J6 window, OLED window, BOOT/RST poke holes):

```bash
cd enclosure
freecadcmd enclosure.py     # writes base.stl / lid.stl
# Flatpak install instead: flatpak run --command=FreeCADCmd org.freecad.FreeCAD enclosure.py
```

Parameters, print settings (PETG, lid outer-face down) and the dimensions to verify on the real
parts before printing are in [`enclosure/README.md`](enclosure/README.md). Edit the
`Parameters` spreadsheet in `PlantLight_PCB_Enclosure.FCStd` and run the same script to change
the design.

### Firmware

**ESPHome (deployment target):** copy `esphome/plant-light.yaml` into your ESPHome config
directory next to a `secrets.yaml` that defines `wifi_ssid`, `wifi_password`,
`api_encryption_key`, `ota_password` and `plant_light_ap_password`, then:

```bash
esphome config plant-light.yaml
esphome compile plant-light.yaml
```

The image embeds the Wi-Fi credentials — do not share or commit the compiled `.bin` files.
First flash over USB-C (WebSerial from the ESPHome dashboard, or `esptool` at address `0x0`),
then add it in Home Assistant as an ESPHome device (`plant-light.local`). Step-by-step
instructions, the HA brightness table for the five stock levels and the OLED display notes are
in [`esphome/README.md`](esphome/README.md).

**Arduino bench firmware:** `firmware/pwm_sweep` is a serial-controlled PWM generator for
scope tests (`cd firmware/pwm_sweep && pio run -t upload`, ESP32-C3 / GPIO4, boots at 0 %).

### Tooling per task

| Task | Needs |
|---|---|
| Analyse captures | plain `python3` (stdlib only) |
| Capture from the scope | `uv sync` (Python 3.12+, pinned `vds1022` API) and an Owon VDS1022 / VDS1022I |
| SPICE simulations | ngspice 44+, numpy; matplotlib + reportlab + pillow for figures and report |
| ESPHome firmware | ESPHome + Home Assistant; a `secrets.yaml` |
| Arduino bench firmware | PlatformIO |
| PCB edits / fab | KiCad 10 |
| Enclosure | FreeCAD 1.1 |

## How the stock light was measured

- **Scope:** Owon VDS1022I, CH1, 10× probe. Pin 12 was probed against pin 11 (IC GND);
  LED output was probed across out+ / out− with the LED panel connected. Duty is always
  measured from 1 ms frames at 5 MSa/s (200 samples per 25 kHz period); 20 ms frames at
  250 kSa/s are under-resolved for duty.
- **Meter:** Owon XDM1241 in series with LED+ (DCI, auto 5 A range, 10 A socket).
- **Key bench facts:** the panel must be connected as the load, otherwise the output sits at a
  flat ~23.9 V DC at every setting; and the stock IC is unmarked — pins 4 (3.3 V), 5/6
  (crystal), 11 (GND) and 12 (PWM output) were identified by probing
  ([`hardware/wiring.md`](hardware/wiring.md)).

Measurement conventions used throughout the project:

- A number without its scope settings is not a measurement. Every row in `measurements.csv`
  carries timebase, V/div, channel, node, level and the capture file.
- Captures are append-only: re-analysis writes a new artefact, never an edited capture.
- Levels are numbered from full brightness: L1 full, L2 one minus press … L5 minimum. The
  phase-1 LED-output captures named `_L2`/`_L3`/`_L4` were actually L3/L4/L5 (see `FINDINGS.md`
  F-001); the true L2 LED output was never captured and L2 rests on the pin 12 duty and the
  current meter.
- Every claim in `FINDINGS.md` cites a capture file or a `measurements.csv` row.

## Documentation index

| Document | Contents |
|---|---|
| [`docs/measurements-and-circuit.md`](docs/measurements-and-circuit.md) | Phase 1–2 results, corrected level tables, circuit model, ESP32 hookup rules |
| [`docs/pwm-guide.pdf`](docs/pwm-guide.pdf) | Illustrated PWM guide: theory, measurements, circuit model, ESP32 fade code |
| [`FINDINGS.md`](FINDINGS.md) | F-001 (LED output), F-002 (pin 12 PWM command), F-003 (LED current) |
| [`hardware/wiring.md`](hardware/wiring.md) | Light identification, control IC pinout, signal map, ESP32 wiring rules |
| [`docs/scope-notes.md`](docs/scope-notes.md) | Capture naming, what to record, VDS1022I specifics, measurement pitfalls |
| [`pcb/README.md`](pcb/README.md) | Board design and revisions, reviews applied, BOM, fab outputs, bench checks |
| [`pcb/sim/README.md`](pcb/sim/README.md) | Simulation models, results and limitations |
| [`pcb/sim/report/plantlight-rev6-spice-simulation-report-2026-12-28.pdf`](pcb/sim/report/plantlight-rev6-spice-simulation-report-2026-12-28.pdf) | 9-page SPICE report with 9 figures |
| [`enclosure/README.md`](enclosure/README.md) | Enclosure parameters, printing, what to measure before printing |
| [`esphome/README.md`](esphome/README.md) | Flashing, Home Assistant integration, OLED display, brightness mapping |
| [`PROJECT.md`](PROJECT.md) | Working log: phases, hypotheses, next actions |
| `docs/owon-api.md`, `notes/` | Bench software notes and dated session logs |

## Safety

- The light runs from a 24 V DC adapter; work only on the isolated low-voltage side. If you
  touch anything on a mains primary side, use an isolation transformer or differential probe
  — the VDS1022I's USB isolation protects the PC, not the operator.
- Both scope channels share ground. Use one ground clip on the board GND (pin 11 / 24 V−),
  never on the PWM pin, +24 V or the mains side, and keep the 24 V secondary floating.
- Never drive the pin 12 node while the stock IC is still connected to it. Add a ~10 kΩ
  pull-down (high = on) and verify the node stays within 0–3.3 V before wiring the ESP32.
- Do not power the ESP32 from the stock HT7533-1 LDO (100 mA; Wi-Fi peaks exceed it). During
  bring-up power it from USB-C, and never connect the module's 5 V pin to both the board and
  USB at once (remove jumper J6 on the rev-6 carrier before flashing).
- On the rev-6 board the TO-220 tab (Q1) is the drain (LED_N potential) — do not ground it or
  fit a grounded heatsink.

## Status and next steps

- **Phases 1–2 (measuring the stock light): done.** Findings F-001 to F-003 above.
- **Phase 3 (ESP32 replacement): in progress.** ESPHome config compiled for the C3, waiting
  for the first USB flash, Wi-Fi join and Home Assistant discovery, then the safe-hookup check
  of the pin 12 node.
- **Controller PCB rev 6:** designed, DRC/ERC clean, SPICE-verified; not ordered or built yet.
  Open bench checks: LED− isolation from 24 V−, module pin order/row spacing and KF301 fit,
  first power-up sequence (J6 open), Wi-Fi range with Q1 beside the antenna.
- **Enclosure:** parametric design finished, not printed yet — measure the real socket stack
  (`socket_h`) and the OLED glass/button positions first.
- **Known refinements:** higher-Isat 68 µH inductor if the buck load grows, low-ESR C3 and
  bench check of TP7 ripple, ESPHome max-on timer, level calibration against the stock duties.

## Related

- [vdsscope](https://github.com/fstp/vdsscope) — Python capture/measure/plot toolkit for the
  Owon VDS1022(I) used to take the bench captures
- [OWON-VDS1022](https://github.com/florentbr/OWON-VDS1022) — scope Python API
  (`vds1022`, pinned in `pyproject.toml`)
- [ESPHome](https://esphome.io/) · [Home Assistant](https://www.home-assistant.io/)
