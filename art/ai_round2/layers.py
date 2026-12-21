# -*- coding: utf-8 -*-
"""Sea-view parallax layers 960x540 from FLUX 1344x768 renders, horizontally looping.
Loop: cross-fade the image with itself rolled by half its width (weight 0 at the edges), so left and right ends meet.
Pixel look: 480x270 adaptive palette, then 2x nearest (same treatment as the CGs).
Game paths backgrounds/layers/<name>.png (PR #24); art-list aliases backgrounds/<alias>.png."""
import os, sys, json, glob
import numpy as np
from PIL import Image, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "out", "layers")
ALIAS = {"sky_dawn": "sky_dawn", "sky_day": "sky_noon", "sky_dusk": "sky_dusk", "sky_night": "sky_night", "sky_dawn2": "sky_fog",
         "far": "far_sea", "mist": "mist_thin", "mist_thick": "mist_thick", "near": "fg_bamboo"}


def loop_h(a):
    """a: float array HxWxC -> horizontally seamless"""
    H, W = a.shape[:2]
    rolled = np.roll(a, W // 2, axis=1)
    x = np.arange(W)
    w = 1 - np.abs(x - W / 2) / (W / 2)          # 1 in the middle, 0 at the edges
    w = np.clip(w * 1.6, 0, 1)[None, :, None]
    return a * w + rolled * (1 - w)


def pixel_look(rgba, colors=40):
    small = rgba.resize((480, 270), Image.BOX)
    rgb = small.convert("RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    a = small.getchannel("A")
    rgb.putalpha(a)
    return rgb.resize((960, 540), Image.NEAREST)


def pick(name):
    picks = json.load(open(os.path.join(D, "picks.json"), encoding="utf-8"))
    files = sorted(glob.glob(os.path.join(D, "raw", f"l_{name}_s*.png")))
    s = picks.get("l_" + name)
    f = [x for x in files if s and f"_s{s}" in x] or files
    return f[0] if f else None


def build(name):
    src = pick(name)
    if not src: print("missing", name); return
    im = Image.open(src).convert("RGB").resize((960, 548), Image.LANCZOS).crop((0, 4, 960, 544))
    a = np.asarray(im).astype(float)
    if name.startswith("sky"):
        rgba = np.dstack([loop_h(a), np.full(a.shape[:2], 255.0)])
    elif name == "far":
        # sky (near-white) -> transparent, soft edge on the horizon
        lum = a.mean(axis=2); sat = a.max(axis=2) - a.min(axis=2)
        alpha = np.clip((235 - lum) * 6 + sat * 4, 0, 255)
        alpha[: int(540 * 0.25)] = 0
        rgba = np.dstack([loop_h(a), loop_h(alpha[..., None])[..., 0]])
    elif name.startswith("mist"):
        lum = a.mean(axis=2)
        alpha = np.clip((lum - 18) * 1.4, 0, 255) * (0.85 if name == "mist_thick" else 0.7)
        rgb = np.full_like(a, 232.0)
        rgba = np.dstack([rgb, loop_h(alpha[..., None])[..., 0]])
    else:  # near: white middle -> transparent; no loop (frame)
        lum = a.mean(axis=2); sat = a.max(axis=2) - a.min(axis=2)
        alpha = np.clip((240 - lum) * 5 + sat * 3, 0, 255)
        rgba = np.dstack([a, alpha])
    out = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA")
    out = pixel_look(out, 48 if name.startswith("sky") else 32)
    os.makedirs(os.path.join(OUT, "backgrounds", "layers"), exist_ok=True)
    out.save(os.path.join(OUT, "backgrounds", "layers", name + ".png"))
    out.save(os.path.join(OUT, "backgrounds", ALIAS[name] + ".png"))
    return out


if __name__ == "__main__":
    for n in (sys.argv[1:] or ALIAS):
        if build(n): print("ok", n)
