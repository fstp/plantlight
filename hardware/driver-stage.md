# Driving the panel from an ESP32 — circuit options

Status: design, not yet built. **Read `docs/measurements-and-circuit.md` first**: the stock
controller's output has been measured (24.85 kHz switching, pin 12 is a 3.3 V logic PWM at
24.87 kHz with duties 100/79.6/59.7/39.8/20.0 %). The stock box already contains the power
stage; phase 3 should reproduce the pin 12 command into the existing stage rather than assume
Option A is needed. The options below remain valid pending the power-stage topology trace.

## What we know / don't know

- Panel: 20 W, 24 V DC in, five brightness levels, four buttons (power, +, -, timer).
- Known from 2026-12-23 measurements: pin 12 is a 3.3 V logic PWM at 24.87 kHz with duty
  100 / 79.6 / 59.7 / 39.8 / 20.0 % at L1-L5; the LED output is switched at ~24.85 kHz
  between ~16.7 and 23.9 V when dimmed, steady 23.92 V DC at full brightness; LED current
  0.6648 / 0.5468 / 0.4085 / 0.2735 / 0.1432 A. See `docs/measurements-and-circuit.md`.
- Still unknown: whether the control box uses a low-side chopper, a buck/freewheel stage or
  something else, the gate node between pin 12 and the switch, and the LED string V_f.

Option A below assumed the panel is fed from a plain 24 V rail. The stock box already
contains a switching power stage, so the phase 3 plan is to reproduce the pin 12 command
into that stage rather than build a new panel driver. The options remain as fallback if the
power stage turns out unsuitable.

## Option A — low-side N-MOSFET chopping the LED return (primary design)

Use when the panel is fed from a plain 24 V rail (CV) and LED− is not bonded to 24 V−.

```
   +24 V ──[F1 1 A]──┬───────────────┬──────────┐
                     │               │          │
                   [C1 470 µF]     [D1 SS34]    │
                     │             cathode→+24V │
                     └───────┬───────┘          │
                             │                  │
                        ┌────┴────┐             │
                        │  LED    │             │
                        │  panel  │             │
                        └────┬────┘             │
                             │ LED−             │
                             ├──────────────────┤ (D1 anode)
                             │
                        ┌────┴────┐
   LEDC pin ──[R1 100 Ω]──┤ G   Q1  │  IRLZ44N (TO-220, 55 V) or AOD4184A (40 V, SMD)
                        │         │
             [R2 10 k]──┤ S       ├── D
                  │     └────┬────┘
                 GND         │
                             ├──[R3 0.1 Ω shunt]── GND ── ESP32 GND
                             └─────────────────────┘
```

Connections:

| From | To | Note |
|---|---|---|
| 24 V+ | LED panel + | through 1 A fuse |
| LED panel − | Q1 drain | |
| Q1 source | GND / shunt | star point back at the adapter's negative terminal |
| Q1 gate | LEDC pin (C3: GPIO4) via 100 Ω | 10 kΩ gate→source keeps it off during boot |
| C1 | across the 24 V rail at the FET | keeps the adapter from seeing hard pulses |
| D1 | cathode to +24 V, anode to drain | catches wire inductance when the FET opens |

Why low side: the gate is referenced to the ESP32's ground, so 3.3 V drives it directly, no gate
driver, no level shifting. At 0.83 A a logic-level FET dissipates tens of milliwatts.

PWM: 3.9 kHz, 10-bit LEDC is a sane default — above audible whine, low enough for clean edges with a
100 Ω gate resistor. 20 kHz also works if something in the setup objects to 4 kHz.

## Option B — the board is a constant-current driver with a DIM input

If phase 2 finds a driver IC with a DIM/EN pin (PWM or analog), **do not chop the 24 V input** to it
and do not switch its output: a CC driver's output capacitor charges to its open-circuit maximum
when the load disappears, which can exceed the cap's rating and confuse the loop.

Instead:

- PWM into DIM: 3.3 V logic through 100 Ω, common ground, same LEDC signal. Check the driver's DIM
  threshold and polarity (some are active-low, some need 2.5–5 V).
- Analog DIM (0–10 V or 0.5–2.5 V): RC low-pass the PWM (10 kΩ + 10 µF → ~1.6 Hz) and buffer with
  an op-amp (MCP6002 on 5 V) or a small level shifter; the RC alone is too weak to drive a DIM pin
  that sinks current.

## Option C — the LED cathodes must stay at ground (high-side switching)

Use a P-channel FET (e.g. IRF4905) with a small NPN/N-MOSFET level shifter, or an N-channel FET with
a bootstrap gate driver (IR2117 / TC4427 + bootstrap diode). Only worth it if the panel's LED− is
bonded to the chassis or to 24 V− and cannot be floated.

## BOM (Option A)

| Ref | Part | Why |
|---|---|---|
| Q1 | IRLZ44N (TO-220) or AOD4184A (TO-252) | logic-level, ≥40 V, ≥5 A |
| R1 | 100 Ω, 1/4 W | gate damping, keeps edges clean at 4–20 kHz |
| R2 | 10 kΩ | gate pull-down, FET off while the ESP32 boots |
| R3 | 0.1 Ω 1 % 1 W | current shunt for calibration (optional but do it) |
| C1 | 470 µF 35 V electrolytic | bulk at the rail |
| D1 | SS34 / SB540 | flyback for wire inductance |
| F1 | 1 A fuse + holder | protects the wiring, not the FET |
| — | screw terminal for the panel | do not solder directly to the stock connector |

## Wiring rules that actually matter

1. **Star ground.** FET source, C1 negative, shunt and the ESP32 ground meet at one point at the
   adapter's negative terminal. Ground bounce here shows up as jitter on the gate.
2. **Keep the gate loop short.** LEDC pin → R1 → gate, and R2 right at the gate-source pins.
3. **Check the panel first.** With the controller unplugged, measure resistance from LED− to the
   panel chassis and to the 24 V− pin. Anything near 0 Ω rules out Option A.
4. **Do not power the ESP32 from the 24 V rail** during bring-up; USB only, common ground.
5. **Fuse the rail.** A shorted FET on a 24 V/20 W supply is not dramatic, but the adapter will
   happily deliver enough to cook a trace.

## Firmware mapping

```c
ledcSetup(0, 3900, 10);        // 3.9 kHz, 10-bit  (core 2.x)
ledcAttachPin(LED_PIN, 0);     // LED_PIN: C3 GPIO4 (3.3 V logic)
ledcWrite(0, duty);            // 0..1023
```

The five stock levels become duty values measured in phase 1/2, stored in the `kLevels` table in
`firmware/pwm_sweep/src/main.cpp`. Long-press ramp becomes a timed increment.

## Bench test plan

1. **Dummy load first**: 24 V / 20 W lamp or a 24 Ω ≥25 W resistor instead of the panel.
2. Scope CH1 on the gate, CH2 on the drain. Check 0/3.3 V levels, edge shape, no ringing above 30 V.
3. Add the shunt, measure LED current vs duty (5 % steps). Expect near-linear; note where it bends
   (adapter burst mode, FET heating).
4. Only then the real panel, and compare the five stock levels against the same duty values.
5. Thermal check after 10 minutes at 100 %: FET and C1 should be barely warm at 0.8 A.

## Open questions after phase 2

- Is the stock output chopped at all, or clean DC with varying amplitude? **Answered
  2026-12-23:** it is switched at ~24.85 kHz between ~16.7 and 23.9 V when dimmed; steady
  DC at full brightness (F-001).
- Where does the button live? **Partly answered:** four tactile switches S1-S4 feed the
  stock IC; the IC owns the level state and generates the pin 12 PWM. Pin 12's destination
  node is still untraced.
- Does the control box contain an inductor (switching driver) or just a FET and resistors?
  Still open; need to trace pin 12 → power stage and inspect the board.
