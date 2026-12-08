"""Per-well audit figure: observations, recovered deposited fit, improved fit. python3 -I a13_figure.py <wells> <fits.csv> <evidence.csv> <out.png>"""
import sys, importlib.util, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
wd, fp, ep, outp = sys.argv[1:5]
spec = importlib.util.spec_from_file_location("m", "/home/claude/p3/code/model_py.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
f = pd.read_csv(fp); E = pd.read_csv(ep); PN = m.PN
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6})
fig, axs = plt.subplots(6, 4, figsize=(11.5, 14.2), sharex=True, sharey=True); axs = axs.ravel(); INK, MUTE, BLUE, GREY = "#1f2328", "#59636e", "#1f6feb", "#8b949e"
for i, r in enumerate(E.itertuples()):
    ax = axs[i]; o = pd.read_csv(f"{wd}/{r.wid}_obs.csv"); Tm = o.time.max(); y0 = o.intensity.min(); R = o.intensity.max() - y0; tt = np.linspace(0, 20, 1001)
    vd = f[(f.wid == r.wid) & (f.tag == "deposited_recovered")].iloc[0][[p + "_N" for p in PN]].values.astype(float)
    vb = f[(f.wid == r.wid) & (f.tag == r.improved_from)].iloc[0][[p + "_N" for p in PN]].values.astype(float)
    ax.axvline(12, color="#d0d7de", lw=0.6, zorder=0)
    ax.plot(tt, y0 + R * m.model(tt / Tm, np.clip(vd, m.LB, m.UB)), color=GREY, lw=1.4, ls=(0, (4, 2)), label="deposited fit (recovered)")
    ax.plot(tt, y0 + R * m.model(tt / Tm, np.clip(vb, m.LB, m.UB)), color=BLUE, lw=1.4, label="improved fit")
    ax.plot(o.time, o.intensity, "o", ms=3.2, mfc="white", mec=INK, mew=0.8, label="classifier scores (S2)", zorder=3)
    hit = r.hmp_deposited < 0.01
    ax.set_title(f"{r.name if not r.name.startswith('nonhit') else 'published non-hit'}  ·  {r.well}", fontsize=8.5, color=INK, loc="left", pad=14)
    ax.text(0, 1.02, f"ℓ {r.ll_recorded:.2f} → {r.ll_improved:.2f}   HMP {r.hmp_deposited:.4f} → {r.primary_lo:.4f}–{r.primary_hi:.4f}", transform=ax.transAxes, fontsize=7.2, color=MUTE, va="bottom")
    ax.tick_params(length=2.5, width=0.6, colors=MUTE); ax.set_xticks([0, 6, 12, 18]); ax.grid(axis="y", color="#eaeef2", lw=0.5); ax.set_axisbelow(True)
axs[23].axis("off"); h, l = axs[0].get_legend_handles_labels()
axs[23].legend(h, l, loc="center left", frameon=False, fontsize=8.5, handlelength=3)
axs[23].text(0.02, 0.12, "vertical line: replenishment at 12 h\nHMP after →: my primary interval\n(all 18 descriptors recomputed)", transform=axs[23].transAxes, fontsize=7.5, color=MUTE)
for ax in axs[19:23]: ax.set_xlabel("time (h)", color=MUTE); ax.tick_params(labelbottom=True)
for ax in axs[::4]: ax.set_ylabel("autophagy score P1_30 (%)", color=MUTE)
fig.suptitle("Independent recomputation of the 21 losses and the two improved non-hits: same observations, same model and bounds", x=0.01, ha="left", fontsize=10.5, color=INK, y=0.995)
fig.tight_layout(rect=(0, 0, 1, 0.985), h_pad=1.6); fig.savefig(outp, dpi=140); print("written", outp)
