# -*- coding: utf-8 -*-
"""buildings/tide_lantern_flame.png: 4-frame flicker of the lit tide lantern (art list 32x48, 4 frames in a row + .json).
The lit lantern (scene_finish output) sits bottom-aligned in each 32x48 cell; the warm paper pixels are re-lit with a
radial hot core whose centre and strength move a little per frame, like a candle flame swaying inside."""
import json
import numpy as np
from PIL import Image

SRC = "out/scene/buildings/tide_lantern_lit.png"
OUT = "out/scene/buildings/tide_lantern_flame"
W, H = 32, 48
FRAMES = [(0, 0, 1.00), (1, -1, 1.10), (-1, 1, 0.92), (0, -2, 1.05)]   # (dx, dy, strength) of the hot core

base = Image.open(SRC).convert("RGBA")
cell = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cell.alpha_composite(base, ((W - base.width) // 2, H - base.height))
a = np.array(cell).astype(float)
r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
warm = (al > 0) & (r > 150) & (r > b + 40)                      # lit paper, not the frame or the ink outline
ys, xs = np.where(warm); cy, cx = ys.mean(), xs.mean()
yy, xx = np.mgrid[0:H, 0:W]
sheet = Image.new("RGBA", (W * len(FRAMES), H), (0, 0, 0, 0))
for i, (dx, dy, k) in enumerate(FRAMES):
    d = np.hypot(xx - (cx + dx), (yy - (cy + dy)) * 0.85)
    glow = np.clip(1 - d / 11, 0, 1) * 70 * k + (k - 1) * 60     # brighter towards the core
    f = a.copy()
    for c, w in ((0, 1.0), (1, 0.8), (2, 0.45)):
        f[..., c] = np.where(warm, np.clip(a[..., c] + glow * w, 0, 255), a[..., c])
    # quantise to 8 levels per channel so it stays pixel-art crisp
    f[..., :3] = np.where(warm[..., None], np.round(f[..., :3] / 16) * 16, f[..., :3])
    sheet.alpha_composite(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)), (i * W, 0))
sheet.save(OUT + ".png")
json.dump({"image": "tide_lantern_flame.png", "frame_width": W, "frame_height": H, "hframes": len(FRAMES), "vframes": 1,
           "animations": {"flicker": {"frames": list(range(len(FRAMES))), "fps": 6, "loop": True}},
           "_source": "lantern_flame.py from buildings/tide_lantern_lit.png"}, open(OUT + ".json", "w", encoding="utf-8"), indent=1)
sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST).save("out/preview/lantern_flame.png")
