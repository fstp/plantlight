#!/usr/bin/env python3
"""Parametric 3D-printable enclosure for the rev-6 plant-light controller PCB.

Built for pcb/plantlight_controller (84 x 42 mm, 4-layer) with the ESP32-C3
SuperMini OLED module (24.9 x 20.5 mm, 17.78 mm rows) on sockets J3/J4, the
LM2596S-5 buck, U2/Q1 LED switch, the two KF301-compatible terminal blocks
(J1 24 V in on the left edge, J2 LED out on the right edge), the USB-C end of
the SuperMini at the top edge (module PCB edge at board y 1.0) and the J6 5 V
jumper at the top-right. The lid carries the vent slots over the buck, the J6
window, the D4 green LED sight hole and a 13 x 10 mm open viewing window over
the 0.42" 72x40 OLED panel (active area centre board 59.62, 15.3); the window
is ~1.9/2.4 mm larger than the 9.196 x 5.18 mm active area per side so the
screen stays readable at an angle across the 13.6 mm air gap to the lid, plus
two 3 mm poke holes over the module's BOOT and RST tact buttons (board
53.5/24.1 and 66.0/24.1, at the far end beside the antenna), each with an
engraved 0.6 mm deep block letter ("B"/"R") in the outer lid face (engraved,
not raised: the lid prints outer-face down, so an open recess closes over a
few short bridges instead of holding the whole plate off the bed).

Handedness: the KiCad board file is drawn Y-down (component side view), while
FreeCAD's top view is Y-up. The board is therefore placed in the enclosure
mirrored in X (a 180 deg in-plane rotation of the real board): exported
enclosure coords are X = outer_l - (wall + edge + x_board), Y = wall + edge_y +
y_board. Base and lid are built in the (un-mirrored) board frame used by all
PARAMS below and mirrored about X = outer_l/2 at the end of main().

Two ways to run it:

  headless (build, save, export STLs):
      flatpak run --command=FreeCADCmd org.freecad.FreeCAD enclosure.py

  from FreeCAD (GUI):
      open PlantLight_PCB_Enclosure.FCStd, edit the Parameters spreadsheet,
      then Tools -> Macros -> rebuild_enclosure (or the toolbar button).
      The sheet is rebuilt from the PARAMS/DERIVED tables on every run:
      edited PARAMS values are kept (and reported if they differ from the
      default), DERIVED formulas are refreshed, missing rows are added.
      A GUI run also re-fits the view and saves the document.

Dimensions come from the KiCad board placement: mounting holes at (4,4),
(80,4), (4,38), (80,38); J1 courtyard y 22.0-33.5 (pins 25.5/30.5); J2
courtyard y 16.0-27.5 (pins 24/19); SuperMini socket rows x 50.73 / 68.51 mm
(rev 6, row spacing 17.78, USB-C centre x = 59.62); J6 courtyard centre
(72.5, 3.88); D4 green LED at (71.5, 19.5); buck U1/L1 around x 22-44. Measure the real module + socket
stack before printing - see README.md.
All dimensions are millimetres.
"""

import os

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.realpath(__file__)) if "__file__" in globals() else os.path.expanduser(
    "~/github/plantlight/enclosure"
)
FCSTD = os.environ.get("ENCLOSURE_FCSTD") or os.path.join(
    HERE, "PlantLight_PCB_Enclosure.FCStd"
)

# name, default, unit, note
PARAMS = [
    ("wall", 2.0, "mm", "side wall thickness"),
    ("floor", 2.0, "mm", "floor thickness"),
    ("edge", 8.0, "mm", "board edge to inner wall, X (clears the corner posts)"),
    ("edge_y", 3.0, "mm", "board edge to inner wall, Y (keeps the USB-C plug reach short)"),
    ("board_w", 84.0, "mm", "PCB length (X)"),
    ("board_d", 42.0, "mm", "PCB width (Y)"),
    ("board_t", 1.6, "mm", "PCB thickness"),
    ("hole_inset", 4.0, "mm", "mounting hole centre from the board edge"),
    ("standoff_h", 5.0, "mm", "board bottom above the floor = boss height"),
    ("boss_d", 6.5, "mm", "mounting boss diameter (inside the 7x7 keep-out)"),
    ("boss_pilot_d", 2.5, "mm", "M3 pilot in the board bosses"),
    ("boss_pilot_depth", 5.0, "mm", "pilot depth (blind: stops at the floor top)"),
    ("inner_h", 34.0, "mm", "interior height; board_top + 22 mm for Q1 plus 4 mm top allowance"),
    ("post_d", 7.0, "mm", "corner lid-screw post diameter"),
    ("pilot_d", 2.5, "mm", "M3 pilot in the corner posts"),
    ("pilot_depth", 11.0, "mm", "corner post pilot depth (M3x12 screw)"),
    ("screw_clear", 3.4, "mm", "lid clearance hole for M3"),
    ("cbore_d", 6.2, "mm", "counterbore for an M3 pan head"),
    ("cbore_h", 1.6, "mm", "counterbore depth"),
    ("lid_t", 3.0, "mm", "lid plate thickness"),
    ("plug_t", 2.0, "mm", "lid locating lip thickness"),
    ("lip_gap", 0.3, "mm", "clearance of the locating lip to the inner wall"),
    ("usb_cx", 59.62, "mm", "SuperMini USB-C centre, board X (socket row centre)"),
    ("usb_w", 15.0, "mm", "USB-C wall slot width (plug overmould passes)"),
    ("usb_h", 11.0, "mm", "USB-C wall slot height"),
    ("socket_h", 11.0, "mm", "MEASURE: board to module PCB underside (8.5 socket + ~2.5 male header)"),
    ("module_t", 1.6, "mm", "SuperMini module PCB thickness"),
    ("usb_cz", 1.6, "mm", "USB-C receptacle centre above the module PCB"),
    ("j1_cy", 27.75, "mm", "J1 window centre, board Y (courtyard 22.0-33.5)"),
    ("j2_cy", 21.75, "mm", "J2 window centre, board Y (courtyard 16.0-27.5)"),
    ("win_w", 14.0, "mm", "terminal window width (J1, J2)"),
    ("win_h", 11.5, "mm", "terminal window height (block is 10.3 mm tall)"),
    ("win_z_below", 0.5, "mm", "window bottom below the board top"),
    ("tie_slot_x", 4.0, "mm", "zip-tie floor slot length (X), per terminal"),
    ("tie_slot_y", 2.0, "mm", "zip-tie floor slot width (Y)"),
    ("tie_off", 3.5, "mm", "zip-tie slot centre from the inner wall"),
    ("tie_spread", 5.0, "mm", "zip-tie slot pair half-spacing (Y) from the window centre"),
    ("vent_n", 5, "pcs", "vent slots per row (0 = sealed)"),
    ("vent_w", 2.5, "mm", "vent slot width"),
    ("vent_gap", 2.5, "mm", "gap between vent slots"),
    ("vent_len_y", 13.0, "mm", "lid vent slot length"),
    ("vent_cx", 33.0, "mm", "vent row centre, board X (over U1 buck)"),
    ("vent_cy", 16.0, "mm", "vent row centre, board Y"),
    ("inlet_h", 5.0, "mm", "side-wall inlet slot height"),
    ("inlet_z", 4.0, "mm", "inlet slot bottom above the outside bottom (floor is 2 mm)"),
    ("j6_win_w", 12.0, "mm", "lid window over the J6 5 V jumper, width"),
    ("j6_win_h", 7.5, "mm", "lid window over J6, height"),
    ("j6_cx", 72.5, "mm", "J6 courtyard centre, board X"),
    ("j6_cy", 3.88, "mm", "J6 courtyard centre, board Y"),
    ("led_d", 6.0, "mm", "lid hole over the D4 green LED"),
    ("led_cx", 71.5, "mm", "D4 centre, board X (rev 6 moved D4 to 71.5)"),
    ("led_cy", 19.5, "mm", "D4 centre, board Y"),
    ("oled_win_w", 13.0, "mm", "lid viewing window over the OLED, width (A.A. 9.196; 1.9 mm margin/side for the viewing angle)"),
    ("oled_win_h", 10.0, "mm", "lid viewing window over the OLED, height (A.A. 5.18; 2.4 mm margin/side for the viewing angle)"),
    ("oled_cx", 59.62, "mm", "OLED centre, board X (module/glass centre)"),
    ("oled_cy", 15.3, "mm", "OLED centre, board Y (A.A. centre: 15.035 if glass centred, ~15.3 if glass sits 0.3 mm toward the far end)"),
    ("btn_hole_d", 3.0, "mm", "lid poke hole over the BOOT/RST buttons (far end of the module)"),
    ("boot_cx", 53.5, "mm", "BOOT button centre, board X (left of the antenna in the KiCad top view)"),
    ("boot_cy", 24.1, "mm", "BOOT button centre, board Y (tact switch on the module far end; diagram/photo 23.6-24.1)"),
    ("rst_cx", 66.0, "mm", "RST button centre, board X (right of the antenna in the KiCad top view)"),
    ("rst_cy", 24.1, "mm", "RST button centre, board Y (tact switch on the module far end; diagram/photo 23.6-24.1)"),
    ("label_relief", 0.6, "mm", "engraved B/R label depth in the lid outer face (0.6 = 3 layers)"),
    ("label_gap", 0.7, "mm", "gap between a poke hole edge and its engraved label"),
]

# name, formula, unit, note  (formulas may reference the aliases above)
DERIVED = [
    ("inner_l", "=2*edge + board_w", "mm", "interior length (X)"),
    ("inner_w", "=2*edge_y + board_d", "mm", "interior width (Y)"),
    ("outer_l", "=inner_l + 2*wall", "mm", "outside length"),
    ("outer_w", "=inner_w + 2*wall", "mm", "outside width"),
    ("base_h", "=floor + inner_h", "mm", "base height, lid excluded"),
    ("board_x", "=wall + edge", "mm", "board bottom-left corner, X"),
    ("board_y", "=wall + edge_y", "mm", "board bottom-left corner, Y"),
    ("post_off", "=wall + post_d/2 - 1.1", "mm", "corner post centre from the outer corner"),
    ("post_h", "=inner_h - plug_t - 0.5", "mm", "post height from the floor"),
    ("board_top", "=floor + standoff_h + board_t", "mm", "top face of the PCB"),
    ("headroom", "=inner_h - standoff_h - board_t", "mm", "board top to lid underside (Q1 needs >= 22)"),
    ("usb_z", "=board_top + socket_h + module_t + usb_cz", "mm", "USB-C centre above the floor"),
    ("usb_z0", "=usb_z - usb_h/2", "mm", "USB slot bottom"),
    ("usb_xx", "=board_x + usb_cx", "mm", "USB slot centre, X"),
    ("j1_yy", "=board_y + j1_cy", "mm", "J1 window centre, Y"),
    ("j2_yy", "=board_y + j2_cy", "mm", "J2 window centre, Y"),
    ("win_z0", "=board_top - win_z_below", "mm", "terminal window bottom"),
    ("j6_xx", "=board_x + j6_cx", "mm", "J6 window centre, X"),
    ("j6_yy", "=board_y + j6_cy", "mm", "J6 window centre, Y"),
    ("led_xx", "=board_x + led_cx", "mm", "LED hole centre, X"),
    ("led_yy", "=board_y + led_cy", "mm", "LED hole centre, Y"),
    ("oled_xx", "=board_x + oled_cx", "mm", "OLED window centre, X"),
    ("oled_yy", "=board_y + oled_cy", "mm", "OLED window centre, Y"),
    ("boot_xx", "=board_x + boot_cx", "mm", "BOOT poke hole centre, X"),
    ("boot_yy", "=board_y + boot_cy", "mm", "BOOT poke hole centre, Y"),
    ("rst_xx", "=board_x + rst_cx", "mm", "RST poke hole centre, X"),
    ("rst_yy", "=board_y + rst_cy", "mm", "RST poke hole centre, Y"),
    ("vent_span", "=vent_n*vent_w + (vent_n-1)*vent_gap", "mm", "vent row span"),
    ("vent_x0", "=board_x + vent_cx - vent_span/2", "mm", "first vent slot, X"),
    ("vent_yy", "=board_y + vent_cy", "mm", "vent row centre, Y"),
    ("b_x1", "=board_x + hole_inset", "mm", "board boss X (left)"),
    ("b_x2", "=board_x + board_w - hole_inset", "mm", "board boss X (right)"),
    ("b_y1", "=board_y + hole_inset", "mm", "board boss Y (top)"),
    ("b_y2", "=board_y + board_d - hole_inset", "mm", "board boss Y (bottom)"),
]


def _v(x, y, z):
    return App.Vector(x, y, z)


def find_sheet(doc):
    for obj in doc.Objects:
        if obj.TypeId == "Spreadsheet::Sheet" and (
                obj.Name == "Parameters" or obj.Label.startswith("Parameters")):
            return obj
    return None


def ensure_sheet(doc):
    """Rebuild the Parameters sheet: keep edited PARAMS values, refresh DERIVED."""
    ss = find_sheet(doc)
    kept = {}
    if ss is not None:
        for name, default, unit, note in PARAMS:
            try:
                kept[name] = float(ss.get(name))
            except Exception:  # missing in an older sheet
                pass
        doc.removeObject(ss.Name)
    ss = doc.addObject("Spreadsheet::Sheet", "Parameters")
    ss.Label = "Parameters - edit column B, then run the macro"

    ss.set("A1", "parameter")
    ss.set("B1", "value")
    ss.set("C1", "unit")
    ss.set("D1", "note")

    row = 2
    for name, default, unit, note in PARAMS:
        value = kept.get(name, default)
        if name in kept and abs(kept[name] - default) > 1e-9:
            print("sheet: kept edited value %s = %s (default %s)" % (name, kept[name], default))
        ss.set("A%d" % row, name)
        ss.set("B%d" % row, str(value))
        ss.setAlias("B%d" % row, name)
        ss.set("C%d" % row, unit)
        ss.set("D%d" % row, note)
        row += 1

    row += 1
    ss.set("A%d" % row, "derived - do not edit")
    row += 1
    for name, formula, unit, note in DERIVED:
        ss.set("A%d" % row, name)
        ss.set("B%d" % row, formula)
        ss.setAlias("B%d" % row, name)
        ss.set("C%d" % row, unit)
        ss.set("D%d" % row, note)
        row += 1
    return ss


def read_params(ss):
    p = {}
    for name, default, unit, note in PARAMS:
        p[name] = float(ss.get(name))
    for name, formula, unit, note in DERIVED:
        p[name] = float(ss.get(name))
    p["vent_n"] = int(round(p["vent_n"]))
    return p


def build_base(p):
    L, W = p["outer_l"], p["outer_w"]
    outer = Part.makeBox(L, W, p["base_h"])
    inner = Part.makeBox(
        p["inner_l"], p["inner_w"], p["inner_h"] + 1,
        _v(p["wall"], p["wall"], p["floor"]),
    )
    shell = outer.cut(inner)

    # corner screw posts, fused into the walls and into the inner corner
    post_xy = [(x, y) for x in (p["post_off"], L - p["post_off"])
               for y in (p["post_off"], W - p["post_off"])]
    posts = [Part.makeCylinder(p["post_d"] / 2, p["post_h"], _v(x, y, p["floor"]))
             for x, y in post_xy]
    shell = shell.fuse(posts)

    # four board bosses under the PCB M3 holes
    boss_xy = [(x, y) for x in (p["b_x1"], p["b_x2"])
               for y in (p["b_y1"], p["b_y2"])]
    bosses = [Part.makeCylinder(p["boss_d"] / 2, p["standoff_h"], _v(x, y, p["floor"]))
              for x, y in boss_xy]
    body = shell.fuse(bosses)

    cutters = []

    # USB-C slot, -Y wall, aligned with the SuperMini USB-C
    cutters.append(
        Part.makeBox(p["usb_w"], p["wall"] + 2, p["usb_h"],
                     _v(p["usb_xx"] - p["usb_w"] / 2, -1, p["usb_z0"]))
    )

    # terminal block windows: J1 left wall, J2 right wall
    cutters.append(
        Part.makeBox(p["wall"] + 2, p["win_w"], p["win_h"],
                     _v(-1, p["j1_yy"] - p["win_w"] / 2, p["win_z0"]))
    )
    cutters.append(
        Part.makeBox(p["wall"] + 2, p["win_w"], p["win_h"],
                     _v(L - p["wall"] - 1, p["j2_yy"] - p["win_w"] / 2, p["win_z0"]))
    )

    # zip-tie slots through the floor, inside each terminal window
    tie_xl = p["wall"] + p["tie_off"]
    tie_xr = L - p["wall"] - p["tie_off"]
    for yy in (p["j1_yy"] - p["tie_spread"], p["j1_yy"] + p["tie_spread"]):
        cutters.append(
            Part.makeBox(p["tie_slot_x"], p["tie_slot_y"], p["floor"] + 1,
                         _v(tie_xl - p["tie_slot_x"] / 2, yy - p["tie_slot_y"] / 2, -1))
        )
    for yy in (p["j2_yy"] - p["tie_spread"], p["j2_yy"] + p["tie_spread"]):
        cutters.append(
            Part.makeBox(p["tie_slot_x"], p["tie_slot_y"], p["floor"] + 1,
                         _v(tie_xr - p["tie_slot_x"] / 2, yy - p["tie_slot_y"] / 2, -1))
        )

    # low inlet slots on both Y walls, under the buck
    for i in range(p["vent_n"]):
        x = p["vent_x0"] + i * (p["vent_w"] + p["vent_gap"])
        cutters.append(
            Part.makeBox(p["vent_w"], p["wall"] + 2, p["inlet_h"],
                         _v(x, -1, p["inlet_z"]))
        )
        cutters.append(
            Part.makeBox(p["vent_w"], p["wall"] + 2, p["inlet_h"],
                         _v(x, W - p["wall"] - 1, p["inlet_z"]))
        )

    # M3 pilot holes: corner posts (lid screws) and board bosses
    z0 = p["floor"] + p["post_h"] - p["pilot_depth"]
    for x, y in post_xy:
        cutters.append(
            Part.makeCylinder(p["pilot_d"] / 2, p["pilot_depth"] + 1, _v(x, y, z0))
        )
    zb = p["floor"] + p["standoff_h"] - p["boss_pilot_depth"]
    for x, y in boss_xy:
        cutters.append(
            Part.makeCylinder(p["boss_pilot_d"] / 2, p["boss_pilot_depth"] + 1,
                              _v(x, y, zb))
        )

    return body.cut(cutters).removeSplitter()


def build_lid(p):
    L, W = p["outer_l"], p["outer_w"]
    z0 = p["base_h"]

    plate = Part.makeBox(L, W, p["lid_t"], _v(0, 0, z0))

    # locating lip: a ring that drops into the base, lip_gap off the inner wall
    lo = p["lip_gap"]
    lip_out = Part.makeBox(p["inner_l"] - 2 * lo, p["inner_w"] - 2 * lo, p["plug_t"],
                           _v(p["wall"] + lo, p["wall"] + lo, z0 - p["plug_t"]))
    lip_in = Part.makeBox(p["inner_l"] - 2 * lo - 2 * p["plug_t"],
                          p["inner_w"] - 2 * lo - 2 * p["plug_t"], p["plug_t"] + 1,
                          _v(p["wall"] + lo + p["plug_t"], p["wall"] + lo + p["plug_t"],
                             z0 - p["plug_t"] - 0.5))
    lip = lip_out.cut(lip_in)
    # notch the lip ring around the four lid screws so no thin slivers remain
    # (the screw clearance holes cut through the lip at the corners)
    for x in (p["post_off"], L - p["post_off"]):
        for y in (p["post_off"], W - p["post_off"]):
            lip = lip.cut(
                Part.makeCylinder(p["screw_clear"] / 2 + 1.4, p["plug_t"] + 2,
                                  _v(x, y, z0 - p["plug_t"] - 1))
            )
    lid = plate.fuse(lip)

    holes = []
    for x in (p["post_off"], L - p["post_off"]):
        for y in (p["post_off"], W - p["post_off"]):
            holes.append(
                Part.makeCylinder(p["screw_clear"] / 2, p["lid_t"] + p["plug_t"] + 2,
                                  _v(x, y, z0 - p["plug_t"] - 1))
            )
            holes.append(
                Part.makeCylinder(p["cbore_d"] / 2, p["cbore_h"] + 1,
                                  _v(x, y, z0 + p["lid_t"] - p["cbore_h"]))
            )

    # lid vent slots over the buck
    for i in range(p["vent_n"]):
        x = p["vent_x0"] + i * (p["vent_w"] + p["vent_gap"])
        holes.append(
            Part.makeBox(p["vent_w"], p["vent_len_y"], p["lid_t"] + 2,
                         _v(x, p["vent_yy"] - p["vent_len_y"] / 2, z0 - 1))
        )

    # J6 5 V jumper access window
    holes.append(
        Part.makeBox(p["j6_win_w"], p["j6_win_h"], p["lid_t"] + 2,
                     _v(p["j6_xx"] - p["j6_win_w"] / 2, p["j6_yy"] - p["j6_win_h"] / 2, z0 - 1))
    )

    # D4 green LED sight hole
    holes.append(
        Part.makeCylinder(p["led_d"] / 2, p["lid_t"] + 2, _v(p["led_xx"], p["led_yy"], z0 - 1))
    )

    # OLED viewing window (0.42" 72x40 panel on the SuperMini OLED module)
    holes.append(
        Part.makeBox(p["oled_win_w"], p["oled_win_h"], p["lid_t"] + 2,
                     _v(p["oled_xx"] - p["oled_win_w"] / 2,
                        p["oled_yy"] - p["oled_win_h"] / 2, z0 - 1))
    )

    # BOOT / RST poke holes (press the module's tact buttons with a pin)
    for bx, by in ((p["boot_xx"], p["boot_yy"]), (p["rst_xx"], p["rst_yy"])):
        holes.append(
            Part.makeCylinder(p["btn_hole_d"] / 2, p["lid_t"] + 2,
                              _v(bx, by, z0 - 1))
        )

    return lid.cut(holes).removeSplitter()


def build_labels(p):
    """Cutter solids for the engraved block "B"/"R" labels above the BOOT/RST
    poke holes (7 x 4.5 mm, 1.0 mm stroke, `label_relief` deep).

    Built in EXPORTED coordinates (after the handedness mirror in main) so the
    letters read upright with the USB wall at the bottom. Engraved, not raised:
    the lid is printed outer face down, so a 0.6 mm recess opens at the bed and
    closes over a few short bridges, while raised letters would leave only the
    letter tops on the bed and the whole plate hovering 0.6 mm up."""
    L = p["outer_l"]
    d = p["label_relief"]
    h, w, s = 7.0, 4.5, 1.0
    z = p["base_h"] + p["lid_t"] - d

    def poly(pts, x0, y0):
        v = [_v(x0 + x, y0 + y, z) for x, y in pts]
        return Part.Face(Part.makePolygon(v + v[:1])).extrude(_v(0, 0, d + 1))

    def rect(a, b, c, e):
        return [(a, c), (b, c), (b, e), (a, e)]

    def y0(cy):
        return cy + p["btn_hole_d"] / 2.0 + p["label_gap"]

    # B: rectangle with clipped right corners and a waist notch, two 2.5 x 2.0 counters
    bx, by = L - p["boot_xx"] - w / 2.0, y0(p["boot_yy"])
    B = poly([(0, 0), (3.6, 0), (4.5, 0.9), (4.5, 2.9), (3.9, 3.5), (4.5, 4.1),
              (4.5, 6.1), (3.6, 7), (0, 7)], bx, by)
    B = B.cut(poly(rect(1, 3.5, 1, 3), bx, by)).cut(poly(rect(1, 3.5, 4, 6), bx, by))

    # R: bowl + stem + diagonal leg
    rx, ry = L - p["rst_xx"] - w / 2.0, y0(p["rst_yy"])
    R = poly([(0, 3), (3.6, 3), (4.5, 3.9), (4.5, 6.1), (3.6, 7), (0, 7)], rx, ry)
    R = R.cut(poly(rect(1, 3.5, 4, 6), rx, ry))
    R = R.fuse(poly(rect(0, s, 0, h), rx, ry))
    R = R.fuse(poly([(1.6, 3.2), (3.4, 0), (4.5, 0), (2.7, 3.2)], rx, ry))
    return Part.makeCompound([B, R])


def get_doc():
    if App.GuiUp:
        doc = App.ActiveDocument
        if doc is not None and doc.getObject("Parameters") is not None:
            return doc
        if os.path.exists(FCSTD):
            return App.openDocument(FCSTD)
        return App.newDocument("PlantLight_PCB_Enclosure")
    if os.path.exists(FCSTD):
        return App.openDocument(FCSTD)
    return App.newDocument("PlantLight_PCB_Enclosure")


def set_feature(doc, name, shape):
    obj = doc.getObject(name)
    if obj is None:
        obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    if App.GuiUp and obj.ViewObject is not None:
        obj.ViewObject.Visibility = True
    return obj


def report(name, shape):
    bb = shape.BoundBox
    print(
        "%-4s %.1f x %.1f x %.1f mm  volume %.1f cm3  valid=%s solids=%d closed=%s"
        % (
            name,
            bb.XLength, bb.YLength, bb.ZLength,
            shape.Volume / 1000.0,
            shape.isValid(), len(shape.Solids),
            all(s.isClosed() for s in shape.Solids),
        )
    )


def check(p):
    """Sanity gates; raise if a sheet edit broke a clearance."""
    errs = []
    L, W, H = p["outer_l"], p["outer_w"], p["base_h"]
    lip_inner = p["wall"] + p["lip_gap"] + p["plug_t"]
    top_limit = H - p["plug_t"] - 1.0          # stay 1 mm below the lip
    post_in = p["post_off"] + p["post_d"] / 2 + 1.0
    post_out_l = L - p["post_off"] - p["post_d"] / 2 - 1.0
    post_out_w = W - p["post_off"] - p["post_d"] / 2 - 1.0

    if p["headroom"] < 22.0:
        errs.append("headroom %.1f < 22 mm required for Q1" % p["headroom"])
    if p["usb_z0"] < p["board_top"] + 1.0:
        errs.append("USB slot bottom %.1f overlaps the board top %.1f" % (p["usb_z0"], p["board_top"]))
    if p["usb_z0"] + p["usb_h"] > top_limit:
        errs.append("USB slot top %.1f above %.1f (lid lip)" % (p["usb_z0"] + p["usb_h"], top_limit))
    if p["win_z0"] + p["win_h"] > top_limit:
        errs.append("terminal window top above %.1f (lid lip)" % top_limit)
    if p["usb_xx"] - p["usb_w"] / 2 < post_in or p["usb_xx"] + p["usb_w"] / 2 > post_out_l:
        errs.append("USB slot runs into a corner post")
    for nm, yy in (("J1", p["j1_yy"]), ("J2", p["j2_yy"])):
        if yy - p["win_w"] / 2 < post_in or yy + p["win_w"] / 2 > post_out_w:
            errs.append("%s window runs into a corner post" % nm)
    for bx in (p["board_x"], p["board_x"] + p["board_w"]):
        for by in (p["board_y"], p["board_y"] + p["board_d"]):
            for px in (p["post_off"], L - p["post_off"]):
                for py in (p["post_off"], W - p["post_off"]):
                    d = ((bx - px) ** 2 + (by - py) ** 2) ** 0.5
                    if d < p["post_d"] / 2 + 0.5:
                        errs.append("board corner (%.1f, %.1f) hits a corner post" % (bx, by))
    if p["floor"] + p["standoff_h"] - p["boss_pilot_depth"] < 1.0:
        errs.append("boss pilot breaks into the floor")
    if p["lid_t"] - p["cbore_h"] < 1.0:
        errs.append("counterbore leaves under 1 mm of lid plate")
    lim_l = lip_inner + 0.5
    lim_h = L - lip_inner - 0.5
    lim_w = W - lip_inner - 0.5
    j6 = (p["j6_xx"] - p["j6_win_w"] / 2, p["j6_xx"] + p["j6_win_w"] / 2,
          p["j6_yy"] - p["j6_win_h"] / 2, p["j6_yy"] + p["j6_win_h"] / 2)
    if j6[0] < lim_l or j6[1] > lim_h or j6[2] < lim_l or j6[3] > lim_w:
        errs.append("J6 lid window runs into the lip")
    if (p["led_xx"] - p["led_d"] / 2 < lim_l or p["led_xx"] + p["led_d"] / 2 > lim_h
            or p["led_yy"] - p["led_d"] / 2 < lim_l or p["led_yy"] + p["led_d"] / 2 > lim_w):
        errs.append("LED hole runs into the lip")
    ox0 = p["oled_xx"] - p["oled_win_w"] / 2
    ox1 = p["oled_xx"] + p["oled_win_w"] / 2
    oy0 = p["oled_yy"] - p["oled_win_h"] / 2
    oy1 = p["oled_yy"] + p["oled_win_h"] / 2
    if ox0 < lim_l or ox1 > lim_h or oy0 < lim_l or oy1 > lim_w:
        errs.append("OLED window runs into the lip")
    # Window must sit inside the module outline (board x 49.37-69.87,
    # y 1.0-26.0) and cover the 0.42" 72x40 active area 9.196 x 5.18 centred at
    # board (59.62, 15.3) -> x 55.02-64.22, y 12.71-17.89, with >= 1.5 mm
    # margin per side so the display stays readable across the 13.6 mm air
    # gap to the lid (Opus 5.6 OLED review 2026-12-27).
    if (ox0 - p["board_x"] < 49.37 or ox1 - p["board_x"] > 69.87
            or oy0 - p["board_y"] < 1.0 or oy1 - p["board_y"] > 26.0):
        errs.append("OLED window leaves the module outline")
    if (ox0 - p["board_x"] > 55.02 - 1.5 or ox1 - p["board_x"] < 64.22 + 1.5
            or oy0 - p["board_y"] > 12.71 - 1.5 or oy1 - p["board_y"] < 17.89 + 1.5):
        errs.append("OLED window does not cover the active area with 1.5 mm margin")

    def _ov(a, b):
        return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]

    if _ov((ox0, ox1, oy0, oy1), j6):
        errs.append("OLED window overlaps the J6 lid window")
    if p["vent_n"] > 0:
        vr = (p["vent_x0"], p["vent_x0"] + p["vent_span"],
              p["vent_yy"] - p["vent_len_y"] / 2, p["vent_yy"] + p["vent_len_y"] / 2)
        if _ov((ox0, ox1, oy0, oy1), vr):
            errs.append("OLED window overlaps the vent slots")
    # engraved B/R labels (board-frame coords here; the mirror in main only
    # flips the exported X, the label sits at the same board-frame x):
    # inside the lip, clear of the openings
    for nm, cx, cy in (("BOOT label", p["boot_xx"], p["boot_yy"]),
                       ("RST label", p["rst_xx"], p["rst_yy"])):
        lx0, lx1 = cx - 4.5 / 2.0, cx + 4.5 / 2.0
        ly0 = cy + p["btn_hole_d"] / 2.0 + p["label_gap"]
        ly1 = ly0 + 7.0
        if lx0 < lim_l or lx1 > lim_h or ly0 < lim_l or ly1 > lim_w:
            errs.append("%s runs into the lip" % nm)
        if _ov((lx0, lx1, ly0, ly1), (ox0, ox1, oy0, oy1)):
            errs.append("%s overlaps the OLED window" % nm)
        if p["vent_n"] > 0 and _ov((lx0, lx1, ly0, ly1),
                                    (p["vent_x0"], p["vent_x0"] + p["vent_span"],
                                     p["vent_yy"] - p["vent_len_y"] / 2,
                                     p["vent_yy"] + p["vent_len_y"] / 2)):
            errs.append("%s overlaps the vent slots" % nm)
        if (max(lx0 - p["led_xx"], 0.0, p["led_xx"] - lx1) ** 2 +
                max(ly0 - p["led_yy"], 0.0, p["led_yy"] - ly1) ** 2) ** 0.5 < p["led_d"] / 2 + 1.0:
            errs.append("%s too close to the LED hole" % nm)

    dxl = max(ox0 - p["led_xx"], 0.0, p["led_xx"] - ox1)
    dyl = max(oy0 - p["led_yy"], 0.0, p["led_yy"] - oy1)
    if (dxl * dxl + dyl * dyl) ** 0.5 < p["led_d"] / 2 + 1.0:
        errs.append("OLED window too close to the LED hole")

    # BOOT / RST poke holes: inside the lip, inside the module outline, clear
    # of the OLED window and the LED hole (>= 1.2 mm web)
    br = p["btn_hole_d"] / 2
    for nm, bx, by in (("BOOT", p["boot_xx"], p["boot_yy"]),
                       ("RST", p["rst_xx"], p["rst_yy"])):
        if (bx - br < lim_l or bx + br > lim_h or by - br < lim_l or by + br > lim_w):
            errs.append("%s poke hole runs into the lip" % nm)
        bxm, bym = bx - p["board_x"], by - p["board_y"]
        if bxm - br < 49.37 or bxm + br > 69.87 or bym - br < 1.0 or bym + br > 26.0:
            errs.append("%s poke hole leaves the module outline" % nm)
        # distance circle centre -> OLED window rectangle
        ddx = max(ox0 - bx, 0.0, bx - ox1)
        ddy = max(oy0 - by, 0.0, by - oy1)
        if (ddx * ddx + ddy * ddy) ** 0.5 < br + 1.2:
            errs.append("%s poke hole too close to the OLED window" % nm)
        if ((bx - p["led_xx"]) ** 2 + (by - p["led_yy"]) ** 2) ** 0.5 < br + p["led_d"] / 2 + 1.0:
            errs.append("%s poke hole too close to the LED hole" % nm)
    if p["vent_n"] > 0:
        if (p["vent_x0"] < lim_l or p["vent_x0"] + p["vent_span"] > lim_h
                or p["vent_yy"] - p["vent_len_y"] / 2 < lim_l
                or p["vent_yy"] + p["vent_len_y"] / 2 > lim_w):
            errs.append("vent slots run into the lip")
    for e in errs:
        print("CHECK FAILED:", e)
    if errs:
        if App.GuiUp:
            raise RuntimeError("enclosure checks failed: " + "; ".join(errs))
        raise SystemExit(1)


def main():
    doc = get_doc()
    ss = ensure_sheet(doc)
    doc.recompute()
    p = read_params(ss)
    check(p)

    print(
        "outer %.1f x %.1f x %.1f mm, interior %.1f x %.1f x %.1f mm, board top %.1f mm, headroom %.1f mm"
        % (p["outer_l"], p["outer_w"], p["base_h"] + p["lid_t"],
           p["inner_l"], p["inner_w"], p["inner_h"], p["board_top"], p["headroom"])
    )
    mx = lambda x: p["outer_l"] - x          # exported X = mirrored board-frame X
    print(
        "exported (mirrored X): USB slot x %.1f, z %.1f..%.1f;  J2 window y %.1f (left wall);  J1 window y %.1f (right wall);  "
        "J6 lid window (%.1f, %.1f);  OLED window (%.1f, %.1f) %.1f x %.1f;  LED hole (%.1f, %.1f);  "
        "BOOT/RST poke holes (%.1f, %.1f) and (%.1f, %.1f) %.1f dia"
        % (mx(p["usb_xx"]), p["usb_z0"], p["usb_z0"] + p["usb_h"],
           p["j2_yy"], p["j1_yy"], mx(p["j6_xx"]), p["j6_yy"],
           mx(p["oled_xx"]), p["oled_yy"], p["oled_win_w"], p["oled_win_h"],
           mx(p["led_xx"]), p["led_yy"],
           mx(p["boot_xx"]), p["boot_yy"], mx(p["rst_xx"]), p["rst_yy"], p["btn_hole_d"])
    )

    base = build_base(p)
    lid = build_lid(p)
    # handedness: mirror about X = outer_l/2 (see module docstring) so the
    # exported parts match the real board (KiCad Y-down top view -> FreeCAD Y-up)
    mp, mn = App.Vector(p["outer_l"] / 2, 0, 0), App.Vector(1, 0, 0)
    base = base.mirror(mp, mn)
    lid = lid.mirror(mp, mn)
    lid = lid.cut(build_labels(p))
    report("base", base)
    report("lid", lid)
    for name, shape in (("base", base), ("lid", lid)):
        if not shape.isValid() or len(shape.Solids) != 1:
            print("CHECK FAILED: %s is not a single valid solid" % name)
            if App.GuiUp:
                raise RuntimeError("%s is not a single valid solid" % name)
            raise SystemExit(1)

    set_feature(doc, "Base", base)
    set_feature(doc, "Lid", lid)
    doc.recompute()

    if App.GuiUp:
        try:
            import FreeCADGui as Gui

            view = Gui.ActiveDocument.ActiveView
            view.viewIsometric()
            view.fitAll()
        except Exception as exc:  # noqa: BLE001 - cosmetic only
            print("view fit failed:", exc)
        if doc.FileName:
            doc.save()

    if not App.GuiUp:
        doc.saveAs(FCSTD)
        print("saved", FCSTD)
        for name, shape in (("base", base), ("lid", lid)):
            path = os.path.join(HERE, name + ".stl")
            shape.exportStl(path)
            print("wrote %s (%d bytes)" % (path, os.path.getsize(path)))
    return doc


# FreeCADCmd executes the file with __name__ set to the module name, not
# "__main__", so run unconditionally (a FreeCAD macro behaves the same way).
main()
