# Scope notes — Owon VDS1022I

## Capture naming

```
captures/YYYYMMDD-HHMM_<phase>_<node>_<level>_<ch>.csv
captures/20261113-1420_p1_ledout_L3_ch1.csv
```

- `<phase>`: `p0` identify, `p1` LED output, `p2` IC→driver, `p3` ESP32.
- `<node>`: `ledout`, `dim`, `gate`, `vin`, `vcc`.
- `<level>`: `L1`..`Ln` for stock levels, `f1000-d30` for ESP32 settings.
- Keep the raw export name in the index row (`capture` column) even if the CSV is renamed.

## What to record with every capture

- timebase (s/div), V/div, probe attenuation (1x/10x), channel, trigger level
- supply voltage/current at that moment
- what the button/level state was, and whether the light was visibly at full/medium/low

Without these the trace is not repeatable.

## VDS1022I specifics

- 2 channels, 25 MHz bandwidth, 100 MSa/s (50 MSa/s with both channels).
- USB side is galvanically isolated — this protects the PC, not the user, and it does not
  isolate the two probe grounds from each other.
- Both channels share ground. Never clip two grounds to different potentials.

## Measurement pitfalls for this project

1. **Two frequencies on one trace.** A switching LED driver puts 20–200 kHz ripple on the
   output; PWM dimming puts a 100 Hz–10 kHz envelope on top. If the trace looks "thick", the
   envelope is the signal and the ripple is noise — measure the envelope (long timebase), then
   zoom to confirm the ripple frequency separately.
2. **Constant-current output.** With a CC driver, V_high may barely move between levels while
   the duty changes. That is expected and is itself a finding, not a failed measurement.
3. **Probe loading.** A 1x probe adds ~100 pF and can round off fast edges. Use 10x for anything
   above a few kHz and note the attenuation.
4. **Ground clip placement.** Clip to the board's ground, not to a random chassis point; on a
   floating supply the "ground" may sit at a non-zero potential.
5. **Trigger drift between levels.** Re-arm the trigger after each button press, or the capture
   can start mid-transition and the duty measurement will be wrong.
6. **Aliasing.** A 25 kHz PWM sampled at 100 kSa/s gives 4 points per period — useless for duty.
   Raise the sample rate (single channel) or lower the timebase, and check
   `sample_rate_hz` in the analysis JSON before trusting the number.
7. **Open-circuit output hides dimming.** With no LED panel on the output the stock controller
   reads a flat ~23.9 V DC at every brightness setting. Connect the panel as the load; the
   dimming then shows as a ~24.85 kHz switching waveform (16.7-23.9 V) whose duty changes.
8. **Use 1 ms frames for the stock output duty.** 20 ms at 250 kSa/s is only 10 samples per
   25 kHz period; a 1 ms frame at 5 MSa/s gives 200 samples per period and a stable duty number.
