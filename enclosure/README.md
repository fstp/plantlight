# Plant-light controller enclosure (rev-6 PCB)

Parametric two-part enclosure for the **rev-6 custom controller PCB**
(`pcb/plantlight_controller`, 84 × 42 mm, 4 layers) — the ESP32-C3 SuperMini
OLED module (24.9 × 20.5 mm, 17.78 mm rows) on sockets J3/J4 — its 0.42" 72×40 OLED is
visible through a window in the lid, LM2596S-5 buck, FAN3111E + IRLZ44N LED switch, J1 24 V in
(left edge in KiCad's top view), J2 LED out (right edge), USB-C at the top
edge and the J6 5 V jumper in the top-right corner — the exported enclosure is
the 180° in-plane rotation of that view (see the Coordinate note below).

One generator script builds both printable parts from a Parameters sheet:
a **base** (board bosses, corner lid posts, wall cutouts, zip-tie slots) and a
**lid** (3 mm plate, 2 mm locating lip, counterbored M3 screws, vent slots over
the buck, a window over J6 and a sight hole over the green LED).

This replaces the earlier ESP32-S3-DevKitC-1 + buck-module scaffold: the
rev-5 PCB integrates everything on one board with its own four M3 holes.
The design was reviewed by Claude Opus 5.6 (2026-12-27); the accepted findings
are folded in (USB-C stack height, asymmetric Y margin, J6 courtyard centre,
post corner fill, zip-tie slots, stronger check gates, sheet refresh). Rev 6
(2026-12-27): only the D4 LED sight-hole centre moved (70.8 → 71.5, D4 moved on
the OLED re-target board); USB-C slot X (59.62), J1/J2 windows and the J6 lid
window are unchanged — the socket row centre and J6 did not move. Then the
**OLED viewing window** was added to the lid (2026-12-27): 13.0 × 10.0 mm
centred on the module's 0.42" panel (board 59.62, 15.3 → exported enclosure
34.38, 20.3), 1.9/2.4 mm larger than the 9.196 × 5.18 mm active area per side
so the display stays readable at an angle across the 13.6 mm air gap to the
glass.

A second Opus 5.6 pass (2026-12-27, `review-oled-2026-12-27.md`) caught two
things, both fixed in the same pass:

- **The model was mirror-imaged relative to the PCB.** The KiCad board file is
  drawn Y-down (component-side view) while FreeCAD's top view is Y-up, so
  copying board coordinates straight in swapped left/right (USB slot at 69.62
  instead of 34.38, J1/J2 walls exchanged). Base and lid are now mirrored about
  X = `outer_l`/2 at the end of `main()`; the board is placed as a 180°
  in-plane rotation of KiCad's top view: exported **X = 104 − (10 + x_board) =
  94 − x_board**, **Y = 5 + y_board** (all coordinates below are exported).
- **The original 10 × 6 mm window was too small in use.** At 13.6 mm above the
  glass it only showed the whole display within ~1.4° of vertical; now 13 × 10
  mm (full display within ~6.5° sideways / ~8.3° lengthwise, ±40–50 mm of head
  movement at 300 mm). The aperture is now slightly larger than the 12 × 11 mm
  glass, so the glass edge and part of the COG band are visible — cosmetic.
  `oled_cy` 15.3 (drawing gives 15.035 with the glass centred; photos suggest
  the glass sits ~0.3 mm toward the far end). `check()` now gates the window
  against the module outline and the active area (≥ 1.5 mm margin per side)
  instead of the glass.
- Also from the review: lid print orientation corrected (outer face down, see
  Printing), lip ring notched at the four screws (no 0.4 mm slivers), README
  post height corrected to 31.5 mm.
- **BOOT/RST poke holes** added (2026-12-27, John): two Ø3.0 mm holes in the lid
  over the module's tact buttons at the far end — BOOT board (53.5, 24.1) and
  RST board (66.0, 24.1) → exported (40.5, 29.1) and (28.0, 29.1). Button
  centres were measured from the vendor diagram and the module photo (±0.4 mm;
  RST is the left button in the photo with USB down, BOOT right; in the KiCad
  view BOOT is left of the antenna). In the exported top view the holes sit
  2.0 mm above the OLED window (gated in `check()`: inside lip, inside module
  outline, ≥1.2 mm web to the window, ≥1 mm to the LED hole). Press with a
  non-metallic rod of ~2–2.5 mm (plastic stylus, toothpick, zip-tie end) —
  not metal: the button pins sit beside the resistor row and a paperclip can
  short it. The buttons are ~13 mm below the lid. `btn_hole_d` = 3.0 mm.
- **Engraved "B"/"R" labels** (2026-12-27): a 7 × 4.5 mm block letter, 1.0 mm
  stroke, 0.6 mm deep, cut into the **outer** lid face above each poke hole
  (0.7 mm gap; exported B x 38.25–42.75, R x 25.75–30.25, y 31.3–38.3; upright
  with the USB wall at the bottom). Engraved rather than raised on purpose:
  the lid prints outer-face down, so a recess opens at the bed and closes over
  a few short bridges, whereas raised letters would leave only the letter tops
  on the bed and the whole plate hovering 0.6 mm up. Third Opus 5.6 pass
  (`review-final-2026-12-27.md`): closure check all landed; it caught the
  raised-label printing conflict (now engraved), a coordinate-frame bug in the
  label gates (fixed: gates now use the board-frame centres), B reading as "8"
  and an R leg with 0.4 mm necks (new glyph polygons with clipped corners,
  waist notch and a solid diagonal leg), button Y 23.8 → 24.1, counterbore
  print note, and the non-metal button tool.

## Files

| File | Purpose |
|---|---|
| `enclosure.py` | the generator: parameters, geometry, STL export |
| `PlantLight_PCB_Enclosure.FCStd` | the FreeCAD document (Parameters sheet + Base + Lid) |
| `base.stl`, `lid.stl` | print-ready exports (git-ignored, written by the headless run) |

## Workflow

1. Open `PlantLight_PCB_Enclosure.FCStd` in FreeCAD.
2. Edit the **Parameters** spreadsheet, column B. Do not rename column A; the
   aliases are what the generator reads.
3. Run the macro: `Tools -> Macros -> rebuild_enclosure -> Execute`
   (the macro also fits the view and saves the document).
4. `File -> Export -> STL` for whatever you changed, or run the macro from a
   terminal to write `base.stl` / `lid.stl` in this folder:

```bash
cd ~/github/plantlight/enclosure
flatpak run --command=FreeCADCmd org.freecad.FreeCAD enclosure.py
```

The macro is symlinked into FreeCAD's macro directory
(`~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v1-1/Macro/rebuild_enclosure.FCMacro`),
so edits to `enclosure.py` apply immediately.

**How the sheet updates:** every run rebuilds the Parameters sheet from the
`PARAMS` / `DERIVED` tables in `enclosure.py`. Edited PARAM values are kept
(and reported when they differ from the default); DERIVED formulas are always
rewritten, so a changed formula reaches an existing FCStd. Save the document
before exporting from a terminal if you edited the sheet in the GUI.

## Default dimensions

- Outer **104 × 52 × 39 mm** (base 36 + lid 3), wall 2, floor 2, 1.6 mm PCB,
  5 mm standoff.
- Interior 100 × 48 × 34 mm; board at (10, 5) — 8 mm clear in X for the corner
  posts, 3 mm in Y so the USB-C plug reach stays short. Board holes (4,4)
  (80,4) (4,38) (80,38) → enclosure (14,9) (90,9) (14,43) (90,43) (unchanged
  by the mirror: the hole pattern is symmetric).
- **Coordinate note:** exported coordinates are the mirrored board frame
  (`X = 94 − x_board`, `Y = 5 + y_board`); the generator's PARAMS/DERIVED still
  use the un-mirrored board values (X = 10 + x_board) and the mirror is applied
  once in `main()`. In exported/FreeCAD top view (Y up) the USB wall is at the
  bottom, J1 (24 V in) is on the **right** wall and J2 (LED out) on the left —
  the physical handedness of the real board when held with USB toward you.
- Headroom over the PCB: **27.4 mm** = Q1's ≥22 mm plus a 4 mm top allowance
  (Q1 is ~18–20 mm standing). The generator refuses to build if a sheet edit
  drops it below 22.
- Board bosses Ø6.5 × 5 mm (screw pilots 2.5 × 5 mm, blind at the floor top);
  corner posts Ø7 × 31.5 mm, centre 4.4 mm from the corner, top 0.5 mm below
  the lid lip.
- Base cutouts:
  - **USB-C slot** in the bottom (−Y) wall, 15 × 11 mm, x = 34.38 (= 94 −
    59.62, the SuperMini row centre), z = 17.3–28.3 mm → USB-C centre at z 22.8
    = board top 8.6 + `socket_h` 11.0 + module 1.6 + receptacle 1.6.
  - **J1 window** (24 V in) right wall, 14 × 11.5 mm, centre y 32.75 (board
    y 27.75; courtyard 22.0–33.5, pins 25.5/30.5), z 8.1–19.6.
  - **J2 window** (LED out) left wall, 14 × 11.5 mm, centre y 26.75 (board
    y 21.75; courtyard 16.0–27.5, pins 24/19).
  - **Zip-tie slots**: two 4 × 2 mm slots through the floor inside each
    terminal window (centres 5 mm either side of the window centre, 3.5 mm
    from the inner wall) for a cable strain-relief tie.
  - **Inlet slots**: 5 × 2.5 × 5 mm low on both Y walls over the buck
    (exported x 49.75–72.25, z 4–9).
- Lid: 3 mm plate + 2 mm lip (`lip_gap` 0.3 mm), 4 counterbored M3 holes over
  the corner posts (with the lip ring notched around each screw), 5 vent
  slots (2.5 × 13 mm) over the buck (exported x 49.75–72.25), a 12 × 7.5 mm
  window over **J6** (exported 21.5, 8.88; board 72.5, 3.88), Ø6 mm sight hole
  over the green LED D4 (exported 22.5, 24.5; board 71.5, 19.5), two Ø3 mm
  **BOOT/RST poke holes** (exported 40.5, 29.1 and 28.0, 29.1; board 53.5,
  24.1 and 66.0, 24.1) with engraved 7 × 4.5 × 0.6 mm **"B"/"R" labels**
  above them (exported B x 38.25–42.75, R x 25.75–30.25, y 31.3–38.3), and a
  13 × 10 mm **OLED viewing window** centred on the
  module's 0.42" 72×40 panel (exported 34.38, 20.3; board 59.62, 15.3). The window is an open aperture
  (the display glass sits 13.6 mm below the lid; add a clear cover/tape if
  dust matters); it is larger than the 9.196 × 5.18 mm active area by
  1.9/2.4 mm per side. Set `vent_n` to 0 for a sealed lid and walls.
- The bosses sit inside the board's 7 × 7 mm pour keep-outs.

## Bill of materials

- 4 × M3 × 6 pan-head screws — PCB to the base bosses (2.5 mm pilot, 4.4 mm
  engagement; M3 × 8 would bottom out)
- 4 × M3 × 12 pan-head screws — lid to the corner posts (pilot depth 11 mm,
  8.1 mm engagement)
- 1–2 small plastic zip ties for the terminal-window slots (optional)
- no glands, no inserts; printed plastic + M3 screws

## Printing

- PETG, 0.2 mm layers, 3 perimeters, 15–20 % infill; add a **brim** —
  104 × 52 sharp corners like to lift.
- Base: print open side up (posts, bosses, walls vertical; window tops are
  14–15 mm bridges — fine in PETG).
- Lid: print **outer face down** on the bed. Printing it inner-face down would
  leave only the 2 mm lip ring touching the bed and bridge the whole
  95 × 43 mm underside 2 mm up — not printable. Outer face down puts the full
  plate on the bed; the lip ring builds up as an open wall, the engraved B/R
  labels open at the bed and close over short ~1 mm bridges (fine), and the
  vents / windows are open at the face. The four Ø6.2 × 1.6 counterbores are
  the exception: each leaves a 1.4 mm-wide annular ledge around the Ø3.4
  through-hole at 1.6 mm height, so add supports under those four ledges (or
  accept slight sag).
- `lip_gap` 0.3 mm clearance; if the shop prints tight/wide change `lip_gap`,
  not the shell.
- Vents open downwards onto live electronics: mount the box sheltered from
  drips/watering, or set `vent_n = 0`.

## Measure before printing

The defaults come from the KiCad rev-6 placement, not from a physical board
(the PCB is not built yet):

- `socket_h` **11.0 mm** = 8.5 mm female socket + ~2.5 mm male-header plastic
  strip under the SuperMini. Measure board → module PCB underside on the real
  parts; this sets the USB-C slot height (`usb_z` 22.8 → slot 17.3–28.3). If
  the measurement is larger, raise `inner_h` too if `check()` complains about
  the lip.
- `usb_cz` 1.6 mm (USB-C centre above the module PCB) and the module's
  USB-C overhang (~2 mm) are datasheet values.
- Module glass position and button centres: the vendor drawings do not dimension
  the panel or the BOOT/RST buttons. Measured from the product images: glass
  12 × 11 centred on the module (A.A centre 7.035 mm from the USB-side glass
  edge → board y 15.035; photos suggest the glass ~0.3 mm toward the far end →
  `oled_cy` 15.3); buttons at board (53.5, 24.1) BOOT and (66.0, 24.1) RST
  (±0.4 mm). Measure both on the real module (USB PCB edge → lit-area centre,
  and button centres) and adjust `oled_cy`, `boot_cx/cy`, `rst_cx/cy` — then
  print a thin lid-only fit test before the final lid.
- `win_h` 11.5 mm covers the 10.3 mm-tall MX126 terminal blocks; `j1_cy`,
  `j2_cy` are the courtyard centres from the KiCad file.
- If the board outline changes, edit `board_w`, `board_d`, `hole_inset`.

## Still open

- Wi-Fi: the antenna sits on the OLED SuperMini's far end (ceramic chip
  between the BOOT/RST buttons, board y ≈ 23.3–25.6; board copper keep-out
  y 21.6–27.5 in rev 6); the plastic box is transparent — range check still on
  the bench list. Avoid metal- or carbon-filled filament.
- USB-C plug reach: in rev 6 the module PCB USB edge is at board y 1.0
  (enclosure Y 6.0), i.e. 4 mm inside the inner wall face; the shell overhangs
  ~2.2 mm, so a standard ~6.5 mm plug nose passes the 2 mm wall and seats in
  the receptacle — check with the actual plug before the final print.
- Q1 tab is the drain; no heatsink, 27.4 mm headroom.
- Optional later: feet/wall-mount tabs; guide tubes under the button holes
  (Ø6/Ø3 × 8 mm) if a bare 3 mm plate is too shallow to guide a rod.
