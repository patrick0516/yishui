# -*- coding: utf-8 -*-
"""Expression busts: busts/<id>_<expr>.png (art_list.md: same base image for every expression, only the face repainted).

prep  : for each base bust (sketches/expr_base/<id>.png, 512x768 RGBA) find the face (largest skin blob in the upper half),
        make a feathered ellipse mask over it, composite the bust on the parchment colour, scale x1.625 to 832x1248 and save
        sketches/po_x_<id>.png with alpha 0 over the face (gen's po_ inpaint mode: alpha = repaint mask, original pixels pasted back).
gen   : FLUX inpaint, one job per expression (prefix x_), seed 7901, denoise 0.62.
finish: scale result back to 512x768, take only the face ellipse (feathered) onto the original bust, keep the original alpha.
        -> out/expr/busts/<id>_<expr>.png and out/preview/expr.png"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

import gen
from scene_gen import BUSTS

BASE = "sketches/expr_base"
OUT = "out/expr/busts"
BG = (240, 226, 196)
SC = 1.625                      # 512x768 -> 832x1248
SEED = 7901

HERO = ("a handsome young Chinese man in his mid twenties wearing a black futou silk cap and a deep teal Tang round-collar robe")
DESC = {"hero": HERO, **{k: v.split(",")[0] for k, v in BUSTS.items()}}

EXPR = {
    "hero": ["pain", "faint_smile", "cold", "calm", "frown"],
    "fisher_wife": ["holding_back", "smile", "calm", "worried"],
    "old_fisher": ["stern", "shaken", "gentle", "calm"],
    "lookout": ["scared", "excited", "admiring", "stubborn"],
    "xiaoqi": ["shocked", "suspicious", "menacing", "calm"],
    "stranger": ["calm"],
    "wu_san": ["sneer"],
}
FACE = {
    "pain": "wincing in pain, brows knit tightly, eyes squeezed half shut, teeth clenched",
    "faint_smile": "a very faint, barely visible smile at one corner of the lips, softened eyes",
    "cold": "cold emotionless stare, slightly narrowed eyes, flat closed mouth",
    "calm": "calm relaxed neutral expression, closed mouth",
    "frown": "frowning, brows drawn together, mouth slightly turned down",
    "holding_back": "holding back tears, lips pressed tightly together, glistening eyes, brave restrained expression",
    "smile": "warm open smile, eyes slightly crinkled",
    "worried": "worried expression, inner eyebrows raised, lips slightly parted",
    "stern": "stern hard look, brows lowered, mouth set in a straight line",
    "shaken": "shaken and stunned, eyes wide, lips parted",
    "gentle": "gentle kind expression, soft eyes, slight smile",
    "scared": "scared, wide frightened eyes, eyebrows raised high, mouth open",
    "excited": "excited, big open grin, bright wide eyes",
    "admiring": "admiring awe, bright shining eyes, small open smile",
    "stubborn": "stubborn defiant pout, jaw set, brows lowered",
    "shocked": "shocked, eyes wide open, mouth open",
    "suspicious": "suspicious, narrowed eyes, one eyebrow raised, skeptical",
    "menacing": "menacing murderous glare, narrowed eyes, tight mouth",
    "sneer": "cruel sneering grin, one corner of the mouth raised, narrowed eyes",
}


BOX = {  # face boxes in the 512x768 base, picked by eye on a 64 px grid (auto skin detection caught necks)
    "hero": (280, 135, 372, 262), "fisher_wife": (215, 160, 345, 335), "old_fisher": (185, 75, 295, 245),
    "lookout": (180, 190, 330, 365), "xiaoqi": (210, 115, 305, 240), "stranger": (250, 270, 470, 430),
    "wu_san": (185, 150, 330, 350),
}


def face_box_auto(im):
    a = np.array(im.convert("RGBA")).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    skin = (al > 200) & (r > 110) & (r > g + 8) & (g > b) & (r - b > 25) & (r - b < 120)
    skin[int(a.shape[0] * 0.6):] = False
    skin = nd.binary_opening(skin, iterations=2)
    lab, n = nd.label(skin)
    s = nd.sum(skin, lab, range(1, n + 1))
    m = lab == (s.argmax() + 1)
    ys, xs = np.where(m)
    # the face is the top part of the blob (neck below): keep rows down to 1.3x the blob width from its top
    x0, x1, y0 = xs.min(), xs.max(), ys.min()
    y1 = min(ys.max(), y0 + int((x1 - x0) * 1.35))
    return x0, y0, x1, y1


def ellipse_mask(size, box, grow=0.04, feather=10):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse([x0 - w * grow, y0 - h * 0.02, x1 + w * grow, y1 + h * 0.08], fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather))


def prep(cid):
    im = Image.open(f"{BASE}/{cid}.png").convert("RGBA")
    box = BOX[cid]
    flat = Image.new("RGBA", im.size, BG + (255,)); flat.alpha_composite(im)
    big = flat.resize((832, 1248), Image.LANCZOS)
    m = ellipse_mask(im.size, box, feather=4).resize((832, 1248), Image.BILINEAR)
    big.putalpha(Image.eval(m, lambda v: 255 - v))
    big.save(f"sketches/po_x_{cid}.png")
    return box


MILD = {"calm", "faint_smile", "cold", "gentle", "smile", "frown", "stern", "suspicious"}


def jobs():
    J = {}
    for cid, exprs in EXPR.items():
        for e in exprs:
            J[f"x_{cid}_{e}"] = dict(w=832, h=1248, seeds=[SEED], init=f"sketches/po_x_{cid}.png", denoise=0.62 if e in MILD else 0.78, prompt=(
                f"{gen.STYLE_PORTRAIT}. Close-up of the face of {DESC[cid]}. Facial expression: {FACE[e]}. "
                f"Same character, same face shape, same hair and headwear, same lighting, plain warm parchment background"))
    return J


def finish():
    os.makedirs(OUT, exist_ok=True)
    tiles = []
    for cid, exprs in EXPR.items():
        base = Image.open(f"{BASE}/{cid}.png").convert("RGBA")
        box = BOX[cid]
        m = ellipse_mask(base.size, box, feather=6)
        row = [base]
        for e in exprs:
            src = f"raw/x_{cid}_{e}_s{SEED}.png"
            if not os.path.exists(src): continue
            g = Image.open(src).convert("RGBA").resize(base.size, Image.LANCZOS)
            g.putalpha(base.getchannel("A"))
            out = base.copy()
            out.paste(g, (0, 0), Image.composite(m, Image.new("L", base.size, 0), base.getchannel("A")))
            out.putalpha(base.getchannel("A"))
            out.save(f"{OUT}/{cid}_{e}.png")
            row.append(out)
        tiles.append(row)
    # preview: face crops
    cw, ch = 200, 220
    sheet = Image.new("RGBA", (cw * 6, ch * len(tiles)), (90, 90, 100, 255))
    for r, (cid, row) in enumerate(zip(EXPR, tiles)):
        x0, y0, x1, y1 = BOX[cid]
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        for c, im in enumerate(row):
            sheet.alpha_composite(im.crop((cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2)), (c * cw, r * ch))
    sheet.save("out/preview/expr.png")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep":
        for cid in EXPR: print(cid, prep(cid))
    elif cmd == "gen":
        J = jobs()
        for k in (sys.argv[2:] or J): gen.run(k, J[k])
    elif cmd == "finish":
        finish()
