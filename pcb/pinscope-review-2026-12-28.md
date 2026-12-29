# Pinscope schematic review — plant-light controller rev 6 (2026-12-28)

Tool: Faradworks Pinscope schematic review (datasheet-backed), MPNs from
`parts-list-2026-12-27.md`.

## Inputs

- **Netlist:** `kicad-cli sch export netlist --format pads` from `plantlight_controller.kicad_sch`
  (42 parts, 20 nets parsed).
- **BOM:** 46 refs built from the board (`Reference`, `Value`, `Footprint`,
  `Manufacturer Part Number`, `LCSC`), MPNs from `parts-list-2026-12-27.md`.
- **Datasheets:** onsemi FAN3111E (for FAN3111ESX), TI LM2596 (for LM2596S-5.0/TR; pin-compatible
  standard part — HGSEMI's own PDF wasn't available), Infineon IRLZ44NPBF, Vishay SS32–SS36 (for
  SS34), Vishay SMBJ5.0A–188A (for SMBJ26A).

## Result — 5 findings (2 ERROR, 3 WARNING), cost $1.01, 0 ICs unreviewed

| # | Ref | Severity | Finding | Triage |
|---|---|---|---|---|
| 1 | U1 | ERROR | D1 (SS34) catch diode reversed — anode on /BUCK_SW, cathode on /GND | **False positive.** KiCad `Device:D_Schottky` has pin 1 = K, pin 2 = A; board pads show D1.1 = /BUCK_SW (K), D1.2 = /GND (A) → correct. Pinscope's extracted SS34 pintable numbers pin 1 = A / pin 2 = K (datasheet convention), mismatching KiCad's symbol pin numbers. |
| 2 | U1 | ERROR | D1 3 A rating below 1.3 × max load (assumes 3 A load) | **Not applicable.** The buck load is the ESP32-C3 module only (<0.6 A peak); 1.3 × 0.6 A = 0.8 A, SS34 3 A is ample. Pinscope read "LM2596 3 A" as the load. |
| 3 | U1 | WARNING | D6 (SMBJ26A) polarity — extracted pintable pin 1 = A on +24V | **Physical board correct, symbol ambiguity.** Schematic uses `Device:D_TVS` (bidirectional style, pins A1/A2); KiCad diode pads have pad 1 = cathode, and D6.1 = /+24V → cathode on +24V, anode GND. Optional cleanup (already an open item): swap to a unidirectional TVS symbol. |
| 4 | U1 | WARNING | C1/C6 35 V rating vs LM2596's "~1.5 × VIN" = 36 V recommendation | **Valid margin note.** 35 V is 1.46× 24 V; works (and C1/C6 are the picked 35 V parts) but slightly under the datasheet's informal 1.5× rule. 50 V parts are the next step if desired. |
| 5 | U2 | WARNING | IN+ abs max = VXREF+0.3 V = 3.6 V; violated only if GPIO4 is 5 V | **Resolved.** GPIO4 is an ESP32-C3 3.3 V GPIO; via R1/R5 the pin sees ~3.29 V. Keep J3.7 as a 3.3 V-only input. |

## Coverage confirmed (positive checks)

- **U2 FAN3111E**: E-variant pin assignment (IN+ input, XREF reference) correct; XREF 3.3 V within
  2–5 V; thresholds 60 %×3.3 V = 1.98 V vs ~3.29 V drive; decoupling C10/C4/C11/C3; R5 pull-down;
  R6 4.7 Ω gate resistor; R2 gate pull-down; Q1 low-side N-MOSFET; no floating pins.
- **U1 LM2596**: VIN 24 V within 40 V operating / 45 V abs max; input decoupling C1+C2+C6+C7;
  ON/OFF pin 5 on GND = enabled; FB pin 4 on +5V_BUCK correct for fixed 5 V; L1 68 µH ≥ 33 µH
  recommended for 24 V→5 V; output decoupling and C3 voltage (2×) OK; D2/D3/D5 roles recognised.

## Tool notes

- Fixed locally: Pinscope called `client.messages.stream(temperature=...)`, which anthropic SDK
  2.25.0 rejects with `TypeError: AsyncMessages.stream() got an unexpected keyword argument
  'temperature'` (sampling params removed from the 2.x SDK). Patch: don't add `temperature` in
  `backend/services/llm/anthropic_provider.py` (`complete()`).
- Pinscope's derating table came out incomplete for this KiCad export: net voltages weren't
  inferred (KiCad net names carry a leading `/`, e.g. `/+24V`), several passive `rated_voltage_v`
  were null, and C1 was skipped at `passive_resolve` (`Unsupported passive subtype for conversion:
  'passive'`, BOM value "100uF 35V" resolved to generic `passive`).
## Actions taken (2026-12-28)

- C1/C6 switched to 50 V parts: C1 → C54350333 (TOPAZ ELR1H101K081200Y, D8×12), C6 → C55265418
  (TOPAZ ELJ1H471M101600Y, D10×16); values, LCSC fields, BOM and schematic PDF regenerated.
- D6 symbol changed from bidirectional `Device:D_TVS` to unidirectional `Device:D_Zener`
  (pin 1 = K on +24 V, pin 2 = A on GND; netlist identical, ERC 0/0, DRC baseline 6 TestPoint
  lib warnings, 0 parity).
- Lesson recorded in skill `kicad-schematic-review`.

- Lesson: Pinscope is a strong datasheet-backed sanity check for ICs, but it does not know the
  actual load current and it assumes datasheet pin numbering for diodes — verify any discrete
  polarity/rating finding against KiCad symbol pin numbers (Device:D_Schottky pin 1 = K) and the
  real load before acting.
