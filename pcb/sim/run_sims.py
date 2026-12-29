#!/usr/bin/env python3
"""Run the plant-light rev-6 SPICE suite with ngspice (44+) and print/save results.

2026-12-28 revision after Opus 5.6 review:
- LM2596 model has no soft-start and a cycle-by-cycle current limit (ILIM 4.8 A typ);
  the startup peak is therefore set by the IC current limit, not by an invented ramp.
- L1 is a saturating 68 uH model (knee 1.0 A, 10 uH above knee; datasheet has no curve).
- Buck burst is 5 ms long; heavy-load quantities are measured in the last 1 ms (10-11 ms).
- Averages are time-weighted (trapezoidal), not plain sample means.
- PWM period is 40.2 us (24.87 kHz) matching the bench; input chain (D5, 3 A fuse, 0.3 Ohm,
  1 uH) is included in the driver test bench; panel Cp is 470 nF fitted to the bench decay.
- C3 ESR is swept 0.056 to 1.0 Ohm and reported separately.
"""
from __future__ import annotations
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
NG = os.environ.get("NGSPICE", "/opt/data/tools/bin/ngspice")
RESULTS = HERE / "results"
RESULTS.mkdir(exist_ok=True)
FUSE_RATING_I2T = 1.64   # Bel Fuse 0685T3000-01 (C1T 3 A, 1206, 63 V) nominal melting I2t A2s

def ngspice(netlist: str, cwd: Path | None = None, timeout: int = 600) -> str:
    r = subprocess.run([NG, "-b", netlist], cwd=str(cwd or HERE), capture_output=True,
                       text=True, timeout=timeout)
    if r.returncode != 0 or re.search(r"\bError\b", r.stderr):
        raise RuntimeError(f"ngspice failed for {netlist}:\n{r.stderr[-2000:]}\n{r.stdout[-1000:]}")
    return r.stdout

def parse_meas(out: str) -> dict:
    vals = {}
    for line in out.splitlines():
        m = re.match(r"^(\w+)\s*=\s*([-+0-9.eE]+)", line)
        if m:
            try: vals[m.group(1)] = float(m.group(2))
            except ValueError: pass
    return vals

def tavg(t, y, m):
    tt, yy = t[m], y[m]
    trap = getattr(np, "trapezoid", None) or np.trapz
    return float(trap(yy, tt) / (tt[-1] - tt[0]))

# ---------------------------------------------------------------- buck
def run_buck():
    out = ngspice(str(HERE / "buck_full.cir"))
    m = parse_meas(out)
    arr = np.loadtxt("/tmp/buck_out.csv")
    t = arr[:, 0]; v5 = arr[:, 1]; v5m = arr[:, 3]; vsw = arr[:, 5]; il = arr[:, 7]; v24 = arr[:, 9]
    msk = (t >= 4e-3) & (t <= 6e-3)
    tt, sw = t[msk], vsw[msk]
    edges = []
    for i in range(1, len(sw)):
        if sw[i-1] < 8 <= sw[i] and (not edges or tt[i]-edges[-1] > 5e-6):
            edges.append(tt[i])
    m["fsw_hz"] = 1.0 / np.mean(np.diff(edges)) if len(edges) > 1 else None
    m["vin_steady_min"] = float(v24[(t >= 2e-3) & (t <= 6e-3)].min())
    m["iin_light"] = -m["iin_avg"]
    m["iin_heavy"] = -m["iin_heavy_avg"]
    m["pin_heavy_w"] = 24.0 * m["iin_heavy"]
    m["pmodule_heavy_w"] = 0.5 * m["vmod_heavy_avg"]
    m["eff_heavy"] = m["pmodule_heavy_w"] / m["pin_heavy_w"]
    # time-weighted check of the plain .meas averages (should agree closely)
    m["v5_heavy_avg_trapz"] = tavg(t, v5, (t >= 10e-3) & (t <= 11e-3))
    m["vmod_heavy_avg_trapz"] = tavg(t, v5m, (t >= 10e-3) & (t <= 11e-3))
    return m

# ---------------------------------------------------------------- buck C3 ESR sweep
def run_buck_esr():
    tpl = (HERE / "buck_full.cir").read_text()
    out = {}
    for esr in (0.056, 0.10, 0.30, 0.50, 1.00):
        cir = tpl.replace("Rc3 n_c3 0 0.10", f"Rc3 n_c3 0 {esr:.3f}")
        cir = cir.replace(".tran 25n 16m uic", ".tran 25n 12m uic")
        csv = Path(f"/tmp/buck_esr_{esr:.3f}.csv")
        cir = cir.replace("/tmp/buck_out.csv", str(csv))
        tmp = RESULTS / f"buck_esr_{esr:.3f}.cir"
        tmp.write_text(cir)
        m = parse_meas(ngspice(str(tmp)))
        out[f"{esr:.3f}"] = {k: m.get(k) for k in
                            ("v5_avg", "v5_ripple", "v5_heavy_avg", "v5_heavy_ripple",
                             "v5_step_min", "v5_step_max", "il_startup_max", "vmod_heavy_avg")}
        if csv.exists():
            csv.unlink()
    return out

# ---------------------------------------------------------------- buck startup current-limit sweep
def run_buck_ilim():
    tpl = (HERE / "buck_full.cir").read_text()
    out = {}
    for ilim in (3.6, 6.9):
        cir = tpl.replace("params: ILIM=4.8", f"params: ILIM={ilim}")
        csv = Path(f"/tmp/buck_ilim_{ilim}.csv")
        cir = cir.replace("/tmp/buck_out.csv", str(csv))
        tmp = RESULTS / f"buck_ilim_{ilim}.cir"
        tmp.write_text(cir)
        m = parse_meas(ngspice(str(tmp)))
        out[f"{ilim}"] = {k: m.get(k) for k in
                          ("il_startup_max", "v5_start_max", "v5_avg", "v5_step_min", "v5_step_max")}
        if csv.exists():
            csv.unlink()
    return out

# ---------------------------------------------------------------- driver
TPL = (HERE / "driver_template.cir").read_text()
PERIOD = 40.2e-6          # 24.876 kHz (bench: 24.87 kHz)
LEVELS = {
    "L1_full": ("DC 3.3", 0.6648, 100.0),
    "L2": ("PULSE(0 3.3 10u 20n 20n 31.9992u 40.2u)", 0.5468, 79.6),
    "L3": ("PULSE(0 3.3 10u 20n 20n 23.9994u 40.2u)", 0.4085, 59.7),
    "L4": ("PULSE(0 3.3 10u 20n 20n 15.9996u 40.2u)", 0.2735, 39.8),
    "L5": ("PULSE(0 3.3 10u 20n 20n 8.04u 40.2u)", 0.1432, 20.0),
}

def run_driver_case(name: str, gpio: str, rsnub: str = "1e12"):
    cir = TPL.replace("__GPIO_SRC__", gpio).replace("__RSNUB__", rsnub)
    if name.startswith("L3"):
        cir = cir.replace(".tran 20n 2500u uic", ".tran 5n 2500u uic")
    csv = RESULTS / f"driver_{name}.csv"
    cir = cir.replace("wrdata /tmp/driver_out.csv", f"wrdata {csv}")
    cir = cir.replace("models/plantlight_models.lib", str(HERE / "models" / "plantlight_models.lib"))
    tmp = RESULTS / f"driver_{name}.cir"
    tmp.write_text(cir)
    ngspice(str(tmp))
    a = np.loadtxt(csv)
    t = a[:, 0]
    names = ["vgate","vdrain","vgate_drv","vgate_in","iq1","iledsense","ig6","v24","vpanel"]
    d = {n: a[:, 2*i+1] for i, n in enumerate(names)}
    win = (2000e-6, 2400e-6)
    m = (t >= win[0]) & (t <= win[1])
    res = dict(avg_led=tavg(t, d["iledsense"], m),
               peak_led=float(np.percentile(d["iledsense"][m], 95)),
               vds_max=float(d["vdrain"][m].max()), vds_min=float(d["vdrain"][m].min()),
               vgs_max=float(d["vgate"][m].max()), vgs_min=float(d["vgate"][m].min()),
               vgate_in_max=float(d["vgate_in"][m].max()),
               v24_avg=tavg(t, d["v24"], m), v24_min=float(d["v24"][m].min()),
               vpanel_min=float(d["vpanel"][m].min()), vpanel_max=float(d["vpanel"][m].max()),
               p_q1=tavg(t, d["vdrain"]*d["iq1"], m),
               ig_source_peak=float(d["ig6"][m].max()), ig_sink_peak=float(-d["ig6"][m].min()))
    return res, t, d

def crossing(t, x, level, rising, t0, t1):
    m = (t >= t0) & (t <= t1); tt = t[m]; xx = x[m]
    for i in range(1, len(xx)):
        if rising and xx[i-1] < level <= xx[i]:
            return tt[i-1] + (level-xx[i-1])/(xx[i]-xx[i-1])*(tt[i]-tt[i-1])
        if not rising and xx[i-1] > level >= xx[i]:
            return tt[i-1] + (level-xx[i-1])/(xx[i]-xx[i-1])*(tt[i]-tt[i-1])
    return None

def run_driver():
    out = {}
    wave = None
    for name, (gpio, bench, duty) in LEVELS.items():
        r, t, d = run_driver_case(name, gpio)
        r["bench_i"] = bench; r["duty_pct"] = duty
        r["err_pct"] = 100*(r["avg_led"]-bench)/bench
        out[name] = r
        if name == "L3":
            wave = (t, d)
    # Switching times from L3: pulse n=15 starts at 10 us + 15*40.2 us = 613 us.
    # Use local 10/90 % levels of each edge window: Vds is ~6 V just before turn-on
    # (the panel/cable voltage has decayed during the 16 us off-time), so fixed 24 V
    # thresholds do not work.
    t, d = wave
    edge_on = 10e-6 + 50*PERIOD
    edge_off = edge_on + 23.9994e-6
    def edge_1090(x, rising, t0, t1):
        mw = (t >= t0) & (t <= t1); xx = x[mw]
        lo = float(np.percentile(xx, 1)); hi = float(np.percentile(xx, 99))
        t10 = crossing(t, x, lo + 0.1*(hi-lo), rising, t0, t1)
        t90 = crossing(t, x, lo + 0.9*(hi-lo), rising, t0, t1)
        return t10, t90
    ton10, ton90   = edge_1090(d["vgate"],  True,  edge_on-2e-6, edge_on+2e-6)
    toff10, toff90 = edge_1090(d["vgate"],  False, edge_off-2e-6, edge_off+2e-6)
    vds_on10, vds_on90   = edge_1090(d["vdrain"], False, edge_on-2e-6, edge_on+2e-6)
    vds_off10, vds_off90 = edge_1090(d["vdrain"], True,  edge_off-2e-6, edge_off+2e-6)
    out["switching_ns"] = dict(gate_rise_10_90=abs(ton90-ton10)*1e9,
                               vds_fall_90_10=abs(vds_on90-vds_on10)*1e9,
                               gate_fall_90_10=abs(toff90-toff10)*1e9,
                               vds_rise_10_90=abs(vds_off90-vds_off10)*1e9)
    r_s, _, _ = run_driver_case("L3_snubber", LEVELS["L3"][0], rsnub="10")
    out["snubber_L3"] = r_s
    return out

# ---------------------------------------------------------------- inrush
IPL = (HERE / "inrush_fuse.cir").read_text()
def run_inrush():
    out = {}
    for rs in (0.1, 0.3, 0.57, 1.0, 2.0):
        cir = IPL.replace(".param RSRC=0.3", f".param RSRC={rs}")
        cir = cir.replace("models/plantlight_models.lib", str(HERE / "models" / "plantlight_models.lib"))
        tmp = RESULTS / f"inrush_{rs}.cir"; tmp.write_text(cir)
        m = parse_meas(ngspice(str(tmp)))
        out[f"{rs:.2f}"] = m
    return out

if __name__ == "__main__":
    summary = {"meta": {"fuse": "Bel Fuse 0685T3000-01 (C1T 3 A, 1206, 63 V)", "fuse_i2t_rating": FUSE_RATING_I2T},
               "buck": run_buck(), "buck_esr_sweep": run_buck_esr(),
               "buck_ilim": run_buck_ilim(), "driver": run_driver(), "inrush": run_inrush()}
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
