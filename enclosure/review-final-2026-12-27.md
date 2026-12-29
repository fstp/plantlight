# Opus 5.6 final enclosure review — closure + BOOT/RST poke holes + B/R labels (2026-12-27)

Reviewer: Claude Opus 5.6 (read-only, `--allowedTools "Read,Grep,Glob"`, 24 turns).
Staged for review: `BRIEF.md`,
`enclosure.py`, `enclosure_README.md`, `lid_layout.md` (exported geometry, build log, probes),
`review-oled-2026-12-27.md` (previous review), lid top render, STL label raster, module
photos/diagram button zooms.

## Verdict (as returned)

**Don't print the lid yet** — one must-fix: the raised B/R labels conflict with printing the
lid outer face down. All earlier must-fixes landed; both button holes are over the right
buttons; no geometry errors in the base (needs `socket_h` measured first).

## Disposition (all applied 2026-12-27)

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | must-fix | Raised labels hold the plate 0.6 mm off the bed when printed outer-face down (only ~24.5 mm² touches, 4860 mm² hovers). Engrave instead. | **Applied** — `build_labels()` now returns cutter solids and `main()` does `lid = lid.cut(build_labels(p))`: 0.6 mm deep engraving in the outer face (z 38.4–39), lid back to 104 × 52 × 5.0 mm, 15.7 cm³, valid single closed solid. Probes: stroke points at z 38.7 empty, z 38.0 solid; counters and plain lid solid at 38.7. |
| 2 | must-fix (within 1) | B reads as "8"; R leg joins through ~0.4 mm necks. | **Applied** — new glyph polygons: B 7 × 4.5 with clipped right corners + waist notch and two 2.5 × 2.0 counters; R with bowl, stem and solid diagonal parallelogram leg. STL top-face raster confirms "R" (left) and "B" (right) read correctly. |
| 3 | should-fix | Label check gates compared exported X with board-frame X. | **Applied** — gates now use `cx = p["boot_xx"] / p["rst_xx"]`, width 4.5, height 7.0. |
| 4 | should-fix | README counterbore print note wrong: each is a 1.4 mm ledge around an open hole, needs supports. | **Applied** — printing section rewritten (engraved labels bridge fine; four counterbore ledges need supports). |
| 5 | should-fix | Button tool advice: no paperclip (metal can short the resistor row); use non-metallic rod ~2–2.5 mm. | **Applied** — README hole section and measure list updated. |
| 6 | should-fix | Bench measurements: add lit-area centre and BOOT/RST button centres, then a thin lid fit test. | **Applied** — "Measure before printing" updated (glass 7.035 mm from USB edge → 15.3; buttons 53.5/24.1 and 66.0/24.1 ±0.4 mm; thin lid-only fit test). |
| 7 | nit | Button Y 23.8 → 24.1 (diagram ~24.1, photo ~23.9). | **Applied** — `boot_cy`/`rst_cy` 24.1, FCStd sheet edited headless; exported holes now (40.5, 29.1) and (28.0, 29.1). |
| 8 | nit | README said holes "below" the OLED window; exported view has them above. | **Applied** — wording corrected ("2.0 mm above"). |
| 9 | nit | README still said rev-5 placement; lid label listed as future option. | **Applied** — rev-6; optional list now feet/mount tabs + guide tubes. |
| 10 | optional | Ø6/Ø3 guide tubes under the button holes. | **Not applied** — noted as optional in README. |
| 11 | closure | Previous review: M1 mirror landed, M2 window landed, M3 print orientation landed (then broken by labels → fixed), N4 lip notch landed, N5 post height landed, N6 socket_h/glass measure still open, N8 inner_h rejected, N9 glass offset open/tolerable. | Confirmed by reviewer; remaining opens are bench tasks. |

## Verification after applying

- Rebuilt headless on burken: lid 104 × 52 × 5.0 mm, 15.7 cm³, valid=True solids=1 closed=True;
  base unchanged (34.4 cm³).
- Probes on the FCStd: engraved strokes cut at z 38.7 / solid at 38.0 (B stem, R stem), B/R
  counters solid at z 38.7, plain lid solid at 38.7, BOOT/RST holes open at (40.5, 29.1) and
  (28.0, 29.1).
- STL top-face raster: "R" left, "B" right, upright, clipped corners + waist notch; both
  glyphs fully formed.
- Reviewer could not run FreeCAD; its volume arithmetic (15.74 cm³) matches the build (15.7)
  and its closure table was checked against the updated source.

## Raw review (as returned)

# Final review: rev-6 enclosure

**Verdict: don't print the lid yet.** There is one must-fix: the raised B/R labels conflict with printing the lid outer face down. The earlier must-fixes have all landed, and both button holes are over the right buttons. I found no geometry errors in the base; it still needs `socket_h` measured first.

I had no shell access, so I didn't rebuild the model or probe the STL. My results come from reading the source, hand arithmetic and reading the images by eye (about ±2 px). The validity and probe results are yours. My hand-calculated lid volume is 15.74 cm³, which matches your 15.7.

## 1. Previous review items

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Mirrored layout | **Landed** | Both parts are mirrored at `enclosure.py:637-639`. All C1 coordinates check out as X = 94 − x, Y = 5 + y. |
| 2 | OLED window 13 × 10 at y 15.3 | **Landed** | Parameters `:113-116`, gates `:536-541`. Margins are 1.90 mm in X and 2.41 mm in Y. In `lid_top.png` it measures about 13.0 × 10.0. |
| 3 | Lid print orientation | **Landed, but broken by the labels** | README `:155` is right for a flat outer face, which the lid no longer has. |
| 4 | Lip slivers | **Landed** | The Ø6.2 notch (`:333-338`) removes the whole lip corner; its farthest point is 2.97 mm from the screw centre, inside the 3.1 mm radius. |
| 5 | Post height 31.5 mm | **Landed** | README `:112`; 34 − 2 − 0.5 = 31.5. |
| 6 | Measure `socket_h` and the lit-area centre | **Open** | `socket_h` is in the README's measuring list, but the lit-area centre is not. Add it. |
| 7a | BOOT/RST holes | **Landed** | See section 2. |
| 7b | "Glazed" wording | **Landed** | It is gone from the README and the docstring. |
| 7c | D4 light pipe | Not applied | Optional. |
| 8 | `inner_h` 34 → 30 | Rejected by you | No objection. |
| 9 | Glass offset of about 0.3 mm | **Open, tolerable** | The window absorbs it. |

## 2. New holes and labels

### C2: hole positions are good
| | Diagram | Photo | Model |
|---|---|---|---|
| BOOT x | 53.45 | 53.40 | 53.5 |
| RST x | 65.95 | 65.92 | 66.0 |
| y, from the USB edge | ~24.1 | ~23.9 | 23.8 |
| y, from the far edge (24.9 mm module) | ~24.3 | ~24.3 | 23.8 |

- **X** is within 0.1 mm.
- **Y** is probably 0.1–0.5 mm too low. I'd use **24.1** for `boot_cy` and `rst_cy`. The two methods disagree because the module measures only about 24.5 mm long in the images, against 24.9 nominal.
- **B and R are over the correct buttons.** With USB toward you, the photo shows RST on the left and BOOT on the right. The lid has R at x 28.0 and B at x 40.5.
- **Webs are fine:** 2.0 mm from each hole to the OLED window, and 2.48 mm from RST to the LED hole.

### C3: R is legible, but B reads as "8"
- **B:** in `label_tops.png` it is a plain rectangle with two square holes. It needs clipped right-hand corners and a waist notch.
- **R:** it reads correctly. The stepped leg joins through necks only about 0.4 mm wide, so a diagonal leg is better.
- **Render mismatch:** I can't see a B in `lid_top.png`, only the R outline. The STL raster shows both, so it is probably a render problem. Re-render to confirm.

### C4: raised labels don't work face down
- The letters would be the lowest 0.6 mm of the print. Only about **24.5 mm²** would touch the bed, while about **4,860 mm²** of plate would start 0.6 mm up in the air.
- This is the same failure as the earlier lip-down problem. The comment at `:394-396` is wrong on this point.
- **Engrave the letters instead.** Face down, a 0.6 mm recess is three layers with letter-shaped gaps, closed by easy 1 mm bridges.
- The lip notch prints fine. The labels are also well clear of the lip: they end at y 36.0, and the limit is 47.2.

### Label gates compare two coordinate frames
At `:554-572`, the label X is in exported coordinates (`outer_l - boot_xx`), but the window, vents and LED are in board coordinates. The gates therefore test the wrong places. The real clearances are fine: 5.7 mm from B to the OLED window and 4.5 mm from R to the LED hole.

### Pressing the buttons
- The buttons are about 13 mm below a 3 mm plate, so the hole barely guides a thin pin.
- The README suggests a paperclip (`:58`), but metal could short the resistor row beside the buttons. Recommend a non-metallic rod of about 2–2.5 mm.

## 3. Action list

### Must fix
**1. Engrave the labels.** In `main()`, change `:640` to:
```python
lid = lid.cut(build_labels(p))
```
Then replace the body of `build_labels()`. This is untested, and it also fixes the letter shapes:
```python
L, h, w, s, d = p["outer_l"], 7.0, 4.5, 1.0, p["label_relief"]
z = p["base_h"] + p["lid_t"] - d
def poly(pts, x0, y0):
    v = [_v(x0 + x, y0 + y, z) for x, y in pts]
    return Part.Face(Part.makePolygon(v + v[:1])).extrude(_v(0, 0, d + 1))
def rect(a, b, c, e): return [(a, c), (b, c), (b, e), (a, e)]
def y0(cy): return cy + p["btn_hole_d"] / 2 + p["label_gap"]
bx, by = L - p["boot_xx"] - w / 2, y0(p["boot_yy"])
B = poly([(0,0),(3.6,0),(4.5,.9),(4.5,2.9),(3.9,3.5),(4.5,4.1),
          (4.5,6.1),(3.6,7),(0,7)], bx, by)
B = B.cut([poly(rect(1,3.5,1,3), bx, by), poly(rect(1,3.5,4,6), bx, by)])
rx, ry = L - p["rst_xx"] - w / 2, y0(p["rst_yy"])
R = poly([(0,3),(3.6,3),(4.5,3.9),(4.5,6.1),(3.6,7),(0,7)], rx, ry)
R = R.cut(poly(rect(1,3.5,4,6), rx, ry))
R = R.fuse([poly(rect(0,s,0,h), rx, ry),
            poly([(1.6,3.2),(3.3,0),(4.6,0),(2.9,3.2)], rx, ry)])
return Part.makeCompound([B, R])
```
- The letters become 7 mm tall with strokes of about 1 mm, so the counters (2.5 × 2.0 mm) are large enough to stick to the bed. They still clear everything.
- The size is hardcoded here, so remove `label_h` and `label_stroke` or wire them back in.
- After the rebuild, expect a lid of **104 × 52 × 5.0 mm** and about 15.7 cm³. A height of 5.6 means the labels are still raised.
- **To drop the labels instead,** delete `:640`. Setting `label_relief` to 0 will probably make `makeBox` fail.

### Should fix
1. **Label gates:** use `cx = p["boot_xx"]` and `cx = p["rst_xx"]` at `:554-555`. For the new letters, also set the width to 4.6 and the height to 7.0.
2. **Counterbores:** use supports at all four. Each is a 1.4 mm ledge around an open hole, not a simple bridge as README `:158-160` says.
3. **Button tool:** replace the paperclip advice with a non-metallic rod.
4. **Bench measurements:** measure `socket_h`, the lit-area centre and the button centres. Then print a thin lid as a fit test.

### Nits
- Set `boot_cy` and `rst_cy` to 24.1. Edit the FCStd sheet too, because it keeps its old values.
- README `:56` says the holes are "below" the OLED window. In the exported view they are above it.
- README `:170` still says rev-5 placement, and `:194` still lists the lid label as a future option.
- Optional: add Ø6/Ø3 guide tubes 8 mm long under the button holes. They print upward without supports and end about 5 mm above the buttons.

## C5: ready to print?
- **Lid:** no. It is ready for a test print once the labels are engraved and the rebuilt STL is checked. Do the final print after the bench measurements.
- **Base:** yes, once `socket_h` is measured, because it sets the USB slot height.

**Not verified:** the KiCad source positions, `socket_h`, the true glass position, the button height, USB plug reach, and whether your actual module matches the vendor images.

