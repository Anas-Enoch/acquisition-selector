"""Figures 1-4 for the PLOS ONE submission. Run from anywhere: python3 figures/make_figs.py <outdir>   (reads only files inside this package)
Sources (all existing result tables; nothing is refitted or rerun here):
  Fig 1  counts stated in the manuscript (census, Table 1, Table 2)
  Fig 2  A, B: observations and fitted vectors of the separate implementation (recomputation_21/wells/*_obs.csv, recomputation_21/out/fits_R_with_python.csv);
         C: extended-domain intervals (final_qualification/out/domains_summary.csv, columns R18_lo/R18_hi), asserted equal to Table 2 at 5 decimals
         (figures/source/table2_extended_intervals.csv holds the Table 2 values)
  Fig 3  figures/source/bootstrap_summary.csv and new_h0_*_hmp.csv: the recorded bootstrap run and its constrained-fit HMP tables
  Fig 4  A: figures/source/pca_stability_*.csv of the bootstrap-cohort and asymptotic-cohort runs; published-matrix angles as recorded;
         B: nominal p-values of the six R fgsea runs (figures/source/torc1_threshold.csv, copied from the v0.6 review evidence archive)
Text is Liberation Sans (metric-compatible with Arial), 8-11 pt at the stated size. TIFF: 300 dpi, RGB, LZW."""
import sys, os, importlib.util, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle, FancyArrowPatch
from PIL import Image
OUT = sys.argv[1]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; R21 = ROOT + "recomputation_21/"; SRC = ROOT + "figures/source/"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "axes.linewidth": 0.8, "pdf.fonttype": 42, "ps.fonttype": 42,
                     "mathtext.fontset": "custom", "mathtext.rm": "Liberation Sans", "mathtext.it": "Liberation Sans:italic", "mathtext.bf": "Liberation Sans:bold", "mathtext.cal": "Liberation Sans"})
INK, MUTE, RULE, BOX = "#1f2937", "#4b5563", "#c9d0d8", "#eef1f5"
DARK, BLUE, ORANGE, LIGHT, GRAY = "#3d4654", "#2f7fb0", "#e9a04b", "#b7d3e6", "#9aa3af"
def save(fig, name):
    fig.savefig(f"{OUT}/{name}.pdf"); fig.savefig(f"{OUT}/{name}.png", dpi=300); plt.close(fig)
    im = Image.open(f"{OUT}/{name}.png").convert("RGB"); im.save(f"{OUT}/{name}.tif", compression="tiff_lzw", dpi=(300, 300)); print(name, im.size)
def clean(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(INK)
    ax.tick_params(colors=INK, length=3, width=0.8)
def panel(ax, letter, x=-0.02, y=1.04): ax.text(x, y, letter, transform=ax.transAxes, fontsize=12, fontweight="bold", color=INK, ha="right", va="bottom")

# ---------------------------------------------------------------- Fig 1
fig = plt.figure(figsize=(7.5, 2.6)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
ax.text(2.2, 92, "A", fontsize=12, fontweight="bold", color=INK, va="center")
for y, big, small in [(64, "5,759 library wells", "1,745 deposited well-level hits"), (36, "5,522 eligible wells", "237 excluded for incomplete descriptors"),
                      (8, "1,644 hits and 3,878 non-hits", "Deposited status among eligible wells")]:
    ax.add_patch(Rectangle((6, y), 38, 20, fc=BOX, ec=RULE, lw=0.6)); ax.text(8, y + 13.2, big, fontsize=11, color=INK, va="center"); ax.text(8, y + 5.2, small, fontsize=8.5, color=MUTE, va="center")
for y0, y1 in [(63.3, 57), (35.3, 29)]: ax.add_patch(FancyArrowPatch((25, y0), (25, y1), arrowstyle="-|>", mutation_scale=8, lw=0.8, color=MUTE))
ax.text(51.2, 92, "B", fontsize=12, fontweight="bold", color=INK, va="center")
ax.text(55, 78, "Fresh seeded search", fontsize=10, color=INK, va="center"); ax.text(80, 78, "Hits", fontsize=10, color=INK, ha="center", va="center"); ax.text(93, 78, "Non-hits", fontsize=10, color=INK, ha="center", va="center")
ax.plot([55, 98], [72, 72], color=INK, lw=0.8)
for y, lab, a, b in [(64, "Improved", "72", "2"), (53, "Tied", "1,569", "3,876"), (42, "Worse", "3", "0")]:
    ax.text(55, y, lab, fontsize=10, color=INK, va="center"); ax.text(80, y, a, fontsize=10, color=INK, ha="center", va="center"); ax.text(93, y, b, fontsize=10, color=INK, ha="center", va="center")
ax.plot([55, 98], [36, 36], color=INK, lw=0.8)
ax.text(55, 27.5, "21 hits lost at fixed inputs", fontsize=10, color=INK, va="center")
ax.text(55, 18.5, "17 robust losses and 4 borderline cases", fontsize=10, color=INK, va="center")
ax.text(55, 11.5, "under the extended scoring domain", fontsize=8.5, color=MUTE, va="center")
ax.text(55, 3.8, "Both improved non-hits remained non-hits", fontsize=8.5, color=MUTE, va="center")
save(fig, "Fig1")

# ---------------------------------------------------------------- Fig 2
spec = importlib.util.spec_from_file_location("m", R21 + "code/model_py.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
F = pd.read_csv(R21 + "out/fits_R_with_python.csv"); E = pd.read_csv(R21 + "out/evidence_table.csv"); D = pd.read_csv(ROOT + "final_qualification/out/domains_summary.csv")
t2 = {r.mutant: (r.extended_lo, r.extended_hi, r.decision) for r in pd.read_csv(SRC + "table2_extended_intervals.csv").itertuples()}
D = D[D.name.isin(t2)].copy(); assert len(D) == 21
for r in D.itertuples():
    assert abs(round(r.R18_lo, 5) - t2[r.name][0]) < 1e-9 and abs(round(r.R18_hi, 5) - t2[r.name][1]) < 1e-9, r.name
    assert (r.classification == "borderline") == (t2[r.name][2] == "Borderline"), r.name
fig = plt.figure(figsize=(7.5, 4.3)); gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.25], left=0.085, right=0.975, top=0.9, bottom=0.115, hspace=0.3, wspace=0.42)
for k, (gene, letter) in enumerate([("RPL31A", "A"), ("CSL4", "B")]):
    ax = fig.add_subplot(gs[k, 0]); r = E[E.name == gene].iloc[0]; o = pd.read_csv(f"{R21}wells/{r.wid}_obs.csv"); Tm = o.time.max(); y0 = o.intensity.min(); R = o.intensity.max() - y0; tt = np.linspace(0, Tm, 1001)
    vd = F[(F.wid == r.wid) & (F.tag == "deposited_recovered")].iloc[0][[p + "_N" for p in m.PN]].values.astype(float)
    vb = F[(F.wid == r.wid) & (F.tag == r.improved_from)].iloc[0][[p + "_N" for p in m.PN]].values.astype(float)
    ax.axvline(12, color=MUTE, lw=0.8, ls=(0, (1, 2)), zorder=0)
    ax.plot(tt, y0 + R * m.model(tt / Tm, np.clip(vd, m.LB, m.UB)), color=GRAY, lw=1.6, ls=(0, (4, 2)), label="Recovered deposited fit")
    ax.plot(tt, y0 + R * m.model(tt / Tm, np.clip(vb, m.LB, m.UB)), color=BLUE, lw=1.6, label="Improved fit")
    ax.plot(o.time, o.intensity, "o", ms=3.6, mfc="white", mec=INK, mew=0.8, zorder=3, label="Classifier score")
    ax.set_xlim(-0.5, 19.5); ax.set_ylim(-4, 104); ax.set_xticks([0, 6, 12, 18]); ax.set_yticks([0, 25, 50, 75, 100]); ax.set_ylabel("Classifier score (%)", color=INK); clean(ax); panel(ax, letter, x=-0.2, y=0.98)
    ax.text(0.97, 0.8, gene, transform=ax.transAxes, fontsize=9.5, fontstyle="italic", color=INK, va="center", ha="right")
    if k == 1: ax.set_xlabel("Time (h)", color=INK)
    if k == 0: ax.legend(frameon=False, fontsize=8, loc="lower left", bbox_to_anchor=(-0.02, 1.02), ncol=2, handlelength=2.2, columnspacing=1.2, labelspacing=0.3, labelcolor=INK, borderpad=0)
ax = fig.add_subplot(gs[:, 1]); D = D.sort_values("R18_lo").reset_index(drop=True); n = len(D)
for i, r in enumerate(D.itertuples()):
    y = n - 1 - i; bord = r.classification == "borderline"; col = ORANGE if bord else BLUE
    ax.plot([r.R18_lo, r.R18_hi], [y, y], color=col, lw=1.6, solid_capstyle="butt")
    ax.plot(r.R18_lo, y, "o", ms=4.6, mfc="white" if bord else BLUE, mec="#c9791d" if bord else BLUE, mew=1.1, zorder=3)
ax.axvline(0.01, color=INK, lw=0.9, ls=(0, (3, 3)), zorder=0); ax.set_xscale("log"); ax.set_xlim(0.004, 0.7); ax.set_xticks([0.005, 0.01, 0.05, 0.1, 0.5]); ax.set_xticklabels(["0.005", "0.01", "0.05", "0.1", "0.5"]); ax.minorticks_off()
ax.set_yticks(range(n)); ax.set_yticklabels(list(D.name)[::-1], fontsize=8, fontstyle="italic"); ax.set_ylim(-0.8, n - 0.2); ax.set_xlabel("Extended HMP interval", color=INK); clean(ax); ax.tick_params(axis="y", length=0); panel(ax, "C", x=-0.2, y=0.985)
ax.legend([Line2D([], [], marker="o", color=BLUE, lw=1.6, ms=4.6), Line2D([], [], marker="o", color=ORANGE, lw=1.6, ms=4.6, mfc="white", mec="#c9791d", mew=1.1)], ["Robust loss", "Borderline"],
          frameon=False, fontsize=8, loc="upper right", labelcolor=INK, borderpad=0.2, handlelength=2.2)
save(fig, "Fig2")

# ---------------------------------------------------------------- Fig 3
b = pd.read_csv(SRC + "bootstrap_summary.csv")
def parts(b0, col):
    q = b[np.isclose(b.b0, b0)]; rej = q[col] < 0.05
    h = pd.read_csv(SRC + f"new_h0_{'7077' if b0 < 80 else '821'}_hmp.csv").set_index("ID").reindex(q.ID[~rej]); assert h.HMP_lo.notna().all()
    non, hit = int((h.HMP_lo >= 0.01).sum()), int((h.HMP_hi < 0.01).sum()); return [int(rej.sum()), non, len(h) - non - hit, hit]
rows = [("70.77", parts(70.77, "p_boot")), ("82.1", parts(82.1, "p_boot")), ("70.77", parts(70.77, "p_asym")), ("82.1", parts(82.1, "p_asym"))]
print(rows); assert [p for _, p in rows] == [[29, 23, 0, 0], [11, 34, 5, 2], [31, 21, 0, 0], [15, 30, 5, 2]]
fig, ax = plt.subplots(figsize=(6.5, 3.1)); ys = [3.35, 2.55, 1.25, 0.45]; cols = [DARK, BLUE, ORANGE, LIGHT]; tc = ["white", "white", INK, INK]
for y, (lab, p) in zip(ys, rows):
    left = 0
    for v, c, t in zip(p, cols, tc):
        if v: ax.barh(y, v, left=left, height=0.56, color=c, edgecolor="white", linewidth=1.2); ax.text(left + v / 2, y, str(v), ha="center", va="center", color=t, fontsize=9)
        left += v
    ax.text(-1.0, y, lab, ha="right", va="center", color=INK, fontsize=9)
ax.text(0, 3.84, "Bootstrap reference (999 replicates per well)", ha="left", va="bottom", color=INK, fontsize=9); ax.text(0, 1.74, "Asymptotic reference", ha="left", va="bottom", color=INK, fontsize=9)
ax.set_xlim(0, 52); ax.set_ylim(0, 4.75); ax.set_yticks([]); ax.set_xticks(range(0, 51, 10)); ax.set_xlabel("Testable capped hits (wells)", color=INK)
ax.text(-6.2, 1.9, "Steepness threshold $b_0$", rotation=90, ha="center", va="center", color=INK, fontsize=9)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_position(("outward", 6)); ax.spines["bottom"].set_bounds(0, 50); ax.spines["bottom"].set_color(INK); ax.tick_params(colors=INK, length=3)
ax.legend([Rectangle((0, 0), 1, 1, color=c) for c in cols], ["Wild-type range rejected", "Non-hit", "Borderline", "Hit"], ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.08),
          handlelength=1, handleheight=0.9, columnspacing=1.8, labelcolor=INK, fontsize=8.5)
fig.subplots_adjust(left=0.16, right=0.97, top=0.92, bottom=0.2); save(fig, "Fig3")

# ---------------------------------------------------------------- Fig 4
pn, pf = pd.read_csv(SRC + "pca_stability_bootstrap_cohorts.csv"), pd.read_csv(SRC + "pca_stability_asymptotic_cohorts.csv")
def loc(P, sc): g = P[P.reference_or_scenario == sc].set_index("universe").max_principal_angle_deg; return g["fixed"], g["own selection"]
pub_new = {"S0_seed2": 0.813, "S2": 0.971, "S3": 0.567, "S4": 0.686}; pub_fro = {"S3": 0.773, "S4": 0.864}       # published-matrix angles as recorded
labels = [("Permutation only", "S0_seed2"), ("21 improved fits", "S2"), ("Wild-type range, 70.77", "S3"), ("Wild-type range, 82.1", "S4")]
fig, (a, c) = plt.subplots(1, 2, figsize=(7.5, 2.9), gridspec_kw={"width_ratios": [1.05, 1]})
for i, (lab, sc) in enumerate(labels):
    y = 3 - i; fx, own = loc(pn, sc)
    if sc in pub_fro:
        ffx, fown = loc(pf, sc); a.plot(pub_fro[sc], y + 0.17, "o", ms=4.6, color=GRAY); a.plot(ffx, y, "^", ms=5.4, color=GRAY); a.plot(fown, y - 0.17, "o", ms=4.6, mfc="white", mec=GRAY, mew=1.1)
    a.plot(pub_new[sc], y + 0.17, "o", ms=4.6, color=BLUE); a.plot(fx, y, "^", ms=5.4, color=DARK); a.plot(own, y - 0.17, "o", ms=4.6, mfc="white", mec="#c9791d", mew=1.1)
    print(lab, pub_new[sc], round(fx, 2), round(own, 2))
a.set_yticks([3, 2, 1, 0]); a.set_yticklabels([l for l, _ in labels]); a.set_ylim(-0.6, 3.6); a.set_xlim(-0.1, 2.75); a.set_xticks(np.arange(0, 2.6, 0.5)); a.set_xlabel("Largest PC1–PC2 principal angle (degrees)", color=INK)
H = [Line2D([], [], marker="o", ls="", ms=4.6, color=BLUE), Line2D([], [], marker="^", ls="", ms=5.4, color=DARK), Line2D([], [], marker="o", ls="", ms=4.6, mfc="white", mec="#c9791d", mew=1.1), Line2D([], [], marker="o", ls="", ms=4.6, color=GRAY)]
a.legend(H, ["Published matrix", "Local, fixed terms", "Local, reselected terms", "Asymptotic cohorts"], frameon=False, loc="upper right", bbox_to_anchor=(1.04, 1.02), handletextpad=0.1, labelspacing=0.25, fontsize=8, labelcolor=INK, borderpad=0.1)
tor = [("Baseline", 0.0381, None), ("GCN2 only", 0.0806, None), ("Other 18 only", 0.0611, None), ("All 19", 0.1260, (0.1023, 0.1478))]
th = pd.read_csv(SRC + "torc1_threshold.csv").set_index("scenario").pvalue
for key, val in [("baseline", 0.0381), ("gcn2_only", 0.0806), ("robust18_without_gcn2", 0.0611), ("robust19_midpoint", 0.1260), ("robust19_audit_min", 0.1023), ("robust19_audit_max", 0.1478)]: assert abs(round(th[key], 4) - val) < 1e-9, key
for i, (lab, p, rng) in enumerate(tor):
    y = 3 - i
    if rng: c.plot(rng, [y, y], color=DARK, lw=1.6, solid_capstyle="butt")
    c.plot(p, y, "o", ms=4.6, mfc="white" if i == 0 else BLUE, mec=DARK if i == 0 else BLUE, mew=1.1, zorder=3)
c.axvline(0.05, color=INK, lw=0.9, ls=(0, (3, 3)), zorder=0); c.set_yticks([3, 2, 1, 0]); c.set_yticklabels(["Baseline", "$\\mathit{GCN2}$ only", "Other 18 only", "All 19"]); c.set_ylim(-0.6, 3.6); c.set_xlim(-0.007, 0.177); c.set_xticks([0, 0.05, 0.10, 0.15])
c.set_xlabel("Nominal p, regulation of TORC1 signaling", color=INK)
for ax in (a, c): clean(ax); ax.tick_params(axis="y", length=0)
panel(a, "A", x=-0.5, y=1.0); panel(c, "B", x=-0.36, y=1.0)
fig.subplots_adjust(left=0.2, right=0.985, top=0.93, bottom=0.17, wspace=0.6); save(fig, "Fig4")
