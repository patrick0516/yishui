# -*- coding: utf-8 -*-
"""Hand-drawn (PIL) cel-style finishing for the hero opening design sheet: the cloth-wrapped huandao on the back,
mended patches, salt stains, small clean-ups. FLUX kept 'eating' these small props, so they are drawn directly in the sheet's
flat-colour + dark-outline style. Input sheet/b_feet_best.png -> sheet/hero_sheet_open_2x.png"""
import math, os
from PIL import Image, ImageDraw, ImageFilter
from detail import paint
from sheet_passes import ROBE_L, STITCH, SALT, CLOTH, CLOTH_D

D = os.path.dirname(os.path.abspath(__file__))
INK = (30, 32, 34); IRON = (66, 62, 58); IRON_HI = (120, 114, 104); ROPE = (186, 148, 98); ROPE_D = (128, 96, 60)


def thick(p0, p1, w):
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    return [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def sword(layer, top, bot, w=30, grip_t=0.14, wraps=26):
    """Cloth-wrapped huandao: ring pommel, short grip, small iron guard, scabbard wrapped in old cloth with binding strips."""
    d = ImageDraw.Draw(layer); L = math.hypot(bot[0] - top[0], bot[1] - top[1]); ux, uy = (bot[0] - top[0]) / L, (bot[1] - top[1]) / L
    g = lerp(top, bot, grip_t)
    ring_c = (top[0] - ux * 20, top[1] - uy * 20)
    d.ellipse([ring_c[0] - 21, ring_c[1] - 21, ring_c[0] + 21, ring_c[1] + 21], outline=INK, width=11)
    d.ellipse([ring_c[0] - 19, ring_c[1] - 19, ring_c[0] + 19, ring_c[1] + 19], outline=IRON, width=6)
    d.polygon(thick(top, g, w * 0.62), fill=CLOTH_D, outline=INK, width=3)                 # grip wrapped in dark cloth cord
    for i in range(1, 8):
        a = lerp(top, g, i / 8); p = thick(a, (a[0] + ux, a[1] + uy), w * 0.62)
        d.line([p[0], p[3]], fill=INK, width=2)
    d.polygon(thick(lerp(top, bot, grip_t - 0.012), lerp(top, bot, grip_t + 0.012), w * 1.3), fill=IRON, outline=INK, width=3)   # guard
    s0 = lerp(top, bot, grip_t + 0.012)
    poly = thick(s0, bot, w); d.polygon(poly, fill=CLOTH, outline=INK, width=3)
    n = int(L * (1 - grip_t) / wraps)
    for i in range(1, n):                                                                  # diagonal cloth binding
        a = lerp(s0, bot, i / n); b = lerp(s0, bot, min(1, i / n + 0.025)); pa = thick(a, b, w)
        d.line([pa[0], pa[2]], fill=CLOTH_D, width=3)
    tip = thick(lerp(s0, bot, 0.985), bot, w); d.polygon(tip, fill=CLOTH_D, outline=INK, width=3)
    return layer


def rope(d, pts, w=10):
    d.line(pts, fill=INK, width=w + 4, joint="curve"); d.line(pts, fill=ROPE, width=w, joint="curve")
    for (a, b) in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        for i in range(0, int(L), 9):
            p = lerp(a, b, i / L); d.line([(p[0] - 3, p[1] - 3), (p[0] + 3, p[1] + 3)], fill=ROPE_D, width=2)


def patch(d, quad, fill=ROBE_L):
    d.polygon(quad, fill=fill, outline=INK, width=2)
    cx = sum(p[0] for p in quad) / 4; cy = sum(p[1] for p in quad) / 4
    inner = [(cx + (x - cx) * 0.82, cy + (y - cy) * 0.82) for x, y in quad]
    for a, b in zip(inner, inner[1:] + inner[:1]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        for i in range(0, int(L) - 4, 9):
            p = lerp(a, b, i / L); q = lerp(a, b, (i + 5) / L); d.line([p, q], fill=STITCH, width=2)


def behind(im, layer, thr=232):
    """paste layer (RGBA) only where the image is still white background."""
    key = im.convert("L").point(lambda v: 255 if v > thr else 0)
    a = Image.composite(layer.getchannel("A"), Image.new("L", im.size, 0), key)
    im.paste(layer.convert("RGB"), (0, 0), a)


def main():
    im = Image.open(os.path.join(D, "sheet/b_feet_best.png")).convert("RGB")
    # side lower body: use seed 6211 (pale salt marks) instead of 6212 (rust-coloured blotches); tiles are identical outside the mask
    im.paste(Image.open(os.path.join(D, "sheet/s_low_s6211.png")).convert("RGB").crop((1024, 640, 1504, 1632)), (1024, 640))
    # ---- back view: sword across the back over the robe, ropes to the right shoulder and left hip
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    top, bot = (2058, 360), (1800, 1000)
    rope(dl, [lerp(top, bot, 0.2), (2050, 452), (2078, 470)])
    rope(dl, [lerp(top, bot, 0.82), (1790, 900), (1756, 906)])
    sword(lay, top, bot)
    im.paste(lay.convert("RGB"), (0, 0), lay.getchannel("A"))
    # ---- side view: lower part of the same sword sticking out behind the back (only where background)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); sword(lay, (1166, 362), (1108, 1064), w=26)
    behind(im, lay)
    d = ImageDraw.Draw(im)
    # ---- mended patches (elbows / hem) in all three views
    patch(d, [(300, 690), (350, 684), (354, 738), (304, 744)])
    patch(d, [(606, 1236), (660, 1232), (664, 1284), (610, 1290)])
    patch(d, [(1218, 690), (1262, 686), (1266, 736), (1222, 742)])
    patch(d, [(1690, 690), (1740, 686), (1744, 738), (1694, 742)])
    patch(d, [(2010, 1226), (2064, 1222), (2068, 1272), (2014, 1278)])
    # ---- salt stains along the hems (soft pale tide marks)
    im = paint(im, [("stain", (300, 1300, 430, 1370), (SALT, .32, 14)), ("stain", (520, 1310, 640, 1380), (SALT, .28, 14)),
                    ("stain", (1760, 1290, 1900, 1370), (SALT, .32, 14)), ("stain", (2080, 1300, 2190, 1370), (SALT, .28, 14)),
                    ("stain", (230, 900, 300, 960), (SALT, .22, 10)), ("stain", (2150, 880, 2220, 940), (SALT, .22, 10))])
    # ---- side view: red toenails -> skin
    px = im.load()
    for y in range(1545, 1605):
        for x in range(1296, 1384):
            r, g, b = px[x, y]
            if r > 60 and r > 1.8 * g and b < 1.6 * g + 30:
                t = 1.0
                px[x, y] = tuple(int(c0 * (1 - t) + c1 * t) for c0, c1 in zip((r, g, b), (232, 178, 150)))
    im.save(os.path.join(D, "sheet/hero_sheet_open_2x.png"))
    print("ok")


if __name__ == "__main__":
    main()
