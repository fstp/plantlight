# Opus 5.6 review — +5V_BUCK trace widths (2026-12-27)

Reviewer: claude-opus-5-6, read-only pass over `net-5Vbuck.md` (net extraction with every
segment's width/layer/length), `pcb/README.md` and the `.kicad_pcb` text.

## Verified outcome

- Width policy is normal and correct: width follows branch current.
- 0.80 mm trunk (L1.2 -> C3.1 -> D3.2): 2.0 A ampacity on 1 oz ext, carries 335 mA DC
  (Wi-Fi peak) and ~0.53 A instantaneous in L1->C3 with 0.39 A p-p inductor ripple; 13.1 mOhm,
  4.4 mV at 335 mA.
- 0.50 mm C4/TP7 branches: 1.45 A ampacity, mA-level loads.
- 0.25 mm chain: 0.87 A ampacity, carries ~2 mA (U2) + the LM2596 FB divider current.
  Correction to the brief: the LM2596S-5 FB pin regulates at 5.0 V and draws the internal
  divider current (~0.5 mA: 5 V / (7.6k + 2.5k) per the TI block diagram); the 10-50 nA
  "feedback bias current" spec applies to the adjustable version only. 28.1 mOhm x 2 mA =
  56 uV; FB current x ~34 mOhm = ~17 uV; total < 0.1 mV vs +/-200 mV tolerance.
- 0.15 mm chain: 0.60 A ampacity, 2 mA average; C10+C11 (1.1 uF) local reservoir gives
  48 nC/1.1 uF = 44 mV droop on the gate pulse; R6 4.7 R caps the pulse at ~1 A.
- FB sensing point at C3.1 is right; B.Cu run sits behind both inner planes.
- C3 -> D3 (12 mm, 7.4 mOhm) is outside the loop; 2.5 mV at 335 mA vs 0.3-0.4 V in D3.
- Verdict: WORKS AS-IS. Must-fix: none.

## Should-fix (APPLIED 2026-12-27, commit 1e1c919 — before the first order)

Applied on the rev-5 board: C10/C11 → U2.1 widened to 0.40 mm via (45.862,32.55) →
(43.85,32.55) → (43.85,34.39) → (45.962,36.5); 0.15 mm feed re-ended at (43.85,32.9248);
C10.1–C11.1 widened to 0.40 mm. DRC: 0 errors, 0 unconnected, 0 parity, 6 lib warnings
(unchanged); fab regenerated.

Original finding text:

C10 -> U2.1 is 6.4 mm of 0.15 mm trace looping around U2 pins 2/3 (~21 mOhm, ~2.6 nH trace,
4-5 nH loop) — the only place where 0.15 mm is the wrong choice, because it is the gate-pulse
decoupling loop. Minimal change: 0.40 mm F.Cu route
  (45.86,32.55) -> (43.85,32.55) -> (43.85,34.39) -> (45.96,36.50),
join the existing 0.15 mm feed at (43.85,32.92), widen C10.1 -> C11.1 to 0.40 mm.
Do NOT widen in place at y=32.92: 0.40 mm there leaves ~0.08 mm to the GND via at
(44.6,33.5) and U2.2. Rerun DRC after.
Deferred: PCB rev 5 is not yet ordered; decide whether to re-route before the first order.

## Nits

- +5V_MOD has a 2 um segment (49.5,3.54)-(49.5,3.538) inside C5's pad — harmless.
- A separate U2 feed from C3.1 would make FB a pure sense wire (~56 uV gain) — not worth it.
- Fault case: shorted U2/C10/C11 -> the 0.15 mm feed fuses (~1.5 A for 1 s) before F1 may
  blow; acceptable (sacrifices the feed, not the FB trace).

## Raw review
**Short answer for John:** yes, it works as-is, and no, the widths shouldn't all match. Width follows branch current: thick for the rail, thin for the sense wire and the ~2 mA driver feed. The one segment I'd improve is C10 → U2.1, which carries the gate-pulse current.

I checked coordinates and widths in the `.kicad_pcb`. I calculated the electrical figures by hand and did not run DRC. The inductance figures are estimates, because the file defines no stackup.

## 1. Width policy: normal and correct

Ampacity is IPC-2221, external layer, 1 oz, 10 °C rise.

| Width | Ampacity | Actual current | Margin | R and drop |
|---|---|---|---|---|
| 0.80 trunk | 2.0 A | 0.335 A DC, ~0.53 A peak in L1 → C3 (ripple ~0.39 A p-p) | 6x DC, ~4x peak | 13.1 mΩ, 4.4 mV |
| 0.50 C4/TP7 | 1.45 A | mA-level ripple; TP7 ≈ 0 | >100x | 6.8 mΩ, ≈ 0 |
| 0.25 chain | 0.87 A | ~2 mA + ~1 mA FB | ~300x | 28.1 mΩ to the via, <0.1 mV |
| 0.15 feed | 0.60 A | ~2 mA average | ~300x | 100 mΩ to the U2 tap, 0.2 mV |

- **Module drop:** FB senses at C3, so only C3 → D3 (12.0 mm, 7.4 mΩ) is outside the loop. That costs 2.5 mV at 335 mA, versus ~0.3–0.4 V in D3.
- **U2 path:** C3 → U2.1 is ~136 mΩ including the vias, or 0.27 mV at 2 mA. The 39.2 mm / 128 mΩ total in the brief includes the C10/C11 legs, which aren't in series with the feed.

## 2. Shared 0.25 mm chain: negligible effect

**Two corrections to the brief:**
- The LM2596S-**5** FB pin regulates at **5.0 V**. The 1.23 V reference sits behind an internal divider.
- FB current is therefore the divider current, roughly 0.5–1.2 mA. The nA figure applies to the ADJ version.

**DC error:**
- U2 feed: 2 mA × 28.1 mΩ = **56 µV**, or 11 ppm of 5 V (14 µV referred to 1.23 V).
- FB current: ~1.2 mA × 34 mΩ ≈ 41 µV.
- The total is ~0.1 mV, against a ±4 % (±200 mV) tolerance.

**Routing:**
- Sensing from C3's THT pad is the right place.
- The B.Cu run has both inner planes between it and the SW copper and L1. The via at (28.4, 17.2) is fine.
- An open anywhere in the FB path would drive the output towards 24 V. That is true of any FB trace, so check TP7 with J6 open, as the README already says.

**Gate pulses:**
- C10 + C11 are sufficient: 48 nC / 1.1 µF = **44 mV droop** (~50 mV with derating). VDD stays ≥ ~4.75 V even at a 4.8 V rail, above the 4.5 V minimum.
- R6 (4.7 Ω) caps the pulse at ≤1.06 A, so 1.4 A is never reached.
- The long feed (~20 nH, 0.13 Ω) carries only ~0.1–0.15 A of recharge current. That disturbs FB by ≲10 mV for under 0.5 µs, which is harmless.

**Weak spot:** C10 → U2.1 is **6.4 mm of 0.15 mm** trace looping around U2 pins 2 and 3. C11 is 8.6 mm away.
- It is ~21 mΩ and ~2.6 nH of trace, perhaps 4–5 nH for the whole loop.
- At ~1 A / 10 ns that gives ~0.3–0.5 V of brief VDD ringing.
- Heating is trivial (~30 mA RMS). It should still work, but this is the only place on the net where 0.15 mm is the wrong choice.

## 3. Same width everywhere? No

**Rule:** size each branch for its own current and drop. Use wide, short copper for the rail and for decoupling pulse loops. Use thin copper for sense and mA-level feeds. Widening the FB wire or the long U2 feed gains nothing.

**Minimal change (should-fix if you re-spin, not a blocker):** replace the 0.15 mm U2.1 → C10.1 segments with 0.40 mm F.Cu:
- (45.86, 32.55) → (43.85, 32.55) → (43.85, 34.39) → (45.96, 36.50)
- Widen C10.1 → C11.1 to 0.40 mm.
- Join the existing 0.15 mm feed at (43.85, 32.92).

This cuts 21 mΩ to ~8 mΩ and trace inductance by about a quarter. **Don't just widen in place:** at y = 32.92 a 0.40 mm track leaves only ~0.08 mm to the GND via at (44.6, 33.5) and U2.2. The route above leaves ~0.25 mm. Rerun DRC afterwards.

**Optional (nit):** give U2 its own feed from C3.1, so FB is a pure sense wire. The benefit is ~56 µV, so I wouldn't bother.

## 4. Anything else on the net

- **+5V_MOD stub:** it is actually (49.5, 3.54) → (49.5, 3.538), so 2 µm long rather than zero. It lies inside C5's pad and is harmless. Delete it if you like (nit).
- **D3:** orientation is correct, with the anode on +5V_BUCK and the cathode on +5V_MOD. The module sees ~4.6–4.7 V, or ~4.4 V worst case, which is enough for a 3.3 V LDO. D3 does not replace the "remove J6 for USB" rule.
- **C4/TP7:** fine. C4 is only an HF bypass, and C3 does the bulk filtering. TP7 is on a no-load branch, so it reads the rail accurately to within a few mV.
- **Fault case (nit):** a shorted U2, C10 or C11 could draw several amps from the buck. The 0.15 mm feed fuses at ~1.5 A for 1 s, and F1 may not blow first. That is acceptable, since it sacrifices the feed before the 0.25 mm FB trace.
- I found nothing on this net that would stop it working.

## Verdict: works as-is

- **Must-fix:** none.
- **Should-fix (next re-spin):** C10/C11 → U2.1 to 0.40 mm, using the route above.
- **Nit:** the 2 µm +5V_MOD stub; a separate U2 feed; the brief's FB description (5.0 V at the pin, ~1 mA, not 1.23 V and nA).
