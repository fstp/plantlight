# Opus 5.6 review of the rev-5 enclosure — 2026-12-27

Reviewer: claude-opus-5-6 (Claude Code on the server), read-only pass over the staged
directory: enclosure.py, README.md, pcb/README.md, KiCad placement data, build log,
point-in-solid probes and STL renders. Raw answer below, then the disposition.

## Disposition

Applied (accepted):
- Must-fix 1: `socket_h` default 8.5 -> 11.0 (8.5 female socket + ~2.5 male header strip);
  USB-C slot centre z 20.3 -> 22.8, slot 17.3..28.3. Still a MEASURE item on real parts.
- Must-fix 2: `ensure_sheet()` now rebuilds the Parameters sheet every run — edited PARAM
  values kept and reported, DERIVED formulas refreshed, missing rows added. Verified by
  editing socket_h=9.0 in the saved FCStd and re-running (kept + slot moved), then restoring 11.
- Should-fix 1: added `edge_y` 3 mm; inner_w 48, outer 104 x 52 x 35; board at (10, 5);
  USB face now ~7.6 mm behind the outer wall.
- Should-fix 3: `j6_cy` 3.88 (J6 courtyard centre), J6 window 12 x 7.5 mm.
- Should-fix 4: `post_off = wall + post_d/2 - 1.1`; post fills the inner corner (no sliver).
- Should-fix 5: two 4 x 2 mm zip-tie slots through the floor inside each terminal window.
- Should-fix 6/7: check() gates against the lip bottom (base_h - plug_t - 1), post clearances
  for USB and both terminal windows, board-corner-to-post distance, boss pilot/floor seal,
  lid plate under the cbore, lid cutouts clear of the lip; RuntimeError in the GUI instead of
  SystemExit.
- Should-fix 9: README documents the sheet rewrite, saving before a terminal export, the new
  socket_h text; GUI run now calls doc.save() when the document has a filename.
- Nits: lip_gap 0.3; LED hole 6 mm; PARAMS notes for inlet_z / boss_pilot_depth corrected;
  README wording (bosses only in keep-outs); pcb/README rev-4 Q1 height 18-20 mm; brim note.

Alternative fix (finding accepted, different remedy):
- Should-fix 2 (`cbore_h = 0`): kept the 1.6 mm counterbore; the overhang was a print
  orientation issue — README now says print the lid inner-face down (counterbores open up).
- Should-fix 8 (remove lid vents): vents kept as default; `vent_n = 0` now documented as the
  sealed option and README says mount sheltered from drips.

Not done (nit, cosmetic):
- lip corner notch around the screw holes; 2 mm vertical corner radius (brim note instead).

## Raw review
The envelope, bosses and posts fit. The USB slot height is wrong by about one header-strip thickness, and the Parameters sheet can silently ignore edits to the script. I checked by arithmetic from the source, the placement file and the renders. I did not re-run FreeCAD or slice the STLs. Coordinates are enclosure mm unless marked "board".

## 1. Fit and interference
- **Board and bosses:** The Ø6.5 boss sits 0.75 inside the board edge and 0.25 inside the 7×7 keep-out. The 5 mm standoff clears trimmed THT leads.
- **Corner posts:** Board corner to post surface is 4.3 mm.
- **Post/wall cavity:** The inner corner (2,2) is 3.54 from the post centre, but the post radius is 3.5. That leaves a ~0.05 mm full-height sliver void behind every post.
- **Lid lip:** The lip bottom is at z 30 and the post top at 29.5, so they clear. The Ø3.4 screw holes cut the lip corners and leave a 0.55 mm sliver.
- **Tall parts:** Nothing hits the lid (underside z 32).
  - Q1 tops out at about z 28.6, leaving 3.4 mm.
  - C6 (10×16 can assumed) reaches about z 24.6. Its edge is about 1 mm from the H4 screw head.
  - The SuperMini top is about z 24.4 with the corrected stack (ask 3).
  - J5 and J6 are clear.

## 2. Fasteners

| Screw | Engagement | Spare depth | Result |
|---|---|---|---|
| M3×6, PCB | 4.4 mm | 0.6 mm | OK, 2 mm floor remains; M3×8 bottoms out |
| M3×12, lid | 8.1 mm (tip z 21.4, post top 29.5) | 2.9 mm | OK |

- **Counterbore:** The rim is 1.4 mm from the lid edge, with 1.4 mm of plastic under the head. A standard M3 pan head is up to 2.4 mm tall, so it stands about 0.8 mm proud.
- **0.5 mm post-to-lip gap:** Fine, because the lid seats on the wall rim.
- **Hardware list:** Correct. Hand-tighten only, since repeated lid removal will wear PETG threads.

## 3. Cutouts
- **USB z is wrong:** `socket_h` = 8.5 is only the female header body. A normally soldered module also has the ~2.5 mm plastic strip of its male header, so board to module is about 11.0.
  - The USB centre is then about z 22.8, not 20.3.
  - A 6.5 mm overmould spans 19.55–26.05 and hits the slot top at 25.8.
- **USB x and size:** x = 69.62 is right. 15×11 suits a normal overmould (about 12.4×6.5) once z is fixed.
- **USB depth:** With the pins centred on the module, the receptacle face is at about board y 2.6. That is **12.6 mm behind the outer wall face**. The overmould must be slim for that whole length, so short, bulky or right-angle plugs will not seat.
- **J1/J2 windows:** They cover the courtyards by 1.25 mm per side, and z 8.1–19.6 covers the block at 8.6–18.9. The terminal faces are about 14 mm (J1) and 12 mm (J2) in from the outside.
- **J6 window:** `j6_cy` = 2.6 is pin 1, not the jumper centre, which is about 3.87. The window clears the far courtyard edge by only 0.18 mm. The jumper is at least 15 mm below the lid top, so it needs tweezers or pliers.
- **Vents and LED hole:** Both are over the right parts and hit nothing. D4 is about 23 mm below the lid underside, so it is visible only from almost straight above.

## 4. Printability
- **Bridges:** The 14–15 mm window bridges are fine in PETG with slight sag. The lip prints upward without support.
- **Counterbore:** This breaks the no-support claim. With the lid face down, the Ø3.4 hole starts in mid-air over the Ø6.2 recess.
- **Lip gap:** 0.25 mm per side is workable but snug; 0.3 is safer from an unknown shop.
- **Small features:** The post cavity and lip slivers are the ones a shop's checker may flag.
- **Warping:** Sharp 104×62 corners invite lifting. Use a brim or a 2 mm vertical corner radius.

## 5. Robustness
- **Strain relief:** There is none, so a cable tug loads the terminals directly.
- **Water:** The vents and J6 window open straight above live electronics, next to plants being watered. Losses are small (ESP32-only buck load, Q1 about 18 mW), so the lid vents are probably unnecessary.
- **Wi-Fi:** No enclosure problem in plain PETG. Avoid carbon- or metal-filled filament.
- **Access:** The SuperMini buttons need the lid off. There is no wall mount or feet.
- **Measure before printing:** board to module PCB underside, module thickness, USB centre height, USB face to board edge, your cable's overmould, terminal height and Q1 height.

## 6. Script and docs
- **Stale sheet:** `ensure_sheet()` returns early if the sheet exists.
  - Edited `PARAMS` defaults or `DERIVED` formulas are ignored without warning, so a cutout stays in its old place.
  - A newly added parameter makes `read_params()` fail.
  - The README's "edits to `enclosure.py` apply immediately" is false for both tables.
- **Unsaved GUI edits:** The macro does not save the document, so a later terminal export uses the last saved numbers.
- **`check()` gaps:**
  - The USB and terminal tops are tested against `base_h - 1` (31), but the lip starts at 30.
  - The USB right limit uses the wall, not the post, so a slot can cut the post. There is no left limit.
  - J1 and J2 are each checked against one post only.
  - Nothing checks board-to-post clearance, boss pilot breaking through the floor, `lid_t - cbore_h`, or the J6, LED and vent positions.
- **`SystemExit` in the GUI:** A failed check probably closes FreeCAD and loses unsaved edits (not tested).
- **`post_off` ignores `wall`:** With `wall` ≤ 1 the posts only touch the walls or detach.
- **Wrong notes:**
  - `inlet_z` says "above the floor", but the code measures from the outside bottom. The slots start 2 mm above the floor, not 4.
  - `boss_pilot_depth` says it stops 1 mm above the floor. It stops at the floor surface.
- **Aliases:** The names and formulas resolve correctly, and the build log matches them.

## Verdict: do not print yet

**Must-fix**
1. `socket_h`: measure it, and use 11.0 rather than 8.5 until then. Set it **in the sheet**, not only in `PARAMS`.
2. `enclosure.py` `ensure_sheet()`: rewrite `DERIVED` on every run, add missing parameters, and print any sheet value that differs from its default.

**Should-fix**
1. `edge`: add `edge_y` = 3 for `inner_w` and `board_y`, keeping `edge` = 8 in X. USB depth drops to about 7.6 mm, outer width to 52 mm, and the posts still clear.
2. `cbore_h`: set to 0. M3×12 still engages 6.5 mm.
3. `j6_cy`: 3.87.
4. `post_off`: `=wall + post_d/2 - 1.1`, which closes the cavity.
5. `build_base()`: add two 4×2 mm zip-tie slots through the floor inside each terminal window.
6. `check()`: use `base_h - plug_t - 1` for the slot and window tops, and add the missing gates above.
7. `check()`: raise `RuntimeError` instead of `SystemExit` when `App.GuiUp`.
8. `build_lid()`: remove the lid vents, or state in the README that the box must be mounted sheltered from drips.
9. `enclosure-README.md`: say to save the FCStd before a terminal export, and correct the "apply immediately" and `socket_h` text.

**Nit**
1. `build_lid()`: notch the lip corners around the screw holes.
2. `lip_gap`: 0.3.
3. `led_d`: 6, or add a light pipe.
4. `PARAMS`: correct the `inlet_z` and `boss_pilot_depth` notes.
5. `enclosure-README.md`: "They stay inside the 7 × 7 mm keep-outs" should refer to the bosses only.
6. `pcb-README.md`: the rev-4 note says Q1 stands ~15 mm; change it to 18–20 mm.
7. `build_base()` / `build_lid()`: add a 2 mm vertical corner radius, or ask the shop for a brim.
