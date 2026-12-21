# -*- coding: utf-8 -*-
"""Horses (three constables' mounts) 96x96 pixel sheets: sprites/actors/horse_{brown,black,grey}.png + .json.
Small sturdy Chinese horse with a simple Tang saddle (dark leather, red saddle cloth) and bridle.
Procedural like the characters (same palette, bevel shading, ink outline), so every frame stays consistent:
walk side / down / up x 4, idle side / down / up x 2, snort x 2.  Side view faces right; left = mirror."""
import json, os, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from actors import P, bevel, tone_dk, tone_hi, OUT

FW = FH = 96
GY = 92                      # ground line (hoof bottoms)
COATS = {
    "brown": dict(coat=(128, 84, 52), mane=(40, 30, 28), muzzle=(96, 62, 42), sock=None),
    "black": dict(coat=(58, 54, 60), mane=(26, 24, 30), muzzle=(44, 40, 46), sock=(208, 202, 186)),
    "grey": dict(coat=(164, 160, 150), mane=(98, 96, 94), muzzle=(118, 112, 106), sock=None),
}
SADDLE, SADDLE_CLOTH, STRAP, HOOF = (78, 52, 36), (150, 52, 44), (46, 34, 28), (40, 36, 34)


S = 1.2          # drawing scale about the ground point: a horse's back sits at about 0.75 of a person's height


class L:
    """drawing layer; coordinates are designed small and mapped through T (scale S about (48, GY), plus dx)"""
    dx = 0
    def __init__(s):
        s.im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    @classmethod
    def T(cls, x, y): return (48 + (x + cls.dx - 48) * S, GY + (y - GY) * S)
    def e(s, b, c):
        x0, y0 = s.T(b[0], b[1]); x1, y1 = s.T(b[2], b[3]); s.d.ellipse([round(x0), round(y0), round(x1), round(y1)], fill=c + (255,))
    def p(s, pts, c): s.d.polygon([tuple(round(v) for v in s.T(x, y)) for x, y in pts], fill=c + (255,))
    def l(s, pts, c, w=1): s.d.line([tuple(round(v) for v in s.T(x, y)) for x, y in pts], fill=c + (255,), width=w)


def put(img, x, y, c):
    X, Y = L.T(x, y); X, Y = round(X), round(Y)
    if 0 <= X < FW and 0 <= Y < FH: img.putpixel((X, Y), c)


def outline(im):
    bevel(im)
    a = im.getchannel("A"); ring = ImageChops.subtract(a.filter(ImageFilter.MaxFilter(3)), a)
    out = Image.new("RGBA", im.size, P["ink"] + (0,)); out.putalpha(ring.point(lambda v: 255 if v else 0))
    out.alpha_composite(im); return out


def leg(L, top, ang_up, ang_low, c, sock=None, up=17, low=15, w0=7, w1=4):
    """two-segment leg from the body (top), angles in degrees from straight down (+ = forward/right)"""
    knee = (top[0] + math.sin(math.radians(ang_up)) * up, top[1] + math.cos(math.radians(ang_up)) * up)
    foot = (knee[0] + math.sin(math.radians(ang_low)) * low, knee[1] + math.cos(math.radians(ang_low)) * low)
    for p0, p1, a0, a1 in ((top, knee, w0, w1 + 1), (knee, foot, w1 + 1, w1)):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; n = math.hypot(dx, dy) or 1; nx, ny = -dy / n, dx / n
        L.p([(p0[0] + nx * a0 / 2, p0[1] + ny * a0 / 2), (p1[0] + nx * a1 / 2, p1[1] + ny * a1 / 2),
             (p1[0] - nx * a1 / 2, p1[1] - ny * a1 / 2), (p0[0] - nx * a0 / 2, p0[1] - ny * a0 / 2)], c)
    if sock: L.e([foot[0] - 2, foot[1] - 5, foot[0] + 2, foot[1] - 1], sock)
    L.p([(foot[0] - 3, foot[1] - 2), (foot[0] + 3, foot[1] - 2), (foot[0] + 3, foot[1] + 1), (foot[0] - 3, foot[1] + 1)], HOOF)
    return foot


# walk: diagonal pairs; (upper, lower) angles per frame
STRIDE = [(14, 4), (4, -2), (-12, -6), (2, 10)]


def side(coat, step=0, mode="walk"):
    L.dx = -8
    k = COATS[coat]; c, mane, dk = k["coat"], k["mane"], tone_dk(k["coat"])
    far = L(); near = L()
    bob = [0, -1, 0, -1][step] if mode == "walk" else 0
    by = 46 + bob
    head_up = -3 if mode == "snort" and step == 1 else (-1 if mode == "idle" and step == 1 else 0)
    # far legs (darker), then body, then near legs
    if mode == "walk":
        a_far_f, a_far_b = STRIDE[(step + 2) % 4], STRIDE[step]
        a_near_f, a_near_b = STRIDE[step], STRIDE[(step + 2) % 4]
    else:
        a_far_f = a_near_f = (2, 0); a_far_b = a_near_b = (-2, 2)
    leg(far, (65, by + 14), a_far_f[0], a_far_f[1], dk, k["sock"] and tone_dk(k["sock"]))
    leg(far, (34, by + 14), -a_far_b[0] * 0.8, -a_far_b[1], dk, k["sock"] and tone_dk(k["sock"]), up=16, w0=9)
    # tail
    sw = {"walk": [0, 1, 0, -1][step], "idle": [0, 2][step % 2], "snort": [0, 1][step % 2]}[mode]
    far.p([(28, by + 2), (24, by + 4), (19 + sw, by + 18), (18 + sw, by + 30), (22 + sw, by + 32), (26, by + 16), (30, by + 6)], mane)
    # body
    far.e([24, by, 72, by + 22], c)
    far.e([22, by + 1, 40, by + 19], c)                   # rump
    # neck + head
    hx, hy = 0, head_up
    far.p([(60, by + 4), (68, by - 14 + hy), (76, by - 20 + hy), (82, by - 14 + hy), (74, by + 6), (70, by + 14)], c)
    far.p([(74, by - 22 + hy), (82, by - 24 + hy), (92, by - 8 + hy), (91, by - 3 + hy), (85, by - 2 + hy), (77, by - 12 + hy)], c)
    far.p([(86, by - 8 + hy), (92, by - 8 + hy), (91, by - 3 + hy), (85, by - 2 + hy)], k["muzzle"])
    far.p([(75, by - 22 + hy), (77, by - 29 + hy), (79, by - 22 + hy)], c)          # ear
    # mane along the neck
    far.p([(66, by - 12 + hy), (74, by - 22 + hy), (77, by - 20 + hy), (69, by - 8 + hy), (63, by + 2)], mane)
    # near legs
    leg(near, (66, by + 15), a_near_f[0], a_near_f[1], c, k["sock"])
    leg(near, (33, by + 15), -a_near_b[0] * 0.8, -a_near_b[1], c, k["sock"], up=16, w0=9)
    # saddle: red cloth, dark leather seat with raised front and back, girth strap, stirrup
    near.p([(40, by - 1), (58, by - 1), (59, by + 10), (39, by + 10)], SADDLE_CLOTH)
    near.p([(41, by - 4), (44, by - 2), (54, by - 2), (57, by - 5), (58, by + 1), (40, by + 1)], SADDLE)
    near.l([(50, by + 10), (50, by + 21)], STRAP, 2)
    near.l([(47, by + 2), (47, by + 16)], STRAP); near.l([(45, by + 16), (49, by + 16)], P["iron"])
    # bridle and rein
    near.l([(78, by - 18 + hy), (88, by - 6 + hy)], STRAP); near.l([(80, by - 12 + hy), (86, by - 13 + hy)], STRAP)
    near.l([(86, by - 5 + hy), (72, by - 2), (57, by - 3)], STRAP)
    img = outline(far.im); img.alpha_composite(outline(near.im))
    # eye + nostril
    put(img, 82, by - 15 + hy, P["ink"] + (255,)); put(img, 90, by - 6 + hy, P["ink"] + (255,))
    if mode == "snort" and step == 1:
        for px, py in ((94, by - 4), (95, by - 6), (93, by - 2), (95, by - 3)):
            put(img, px, py + hy, (236, 236, 230, 200))
    return img


def front(coat, step=0, back=False, mode="walk"):
    L.dx = 0
    k = COATS[coat]; c, mane, dk = k["coat"], k["mane"], tone_dk(k["coat"])
    far = L(); near = L(); cx = 48
    bob = [0, -1, 0, -1][step] if mode == "walk" else 0
    lift = [(0, 4), (0, 0), (4, 0), (0, 0)][step] if mode == "walk" else (0, 0)
    by = 44 + bob
    if not back:
        # hind legs behind (short, darker), then chest, then front legs, neck and head on top
        for x0, lf in ((cx - 9, lift[1]), (cx + 9, lift[0])):
            far.p([(x0 - 3, by + 18), (x0 + 3, by + 18), (x0 + 2, GY - 4 - lf), (x0 - 2, GY - 4 - lf)], dk)
            far.p([(x0 - 3, GY - 5 - lf), (x0 + 3, GY - 5 - lf), (x0 + 3, GY - 2 - lf), (x0 - 3, GY - 2 - lf)], HOOF)
        far.e([cx - 16, by + 2, cx + 16, by + 30], c)
        for x0, lf in ((cx - 7, lift[0]), (cx + 7, lift[1])):
            near.p([(x0 - 4, by + 22), (x0 + 4, by + 22), (x0 + 3, GY - 3 - lf), (x0 - 3, GY - 3 - lf)], c)
            if k["sock"]: near.p([(x0 - 3, GY - 9 - lf), (x0 + 3, GY - 9 - lf), (x0 + 3, GY - 3 - lf), (x0 - 3, GY - 3 - lf)], k["sock"])
            near.p([(x0 - 4, GY - 3 - lf), (x0 + 4, GY - 3 - lf), (x0 + 4, GY - lf), (x0 - 4, GY - lf)], HOOF)
        # saddle cloth showing at both sides
        near.p([(cx - 17, by + 4), (cx - 13, by + 4), (cx - 13, by + 14), (cx - 17, by + 14)], SADDLE_CLOTH)
        near.p([(cx + 13, by + 4), (cx + 17, by + 4), (cx + 17, by + 14), (cx + 13, by + 14)], SADDLE_CLOTH)
        # neck + head (long face toward the viewer)
        near.p([(cx - 9, by + 10), (cx - 7, by - 6), (cx + 7, by - 6), (cx + 9, by + 10)], c)
        hy = -2 if mode == "idle" and step == 1 else 0
        near.e([cx - 8, by - 24 + hy, cx + 8, by - 4 + hy], c)
        near.e([cx - 6, by - 9 + hy, cx + 6, by + 3 + hy], k["muzzle"])
        near.p([(cx - 8, by - 22 + hy), (cx - 7, by - 29 + hy), (cx - 4, by - 23 + hy)], c)
        near.p([(cx + 4, by - 23 + hy), (cx + 7, by - 29 + hy), (cx + 8, by - 22 + hy)], c)
        near.p([(cx - 3, by - 26 + hy), (cx + 3, by - 26 + hy), (cx + 2, by - 18 + hy), (cx - 2, by - 18 + hy)], mane)  # forelock
        near.l([(cx - 7, by - 12 + hy), (cx + 7, by - 12 + hy)], STRAP)
        img = outline(far.im); img.alpha_composite(outline(near.im))
        for ex in (cx - 5, cx + 5): put(img, ex, by - 17 + hy, P["ink"] + (255,))
        for nx in (cx - 2, cx + 2): put(img, nx, by - 1 + hy, P["ink"] + (255,))
        return img
    # back view: rump and tail toward the viewer, head small beyond the saddle
    hy = -2 if mode == "idle" and step == 1 else 0
    far.e([cx - 7, by - 26 + hy, cx + 7, by - 6 + hy], c)
    far.p([(cx - 7, by - 26 + hy), (cx - 5, by - 33 + hy), (cx - 3, by - 25 + hy)], c)
    far.p([(cx + 3, by - 25 + hy), (cx + 5, by - 33 + hy), (cx + 7, by - 26 + hy)], c)
    far.p([(cx - 3, by - 26 + hy), (cx + 3, by - 26 + hy), (cx + 3, by - 4), (cx - 3, by - 4)], mane)     # mane down the neck
    for x0, lf in ((cx - 7, lift[1]), (cx + 7, lift[0])):
        far.p([(x0 - 3, by + 18), (x0 + 3, by + 18), (x0 + 2, GY - 5 - lf), (x0 - 2, GY - 5 - lf)], dk)
        far.p([(x0 - 3, GY - 6 - lf), (x0 + 3, GY - 6 - lf), (x0 + 3, GY - 3 - lf), (x0 - 3, GY - 3 - lf)], HOOF)
    near.e([cx - 17, by, cx + 17, by + 30], c)
    near.p([(cx - 12, by - 3), (cx + 12, by - 3), (cx + 13, by + 6), (cx - 13, by + 6)], SADDLE_CLOTH)
    near.p([(cx - 9, by - 6), (cx + 9, by - 6), (cx + 10, by + 2), (cx - 10, by + 2)], SADDLE)
    for x0, lf in ((cx - 10, lift[0]), (cx + 10, lift[1])):
        near.p([(x0 - 5, by + 22), (x0 + 5, by + 22), (x0 + 3, GY - 3 - lf), (x0 - 3, GY - 3 - lf)], c)
        if k["sock"]: near.p([(x0 - 3, GY - 9 - lf), (x0 + 3, GY - 9 - lf), (x0 + 3, GY - 3 - lf), (x0 - 3, GY - 3 - lf)], k["sock"])
        near.p([(x0 - 4, GY - 3 - lf), (x0 + 4, GY - 3 - lf), (x0 + 4, GY - lf), (x0 - 4, GY - lf)], HOOF)
    sw = [0, 1, 0, -1][step] if mode == "walk" else [0, 1][step % 2]
    near.p([(cx - 3, by + 4), (cx + 3, by + 4), (cx + 4 + sw, by + 30), (cx + sw, by + 34), (cx - 4 + sw, by + 30)], mane)
    img = outline(far.im); img.alpha_composite(outline(near.im))
    return img


def build(coat):
    anims = {
        "walk_side": [side(coat, i) for i in range(4)], "walk_down": [front(coat, i) for i in range(4)],
        "walk_up": [front(coat, i, True) for i in range(4)],
        "idle_side": [side(coat, i % 2, "idle") for i in range(2)], "idle_down": [front(coat, i, mode="idle") for i in range(2)],
        "idle_up": [front(coat, i, True, mode="idle") for i in range(2)], "snort": [side(coat, i, "snort") for i in range(2)],
    }
    cols = 8; idx = {}; n = 0
    for k, v in anims.items():
        if n % cols + len(v) > cols: n += cols - n % cols
        idx[k] = list(range(n, n + len(v))); n += len(v)
    rows = (n + cols - 1) // cols
    sheet = Image.new("RGBA", (FW * cols, FH * rows), (0, 0, 0, 0))
    for k, v in anims.items():
        for i, im in zip(idx[k], v): sheet.alpha_composite(im, ((i % cols) * FW, (i // cols) * FH))
    name = f"horse_{coat}"
    fps = {"snort": 4}
    meta = {"image": name + ".png", "frame_width": FW, "frame_height": FH, "hframes": cols, "vframes": rows, "facing": "right",
            "pivot": {"x": 48, "y": GY},
            "animations": {k: {"frames": idx[k], "fps": fps.get(k, 8 if k.startswith("walk") else 2), "loop": k != "snort"} for k in anims},
            "_source": "art/ai_round2/horse_sprite.py (procedural pixel art, same palette and shading as the characters)"}
    meta["animations"]["idle"] = dict(meta["animations"]["idle_side"]); meta["animations"]["walk"] = dict(meta["animations"]["walk_side"])
    os.makedirs(OUT, exist_ok=True); sheet.save(os.path.join(OUT, name + ".png"))
    json.dump(meta, open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return sheet


if __name__ == "__main__":
    sheets = [build(c) for c in COATS]
    prev = Image.new("RGBA", (sheets[0].width, sum(s.height for s in sheets)), (200, 190, 160, 255)); y = 0
    for s in sheets: prev.alpha_composite(s, (0, y)); y += s.height
    prev.resize((prev.width * 2, prev.height * 2), Image.NEAREST).save(os.path.join(os.path.dirname(OUT), "..", "preview", "horses.png"))
    print("ok", [s.size for s in sheets])
