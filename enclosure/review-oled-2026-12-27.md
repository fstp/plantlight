# Opus 5.6 review — enclosure lid openings & OLED viewing window (2026-12-27)

Reviewer: Claude Opus 5.6 (read-only, `--allowedTools "Read,Grep,Glob"`, 24 turns).
Staged for review: `BRIEF.md`, `lid_layout.md`,
`enclosure.py`, `enclosure/README.md`, lid STL renders, module photos/pinout/dimension
drawing, the 0.42" panel (ZJY042-7240TSWEG01) mechanical drawing page + zooms and datasheet.

## Verdict (as returned)

**Don't print yet** — two must-fix findings: (1) the enclosure was mirror-imaged relative to
the real PCB; (2) the 10 × 6 mm window only shows the whole display from ~1.4° off vertical
because the glass sits 13.6 mm below the lid. Panel arithmetic confirmed to 0.1 mm.

## Disposition (all applied 2026-12-27 unless noted)

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | must-fix | **Mirrored layout.** KiCad board coords are Y-down (component-side view); copying them into FreeCAD (Y-up top view) swapped left/right: USB slot at 69.62 instead of 34.38, J1/J2 walls exchanged. | **Confirmed & fixed.** Checked the board file (J1 at 8.5, 25.5 = left, J2 at 78, 24 = right, USB edge y 1.0). `main()` now mirrors base and lid about X = `outer_l`/2: exported coords are X = 94 − x_board, Y = 5 + y_board (physical 180° rotation of the KiCad top view). Rebuilt: USB slot x 34.38, J1 right wall y 32.75, J2 left wall y 26.75, vents 49.75–72.25, J6 window (21.5, 8.88), OLED window (34.38, 20.3), LED hole (22.5, 24.5); point probes confirm base slot/wall windows and lid openings at the mirrored coordinates (old 69.62 is solid again). README/PROJECT/PCB README updated, coordinate mapping documented. |
| 2 | must-fix | **Window too small in normal use.** Margins 0.40/0.41 mm at 16.6 mm to the top rim allow only ±1.4° before an edge clips; at 5° you lose ~20 % of the height. Recommended 13 × 10 mm at `oled_cy` 15.3. | **Arithmetic verified & applied.** `oled_win_w` 10→13, `oled_win_h` 6→10, `oled_cy` 15.1→15.3; margins now 1.90 mm x / 2.41 mm y (~6.5°/8.3° full view, ±40–50 mm head movement at 300 mm). Sheet values edited headless to match. `check()` gates rewritten: window inside the module outline and ≥ 1.5 mm margin around the 9.196 × 5.18 A.A at (59.62, 15.3) — the glass/COG gate was removed since the larger aperture now shows the glass edge (cosmetic). |
| 3 | must-fix | **Lid print advice wrong.** Inner-face-down leaves only the 2 mm lip ring on the bed and bridges the 95.4 × 43.4 mm underside 2 mm up. | **Applied** — README printing section rewritten: print outer face down (full plate on bed; counterbores become four small Ø6.2 bridges, note supports/bridging; lip builds as an open wall). |
| 4 | nit | Screw holes cut the lip leaving ~0.4 mm slivers — notch the lip corners. | **Applied** — lip ring cut by Ø(3.4+2.8) cylinders at the four screw centres before fusing to the plate; probe: corner lip removed, side strips intact. |
| 5 | nit | README post height says 27.5 mm, code gives 31.5 mm. | **Applied** — README corrected to Ø7 × 31.5 mm. |
| 6 | should-fix | Measure the real module: USB-end edge → lit-area centre and `socket_h`, then set `oled_cy = 1.0 + distance`. | **Open — bench task** (already on the measure-before-printing list). |
| 7 | nit | BOOT/RST poke holes (positions estimated from photo), D4 light pipe, glazed wording. | BOOT/RST holes and light pipe **not applied** (button positions not measured; optional); "glazed by the glass" wording removed from the docstring/README (window is an open aperture, glass 13.6 mm below). |
| 8 | optional | `inner_h` 34 → 30 to shorten the viewing gap. | **Rejected** — the 4 mm top allowance is deliberate (user request; headroom 27.4 ≥ 22 mm for Q1). |
| 9 | note | Glass sits ~0.3 mm toward the far end (photo vs diagram disagreement), glass position not dimensioned by the vendor. | Recorded; `oled_cy` 15.3 hedges (15.035 centred / ~15.3 offset) and the 13 × 10 window absorbs ±1 mm. |

## Verified arithmetic

- A.A centre from panel far edge: 1.375 + 5.18/2 = 3.965 mm → 7.035 mm from USB-side glass
  edge → board y 15.035 if glass centred (drawing reading 0.875 / 1.375 confirmed by reviewer).
- Viewing angles: full display visible within atan(margin / 16.6 mm) from vertical:
  old 0.41/16.6 → 1.4°; new 1.902 & 2.41/16.6 → 6.5° / 8.3°.
- Lid volume after change: 16.0 → 15.8 cm³ (13 × 10 opening + lip notches; valid single closed
  solid); base 34.4 cm³ unchanged.

## Raw review (as returned)

# Review: OLED window and lid openings

**Verdict: don't print yet.** There are two must-fix issues:
1. **The enclosure looks mirror-imaged relative to the real PCB.** This affects both the base and the lid.
2. **The 10 × 6 window only shows the whole display from almost exactly straight on.** The glass sits 13.6 mm below the lid.

Your panel arithmetic is right to within 0.1 mm.

**What I couldn't check:** shell commands and PDF rendering were unavailable. I read image positions by eye (about ±2 px), didn't open the PDF itself, and didn't rebuild the model or probe the STL. My hand-calculated lid volume is about 16.0 cm³, which matches yours.

## 1. What the openings are for

| Opening | Purpose |
|---|---|
| 10 × 6 rectangle | View of the 0.42" OLED (`enclosure.py:339-344`) |
| 12 × 7.5 rectangle, near the edge | Access to the J6 5 V jumper (`:328-332`) |
| Ø6 round hole | View of the green D4 LED (`:334-337`) |
| 5 slots | Cooling for the buck converter (`:320-326`) |
| 4 corner holes | M3 lid screws |

The set of openings is sensible, with these limits:
- **J6:** the jumper is about 27 mm below the lid, so you need tweezers or the lid off.
- **D4:** the LED is about 30 mm below the outer face, so you only see it directly within about 6° of vertical. A light pipe would help.
- **BOOT/RST:** there is no access. The buttons are at about board (53.2, 24.0) and (66.0, 24.0), estimated from the photo. Two Ø3 poke holes would fit there.
- **Antenna:** it needs no opening in a plastic lid.
- **Glazing:** the window is an open hole. "Glazed by the module's own glass" (`:11-12`) is wrong, because that glass is 13.6 mm lower.

### Must-fix: mirrored layout
- The README puts USB on the top edge, J1 on the left and J6 at top-right. That is KiCad's component-side view, with **Y pointing down**.
- `enclosure.py:115-132` copies those coordinates directly into FreeCAD, where **Y points up** when viewed from above.
- Looking down at the model with the USB wall away from you, J1 (X = 0) is therefore on your **right**. On the real board it is on the left.
- Rotating the board can't fix this. With USB at the slotted wall, the connector lands at X = 104 − 69.62 = **34.38**, but the slot is at 69.62.
- `lid_topdown.png` is not Y-flipped as the brief says. It is the normal view from above.

This holds unless the coordinates were already converted from KiCad's convention, and nothing in the files suggests they were. To confirm, lay a 1:1 component-side PCB printout in the model.

The simplest fix goes after `build_base` and `build_lid` (`:492-493`):
```python
c, n = App.Vector(p["outer_l"]/2, 0, 0), App.Vector(1, 0, 0)
base, lid = base.mirror(c, n), lid.mirror(c, n)
```
Board coordinates stay valid, and exported X becomes 104 − X. The documented enclosure X values need updating.

## 2. Panel drawing
Your reading is **confirmed** [`panel_p4_left.png`]. Both dimensions start at the panel edge opposite the FPC: 0.875 to the V.A and 1.375 to the A.A.
- A.A centre from the far edge: 1.375 + 5.18/2 = **3.965 mm**
- A.A centre from the USB-side edge: 11.0 − 3.965 = **7.035 mm**
- With centred glass, the A.A spans board y 12.445–17.625, centred at **15.035**.
- The polariser ends at y 11.5 and the cap glass at y 11.0. Your 11.6 band edge is therefore slightly conservative.

## 3. Claims against the photos
**Orientation is confirmed.** There are 8 pads per side. V5 and 10 are at the USB end, 0 and 3 at the BOOT/RST end, and the FPC faces USB.

| | Scale from pads | Glass far edge | Implied A.A centre y |
|---|---|---|---|
| Photo | ~15.4 px/mm | board y 19.4–19.6 | 15.4–15.6 |
| Diagram | ~12.3 px/mm | board y 19.2–19.3 | 15.2–15.3 |

- **C1:** horizontal centring is good. Vertically, the glass appears to sit **about 0.35 mm toward the far end** (range 0.2–0.55). My confidence is low to moderate, because both images appear to show the same module picture and units may vary.
- **C2:** the arithmetic is correct for centred glass. My best estimate is y ≈ 15.3–15.4.
- **C3:** the horizontal margin is 0.402. The vertical margins are **0.345 (USB side) and 0.475 (far side)**, not equal. With a 0.5 mm glass shift, the far edge of the A.A is clipped by about 0.03 mm.
- **C4:** the A.A gate (`:442-443`) assumes a centre of 15.1, not 15.035. No gate considers viewing angle or handedness.

## 4. Size and position
**Straight on, it is just big enough.** If the hole prints 0.2 mm undersize, about 0.3 mm of margin remains. Module, panel and lid position errors could plausibly add up to 0.5 mm.

**In normal use, it is too small.** The outer rim is 13.6 + 3.0 = 16.6 mm above the glass:
- The full display is visible only within atan(0.41/16.6) ≈ **1.4°**. From 300 mm away, that is about ±10 mm of head movement.
- At 5° of vertical tilt you lose about 1.0 mm, or 20% of the height.
- At 10° you lose about 2.5 mm, or half the height.

**Recommended values:**

| Parameter | Now | New |
|---|---|---|
| `oled_win_w` | 10.0 | **13.0** |
| `oled_win_h` | 6.0 | **10.0** |
| `oled_cx` | 59.62 | 59.62 |
| `oled_cy` | 15.1 | **15.3** |

- The new window spans board x 53.12–66.12, y 10.3–20.3.
- From 300 mm, head movement improves to about ±49 mm vertically and ±41 mm horizontally.
- The trade-off is that the glass edge and part of the COG band become visible. That is cosmetic, and the 10 × 6 window also shows them at an angle.

**Two things will block this change:**
- The glass/COG gate (`:439-441`) will reject the new size. Remove it, and base the A.A gate on y 12.71–17.89 with at least 1.5 mm margin per side.
- Changing the defaults in `PARAMS` won't affect the existing FCStd, because `ensure_sheet` keeps the old sheet values (`:157-176`). Edit the sheet, or build to a new file.

**Optional:** `inner_h` 34 → 30 cuts the gap to 9.6 mm. By my arithmetic it passes the gates, with 23.4 mm headroom and the USB slot top at 28.3 against a 29.0 limit. Check why it was set to 34 first.

## 5. Mechanical and print

| Material left between window and | 10 × 6 | 13 × 10 |
|---|---|---|
| Vents | 10.4 mm | 8.9 mm |
| LED hole | 4.0 mm | 2.4 mm |
| J6 window | 4.8 mm | 2.7 mm |

- Both sizes are fine in a 3 mm plate, and the lip and posts are well clear. Avoid a wide chamfer on the LED side.
- **The README's print advice is wrong** (`:112-114`). With the inner face down, only the 2 mm lip touches the bed, leaving a **95.4 × 43.4 mm area unsupported** 2 mm up. Either use supports, or print outer face down and support the four small counterbores.
- The screw holes cut into the lip, leaving slivers about 0.4 mm thick. Notch the lip at the corners.

## 6. Action list
**Must fix**
1. Confirm the handedness, then mirror both base and lid.
2. Set the window to 13.0 × 10.0 at (59.62, 15.3), and update the gates and the saved sheet.
3. Correct the lid print orientation or support instructions.

**Should fix**
1. Measure the real module before the final print: USB-end PCB edge to the lit area's centre, plus `socket_h`. Then `oled_cy` = 1.0 + that distance.
2. Test the fit with a thin lid-only print.
3. Add a clear cover over the window if drips or dust matter.

**Nits**
- Add BOOT/RST poke holes and a D4 light pipe.
- Notch the lip corners.
- Correct the README post height: it says 27.5 mm, but the code gives 31.5 mm (`:118`).

