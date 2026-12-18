"""Scheme of the DFT part of the shared repo: free-ligand structure -> DFT single point and morfeus -> descriptor table (2026-11-20).
The table cells are a drawing (no data values). 69 ligands x 13 descriptors as in ligand_descriptors_kraken_format.csv.
Inputs : figures/axes_renders/L1_level0.png
Output : figures/id_share__dft.png
Run    : conda run -n base python scripts/fig_share_dft.py   (cost 0)"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

matplotlib.rcParams["mathtext.default"] = "regular"
HERE = Path(__file__).resolve().parent
FIG = HERE.parent / "figures"
FL = fm.FontProperties(family="Arial", size=21)
FT = fm.FontProperties(family="Arial", size=18)
ORANGE, GREY = "#e08a1e", "#555555"
GROUPS = [("HOMO", 1, "Purples"), ("V$_{min}$", 1, "Reds"), ("Buried volume", 6, "Oranges"), ("Sterimol", 4, "YlOrBr"), ("Volume", 1, "Greys")]
rng = np.random.default_rng(1)

fig = plt.figure(figsize=(19, 6.2))
bg = fig.add_axes([0, 0, 1, 1])
bg.set_xlim(0, 1)
bg.set_ylim(0, 1)
bg.axis("off")
for q, (el, c) in enumerate((("H", "#eef0f6"), ("C", "#5b6070"), ("O", "#b3261e"), ("F", "#3f7d3a"), ("P", "#f59a1a"))):
    bg.scatter([0.03 + 0.042 * q], [0.93], s=260, color=c, edgecolors="#888888" if el == "H" else c, linewidths=1.0)
    bg.text(0.03 + 0.042 * q + 0.009, 0.93, el, fontproperties=FT, ha="left", va="center")
bg.text(0.70, 0.93, "Free-ligand descriptors", fontproperties=FL, ha="center", va="center")
ax = fig.add_axes([0.005, 0.10, 0.26, 0.74])
ax.imshow(plt.imread(FIG / "axes_renders/L1_level0.png")[150:1000, 80:1130])
ax.axis("off")
ax.annotate("P", xy=(360, 433), xytext=(150, 730), fontproperties=FL, color=ORANGE, ha="center", va="center",
            arrowprops=dict(arrowstyle="-", color=ORANGE, linewidth=1.8, shrinkA=2, shrinkB=0))
bg.text(0.135, 0.07, "Free ligand", fontproperties=FL, ha="center", va="center")
# calculation box
yc = 0.47
bg.add_patch(FancyBboxPatch((0.300, yc - 0.13), 0.125, 0.26, boxstyle="round,pad=0.008,rounding_size=0.015", facecolor="#f3f3f3", edgecolor=GREY, linewidth=1.5))
bg.text(0.3625, yc + 0.06, "DFT", fontproperties=FL, ha="center", va="center")
bg.text(0.3625, yc - 0.04, "PBE0-D3BJ\ndef2-SVP", fontproperties=FT, ha="center", va="center", linespacing=1.3)
bg.add_patch(FancyArrowPatch((0.262, yc), (0.288, yc), arrowstyle="-|>", mutation_scale=20, color=GREY, linewidth=1.8))
bg.add_patch(FancyArrowPatch((0.437, yc), (0.463, yc), arrowstyle="-|>", mutation_scale=20, color=GREY, linewidth=1.8))
# descriptor table: rows = ligands, columns = 13 descriptors in 5 groups
am = fig.add_axes([0.475, 0.06, 0.50, 0.80])
rows = ["L1", "L2", "L3", "L4", "...", "L69"]
x = 0
for g, k, cm in GROUPS:
    for j in range(k):
        for i, r in enumerate(rows):
            if r != "...":
                am.add_patch(Rectangle((x + j, i), 0.92, 0.86, facecolor=plt.get_cmap(cm)(0.25 + 0.45 * rng.random()), edgecolor="none"))
    am.plot([x + 0.02, x + 0.02, x + k - 0.1, x + k - 0.1], [-0.12, -0.3, -0.3, -0.12], color=GREY, linewidth=1.3)
    am.text(x + k / 2 - 0.04, -0.45, g, fontproperties=FT, ha="center" if k > 1 else "left", va="bottom", rotation=0 if k > 1 else 50, rotation_mode="anchor")
    x += k
for i, r in enumerate(rows):
    am.text(-0.35, i + 0.43, r, fontproperties=FT, ha="right", va="center")
dim = dict(arrowstyle="<->", color=GREY, linewidth=1.3, shrinkA=0, shrinkB=0)
am.annotate("", xy=(-1.7, 0), xytext=(-1.7, len(rows) - 0.14), arrowprops=dim)
am.text(-1.95, (len(rows) - 0.14) / 2, "69 ligands", fontproperties=FT, ha="right", va="center", rotation=90, color="#333333")
am.annotate("", xy=(0, len(rows) + 0.25), xytext=(13 - 0.08, len(rows) + 0.25), arrowprops=dim)
am.text(6.5, len(rows) + 0.45, "13 descriptors", fontproperties=FT, ha="center", va="top", color="#333333")
am.set_xlim(-2.8, 14.4)
am.set_ylim(len(rows) + 1.3, -2.3)
am.axis("off")
fig.savefig(FIG / "id_share__dft.png", dpi=130, facecolor="white")
print("saved")
