# -*- coding: utf-8 -*-
"""Inventory icons: FLUX raw/i_<id>_s<seed>.png -> out/icons/icons/items/<id>.png, 32x32, transparent.
Cut out on white, crop, fit the longer side to 30 px (1 px margin), snap to the shared palette, ink outline."""
import os, sys, glob, json
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from pixelize import white_key, snap, outline, drop_specks

OUT = os.path.join(D, "out", "icons", "icons", "items")


ROT = {}
GREY_ITEMS = {"family_jade", "pirate_saber"}   # the object itself is pale grey: unshadow would eat it
THIN = {"fishing_fork", "pirate_bow", "rusty_trident"}   # thin lines: keep faint alpha so the shaft/string survives the downscale


def unshadow(im):
    """grey contact shadow left under the object by the white key: eat light, unsaturated pixels from the transparent side"""
    import numpy as np
    from scipy import ndimage as nd
    a = np.array(im).astype(int)
    rgb = a[..., :3]; lum = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
    grey = (lum > 140) & (lum < 215) & (sat < 32) & (a[..., 3] > 0)
    out = a[..., 3] == 0
    lab, n = nd.label(grey)
    touch = np.unique(lab[nd.binary_dilation(out) & grey])
    kill = np.isin(lab, touch[touch > 0])
    a[..., 3][kill] = 0
    return Image.fromarray(a.astype("uint8"))


def finish(iid, seed=None, size=32):
    files = sorted(glob.glob(os.path.join(D, "raw", f"i_{iid}_s*.png")))
    f = [x for x in files if seed and f"_s{seed}" in x] or files
    if not f: print("missing", iid); return None
    im = white_key(Image.open(f[0]))
    if iid not in GREY_ITEMS: im = unshadow(im)
    if iid in ROT: im = im.rotate(ROT[iid], expand=True, resample=Image.BICUBIC)
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    k = (size - 4) / max(im.size)
    w, h = max(1, round(im.width * k)), max(1, round(im.height * k))
    small = im.convert("RGB").resize((w, h), Image.BOX)
    a = drop_specks(im.getchannel("A").resize((w, h), Image.BOX).point(lambda v: 255 if v > (45 if iid in THIN else 110) else 0), 6)
    small.putalpha(a); small = snap(small)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0)); out.alpha_composite(small, ((size - w) // 2, (size - h) // 2))
    out = outline(out)
    os.makedirs(OUT, exist_ok=True); out.save(os.path.join(OUT, iid + ".png")); return out


if __name__ == "__main__":
    picks = json.load(open(os.path.join(D, "picks.json"), encoding="utf-8"))
    ids = sys.argv[1:] or sorted({os.path.basename(p)[2:].rsplit("_s", 1)[0] for p in glob.glob(os.path.join(D, "raw", "i_*_s*.png"))})
    for i in ids:
        if finish(i, picks.get("i_" + i)) is not None: print("ok", i)
