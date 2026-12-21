# -*- coding: utf-8 -*-
"""Story CGs: FLUX raw/c_<name>_s<seed>.png (1344x768) -> out/cg/cg/<name>.png 960x540, opaque.
Pixel look lighter than the sprites (art_list: shrink to 480x270, nearest back up to 960x540), adaptive palette of 48
colours so each picture keeps its own mood (warm lantern red, cold underwater blue...)."""
import os, sys, glob, json
from PIL import Image, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "out", "cg", "cg")


def unbar(im):
    """FLUX sometimes paints cinematic letterbox bars: cut flat near-black rows off top and bottom (plus 2 px of edge)"""
    import numpy as np
    a = np.array(im.convert("L")).astype(int)
    def flat(r): return a[r].mean() < 10 and a[r].std() < 5
    top = 0
    while top < a.shape[0] // 4 and flat(top): top += 1
    bot = a.shape[0]
    while bot > a.shape[0] * 3 // 4 and flat(bot - 1): bot -= 1
    top, bot = (top + 2 if top else 4), (bot - 2 if bot < a.shape[0] else a.shape[0] - 4)
    return im.crop((0, top, im.width, bot))


def finish(name, seed=None):
    files = sorted(glob.glob(os.path.join(D, "raw", f"c_{name}_s*.png")))
    f = [x for x in files if seed and f"_s{seed}" in x] or files
    if not f: print("missing", name); return None
    im = unbar(Image.open(f[0]).convert("RGB"))
    # cover-fit to 16:9 (bars removed leave a wider picture: crop its sides)
    k = max(960 / im.width, 540 / im.height)
    w, h = round(im.width * k), round(im.height * k)
    im = im.resize((w, h), Image.LANCZOS)
    im = im.crop(((w - 960) // 2, (h - 540) // 2, (w - 960) // 2 + 960, (h - 540) // 2 + 540))
    small = im.filter(ImageFilter.UnsharpMask(2, 50, 2)).resize((480, 270), Image.BOX)
    small = small.quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    out = small.resize((960, 540), Image.NEAREST)
    os.makedirs(OUT, exist_ok=True); out.save(os.path.join(OUT, name + ".png")); return out


if __name__ == "__main__":
    picks = json.load(open(os.path.join(D, "picks.json"), encoding="utf-8"))
    names = sys.argv[1:] or sorted({os.path.basename(p)[2:].rsplit("_s", 1)[0] for p in glob.glob(os.path.join(D, "raw", "c_*_s*.png"))})
    for n in names:
        if finish(n, picks.get("c_" + n)) is not None: print("ok", n)
