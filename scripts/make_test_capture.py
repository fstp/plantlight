#!/usr/bin/env python3
"""Write a synthetic scope capture so the analysis toolchain can be tested
without any hardware attached. Default: 1 kHz, 30 % duty, 0-3.3 V, 2 % noise.

  make_test_capture.py /tmp/test.csv
  make_test_capture.py /tmp/test.csv --freq 25000 --duty 55 --rate 2000000
"""

import argparse
import math
import random


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--freq", type=float, default=1000.0)
    ap.add_argument("--duty", type=float, default=30.0)
    ap.add_argument("--rate", type=float, default=200_000.0, help="samples per second")
    ap.add_argument("--v-high", type=float, default=3.3)
    ap.add_argument("--v-low", type=float, default=0.0)
    ap.add_argument("--noise", type=float, default=0.02, help="fraction of Vpp")
    ap.add_argument("--cycles", type=float, default=20.0)
    args = ap.parse_args()

    period = 1.0 / args.freq
    n = int(args.rate * period * args.cycles)
    dt = 1.0 / args.rate
    pp = args.v_high - args.v_low
    high_frac = args.duty / 100.0

    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("time_s,voltage_v\n")
        for i in range(n):
            t = i * dt
            phase = (t % period) / period
            v = args.v_high if phase < high_frac else args.v_low
            v += random.uniform(-1, 1) * args.noise * pp
            fh.write(f"{t:.9f},{v:.6f}\n")
    print(f"wrote {args.out}: {n} samples, {args.freq:g} Hz, {args.duty:g} % duty")


if __name__ == "__main__":
    raise SystemExit(main())
