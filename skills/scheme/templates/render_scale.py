"""Real-space scale of the OVITO scheme renders, so that one Cu atom has the same size in every image of a group.

s_render.py frames each structure on its own: an orthographic view whose visible width is
extent * MARGIN, with extent = 2 * (largest distance of an atom from the bounding-box centre + 1.3 A).
The same numbers are recomputed here from the structure file.
"""
from pathlib import Path

import numpy as np
from ase.io import read
from PIL import Image

SCHEME = Path(__file__).resolve().parent.parent / "renders" / "scheme"
PAIRS = [("s_out", "s_struct"), ("s_out", "c_struct"), ("c_out", "c_struct"), ("f_out", "f_struct")]
MARGIN = 1.08


def ang_per_px(name):
    """Angstrom per pixel of renders/scheme/*_out/<name>.png."""
    for out, struct in PAIRS:
        img, xyz = SCHEME / out / f"{name}.png", SCHEME / struct / f"{name}.xyz"
        if img.exists() and xyz.exists():
            pos = read(xyz).positions
            centre = (pos.max(axis=0) + pos.min(axis=0)) / 2
            extent = 2 * (np.linalg.norm(pos - centre, axis=1).max() + 1.3)
            return extent * MARGIN / Image.open(img).size[0]
    raise FileNotFoundError(name)


def common_sizes(named_arrays, box):
    """named_arrays: [(name, cropped image array)]. Returns the longer-side length in inches for each image,
    all at one inch-per-angstrom scale, the largest image filling `box` inches."""
    real = [max(a.shape[:2]) * ang_per_px(n) for n, a in named_arrays]
    k = box / max(real)
    return [r * k for r in real]
