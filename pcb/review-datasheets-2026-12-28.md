# Opus 5.6 review — component Datasheet properties (2026-12-28)

Task (John): add datasheet links for each component to its properties, have Opus 5.6 verify.

## What was written

`Datasheet` property set on 35 parts in both `plantlight_controller.kicad_sch` (placed symbols)
and `plantlight_controller.kicad_pcb` (footprints). Bare test pads TP1–TP7 and mounting holes
H1–H4 have no manufacturer part and stay blank. Staged for review (`BRIEF.md`, `links.md`, `pdfs/`, `pdf_evidence.txt`). Each URL was
fetched: HTTP 200, `%PDF`, first pages text-checked for the MPN/family.

## Review 1 — findings (`review.md`)

Verdict: **not ready** — must replace D1/D2/D3/D5: the Vishay SS32–SS36 sheet (88751) covers
the **SMC (DO-214AB)** package, not the SMA (DO-214AC) part in the BOM (KTP SS34, LCSC
C51883209). Everything else OK or acceptable:
- OK: C1–C8, C10–C12 (exact part/family sheets), D4, D6, F1, L1, Q1, R1–R6, U1, U2.
- Acceptable: C9 (DNP, YAGEO CC X7R family), J1/J2 (generic KF301 sheet), J3–J6
  (representative Samtec SSW/TSW sheets for the owned generic headers/sockets).
- Optional: change C3 value text to `220uF 16V`.
- Note: U2's symbol previously carried a FAN3111C datasheet default; its placed property is
  now the onsemi FAN3111E sheet (pin 4 = XREF).

## Applied fixes

- D1, D2, D3, D5 → KTP SS32–SS320 datasheet:
  `https://datasheet.lcsc.com/datasheet/pdf/771b6e7db14c05c6da0cb90a695d7ed5.pdf?productCode=C51883209`
  (PDF in staging `pdfs/ktp_SS34.pdf`: SS34 40 V 3 A, SMA DO-214AC, IFSM 80 A).
- C3 value text changed to `220uF 16V` in schematic, board, BOM, README.
- C9, J3–J6 kept as accepted; no other link changes.

## Review 2 — follow-up (`review_followup.md`)

Verdict: **D1/D2/D3/D5 replacement link is correct; datasheet links are ready to ship — no
link changes needed.** Opus correction to my notes: KTP SS34 Vf max is **0.55 V @3 A** (0.70 V
is the SS36 value) — updated in `parts-list-2026-12-27.md`. It also noted the SS34 average
current rating derates above ~75 °C ambient (125 °C Tj limit) — worth remembering for thermal
checks; D1/D5 dissipate only ~0.15–0.30 W at the simulated currents.

## Validation

ERC 0 / 0; DRC 0 errors / 0 unconnected / 0 schematic parity (6 TestPoint lib warnings);
PADS netlist unchanged (byte-identical); BOM regenerated and matches kicad-cli output;
schematic PDF/PNG regenerated.
