# 2026-11-13 — the light is identified

- 2025-04-22 · "24V Grow Lights for Seed Start, LM281B+660nm Plant Lights for Indoor Plants, Full
  Spectrum LED Gear Lighting, High PPFD Grow Light and 5 Tier Dimmable 20W 350umol s/m²@Dist:15cm"
  · qty 1 · https://www.amazon.se/dp/B0DQGHC4B3

Listing (fetched 2026-11-13): **SENCHIKER Large 24V Indoor Grow Light, White 20 W** — telescopic
rod 55–178 cm on a 22 cm base (the "5 tier" in the order title is five *brightness steps*, not five
shelves), LUMILEDS 0.5 W full-spectrum + 660 nm, 105 µmol/s/m² at 30 cm, 24 V DC input,
6/12/16 h cycle timer, one multifunction button (short press cycles 5 levels, long press ramps
0–100 %), inline control box, 42 × 22 cm head.

Consequences for the plan:

- Phase 1 now has a fixed set of levels: the five button steps. Measure output at each.
- The long-press ramp means the IC generates intermediate duties itself — the ESP32 replacement
  should reproduce the five steps first, then may exceed them.
- The timer lives in the IC too; decide later whether the ESP32 replaces it (needs an RTC/NTP) or
  the timer stays as-is.
- The 24 V rail means the power stage is low-voltage: safe to probe, but the LEDs may be wired as
  several series strings — check the connector and the board's output topology.
