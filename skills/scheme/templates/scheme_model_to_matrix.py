"""Explanatory figure for the shared embedding data: structure -> per-atom embedding matrix -> stored forms (2026-11-20).
One figure per model. Rows: free ligand (L1) and HRh(CO)3L (L1). Columns: OVITO render, per-atom matrix, stored forms
(row of the site atom through a straight arrow; all atoms through a square bracket).
The matrix cells are a drawing (no data values); atom counts are those of L1 (115 and 123 atoms).
Inputs : figures/axes_renders/L1_level0.png, L1_level1.png
Outputs: figures/id_share__pooling_mace.png, figures/id_share__pooling_uma.png
Run    : conda run -n base python scripts/fig_share_pooling.py   (cost 0)"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

matplotlib.rcParams["mathtext.default"] = "regular"
HERE = Path(__file__).resolve().parent
FIG = HERE.parent / "figures"
FL = fm.FontProperties(family="Arial", size=21)
FT = fm.FontProperties(family="Arial", size=18)
ORANGE = "#e08a1e"
ROWS = [("Free ligand", "L1_level0.png", ["P", "C", "C", "C", "H", "H"], 115, [(0, "P")]),
        ("HRh(CO)$_3$L", "L1_level1.png", ["Rh", "P", "C", "O", "H", "H"], 123, [(0, "Rh"), (1, "P")])]
# site-atom labels on the renders: (text, atom position, text position) in pixels of the cropped image
LABELS = [[("P", (360, 433), (150, 730))],
          [("Rh", (308, 410), (120, 90)), ("P", (387, 438), (150, 760))]]
MODELS = [("mace", "MACE-OMOL", 3072, "Blues", "#3b6fb6"), ("uma", "UMA (OMol25)", 128, "Greens", "#2a9d5c")]

for tag, mname, D, cmap, col in MODELS:
    rng = np.random.default_rng(0)
    fig = plt.figure(figsize=(19, 10.2))
    bg = fig.add_axes([0, 0, 1, 1])
    bg.set_xlim(0, 1)
    bg.set_ylim(0, 1)
    bg.axis("off")
    bg.text(0.52, 0.955, "Per-atom embedding", fontproperties=FL, ha="center", va="center")
    # element colours of the renders
    for q, (el, c) in enumerate((("H", "#eef0f6"), ("C", "#5b6070"), ("O", "#b3261e"), ("F", "#3f7d3a"), ("P", "#f59a1a"), ("Rh", "#1b8f9c"))):
        bg.scatter([0.03 + 0.042 * q], [0.955], s=260, color=c, edgecolors="#888888" if el == "H" else c, linewidths=1.0)
        bg.text(0.03 + 0.042 * q + 0.009, 0.955, el, fontproperties=FT, ha="left", va="center")
    for r, (name, png, atoms, n, sites) in enumerate(ROWS):
        y0 = 0.50 - 0.47 * r
        ax = fig.add_axes([0.005, y0, 0.26, 0.42])
        ax.imshow(plt.imread(FIG / "axes_renders" / png)[150:1000, 80:1130])
        ax.axis("off")
        for lab_, xy_, xt_ in LABELS[r]:                      # name the site atoms on the render
            ax.annotate(lab_, xy=xy_, xytext=xt_, fontproperties=FL, color=ORANGE, ha="center", va="center",
                        arrowprops=dict(arrowstyle="-", color=ORANGE, linewidth=1.8, shrinkA=2, shrinkB=0), zorder=5)
        bg.text(0.135, y0 - 0.005, f"{name}, {n} atoms", fontproperties=FL, ha="center", va="center")
        # pretrained model drawn as a small network between the structure and the matrix
        yc0, xs, cnt = y0 + 0.215, [0.295, 0.325, 0.355], [3, 4, 3]
        pts = [[(x, yc0 + 0.042 * (k - (c_ - 1) / 2)) for k in range(c_)] for x, c_ in zip(xs, cnt)]
        for a_, b_ in zip(pts[:-1], pts[1:]):
            for p1 in a_:
                for p2 in b_:
                    bg.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#b5b5b5", linewidth=0.9, zorder=1)
        for layer in pts:
            bg.scatter([p[0] for p in layer], [p[1] for p in layer], s=230, color=col, edgecolors=col, zorder=2)
        bg.text(0.325, yc0 - 0.125, f"Pretrained\n{mname}", fontproperties=FT, ha="center", va="center", linespacing=1.3)
        bg.add_patch(FancyArrowPatch((0.258, yc0), (0.283, yc0), arrowstyle="-|>", mutation_scale=20, color="#555555", linewidth=1.8))
        bg.add_patch(FancyArrowPatch((0.367, yc0), (0.392, yc0), arrowstyle="-|>", mutation_scale=20, color="#555555", linewidth=1.8))
        am = fig.add_axes([0.405, y0 + 0.03, 0.2226, 0.385])
        nr, nc = len(atoms) + 1, 14
        for i in range(nr):
            for j in range(nc):
                if i != nr - 2:
                    am.add_patch(Rectangle((j, i), 0.92, 0.86, facecolor=plt.get_cmap(cmap)(0.25 + 0.6 * rng.random()), edgecolor="none"))
        for si, _ in sites:
            am.add_patch(Rectangle((-0.12, si - 0.07), nc + 0.16, 1.0, facecolor="none", edgecolor=ORANGE, linewidth=2.5))
        for i, s in enumerate(atoms[:-1] + ["...", atoms[-1]]):
            am.text(-0.5, i + 0.43, s, fontproperties=FT, ha="right", va="center", color=ORANGE if i in [q for q, _ in sites] else "#1c1c1c")
        # dimensions of the matrix: rows = atoms of the structure, columns = features of the model
        dim = dict(arrowstyle="<->", color="#555555", linewidth=1.3, shrinkA=0, shrinkB=0)
        am.annotate("", xy=(0, -0.42), xytext=(nc - 0.08, -0.42), arrowprops=dim)
        am.text(nc / 2, -0.62, f"{D} features", fontproperties=FT, ha="center", va="bottom", color="#333333")
        am.annotate("", xy=(-2.4, 0), xytext=(-2.4, nr - 0.14), arrowprops=dim)
        am.text(-2.65, (nr - 0.14) / 2, f"{n} atoms", fontproperties=FT, ha="right", va="center", rotation=90, color="#333333")
        am.set_xlim(-3.4, nc + 0.1)
        am.set_ylim(nr + 0.1, -1.3)
        am.axis("off")
        fy = lambda i: y0 + 0.03 + 0.385 * (1 - (i + 1.3) / (nr + 1.4))     # matrix row coordinate -> figure y
        x0, xv, xt = 0.634, 0.705, 0.84
        for si, sn in sites:                                                 # site atoms: straight arrow from the framed row
            yc = fy(si + 0.43)
            bg.add_patch(FancyArrowPatch((x0 + 0.012, yc), (xv - 0.01, yc), arrowstyle="-|>", mutation_scale=18, color=ORANGE, linewidth=1.6))
            for j in range(14):
                bg.add_patch(Rectangle((xv + 0.0095 * j, yc - 0.0075), 0.0083, 0.015, facecolor=ORANGE, edgecolor="none", alpha=0.45 + 0.55 * rng.random()))
            bg.text(xt, yc, f"{sn}, 1 x {D}", fontproperties=FT, ha="left", va="center")
        yt, yb = fy(-0.07), fy(nr - 0.14)                                    # all atoms: square bracket over every row
        bg.plot([x0 - 0.007, x0, x0, x0 - 0.007], [yt, yt, yb, yb], color=col, linewidth=1.8, solid_capstyle="butt")
        ym = fy(4.4)
        bg.add_patch(FancyArrowPatch((x0, ym), (xv - 0.01, ym), arrowstyle="-|>", mutation_scale=18, color=col, linewidth=1.6))
        for j in range(14):
            for q in range(5):
                bg.add_patch(Rectangle((xv + 0.0095 * j, ym - 0.0445 + q * 0.018), 0.0083, 0.015, facecolor=col, edgecolor="none", alpha=0.45 + 0.55 * rng.random()))
        bg.text(xt, ym, f"All atoms, {n} x {D}", fontproperties=FT, ha="left", va="center")
    fig.savefig(FIG / f"id_share__pooling_{tag}.png", dpi=130, facecolor="white")
    plt.close(fig)
print("saved")
