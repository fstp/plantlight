#!/usr/bin/env python3
"""Measure one scope trace: levels, frequency, duty, edge times.

Reads any two-column time/voltage CSV (Owon VDS1022I export, or the output of
make_test_capture.py). Prints JSON. With --append-index it also appends one
row to measurements.csv, which is the project's index of every measurement.

Stdlib only: this has to run on a stock python3 on burken, no numpy.

Usage:
  analyze_capture.py captures/20261113-1015_level3_ch1.csv
  analyze_capture.py trace.csv --time-unit ms --append-index \
      --phase 1 --level 3 --channel ch1 --node led_out \
      --timebase 1e-3 --volt-div 5 --capture captures/20261113-1015_level3_ch1.png
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import statistics
import sys

TIME_NAMES = ("time", "t", "second", "sec", "timestamp")
VOLT_NAMES = ("volt", "v", "value", "amplitude", "ch1", "ch2", "signal")


# ---------------------------------------------------------------- csv loading

def _is_number(text: str) -> bool:
    try:
        float(text)
        return True
    except (TypeError, ValueError):
        return False


def _scale_from_header(header: str) -> float:
    h = header.lower()
    if "ns" in h:
        return 1e-9
    if "us" in h or "\u00b5s" in h:
        return 1e-6
    if "ms" in h:
        return 1e-3
    return 1.0


def load_capture(path: str, time_unit: str = "auto", sample_rate: float | None = None):
    """Return (times, volts, info). Raises ValueError on unusable input."""
    with open(path, newline="", encoding="utf-8-sig") as fh:
        sample = fh.read(8192)
        fh.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t ")
        except csv.Error:
            dialect = csv.excel
        rows = [r for r in csv.reader(fh, dialect) if r and any(c.strip() for c in r)]

    rows = [r for r in rows if not r[0].lstrip().startswith(("#", "//"))]
    if not rows:
        raise ValueError("file is empty")

    header = None
    if not _is_number(rows[0][0].strip()) or not _is_number(rows[0][-1].strip()):
        header = [c.strip().lower() for c in rows[0]]
        rows = rows[1:]

    ncols = max(len(r) for r in rows)
    if ncols < 1:
        raise ValueError("no data rows")

    t_idx, v_idx = None, None
    scale = 1.0
    if header:
        for i, name in enumerate(header):
            if any(name == k or name.startswith(k) for k in TIME_NAMES):
                t_idx = i
                break
        for i, name in enumerate(header):
            if i != t_idx and any(k in name for k in VOLT_NAMES):
                v_idx = i
                break
        if t_idx is not None:
            scale = _scale_from_header(header[t_idx])
        if v_idx is None and ncols == 2:
            v_idx = 1 if t_idx == 0 else 0
    if v_idx is None:
        v_idx = min(1, ncols - 1)
    if t_idx is None and not sample_rate:
        raise ValueError(
            "no time column found: pass --sample-rate (samples per second) "
            "or export a capture that includes time"
        )

    times, volts = [], []
    rate = float(sample_rate) if sample_rate else 0.0
    for row in rows:
        if len(row) <= max(v_idx, t_idx if t_idx is not None else 0):
            continue
        try:
            v = float(row[v_idx])
        except ValueError:
            continue
        if t_idx is not None:
            try:
                t = float(row[t_idx])
            except ValueError:
                continue
        else:
            t = float(len(times)) / rate
        times.append(t * scale)
        volts.append(v)

    if len(volts) < 8:
        raise ValueError(f"only {len(volts)} numeric samples; need at least 8")

    if time_unit != "auto":
        factor = {"s": 1.0, "ms": 1e-3, "us": 1e-6, "ns": 1e-9}[time_unit] / scale
        times = [t * factor for t in times]

    return times, volts, {"header": header, "columns": ncols, "rows": len(volts)}


# ------------------------------------------------------------------ measuring

def _pct(sorted_vals, frac):
    if not sorted_vals:
        return float("nan")
    pos = frac * (len(sorted_vals) - 1)
    lo, hi = int(math.floor(pos)), int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def _crossing(t0, v0, t1, v1, level):
    if v1 == v0:
        return t1
    return t0 + (level - v0) * (t1 - t0) / (v1 - v0)


def measure(times, volts):
    order = sorted(range(len(times)), key=lambda i: times[i])
    t = [times[i] for i in order]
    v = [volts[i] for i in order]

    diffs = [b - a for a, b in zip(t, t[1:]) if b > a]
    dt = statistics.median(diffs) if diffs else 0.0
    duration = t[-1] - t[0]

    sv = sorted(v)
    low = _pct(sv, 0.05)
    high = _pct(sv, 0.95)
    pp = high - low
    mid = (high + low) / 2.0

    out = {
        "samples": len(v),
        "duration_s": duration,
        "sample_interval_s": dt,
        "sample_rate_hz": (1.0 / dt) if dt else None,
        "v_low_v": low,
        "v_high_v": high,
        "v_pp_v": pp,
        "v_mid_v": mid,
        "freq_hz": None,
        "period_s": None,
        "duty_pct": None,
        "high_time_s": None,
        "low_time_s": None,
        "rise_time_s": None,
        "fall_time_s": None,
        "rising_edges": 0,
        "falling_edges": 0,
        "warnings": [],
    }

    if pp <= 1e-9:
        out["warnings"].append("flat trace: no measurable swing")
        return out

    hyst = 0.05 * pp
    state = v[0] > mid
    edges = []
    for i in range(1, len(v)):
        if state and v[i] < mid - hyst:
            edges.append((_crossing(t[i - 1], v[i - 1], t[i], v[i], mid), "f"))
            state = False
        elif not state and v[i] > mid + hyst:
            edges.append((_crossing(t[i - 1], v[i - 1], t[i], v[i], mid), "r"))
            state = True

    rises = [e[0] for e in edges if e[1] == "r"]
    falls = [e[0] for e in edges if e[1] == "f"]
    out["rising_edges"] = len(rises)
    out["falling_edges"] = len(falls)

    if len(rises) >= 2:
        periods = [b - a for a, b in zip(rises, rises[1:])]
        period = statistics.median(periods)
        out["period_s"] = period
        out["freq_hz"] = 1.0 / period if period > 0 else None

        highs = []
        for start, end in zip(rises, rises[1:]):
            fall = next((f for f in falls if start < f < end), None)
            if fall is not None:
                highs.append(fall - start)
        if highs:
            high_time = statistics.mean(highs)
            out["high_time_s"] = high_time
            out["low_time_s"] = period - high_time
            out["duty_pct"] = 100.0 * high_time / period
    else:
        out["warnings"].append("fewer than 2 rising edges: no period/duty from edges")
        hi_frac = sum(1 for x in v if x > mid) / len(v)
        out["duty_pct"] = 100.0 * hi_frac
        out["warnings"].append("duty_pct is the raw high fraction, not edge-timed")

    # 10-90 % rise / fall times at the first few edges (needs >= 3 samples per edge)
    if dt and pp > 0:
        rise_times, fall_times = [], []
        lo10, hi90 = low + 0.1 * pp, low + 0.9 * pp
        for idx, direction in edges[:40]:
            i = min(range(len(t)), key=lambda k: abs(t[k] - idx))
            if direction == "r":
                window = [(t[k], v[k]) for k in range(max(0, i - 4), min(len(t), i + 4))]
                seq = [lo10, hi90]
                found = []
                for level in seq:
                    for (ta, va), (tb, vb) in zip(window, window[1:]):
                        if (va - level) * (vb - level) <= 0 and vb != va:
                            found.append(_crossing(ta, va, tb, vb, level))
                            break
                if len(found) == 2:
                    rise_times.append(found[1] - found[0])
            else:
                window = [(t[k], v[k]) for k in range(max(0, i - 4), min(len(t), i + 4))]
                found = []
                for level in (hi90, lo10):
                    for (ta, va), (tb, vb) in zip(window, window[1:]):
                        if (va - level) * (vb - level) <= 0 and vb != va:
                            found.append(_crossing(ta, va, tb, vb, level))
                            break
                if len(found) == 2:
                    fall_times.append(found[1] - found[0])
        if rise_times:
            out["rise_time_s"] = statistics.median(rise_times)
        if fall_times:
            out["fall_time_s"] = statistics.median(fall_times)

    if out["freq_hz"] and dt and out["freq_hz"] * dt > 0.05:
        out["warnings"].append(
            "fewer than ~20 samples per PWM period: edges and duty are under-resolved"
        )
    if out["rise_time_s"] is not None and dt and out["rise_time_s"] <= 2.5 * dt:
        out["warnings"].append(
            "rise time is at the sampling limit: treat edge times as an upper bound"
        )
    if out["duty_pct"] is not None and not (0.5 <= out["duty_pct"] <= 99.5):
        out["warnings"].append("duty near 0 or 100 %: check trigger level and vertical range")

    return out


# ----------------------------------------------------------------------- entry

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv_path")
    ap.add_argument("--time-unit", default="auto", choices=["auto", "s", "ms", "us", "ns"])
    ap.add_argument("--sample-rate", type=float, default=None,
                    help="samples per second, only for captures with no time column")
    ap.add_argument("--append-index", action="store_true",
                    help="append a row to measurements.csv (needs the metadata flags)")
    ap.add_argument("--index", default="measurements.csv")
    ap.add_argument("--phase", default="")
    ap.add_argument("--level", default="")
    ap.add_argument("--channel", default="")
    ap.add_argument("--node", default="")
    ap.add_argument("--timebase", default="")
    ap.add_argument("--volt-div", default="")
    ap.add_argument("--capture", default="")
    ap.add_argument("--notes", default="")
    args = ap.parse_args(argv)

    times, volts, info = load_capture(args.csv_path, args.time_unit, args.sample_rate)
    result = measure(times, volts)
    result["file"] = args.csv_path
    result["info"] = info
    print(json.dumps(result, indent=2, ensure_ascii=False))

    if args.append_index:
        row = [
            _today(),
            args.phase, args.level, args.channel, args.node,
            _fmt(result["freq_hz"]), _fmt(result["duty_pct"]),
            _fmt(result["v_high_v"]), _fmt(result["v_low_v"]), _fmt(result["v_pp_v"]),
            args.timebase, args.volt_div,
            args.capture or os.path.basename(args.csv_path),
            args.notes,
        ]
        new = not os.path.exists(args.index)
        with open(args.index, "a", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(["date", "phase", "level", "channel", "node", "freq_hz",
                            "duty_pct", "v_high_v", "v_low_v", "v_pp_v", "timebase_s",
                            "volt_div", "capture", "notes"])
            w.writerow(row)
        print(f"appended to {args.index}", file=sys.stderr)

    return 0


def _fmt(value):
    if value is None:
        return ""
    return f"{value:.6g}"


def _today() -> str:
    """Bench-local date. The server runs UTC; the bench is Europe/Stockholm."""
    from datetime import datetime

    try:
        from zoneinfo import ZoneInfo

        return datetime.now(ZoneInfo("Europe/Stockholm")).date().isoformat()
    except Exception:
        return datetime.now().date().isoformat()


if __name__ == "__main__":
    raise SystemExit(main())
