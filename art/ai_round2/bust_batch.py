# -*- coding: utf-8 -*-
"""Busts for the speaking characters: FLUX raw/u_<id>_s<seed>.png (parchment background, often full body) ->
busts/<id>.png 512x768 (head to waist, transparent) + portraits/<id>.png 128x128 (face, parchment kept as a soft card).
Face box comes from the head: top of the figure + skin-coloured rows."""
import os, sys, json
import numpy as np
from PIL import Image, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from bust_cut import bg_mask

OUT = os.path.join(D, "out", "busts_portraits")


def head_box(im, fg):
    a = np.asarray(im.convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    skin = fg & (r > 150) & (r > g + 12) & (g > b) & (r - b > 35)
    ys, xs = np.nonzero(fg)
    top = ys.min()
    H = fg.shape[0]
    # face = skin pixels within the top 30% of the figure
    fh = ys.max() - top
    band = skin.copy(); band[: top] = False; band[top + int(fh * 0.3):] = False
    sy, sx = np.nonzero(band)
    if len(sx) < 50:
        cx = int(np.median(xs[ys < top + fh * 0.15])); cy = top + int(fh * 0.08)
    else:
        cx = int(np.median(sx)); cy = int(np.median(sy))
    return top, fh, cx, cy


def run(cid, seed, prefix="u_"):
    src = os.path.join(D, "raw", f"{prefix}{cid}_s{seed}.png")
    im = Image.open(src).convert("RGB")
    bg = bg_mask(im); fg = ~bg
    top, fh, cx, cy = head_box(im, fg)
    alpha = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba = im.copy(); rgba.putalpha(alpha)
    W, H = im.size
    # bust window: from a little above the head down to about the waist (half-body); 2:3
    full = fh > H * 0.7                                   # FLUX drew the whole figure: keep head to waist
    bh = int(fh * 0.62) if full else int(min(H - top, fh))
    head_h = fh * 0.13 if full else fh * 0.24
    bw = int(bh * 2 / 3)
    y0 = max(0, top - int(bh * 0.06)); x0 = int(min(max(0, cx - bw * 0.5), W - bw))
    bust = rgba.crop((x0, y0, x0 + bw, y0 + bh)).resize((512, 768), Image.LANCZOS)
    os.makedirs(os.path.join(OUT, "busts"), exist_ok=True); os.makedirs(os.path.join(OUT, "portraits"), exist_ok=True)
    bust.save(os.path.join(OUT, "busts", f"{cid}.png"))
    fs = int(head_h * 1.25)
    fx0 = int(min(max(0, cx - fs / 2), W - fs)); fy0 = int(max(0, cy - fs * 0.5))
    im.crop((fx0, fy0, fx0 + fs, fy0 + fs)).resize((128, 128), Image.LANCZOS).save(os.path.join(OUT, "portraits", f"{cid}.png"))
    return bust


if __name__ == "__main__":
    picks = json.load(open(os.path.join(D, "picks.json"), encoding="utf-8"))
    for arg in sys.argv[1:]:        # "lookout" (raw u_lookout) or "u2_old_fisher" / "n_zhu_liu" (other jobs)
        prefix, cid = ("u_", arg)
        for p in ("u2_", "n_"):
            if arg.startswith(p): prefix, cid = p, arg[len(p):]
        run(cid, picks.get(prefix + cid, {"u_": 7401, "u2_": 7411, "n_": 7421}[prefix]), prefix); print("ok", cid)
