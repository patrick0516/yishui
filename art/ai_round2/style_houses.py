# -*- coding: utf-8 -*-
"""Style sample houses (shop, chen, zheng): img2img from a *shaded* layout guide. The first try (house_gen.py) used flat colour
areas and FLUX kept them flat; here the guide has tile columns, eave shadow, light falloff and material noise."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import gen
from style_gen import ART

S = 4
H = {  # w, h, door x0,x1 (px), eave y, roof kind, text
    "shop": (320, 205, 132, 188, 78, "tile", "a graceful small Tang dynasty village shop, dark blue grey clay tile roof with rounded tile ridges, white lime plaster walls between dark timber columns, "
             "an open doorway with a wooden counter and shelves of jars inside, a faded indigo cloth curtain hanging over the doorway, lattice windows with vertical wooden bars, clay jars and plants by the wall"),
    "chen": (256, 242, 100, 126, 118, "thatch", "a humble but beautiful old fisherman's cottage, thick layered golden brown thatch roof with moss, weathered timber and mud plaster walls, "
             "one narrow plank door, a lattice window with vertical wooden bars, a fishing net and gourds hanging on the wall, firewood stacked by the wall, ferns at the base"),
    "zheng": (352, 204, 132, 188, 78, "tile", "a graceful modest Tang dynasty fisherman's family house, dark blue grey clay tile roof with rounded tile ridges, white lime plaster walls between dark timber columns, "
              "a wooden plank double door, two lattice windows with vertical wooden bars, flower pots by the wall"),
}


def guide(k):
    w, h, d0, d1, ev, kind, _ = H[k]
    rng = np.random.default_rng(5)
    im = Image.new("RGB", (w * S, h * S), (255, 255, 255)); d = ImageDraw.Draw(im)
    q = lambda *a: [v * S for v in a]
    wall = (222, 212, 188) if kind == "tile" else (150, 118, 84)
    d.rectangle(q(12, ev - 4, w - 12, h - 9), fill=wall)
    for x in np.linspace(12, w - 18, 6 if w > 300 else 5): d.rectangle(q(x, ev, x + 6, h - 9), fill=(84, 54, 38))
    d.rectangle(q(12, ev + 2, w - 12, ev + 8), fill=(88, 58, 40))
    d.rectangle(q(6, h - 10, w - 6, h - 1), fill=(132, 128, 114))
    d.rectangle(q(d0 - 5, h - 126, d1 + 5, h - 9), fill=(80, 50, 34))
    d.rectangle(q(d0, h - 120, d1, h - 9), fill=(46, 34, 28) if k == "shop" else (104, 70, 46))
    d.line(q((d0 + d1) / 2, h - 120, (d0 + d1) / 2, h - 9), fill=(50, 34, 26), width=S)
    if k == "shop": d.rectangle(q(d0 - 4, h - 118, d1 + 4, h - 96), fill=(70, 96, 118)); d.rectangle(q(d0, h - 46, d1, h - 38), fill=(140, 98, 62))
    for x in ([42, w - 78] if w > 300 else [182]):
        d.rectangle(q(x, h - 92, x + 36, h - 56), fill=(92, 62, 42))
        for i in range(3, 34, 5): d.rectangle(q(x + i, h - 88, x + i + 2, h - 60), fill=(36, 28, 26))
    # roof: hip-gable slope, ridge flat, chiwei
    ry, ins = 14, 30
    base = (78, 90, 100) if kind == "tile" else (160, 130, 84)
    d.polygon(q(ins, ry) + q(w - ins, ry) + q(w - 1, ev) + q(0, ev), fill=base)
    if kind == "tile":
        n = w // 9
        for i in range(n + 1):
            t = i / n; a = (ins + (w - 2 * ins) * t, ry + 3); b = (w * t, ev)
            d.line(q(*a, *b), fill=(118, 132, 140), width=3 * S // 2); d.line(q(a[0] + 2.4, a[1], b[0] + 2.8, b[1]), fill=(42, 50, 60), width=S)
        for i in range(n): d.ellipse(q(w * i / n + 1, ev - 4, w * i / n + 7, ev + 2), fill=(104, 116, 122))
    else:
        for r in range(6): 
            y = ry + (ev - ry) * (r + 1) / 6; x = ins * (1 - (r + 1) / 6); d.line(q(x, y, w - x, y), fill=(104, 82, 52), width=S)
        for _ in range(900):
            x, y = rng.uniform(ins, w - ins), rng.uniform(ry, ev); d.line(q(x, y, x + rng.uniform(-3, 3), y + 9), fill=tuple(int(c) for c in np.array(base) + rng.integers(-40, 34)), width=S // 2)
    d.rectangle(q(ins - 6, ry - 5, w - ins + 6, ry + 3), fill=(58, 66, 74) if kind == "tile" else (120, 94, 58))
    if kind == "tile":
        for x, s in ((ins - 6, 1), (w - ins + 6, -1)):       # owl tails curl inward over the ridge
            d.polygon([(v[0] * S, v[1] * S) for v in ((x, ry + 3), (x - s * 3, ry - 6), (x + s * 1, ry - 13), (x + s * 8, ry - 12), (x + s * 4, ry - 8), (x + s * 9, ry - 5))], fill=(52, 60, 68))
    a = np.asarray(im).astype(float); m = a.min(2) < 250
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    sh = np.ones(m.shape); u = (yy / S - ev) / 26
    sh *= np.where((u > 0) & (u < 1), .5 + .5 * u, 1)                      # eave shadow
    sh *= 1.12 - .3 * xx / a.shape[1]                                      # light from the left
    n1 = rng.normal(0, 1, (a.shape[0] // 6 + 1, a.shape[1] // 6 + 1)); n1 = np.asarray(Image.fromarray(n1.astype(np.float32)).resize((a.shape[1], a.shape[0]), Image.BICUBIC))
    a = np.where(m[..., None], a * sh[..., None] + n1[..., None] * 13 + rng.normal(0, 12, a.shape), a)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((w * S // 16 * 16, h * S // 16 * 16), Image.LANCZOS)
    out.save(f"sketches/st_h_{k}.png"); return out


if __name__ == "__main__":
    dn = float(sys.argv[1]) if len(sys.argv) > 1 else .86
    for k in (sys.argv[2:] or H):
        g = guide(k)
        gen.run(f"st_h_{k}_d{int(dn*100)}", dict(w=g.width, h=g.height, seeds=[8101, 8102], init=f"sketches/st_h_{k}.png", denoise=dn,
                prompt=ART + "one building, front elevation filling the whole image width, straight flat roof ridge with owl-tail chiwei ornaments at both ends, wide gently sloping roof with straight eaves, "
                "intricate realistic material detail, plain flat pure white background: " + H[k][6]))
