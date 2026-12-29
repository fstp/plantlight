# Plant-light controller: parts audit and shopping list (rev 6)

> LCSC part numbers picked for the rev-6 BOM (cheapest that work, Opus 5.6 reviewed):
> see `parts-list-2026-12-27.md`. The audit below is the stock check / what-to-buy summary.

Audit date: 2026-12-25 for the stock check; rows corrected for rev 6 on 2026-12-27 (module =
SuperMini **OLED** variant, C8 10 µF, C10/C11 swap, R5/R6 added). BOM:
`pcb/plantlight_controller/fab/plantlight_controller-bom.csv` (rev 6, Q1 = IRLZ44N).

Checked against the parts on hand.

## Already covered by stock

| Refs | Part | Source |
|---|---|---|
| Q1 | IRLZ44N TO-220 (1 needed) | 10-pack, 9 spare |
| J1, J2 | KF301-2P terminal blocks, 5.0 mm pitch | 100-pc KF301 kit (5.0 mm) |
| J3, J4 | 1x8 2.54 mm female sockets | Snapped from the 40-pin female strips in a 75-pc PCB kit |
| J5, J6 | 1x6 and 1x2 2.54 mm male headers | Snapped from the 40-pin male strips in the same kit |
| module | ESP32-C3 SuperMini **OLED** (0.42" 72×40) | owned; rev 6 socket is for the OLED variant — confirm the board in hand is that one (pin rows 17.78 mm, pin 1 2.2 mm from the USB PCB edge, antenna between BOOT/RST) |
| TP1-TP7 | test points | Bare 1.5 mm THT pads in the footprint, nothing to fit (header-pin loops optional) |
| C3 (stopgap) | 220 uF 10 V | a 500-pc electrolytic kit has 220 uF 10 V, generic 5x11 mm, 2 mm lead pitch. Not the low-ESR 8 mm part the BOM names; usable with the leads spread to 3.5 mm |

Not covered by the owned kits:

- Electrolytic kit: 100 uF tops out at 25 V and 470 uF at 16 V (standard 24-value 500-pc
  assortment), so no 35 V part for C1 or C6. Check the sleeves to confirm.
- All 0805 parts: the owned passive kits are through-hole only (ceramic P=5.08, 1/4 W metal
  film resistors, 3/5 mm LEDs, DO-41 diode kit with 1N5817/1N5819, not SS34).
- ICs: no FAN3111E and no LM2596S-5 IC (only 10 adjustable LM2596 modules).
- No SS34, SMBJ26A, 1206 fuse, 68 uH 7.3x7.3 inductor, 0805 LED, or 2.54 mm jumper shunt.

## To buy

### Semiconductors, magnetics, protection

| Refs | Part | Package / MPN | Fit | Buy |
|---|---|---|---|---|
| U2 | FAN3111E gate driver | FAN3111ESX (onsemi), SOT-23-5 | 1 | 2 |
| U1 | LM2596S-5.0 | TO-263-5 (TI LM2596S-5.0/NOPB or HTC LM2596S-5.0) | 1 | 2 |
| L1 | 68 uH inductor | Sunltech SLH0704S680MTT, 7.3x7.3x4.5 mm, IDC 0.90 A | 1 | 2 |
| D1, D2, D3, D5 | SS34 | SMA (DO-214AC), 40 V 3 A Schottky | 4 | 10 |
| D6 | SMBJ26A | SMB, 600 W TVS, 26 V standoff | 1 | 3 |
| F1 | 3 A slow-blow fuse | Bel Fuse 0685T3000-01, 1206, 1.64 A²s | 1 | 5 |
| D4 | Green LED | 0805 | 1 | 5 |

### Electrolytics (through-hole)

| Refs | Part | Footprint / example MPN | Fit | Buy |
|---|---|---|---|---|
| C1 | 100 uF 35 V low-ESR | D8 mm, P3.5 mm, e.g. Panasonic EEU-FR1V101 | 1 | 2 |
| C6 | 470 uF 35 V low-ESR | D10 mm, P5.0 mm, e.g. Panasonic EEU-FR1V471 | 1 | 2 |
| C3 | 220 uF 10 V low-ESR | D8 mm, P3.5 mm, e.g. Panasonic EEU-FR1A221 | 1 | 2 (recommended; kit part is a stopgap) |

### 0805 chip parts

| Refs | Value | Fit | Buy |
|---|---|---|---|
| C2, C4, C10, C12 | 100 nF 50 V X7R | 4 | 10 |
| C7 | 1 uF 50 V X7R | 1 | 5 |
| C11 | 1 uF 25 V X7R | 1 | 5 |
| C5, C8 | 10 uF 25 V X5R/X7R | 2 | 5 |
| R1 | 33 ohm 1 % | 1 | 5 |
| R2, R5 | 10 kohm 1 % | 2 | 10 |
| R3 | 1 kohm 1 % | 1 | 5 |
| R6 | 4.7 ohm 1 % | 1 | 5 |
| R4, C9 (DNP) | 10 ohm, 1 nF 100 V | 0 fitted | 5 each (optional spares for the snubber) |

### Mechanical

| Refs | Part | Fit | Buy |
|---|---|---|---|
| J6 | 2.54 mm jumper shunt (cap) | 1 | 2 |

### PCB

- Order 4 layers, 84 x 42 mm, 1.6 mm, HASL, 1 oz outer / 0.5 oz inner at JLCPCB from
  `pcb/plantlight_controller/fab/plantlight_controller-gerbers.zip` (minimum 5 boards).

## Before ordering / building

1. Check the electrolytic kit sleeves for 100 uF 35 V and 470 uF 35 V (expected absent).
2. Confirm the KF301 blocks in the kit are the 5.0 mm parts and fit the J1/J2 pads.
3. Find any 2.54 mm jumper shunts in the box; otherwise they are on the buy list.
4. Bench checks in `pcb/README.md` still apply: LED- isolation, OLED SuperMini fit (17.78 mm
   row spacing, pin-1 2.2 mm from the USB PCB edge, USB end to the top edge — never insert it
   180° reversed), KF301 fit, and the first power-up sequence (J6 open first).
