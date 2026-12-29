# Hardware

## The light — identified

| Field | Value |
|---|---|
| Product | SENCHIKER "Large 24V Indoor Grow Light", White 20 W |
| ASIN | [B0DQGHC4B3](https://www.amazon.se/dp/B0DQGHC4B3) (Amazon.se) |
| Bought | 2025-04-22 |
| Form | floor-standing, telescopic rod 55–178 cm, 22 cm base, 42 × 22 cm head |
| Light | full spectrum + reinforced 660 nm, LUMILEDS 0.5 W LEDs, 120° spread |
| Output | 20 W, 105 µmol/s/m² PPFD @ 30 cm, energy class E |
| Input | 24 V DC from an external certified adapter → ≈0.83 A at full power |
| Controls | inline control box with four tactile switches S1-S4 on a V1.2 (2023.12.11) PCB: power, +, -, timer 6/12/16 h; the round keypad pod is a loose overlay with no connector, so press the PCB switches directly when opened |
| Cable | runs outside the rod down to the control box |

The listing/review description ("one multifunction button, short press 5 steps, long press
stepless") does not match this unit: the bench found four switches S1-S4 (power, +, -, timer)
under a loose round keypad overlay. Five brightness levels were confirmed by pin 12 duty and
LED current (F-002, F-003); the long-press stepless behaviour was not tested.

**Input voltage:** the Amazon order (2025-04-22, ASIN B0DQGHC4B3) is the 24 V variant ("24V Grow
Lights for Seed Start ... 20W"), and the control board's HT7533-1 LDO takes 24 V down to 3.3 V
(bench note 2026-07-13). The adapter output has not been captured with the scope yet.

**Why this matters:** the four switches are read by the stock IC, which owns the level state,
the dimming PWM and the timer. Replacing it with an ESP32 means either emulating the buttons
into the original IC, or removing the IC and driving the power stage at the node pin 12
drives — the measurements in `docs/measurements-and-circuit.md` show the latter signal is a
24.87 kHz, 3.3 V logic PWM.

## Controller board — identified at the bench (2026-07-13)

| Field | Value |
|---|---|
| Board marking / revision | silkscreen V1.2, 2023.12.11 (bench photo 2026-12-23) |
| Stock IC part number | unmarked (no label) |
| IC package / pin count | package not recorded; pins 4, 5, 6, 11, 12 identified by probing |
| IC supply | HT7533-1 LDO, SOT89-3, steps 24 V down to 3.3 V |
| LED string (measured) | V_f _ V, rated current _ mA (still open; measured currents in `current_levels.csv`) |
| Output connector pinout | _fill in_ (pin 1 = ?, pin 2 = ?) |
| Button type | four tactile switches S1-S4: power, +, -, timer (bench 2026-12-23) |
| Timer | on the IC; button on the PCB, LEDs 6/12/16 (`V1.2` board) |

Photos and the bench analysis (2026-07-13) are kept with the project's private bench notes.

### Control IC pinout (bench discovery 2026-07-13)

| Pin | Function | Evidence |
|---|---|---|
| 4 | 3.3 V rail (HT7533-1 LDO output) | bench note 2026-07-13 |
| 5, 6 | crystal / oscillator | bench note 2026-07-13 |
| 11 | GND | bench note 2026-07-13 |
| 12 | PWM output | bench note 2026-07-13; scope-measured 2026-12-23: 3.3 V logic, 24.87 kHz, duty 100 / 79.6 / 59.7 / 39.8 / 20.0 % at L1-L5 (old DMM averages 2.32 V / 0.47 V are superseded and do not match) |

PWM capture hookup: CH1 probe tip on pin 12, ground clip on pin 11 (or the 24 V adapter
negative), 10x probe, 1 V/div (`range=10v,probe=10`), trigger CH1 rise at 1.65 V.
Pin 12 is on the 3.3 V domain (pin 4 is the LDO output), so a 10 V range is safe.

## Signal map (fill as measured)

| Node | Where | Expected | Measured |
|---|---|---|---|
| VIN | adapter input | 24 V DC | 24 V DC documented (listing + LDO input), not yet scope-measured |
| VCC | IC supply | 3.3/5 V | 3.3 V (pin 4, LDO output, bench note 2026-07-13) |
| DIM / GATE | IC → power stage | logic PWM | pin 12 PWM output, 3.3 V logic, 24.87 kHz, duty 100/79.6/59.7/39.8/20.0 % at L1-L5 (p2 captures 2026-12-23) |
| LED+ / LED− | output to string | CC, PWM-chopped | full brightness steady 23.92 V DC; dimmed 24.85 kHz switching between ~16.7 and 23.9 V; voltage duty 63.4/43.5/23.6 % at L3-L5 (L2 output not captured; L5 has two duplicate captures; p1 captures 2026-12-23, see level-label correction in `docs/measurements-and-circuit.md`) |

## ESP32 wiring (phase 3)

| ESP32 pin | To | Note |
|---|---|---|
| LEDC pin (C3 GPIO4) | node pin 12 drove (power-stage input) | 3.3 V logic (C3 is not 5 V tolerant); `firmware/pwm_sweep` is set to C3 / `esp32-c3-devkitm-1` / `LED_PIN=4`; add a ~10 kΩ pull-down (high = on); remove/isolate the stock IC first |
| GND | board GND (pin 11) | common ground, scope ground here too |
| 5V/VIN | not from pin 4, and never with USB-C plugged in | the HT7533-1 is a 100 mA LDO; power the C3 SuperMini from USB-C during bring-up and sequence power so its output is low before 24 V is applied |

The deployed ESPHome config is `esphome/plant-light.yaml` (C3 GPIO4, 24.87 kHz LEDC,
monochromatic light, HA entity `light.plant_light`); see `esphome/README.md` for flashing and
Home Assistant steps. The Arduino `firmware/pwm_sweep` is the serial bench generator.

Do not power the ESP32 from the 24 V rail directly or from pin 4. Keep the stock 24 V adapter
for the driver and feed the ESP32 separately (USB-C) during bring-up. On the ESP32-C3 SuperMini
GPIO2, GPIO8 and GPIO9 are strapping pins at reset (GPIO8 also drives the onboard LED, GPIO9 is
the BOOT button); GPIO18/19 are the USB-C D-/D+ and GPIO20/21 are UART0. GPIO4 is the first
choice; GPIO3, 5, 6, 7 and 10 are also free. Removing the stock IC also removes the buttons and
timer.
