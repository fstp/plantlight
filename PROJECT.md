# Project state

**Status:** phases 1 and 2 done (F-001, F-002, F-003 incl. LED current); summary in
`docs/measurements-and-circuit.md`; phase 3 ESP32 reproduction next — ESPHome config
`esphome/plant-light.yaml` compiled for the C3 on the server, waiting for first USB flash and
Home Assistant discovery
**Started:** 2026-11-13

## Goal

Replace the stock controller IC of the LED plant light with an ESP32 that reproduces the
IC's dimming signal, so brightness levels become software-controlled (and later schedulable).

## Hardware

| Part | Detail |
|---|---|
| LED light | SENCHIKER 20 W floor-standing grow light, 24 V DC, 5 levels + stepless dim, 6/12/16 h timer — ASIN B0DQGHC4B3, bought 2025-04-22 (`hardware/wiring.md`) |
| Controller board | inline control box, HT7533-1 LDO, unmarked MCU; pinout in `hardware/wiring.md` |
| Stock IC | unmarked (no label); pins 4, 5/6, 11, 12 identified by probing |
| Oscilloscope | Owon VDS1022I, 2 ch, 25 MHz, USB-isolated |
| Multimeter | Owon XDM1241, 55,000 counts; DCI auto 5 A range, red lead in the 10 A socket |
| Scope software | burken `~/github/OWON-VDS1022` — Java GUI + `vds1022` Python API (`docs/owon-api.md`) |
| MCU | ESP32-C3 SuperMini (target; RISC-V, 3.3 V logic, GPIO4 for LEDC); ESP32-S3-DevKitC-1-N16R8 also owned; S3 has no GPIO25. ESPHome config in `esphome/plant-light.yaml` (HA light `light.plant_light`); Arduino bench firmware env `esp32c3` / `esp32-c3-devkitm-1`, `LED_PIN=4` |

## Phases

**0 — Identify (done).** Photos of both sides of the controller, IC pinout, connector
inventory; LED string V_f and rated current are still open (`hardware/wiring.md` says
`_fill in_`). Output: `hardware/wiring.md`.

**1 — LED output vs power level (done; labels corrected 2026-12-23).** Scope on the LED output
at every button level. Record V_high/V_low, frequency, duty in `measurements.csv`.
The phase-1 captures labelled L2-L4 are actually L3-L5; the real L2 output was not captured.
See `docs/measurements-and-circuit.md` for the corrected table.
Question was: is dimming done by chopping the LED current (PWM) or by moving an analog
current setpoint? Answer: switching PWM at ~24.85 kHz.

**2 — PWM at the driver (done).** Probe pin 12 (IC output) against pin 11 GND. Record
frequency, duty, logic levels, rise/fall per level.
Question: what does the IC actually command, and at what voltage? Answer: 3.3 V logic PWM at
24.87 kHz, duty 100 / 79.6 / 59.7 / 39.8 / 20.0 %.

**3 — ESP32 replacement (next).** Deploy the ESPHome light (`esphome/plant-light.yaml`: C3
GPIO4, 24.87 kHz LEDC, gamma 2.2, 1 s fade, `ALWAYS_OFF` at boot) and add it to Home Assistant
as `light.plant_light`; see `esphome/README.md`. Verify the LED output matches the phase-1
captures and pin 12 duties (L2 has no LED output capture; check L2 by pin 12 duty and current),
then add levels the stock controller never had. `firmware/pwm_sweep` remains the serial bench
generator. Read the phase 3 warnings in `docs/measurements-and-circuit.md` first (isolate the
IC, pull-down, power sequencing, boot at 0 % duty, C3 pin choice).

## Hypotheses (status)

- H1 (supported): the output is switched; V_high stays ~23.9 V while the duty changes with
  level. LED current scales with the pin 12 duty (F-001 to F-003).
- H2 (resolved, different from expected): the board has four tactile switches (power, +, -,
  timer) read by the IC, not a single multifunction button; the ESP32 must emulate/replace
  the IC function.
- H3 (partly confirmed): pin 12 is a 3.3 V logic PWM and can drive a logic-level gate or DIM
  input; the actual destination node is not traced yet.
- H4 (ruled out): there is no low-frequency dimming envelope; the dimming is the duty of the
  ~24.85 kHz switching waveform itself.

## Next actions

1. Flash the compiled ESPHome image to the C3 over USB-C (ESPHome dashboard, device
   `plant-light`), let it join Wi-Fi,
   and add it to Home Assistant; see `esphome/README.md`. The image now includes the 0.42"
   SSD1306 status display (GPIO5 SDA / GPIO6 SCL, 0x3C): `WiFi OK/--`, `Dim nn%` (HA
   brightness) and `PWM nn%` (duty after gamma 2.2).
2. Wire safely: isolate IC pin 12, add the 10 kΩ pull-down, check the node 0–3.3 V, then
   GPIO4 -> pin 12 node and C3 GND -> pin 11; test HA light on/off/brightness/transition and
   compare the LED output/current with the five stock levels.
3. Trace the node between IC pin 12 and the power stage (gate/switch) per level if the stock
   power stage is kept; meter the LED string V_f and rated current (current per level is in
   `current_levels.csv`).
4. Custom controller PCB (`pcb/plantlight_controller`, KiCad 10): **rev 6, 4-layer, FAN3111E
   gate driver + IRLZ44N Q1, ESP32-C3 SuperMini OLED socket**. Rev 2 after the Opus post-layout
   review (stack F.Cu / In1.Cu GND plane / In2.Cu +24V plane / B.Cu; compact buck; hand-routed
   locked power; antenna + hole keepouts; 84 × 42 mm); rev 3 added **U2 FAN3111E** (SOT-23-5,
   GPIO4 → R1 33R → IN+, OUT → R6 4.7R → Q1 gate, R2 10k pulldown, VDD +5V_BUCK, XREF +3V3);
   rev 4 replaced Q1 with **IRLZ44N**; rev 5 applied the rev-4 review (J6 outside the module,
   R5 10k GATE_IN pulldown, Q1 moved down, C10/C11 swapped, antenna keep-out split).
   **Rev 6** re-targets the sockets to the 0.42" OLED SuperMini module (24.9 × 20.5 mm, rows
   17.78 mm, pin 1 at y 3.2, module outline x 49.37–69.87 / y 1.0–26.0): J3 → (68.51, 3.2),
   J4 → (50.73, 3.2); pin map J4.1 +5V_MODULE, J4.2 GND, J4.3 +3V3, J4.7 GPIO1, J4.8 GPIO0,
   J3.1 GPIO10, J3.7 GPIO4, J3.8 GPIO3 (J5.2/J5.3 swapped); antenna keep-out x 52.5–66.0,
   y 21.6–27.5 + pour-only surround to the module edge; C5/D3/R3/D4 moved, C8 → (54.0, 3.6)
   10 µF; all moved nets re-routed. Opus 5.6 rev-6 review applied same day (5V label → J4.1,
   keep-out/GPIO4, C8, J6 text, title blocks rev 6 + REV 6 silk, +5V_MOD straightened, jog
   cleanup, second +24V via); see `pcb/README.md` + `pcb/review-6-2026-12-27.md`. 46 footprints,
   29 nets, 188 segments, 40 vias; ERC 0/0, DRC 0 errors / 0 unconnected / 0 parity (6
   TestPoint lib warnings). Fab regenerated (rev 6): 4-layer Gerbers, PTH 84 (40 vias),
   BOM/pos/schematic PDF. Next: bench-check LED− isolation, module pin order/orientation,
   KF301 fit, Q1 headroom ≥22 mm and Wi-Fi range, then order at JLCPCB and build.
5. Enclosure (`enclosure/`, FreeCAD 1.1): parametric 3D-printable case for the rev-6 PCB —
   generator `enclosure.py` + `PlantLight_PCB_Enclosure.FCStd` (Parameters sheet, Base, Lid);
   outer 104 × 52 × 39 mm (34 mm interior, +4 mm top allowance), board on 4 M3 bosses, corner
   lid posts, wall cutouts for USB-C (top, x centre 59.62) and J1/J2 terminals, zip-tie slots,
   lid vent slots over the buck, J6 window, LED sight hole (D4 at 71.5, 19.5) and a 13 × 10 mm
   **OLED viewing window** over the module's 0.42" 72×40 panel (board 59.62, 15.3 → exported
   enclosure 34.38, 20.3). Reviewed by Opus 5.6 (2026-12-27, `enclosure/review-opus-5.6-2026-12-27.md`);
   a second Opus 5.6 OLED pass (`enclosure/review-oled-2026-12-27.md`) caught that the model was
   mirror-imaged vs the KiCad board (now mirrored in X in `main()`: exported X = 94 − x_board,
   Y = 5 + y_board; USB slot x 34.38, J1 right wall, J2 left) and that 10 × 6 was too small at
   the 13.6 mm viewing distance (now 13 × 10, AA margin 1.9/2.4 mm); lid print orientation and
   lip corner notches fixed. USB-C stack 11 mm (`socket_h`); rev-6 re-check done (only D4 hole
   moved). Lid also has two Ø3 mm BOOT/RST poke holes over the module's far-end tact buttons
   (board 53.5/24.1 and 66.0/24.1; exported 40.5/29.1 and 28.0/29.1) with engraved 7 × 4.5 ×
   0.6 mm "B"/"R" labels above them; final Opus 5.6 pass (`enclosure/review-final-2026-12-27.md`)
   closed the earlier findings, moved the labels to engraving (raise conflicts with outer-face-
   down printing), fixed the label gates and improved the glyphs. Exports base.stl / lid.stl
   headless (`flatpak run --command=FreeCADCmd … enclosure.py`).
   Before printing: measure the real SuperMini socket stack (`socket_h`) and the true glass
   position; see `enclosure/README.md`.

## Safety

If the controller has a mains input, the primary side is off-limits: work only on the
isolated low-voltage side, or use an isolation transformer / differential probe. The
VDS1022I's USB isolation protects the PC, not you.
