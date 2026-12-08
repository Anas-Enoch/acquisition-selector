"""Fig 1, redrawn from the numbers stated in the manuscript (census, Table 1, Table 2). Only the classification line in panel B
differs from the archived figure: it now reports the extended-domain classification."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
INK, MUTE, BOX, BOX2, RULE = "#1f2937", "#374151", "#eef1f5", "#dde6ec", "#d5dbe1"
fig = plt.figure(figsize=(7.5, 2.75)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
ax.text(5, 88, "A", fontsize=13, color=INK, va="center"); ax.text(9, 88, "Screen census", fontsize=13, color=INK, va="center")
for y, col, big, small in [(58, BOX, "5,759 library wells", "1,745 deposited well-level hits"), (33, BOX, "5,522 eligible wells", "237 excluded for incomplete descriptors"),
                           (9, BOX2, "1,644 hits  /  3,878 non-hits", "Deposited status among eligible wells")]:
    ax.add_patch(Rectangle((5, y), 40, 18, fc=col, ec="none")); ax.text(6.5, y + 12.2, big, fontsize=11.5, color=INK, va="center"); ax.text(6.5, y + 4.6, small, fontsize=9, color=MUTE, va="center")
for y0, y1 in [(57.5, 51.5), (32.5, 27.5)]: ax.add_patch(FancyArrowPatch((25, y0), (25, y1), arrowstyle="->", mutation_scale=9, lw=0.8, color=MUTE))
ax.text(55.5, 88, "B", fontsize=13, color=INK, va="center"); ax.text(59.5, 88, "Fresh seeded search", fontsize=13, color=INK, va="center")
ax.text(76, 71, "Hits", fontsize=10.5, color=INK, ha="center", va="center"); ax.text(91.5, 71, "Non-hits", fontsize=10.5, color=INK, ha="center", va="center")
for y, lab, a, b in [(59, "Improved", "72", "2"), (49, "Tied", "1,569", "3,876"), (39, "Worse", "3", "0")]:
    ax.text(55.5, y, lab, fontsize=10.5, color=INK, va="center"); ax.text(76, y, a, fontsize=10.5, color=INK, ha="center", va="center"); ax.text(91.5, y, b, fontsize=10.5, color=INK, ha="center", va="center")
    ax.plot([55.5, 95], [y - 5, y - 5], color=RULE, lw=0.8)
ax.text(55.5, 27, "21 hits lost at fixed inputs", fontsize=10.5, color=INK, va="center")
ax.text(55.5, 18.5, "17 robust losses, 4 borderline cases", fontsize=10.5, color=INK, va="center")
ax.text(55.5, 11.5, "under the extended scoring domain", fontsize=9, color=MUTE, va="center")
ax.text(55.5, 4.5, "Both improved non-hits retained non-hit status", fontsize=9, color=MUTE, va="center")
for ext, kw in [("png", dict(dpi=300)), ("tif", dict(dpi=300, pil_kwargs={"compression": "tiff_lzw"})), ("pdf", {})]: fig.savefig(f"figs/Fig1.{ext}", **kw)
print("Fig1 written")
