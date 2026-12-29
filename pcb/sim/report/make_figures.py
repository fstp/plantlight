#!/usr/bin/env python3
import json, os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.ticker import MultipleLocator

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
RES = SIM / "results"
OUT = HERE / "figures"
CACHE = HERE / ".cache"
OUT.mkdir(parents=True, exist_ok=True)
CACHE.mkdir(parents=True, exist_ok=True)
NG = os.environ.get("NGSPICE", "/opt/data/tools/bin/ngspice")
SUM = json.loads((RES / "summary.json").read_text())
BUCK_CSV = Path(os.environ.get("BUCK_OUT", "/tmp/buck_out.csv"))

BLUE="#1f5fa8"; ORANGE="#d97706"; GREEN="#2e7d32"; RED="#c0392b"; PURPLE="#6d4aa6"
GRAY="#64748b"; LIGHT="#e2e8f0"; DARK="#0f172a"
plt.rcParams.update({
    "font.family":"DejaVu Sans", "font.size":9.2, "axes.titlesize":10.2,
    "axes.titleweight":"bold", "axes.labelsize":8.8, "xtick.labelsize":8.2,
    "ytick.labelsize":8.2, "legend.fontsize":8.2, "figure.facecolor":"white",
    "axes.facecolor":"white", "axes.edgecolor":"#94a3b8", "axes.linewidth":0.7,
    "grid.color":"#e2e8f0", "grid.linewidth":0.6, "axes.axisbelow":True,
    "axes.spines.top":False, "axes.spines.right":False,
    "savefig.dpi":220, "savefig.bbox":"tight", "savefig.pad_inches":0.08,
})
def style(ax, grid=True):
    if grid: ax.grid(True)
    for s in ("top","right"):
        ax.spines[s].set_visible(False)
    return ax
def save(fig, name):
    p=OUT/name; fig.savefig(p); plt.close(fig); print("wrote",p)

# ------------------------------------------------------------------ fig01 test bench
def fig_testbench():
    fig, ax = plt.subplots(figsize=(9.4, 4.15))
    ax.set_xlim(0,100); ax.set_ylim(0,100); ax.axis("off")
    def band(y0,y1,color,title):
        ax.add_patch(FancyBboxPatch((1.2,y0),97.6,y1-y0, boxstyle="round,pad=0.25,rounding_size=1.2",
                     linewidth=0.9, edgecolor=color, facecolor=color+"12"))
        ax.text(2.8,y1-2.0,title,fontsize=9.4,weight="bold",color=color,va="top")
    def box(x,y,w,h,title,body,edge):
        ax.add_patch(FancyBboxPatch((x,y),w,h, boxstyle="round,pad=0.25,rounding_size=1.0",
                     linewidth=0.95, edgecolor=edge, facecolor="white"))
        ax.text(x+w/2,y+h-1.35,title,ha="center",va="top",fontsize=9.3,weight="bold",color=DARK)
        ax.text(x+w/2,y+h/2-1.75,body,ha="center",va="center",fontsize=8.55,color="#334155",linespacing=1.25)
    def arrow(x0,x1,y,color=GRAY):
        ax.add_patch(FancyArrowPatch((x0,y),(x1,y),arrowstyle="-|>",mutation_scale=10,
                     linewidth=1.2,color=color,shrinkA=0,shrinkB=0))
    band(67,99,BLUE,"A · 24 V to 5 V buck and module rail  (buck_full.cir)")
    box(2.5,70.5,14.5,20.5,"24 V input","0.3 Ω + 1 µH\n50 mΩ fuse\n24 V step",BLUE)
    box(19.5,70.5,19.5,20.5,"Input protection","F1 3 A C1T · D5 SS34\nD6 SMBJ26A\nC1 100 µF · C6 470 µF",BLUE)
    box(41.5,70.5,21,20.5,"LM2596S-5.0 buck","150 kHz · L1 68 µH\nD1 SS34 · C3 220 µF",BLUE)
    box(65,70.5,25.5,20.5,"+5V_MODULE rail","D3 SS34 → C5/C8 10 µF\n5.0 V → 4.66 / 4.58 V\nESP32-C3 0.08 / 0.5 A",BLUE)
    arrow(17.3,19.2,80.8); arrow(39.3,41.2,80.8); arrow(62.8,64.7,80.8)
    band(35.5,65,ORANGE,"B · Gate drive, Q1 and 20 W LED panel  (driver_template.cir, PWM 24.87 kHz)")
    box(2.5,38.5,15,20,"GPIO4 · R1/R5","3.3 V PWM\nR1 33 Ω · R5 10 k",ORANGE)
    box(20,38.5,19.5,20,"FAN3111E","XREF 3.3 V · 5 V VDD\nVIL 0.99 / VIH 1.98 V\n5 V rail-to-rail",ORANGE)
    box(42,38.5,18.5,20,"Q1 IRLZ44N","R6 4.7 Ω · R2 10 k\nVgs 4.995 V\nRds(on) 24 mΩ",ORANGE)
    box(63,38.5,27.5,20,"20 W LED panel","16.5 V + 11 Ω · 2 µH cable\nD2 SS34 flyback\nLED current 0.13–0.68 A",ORANGE)
    arrow(17.8,19.7,48.5); arrow(39.8,41.7,48.5); arrow(60.8,62.7,48.5)
    band(3,33,RED,"C · Hot-plug inrush and fuse I²t  (inrush_fuse.cir, Rs = 0.10–2.00 Ω)")
    box(2.5,6,17,20,"24 V hot-plug","Rs sweep\n0.10–2.00 Ω\n1 µH lead",RED)
    box(23,6,21,20,"F1 + D5 + D6","F1 3 A C1T slow-blow\nD5 SS34 · 1 mΩ shunt\nD6 SMBJ26A",RED)
    box(47.5,6,22.5,20,"Bulk capacitance","C1 100 µF + C6 470 µF\nC2 100 nF + C7 1 µF\n≈ 570 µF total",RED)
    box(73,6,17,20,"Load and I²t","0.35 A load\nI(D5)² integrated\nI²t at 1 ms",RED)
    arrow(19.8,22.7,16); arrow(44.3,47.2,16); arrow(70.3,72.7,16)
    fig.suptitle("Plant-light controller rev 6: the three SPICE test benches", fontsize=12.6, weight="bold", x=0.02, ha="left", y=1.015)
    fig.text(0.02,-0.018,"Behavioural models calibrated to datasheets and bench data. Test benches mirror the rev-6 schematic; values shown are the ones used in the netlists.",fontsize=8.0,color="#475569")
    save(fig,"fig01_testbench.png")

def load_buck():
    a=np.loadtxt(BUCK_CSV)
    t=a[:,0]; v5=a[:,1]; v5m=a[:,3]; vsw=a[:,5]; il=a[:,7]; v24=a[:,9]
    return t,v5,v5m,vsw,il,v24

def thin(t, *ys, maxn=18000):
    if len(t)<=maxn: return (t,)+ys
    idx=np.linspace(0,len(t)-1,maxn).astype(int)
    return (t[idx],)+tuple(y[idx] for y in ys)

def fig_buck_startup(t,v5,v5m,vsw,il,v24):
    m=(t>=0.02e-3)&(t<=2.0e-3)
    tt,v5s,v24s=thin(t[m],v5[m],v24[m])
    m2=(t>=0.02e-3)&(t<=0.45e-3)
    tim,il2=thin(t[m2],il[m2],maxn=14000)
    fig,(ax1,ax2)=plt.subplots(2,1,figsize=(7.3,4.6),sharex=False,gridspec_kw={"height_ratios":[1.05,1]})
    ax1b=ax1.twinx()
    ax1.plot(tt*1e3,v5s,color=BLUE,lw=1.6,label="+5V_BUCK")
    ax1b.plot(tt*1e3,v24s,color=GRAY,lw=1.1,ls="--",label="V24 input rail")
    ax1.set_ylabel("+5V_BUCK (V)",color=BLUE); ax1b.set_ylabel("V24 rail (V)",color=GRAY)
    ax1.set_ylim(0,5.35); ax1b.set_ylim(0,26)
    ax1.tick_params(axis="y",colors=BLUE); ax1b.tick_params(axis="y",colors=GRAY)
    ax1.axhline(5.0,color=BLUE,lw=0.7,ls=":",alpha=0.8)
    ax1.annotate("startup max 5.013 V",xy=(0.55,5.013),xytext=(0.72,5.16),fontsize=8,color=BLUE,
                 arrowprops=dict(arrowstyle="-",color=BLUE,lw=0.7))
    ax1b.annotate("V24 = 8.1 V at 0.1 ms while C1/C6 charge,\nreaches 23.6 V by ~1.5 ms",xy=(0.10,8.1),xytext=(0.50,2.0),fontsize=8,color="#475569",
                 arrowprops=dict(arrowstyle="->",color="#64748b",lw=0.8))
    ax1.set_title("Startup: 24 V rail rise and +5 V response (no soft-start)",loc="left")
    ax1b.set_zorder(ax1.get_zorder()-1); ax1.set_zorder(ax1b.get_zorder()+1); ax1.patch.set_visible(False)
    style(ax1); ax1b.spines["top"].set_visible(False)
    l1,lb1=ax1.get_legend_handles_labels(); l2,lb2=ax1b.get_legend_handles_labels()
    ax1.legend(l1+l2,lb1+lb2,loc="center right",frameon=True,framealpha=0.95,edgecolor=LIGHT)
    ax2.plot(tim*1e3,il2,color=ORANGE,lw=0.75,label="L1 current")
    ax2.axhline(0.90,color=RED,lw=1.1,ls="--")
    ax2.axhline(4.8,color=PURPLE,lw=0.9,ls=":")
    ax2.text(0.30,0.82,"L1 rated IDC 0.90 A",color=RED,fontsize=7.6,va="bottom",bbox=dict(facecolor="white",edgecolor="none",alpha=0.85,pad=1.0))
    ax2.text(0.31,5.18,"LM2596 typ current limit 4.8 A",color=PURPLE,fontsize=7.4,va="bottom",bbox=dict(facecolor="white",edgecolor="none",alpha=0.85,pad=1.0))
    ax2.annotate("startup peak 5.085 A at 0.26 ms\n(current limit; 4.03–6.99 A for 3.6–6.9 A ILIM)",xy=(0.264,5.085),xytext=(0.10,3.15),
                 fontsize=7.6,color=DARK,arrowprops=dict(arrowstyle="->",color=ORANGE,lw=0.9),
                 bbox=dict(facecolor="white",edgecolor="none",alpha=0.85,pad=1.0))
    ax2.set_ylabel("I(L1) (A)"); ax2.set_xlabel("time (ms), L1 current detail 0–0.45 ms"); ax2.set_ylim(0,5.6); ax2.set_xlim(0,0.45)
    style(ax2)
    fig.tight_layout(h_pad=0.9)
    save(fig,"fig02_buck_startup.png")


def fig_buck_step(t,v5,v5m,vsw,il,v24):
    m=(t>=5.85e-3)&(t<=12.05e-3)
    tt,v5s,v5ms=thin(t[m],v5[m],v5m[m],maxn=18000)
    fig,(ax1,ax2)=plt.subplots(2,1,figsize=(7.3,4.3),sharex=True,gridspec_kw={"height_ratios":[1,1]})
    for ax in (ax1,ax2):
        ax.axvspan(6.0,11.0,color="#e2e8f0",alpha=0.65,zorder=0)
    ax1.plot(tt*1e3,v5s,color=BLUE,lw=1.35)
    ax1.axhline(5.0,color=GRAY,lw=0.7,ls=":")
    ax1.set_ylim(4.93,5.075)
    ax1.set_title("Load step: ESP32 module burst 0.08 → 0.5 A for 5 ms",loc="left")
    ax1.set_ylabel("+5V_BUCK (V)")
    ax1.annotate("4.949 V\n(−51 mV)",xy=(6.002,4.9486),xytext=(6.20,4.947),fontsize=8,color=RED,
                 arrowprops=dict(arrowstyle="->",color=RED,lw=0.8))
    ax1.annotate("5.039 V\n(+39 mV)",xy=(11.002,5.0387),xytext=(11.32,5.045),fontsize=8,color=GREEN,
                 arrowprops=dict(arrowstyle="->",color=GREEN,lw=0.8))
    ax1.text(8.5,5.043,"heavy load 0.5 A",ha="center",fontsize=8,color="#334155")
    style(ax1)
    ax2.plot(tt*1e3,v5ms,color=GREEN,lw=1.35)
    ax2.set_ylim(4.54,4.71); ax2.set_ylabel("+5V_MODULE (V)"); ax2.set_xlabel("time (ms)")
    ax2.axhline(4.6558,color=GRAY,lw=0.6,ls=":")
    ax2.annotate("4.656 V idle",xy=(5.89,4.656),xytext=(5.92,4.678),fontsize=8,color="#334155")
    ax2.annotate("4.578 V minimum at 0.5 A\n(D3 SS34 drop ≈0.42 V)",xy=(6.05,4.578),xytext=(6.65,4.555),fontsize=8,color=ORANGE,
                 arrowprops=dict(arrowstyle="->",color=ORANGE,lw=0.8))
    ax2.text(8.5,4.695,"D3 SS34 series diode",ha="center",fontsize=8,color=GREEN)
    style(ax2)
    fig.tight_layout(h_pad=0.9)
    save(fig,"fig03_buck_step.png")


def fig_buck_ripple(t,v5,v5m,vsw,il,v24):
    m=(t>=10.500e-3)&(t<=10.538e-3)
    tt,v5s,sws,ils=thin(t[m],v5[m],vsw[m],il[m],maxn=12000)
    fig,axs=plt.subplots(3,1,figsize=(7.3,4.7),sharex=True,gridspec_kw={"height_ratios":[1,1,1]})
    t_us=tt*1e6
    axs[0].plot(t_us,v5s,color=BLUE,lw=1.25)
    axs[0].set_ylabel("+5V_BUCK (V)"); axs[0].set_ylim(4.984,5.016)
    axs[0].set_title("Steady state at 0.5 A: 150 kHz switching, 20.2 mV ripple",loc="left")
    axs[0].annotate("20.2 mV pp",xy=(10500.5,4.990),xytext=(10505.0,5.001),fontsize=8,color=BLUE,
                    arrowprops=dict(arrowstyle="->",color=BLUE,lw=0.8))
    axs[1].plot(t_us,sws,color=PURPLE,lw=1.0); axs[1].set_ylabel("V(SW) (V)"); axs[1].set_ylim(-1.5,25.5)
    axs[1].axhline(23.82,color=GRAY,lw=0.5,ls=":"); axs[1].text(10500.3,-1.9,"SW −0.62 V to 23.82 V; D1 catches the negative side",fontsize=6.8,color=PURPLE,va="bottom")
    axs[2].plot(t_us,ils,color=ORANGE,lw=1.1); axs[2].set_ylabel("I(L1) (A)"); axs[2].set_xlabel("time (µs)")
    axs[2].set_ylim(0.25,0.78)
    axs[2].annotate("avg 0.501 A\n0.420 A pp",xy=(10511,0.54),xytext=(10517,0.56),fontsize=8,color=ORANGE,
                    arrowprops=dict(arrowstyle="->",color=ORANGE,lw=0.8))
    for ax in axs: style(ax)
    axs[1].set_ylim(-2.5,27.5)
    fig.tight_layout(h_pad=0.7)
    save(fig,"fig04_buck_ripple.png")


def fig_driver_current():
    order=[("L1_full",100.0),("L2",79.6),("L3",59.7),("L4",39.8),("L5",20.0)]
    dx=np.array([d for _,d in order])
    simx=np.array([SUM["driver"][k]["avg_led"] for k,_ in order])
    bx=np.array([SUM["driver"][k]["bench_i"] for k,_ in order])
    ex=np.array([SUM["driver"][k]["err_pct"] for k,_ in order])
    fig,ax=plt.subplots(figsize=(7.3,4.2))
    ax.plot(dx,simx,"-o",color=BLUE,lw=1.6,ms=5,label="SPICE: board input chain included",zorder=3)
    ax.plot(dx,bx,"o",color=ORANGE,ms=9,mfc="white",mew=1.7,label="Bench, stock controller (2026-12-23)",zorder=4)
    for x,y,e in zip(dx,simx,ex):
        ax.annotate(f"{e:+.1f}%",xy=(x,y),xytext=(0,-16),textcoords="offset points",ha="center",fontsize=7.4,color="#334155")
    ax.set_xlabel("PWM duty (%)"); ax.set_ylabel("Average LED current (A)")
    ax.set_xlim(10,108); ax.set_ylim(0,0.78); ax.grid(True,axis="both")
    ax.set_title("LED current vs PWM duty: board simulation vs stock bench",loc="left")
    ax.legend(loc="lower right",frameon=True,edgecolor=LIGHT)
    style(ax)
    fig.text(0.02,-0.035,"Simulation includes D5 SS34, the 3 A fuse and 0.3 Ω + 1 µH source; the bench was the stock controller. Panel model fitted to the same bench data; 6.5–9.7% lower current is the new board's input-drop cost.",fontsize=6.9,color="#475569")
    fig.tight_layout()
    save(fig,"fig05_driver_current.png")


def fig_driver_edges():
    a=np.loadtxt(RES/"driver_L3.csv")
    names=["vgate","vdrain","vgate_drv","vgate_in","iq1","iledsense","ig6","v24","vpanel"]
    d={n:a[:,2*i+1] for i,n in enumerate(names)}; t=a[:,0]
    fig,axs=plt.subplots(2,2,figsize=(7.3,4.4))
    win_on=(2018.6e-6,2021.3e-6); win_off=(2042.8e-6,2045.6e-6)
    for col,(w,label,gt) in enumerate([(win_on,"turn-on","Turn-on · gate rise 80 ns, Vds fall 19 ns"),
                                       (win_off,"turn-off","Turn-off · gate fall 183 ns, Vds rise 79 ns")]):
        m=(t>=w[0])&(t<=w[1]); tt,vg,vd=thin(t[m],d["vgate"][m],d["vdrain"][m],maxn=15000)
        ax=axs[0,col]; ax.plot(tt*1e6,vg,color=ORANGE,lw=1.35)
        ax.set_ylim(-2.8,5.8); ax.set_ylabel("Vgs (V)" if col==0 else ""); ax.set_xlabel("time (µs)")
        ax.set_title(gt,loc="left",fontsize=9.3)
        ax.axhline(4.495,color=GRAY,lw=0.5,ls=":"); ax.axhline(0.5,color=GRAY,lw=0.5,ls=":")
        style(ax)
        ax=axs[1,col]; ax.plot(tt*1e6,vd,color=BLUE,lw=1.3)
        ax.set_ylim(-1.5,23.5); ax.set_ylabel("Vds (V)" if col==0 else ""); ax.set_xlabel("time (µs)")
        ax.text(tt[0]*1e6+0.05,22.0,"Vds max 19.3 V (IRLZ44N 55 V)",fontsize=6.9,color=RED,va="top")
        style(ax)
    fig.tight_layout(h_pad=0.9,w_pad=1.0)
    fig.text(0.02,-0.045,"L3 (59.7% duty, 24.87 kHz), IRLZ44N with FAN3111E on 5 V; Vgs undershoot −2.3 V is inside the ±16 V rating. Times are local 10–90% crossings.",fontsize=6.8,color="#475569")
    save(fig,"fig06_driver_edges.png")


def fig_driver_ring():
    def load(fn):
        a=np.loadtxt(RES/fn); names=["vgate","vdrain","vgate_drv","vgate_in","iq1","iledsense","ig6","v24","vpanel"]
        return a[:,0],{n:a[:,2*i+1] for i,n in enumerate(names)}
    t,d=load("driver_L3.csv"); ts,s=load("driver_L3_snubber.csv")
    win=(2016e-6,2058e-6)
    m=(t>=win[0])&(t<=win[1]); ms=(ts>=win[0])&(ts<=win[1])
    tt,vp,vd=thin(t[m],d["vpanel"][m],d["vdrain"][m],maxn=16000)
    tt2,vd2=thin(ts[ms],s["vdrain"][ms],maxn=16000)
    fig,ax=plt.subplots(figsize=(7.3,3.9))
    ax.plot(tt*1e6,vp,color=BLUE,lw=1.35,label="LED panel voltage (across panel terminals)")
    ax.plot(tt*1e6,vd,color=GRAY,lw=1.1,label="Q1 Vds, R4/C9 not fitted")
    ax.plot(tt2*1e6,vd2,color=GREEN,lw=1.0,ls="--",label="Q1 Vds, snubber 10 Ω + 1 nF fitted")
    ax.set_xlim(win[0]*1e6,win[1]*1e6); ax.set_ylim(-1,26)
    ax.set_xlabel("time (µs)"); ax.set_ylabel("voltage (V)")
    ax.set_title("One switching cycle at L3: panel stays at 16.4–24.1 V, Q1 Vds peaks 19.3 V",loc="left",fontsize=9.6)
    ax.annotate("on: 24.1 V",xy=(2030,24.05),xytext=(2030,25.2),fontsize=7.6,color=BLUE,ha="center")
    ax.annotate("off plateau 16.4 V\n(bench 16.7–16.9 V)",xy=(2048,16.5),xytext=(2048,9.0),fontsize=7.6,color=BLUE,
                arrowprops=dict(arrowstyle="->",color=BLUE,lw=0.7))
    ax.annotate("Vds spike 19.3 V\nsnubber: 16.9 V",xy=(2044.6,19.0),xytext=(2033.5,19.5),fontsize=7.6,color="#334155",
                arrowprops=dict(arrowstyle="->",color="#64748b",lw=0.7))
    ax.legend(loc="lower right",frameon=True,edgecolor=LIGHT,fontsize=7.4)
    style(ax)
    fig.text(0.02,-0.045,"No negative ring: the panel plateau is set by the LED knee. Probe across the panel terminals differentially (two probes + math), never with the ground clip on LED_N.",fontsize=7.0,color="#475569")
    fig.tight_layout()
    save(fig,"fig07_driver_ring.png")


def fig_inrush_limits():
    d=SUM["inrush"]; rs=sorted(float(k) for k in d)
    ipk=[d[f"{r:.2f}"]["ipk"] for r in rs]; i2t=[d[f"{r:.2f}"]["i2t"] for r in rs]
    rating=float(SUM["meta"]["fuse_i2t_rating"])
    fig,(ax1,ax2)=plt.subplots(2,1,figsize=(7.3,4.8),sharex=True,gridspec_kw={"height_ratios":[1,1]})
    ax1.plot(rs,ipk,"-o",color=RED,lw=1.5,ms=5.5)
    for r,v in zip(rs,ipk):
        ax1.annotate(f"{v:.1f} A",xy=(r,v),xytext=(0,7),textcoords="offset points",ha="center",fontsize=7.2,color="#334155")
    ax1.set_xscale("log"); ax1.set_xticks(rs); ax1.set_xticklabels([f"{r:g}" for r in rs])
    ax1.set_ylabel("Peak I(D5) (A)"); ax1.set_ylim(0,100)
    ax1.set_title("Hot-plug inrush vs source resistance (F1 now Bel C1T 3 A)",loc="left")
    ax1.text(0.11,92,"peak at 0.1 Ω: 89.6 A; pulse carries 0.647 A²s (well inside D5 26.6 A²s surge)",fontsize=6.9,color="#7f1d1d")
    style(ax1)
    ax2.axhspan(rating,1.85,color="#fee2e2",alpha=0.65,zorder=0)
    ax2.axhspan(0,rating,color="#dcfce7",alpha=0.45,zorder=0)
    ax2.axhline(rating,color="#7f1d1d",lw=1.0,ls="--")
    ax2.axhline(0.5*rating,color="#7f1d1d",lw=0.7,ls=":")
    ax2.text(0.108,1.69,f"F1 nominal melting I²t {rating:.2f} A²s",fontsize=7.8,color="#7f1d1d")
    ax2.text(0.108,0.5*rating+0.03,"50% repeat-pulse guideline 0.82 A²s",fontsize=7.2,color="#7f1d1d",bbox=dict(facecolor="#dcfce7",edgecolor="none",alpha=0.8,pad=1.0))
    ax2.plot(rs,i2t,"-o",color=DARK,lw=1.5,ms=5.5)
    for r,v in zip(rs,i2t):
        ax2.annotate(f"{v:.3f} ({100*v/rating:.0f}%)",xy=(r,v),xytext=(0,8),textcoords="offset points",ha="center",fontsize=7.2,color="#334155")
    ax2.set_xscale("log"); ax2.set_xticks(rs); ax2.set_xticklabels([f"{r:g}" for r in rs])
    ax2.set_ylabel("I²t at 1 ms (A²s)"); ax2.set_xlabel("total source resistance R_src (Ω)"); ax2.set_ylim(0,1.85)
    ax2.text(0.115,1.35,"below rating: no fuse opening",fontsize=7.4,color="#166534")
    style(ax2)
    fig.tight_layout(h_pad=0.9)
    save(fig,"fig08_inrush_limits.png")


def ensure_inrush_waves():
    import subprocess
    tpl=(SIM/"inrush_fuse.cir").read_text()
    for rs in ["0.10","0.30","0.57","1.00","2.00"]:
        out=CACHE/f"inrush_{rs}.csv"
        if out.exists(): continue
        cir=tpl.replace(".param RSRC=0.3", f".param RSRC={rs}")
        cir=cir.replace("models/plantlight_models.lib", str(SIM/"models"/"plantlight_models.lib"))
        cir=cir.replace("print ipk i2t i2t5 v24_end v24_min",
                        f"print ipk i2t i2t5 v24_end v24_min\nwrdata {out} v(vin_f2,d5a) v(v24) v(it2)")
        tmp=CACHE/f"inrush_{rs}.cir"; tmp.write_text(cir)
        subprocess.run([NG,"-b",str(tmp)],check=True,capture_output=True)

def fig_inrush_wave():
    ensure_inrush_waves()
    outdir=str(CACHE)
    colors={"0.10":RED,"0.30":ORANGE,"0.57":GREEN}
    rating=float(SUM["meta"]["fuse_i2t_rating"])
    fig,(ax1,ax2)=plt.subplots(2,1,figsize=(7.3,4.6),sharex=True)
    for rs,c in colors.items():
        a=np.loadtxt(f"{outdir}/inrush_{rs}.csv"); t=a[:,0]; cur=a[:,1]/0.001; it2=a[:,5]
        m=(t<=1.2e-3)&(t>=1e-9)
        tt,cc,qq=thin(t[m],cur[m],it2[m],maxn=12000)
        ax1.plot(tt*1e3,cc,color=c,lw=1.15,label=f"Rs = {rs} Ω")
        ax2.plot(tt*1e3,qq,color=c,lw=1.35,label=f"Rs = {rs} Ω")
    ax1.set_yscale("log"); ax1.set_ylim(2,150); ax1.set_ylabel("I(D5) (A, log)")
    ax1.set_title("Inrush current and cumulative I²t during hot-plug (24 V step)",loc="left")
    ax1.legend(loc="upper right",frameon=True,edgecolor=LIGHT,ncol=3,fontsize=7.6)
    style(ax1)
    ax2.axhline(rating,color="#7f1d1d",lw=1.0,ls="--")
    ax2.axhline(0.5*rating,color="#7f1d1d",lw=0.7,ls=":")
    ax2.text(0.015,rating+0.04,f"F1 nominal melting {rating:.2f} A²s",fontsize=7.8,color="#7f1d1d")
    ax2.text(0.015,0.5*rating+0.04,"50% guideline 0.82 A²s",fontsize=7.2,color="#7f1d1d")
    ax2.set_ylim(0,1.85); ax2.set_xlim(0,1.2); ax2.set_ylabel("I²t (A²s)"); ax2.set_xlabel("time (ms)")
    style(ax2)
    fig.tight_layout(h_pad=0.8)
    save(fig,"fig09_inrush_wave.png")


if __name__=="__main__":
    fig_testbench()
    t,v5,v5m,vsw,il,v24=load_buck()
    fig_buck_startup(t,v5,v5m,vsw,il,v24)
    fig_buck_step(t,v5,v5m,vsw,il,v24)
    fig_buck_ripple(t,v5,v5m,vsw,il,v24)
    fig_driver_current()
    fig_driver_edges()
    fig_driver_ring()
    fig_inrush_limits()
    fig_inrush_wave()
