# -*- coding: utf-8 -*-
"""Style sample: palette ramps by name, and the small hand-drawn sprites (prayer ribbon, foreground silver grass)."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from style_assets import RAMPS, OUT, quant
N = 256
P = lambda k: np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in RAMPS[k].split()], float)
ink, tile, wood, wall, earth, pine, moss, water, red, lamp = [P(k) for k in RAMPS]


def nz(s, seed):
    n = nd.gaussian_filter(np.random.default_rng(seed).normal(0, 1, (N, N)), s, mode="wrap"); return n / n.std()


def ribbon():
    """red prayer strip for the boughs"""
    a = np.zeros((15, 5, 4), np.uint8)
    for y in range(15):
        x = 1 + (y > 5) - (y > 11); a[y, x:x + 3] = [(*red[3].astype(int), 255), (*red[4 if y % 5 < 2 else 3].astype(int), 255), (*red[1].astype(int), 255)]
    a[14, 2] = 0; Image.fromarray(a).save(f"{OUT}/ribbon.png")


def reeds(seed=5):
    """foreground silver grass for the two lower corners (drawn sharp; the scene blurs and darkens it)"""
    r = np.random.default_rng(seed); w, h = 960, 150; im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    for _ in range(520):
        side = r.random() < .5; u = r.random() ** 1.7 * 250; x = u if side else w - u * .9; L = (1 - u / 300) * r.uniform(45, 128); lean = r.uniform(4, 34) * (1 if r.random() < .75 else -1)
        c = tuple(int(v) for v in [pine[3], pine[4], moss[2], moss[3]][r.integers(4)]) + (255,)
        p = [(x + lean * t ** 2, h - L * t) for t in np.linspace(0, 1, 9)]; d.line(p, fill=c, width=2)
        if r.random() < .16:
            for t in np.linspace(.82, 1.12, 9): q = 3.2 * np.sin((t - .8) / .34 * np.pi) + .6; cx, cy = x + lean * t ** 2, h - L * t; d.ellipse((cx - q, cy - 3, cx + q, cy + 3), fill=(*[int(v) for v in wall[3]], 255))
    im.save(f"{OUT}/fg_reed.png")


if __name__ == "__main__":
    reeds(); ribbon()
