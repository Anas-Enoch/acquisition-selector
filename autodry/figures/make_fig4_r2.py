"""Fig 4, revision 2. Derived from the Fig 4 block of figures/make_figs.py (repository package 1.0.0-rc1); same marks, colours and type.
Changes: panel A plots the 18-ranking update and adds a row for the 17 robust cases; panel B adds the 17-case runs of the second platform.
Usage: make_fig4_r2.py TA_OUTCOMES_CSV TORC1_THRESHOLD_CSV TORC1_17CASE_R_RESULTS_CSV OUTDIR      (nothing is refitted or rerun here)"""
import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from PIL import Image
INK, DARK, BLUE, GRAY, ORANGE_EDGE = "#1f2937", "#3d4654", "#2f7fb0", "#9aa3af", "#c9791d"
def draw(outcomes_csv, threshold_csv, case17_csv):
    plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "axes.linewidth": 0.8, "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.bbox": "standard",
                         "axes.labelsize": 9, "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 8, "xtick.direction": "out", "ytick.direction": "out",
                         "mathtext.fontset": "custom", "mathtext.rm": "Liberation Sans", "mathtext.it": "Liberation Sans:italic", "mathtext.bf": "Liberation Sans:bold", "mathtext.cal": "Liberation Sans"})
    O = pd.read_csv(outcomes_csv).set_index("variant")
    ang = lambda v: (float(O.published_angle_deg[v]), float(O.angle_fixed_deg[v]), float(O.angle_own_deg[v]))      # published matrix, fixed terms, reselected terms
    rows = [("Permutation only", "reference R-full", None), ("21 improved fits", "S2 full mid", None), ("17 robust cases", "S2-17 full mid", None),
            ("Wild-type range, 70.77", "S3 full mid", "S3a full mid"), ("Wild-type range, 82.1", "S4 full mid", "S4a full mid")]
    fig, (a, c) = plt.subplots(1, 2, figsize=(7.5, 3.25), gridspec_kw={"width_ratios": [1.05, 1]}); n = len(rows); used = []
    for i, (lab, v, va) in enumerate(rows):
        y = n - 1 - i
        if va:
            p, fx, own = ang(va); used.append((lab + " (asymptotic cohort)", p, fx, own))
            a.plot(p, y + 0.17, "o", ms=4.6, color=GRAY); a.plot(fx, y, "^", ms=5.4, color=GRAY); a.plot(own, y - 0.17, "o", ms=4.6, mfc="white", mec=GRAY, mew=1.1)
        p, fx, own = ang(v); used.append((lab, p, fx, own))
        a.plot(p, y + 0.17, "o", ms=4.6, color=BLUE); a.plot(fx, y, "^", ms=5.4, color=DARK); a.plot(own, y - 0.17, "o", ms=4.6, mfc="white", mec=ORANGE_EDGE, mew=1.1)
    a.set_yticks(range(n - 1, -1, -1)); a.set_yticklabels([r[0] for r in rows]); a.set_ylim(-0.6, n - 0.4); a.set_xlim(-0.1, 2.75); a.set_xticks(np.arange(0, 2.6, 0.5)); a.set_xlabel("Largest PC1–PC2 principal angle (degrees)", color=INK)
    H = [Line2D([], [], marker="o", ls="", ms=4.6, color=BLUE), Line2D([], [], marker="^", ls="", ms=5.4, color=DARK), Line2D([], [], marker="o", ls="", ms=4.6, mfc="white", mec=ORANGE_EDGE, mew=1.1), Line2D([], [], marker="o", ls="", ms=4.6, color=GRAY)]
    a.legend(H, ["Published matrix", "Local, fixed terms", "Local, reselected terms", "Asymptotic cohorts"], frameon=False, loc="lower left", bbox_to_anchor=(-0.04, 1.0), ncol=2, columnspacing=1.0, handletextpad=0.1, labelspacing=0.25, fontsize=8, labelcolor=INK, borderpad=0.1)
    th = pd.read_csv(threshold_csv).set_index("scenario").pvalue; r17 = pd.read_csv(case17_csv).set_index("run").pval.astype(float)
    assert abs(r17["control_baseline"] - th["baseline"]) < 1e-15                                                   # the second platform's control equals the archived baseline
    tor = [("Baseline", th["baseline"], None, "o"), ("$\\mathit{GCN2}$ only", th["gcn2_only"], None, "o"), ("Other 18 only", th["robust18_without_gcn2"], None, "o"),
           ("All 19", th["robust19_midpoint"], (th["robust19_audit_min"], th["robust19_audit_max"]), "o"),
           ("17 robust", r17["robust17_midpoint"], (r17["robust17_audit_min"], r17["robust17_audit_max"]), "s")]
    m = len(tor)
    for i, (lab, p, rng, mk) in enumerate(tor):
        y = m - 1 - i
        if rng: c.plot(rng, [y, y], color=DARK, lw=1.6, solid_capstyle="butt")
        c.plot(p, y, mk, ms=4.6, mfc="white" if i == 0 else BLUE, mec=DARK if i == 0 else BLUE, mew=1.1, zorder=3)
    c.axvline(0.05, color=INK, lw=0.9, ls=(0, (3, 3)), zorder=0); c.set_yticks(range(m - 1, -1, -1)); c.set_yticklabels([t[0] for t in tor]); c.set_ylim(-0.6, m - 0.4); c.set_xlim(-0.007, 0.177); c.set_xticks([0, 0.05, 0.10, 0.15])
    c.set_xlabel("Nominal p, regulation of TORC1 signaling", color=INK)
    for ax in (a, c):
        for s in ("top", "right"): ax.spines[s].set_visible(False)
        for s in ("left", "bottom"): ax.spines[s].set_color(INK)
        ax.tick_params(colors=INK, length=3, width=0.8); ax.tick_params(axis="y", length=0)
    for ax, letter, x in ((a, "A", -0.5), (c, "B", -0.36)): ax.text(x, 1.02, letter, transform=ax.transAxes, fontsize=12, fontweight="bold", color=INK, ha="right", va="bottom")
    fig.subplots_adjust(left=0.2, right=0.985, top=0.86, bottom=0.155, wspace=0.6)
    return fig, used, [(t[0], float(t[1]), None if t[2] is None else (float(t[2][0]), float(t[2][1]))) for t in tor]
if __name__ == "__main__":
    fig, used, tor = draw(*sys.argv[1:4]); out = sys.argv[4]
    fig.savefig(f"{out}/Fig4.png", dpi=300); im = Image.open(f"{out}/Fig4.png").convert("RGB"); im.save(f"{out}/Fig4.tif", compression="tiff_lzw", dpi=(300, 300)); print("Fig4", im.size)
    for u in used: print("A", u)
    for t in tor: print("B", t)
