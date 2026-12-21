# -*- coding: utf-8 -*-
"""花奴 (cat) 32x32 pixel sheet: calico, notched right ear, black tail tip.  Procedural, no AI model."""
import json, os
from PIL import Image, ImageDraw
from actors import P, outlined, OUT

CW = CH = 32
WHITE, ORANGE, BLACK, EYE, PINK = P["frost"], P["ochre"], P["black"], P["gold"], P["madder"]


class L:
    def __init__(s):
        s.im = Image.new("RGBA", (64, 96), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def e(s, b, c): s.d.ellipse([round(v) for v in b], fill=c + (255,))
    def r(s, b, c): s.d.rectangle([round(v) for v in b], fill=c + (255,))
    def p(s, pts, c): s.d.polygon([(round(x), round(y)) for x, y in pts], fill=c + (255,))
    def l(s, pts, c, w=1): s.d.line([(round(x), round(y)) for x, y in pts], fill=c + (255,), width=w)
    def x(s, x, y, c): s.im.putpixel((round(x), round(y)), c + (255,))


def crop(layer):
    o = outlined(layer); return o.crop((16, 32, 48, 64))   # work area is the centre 32x32 of a 64x96 canvas


def side(step=0, mode="walk", t=0):
    a = L(); ox, gy = 16, 62  # canvas coords: cell x 16..48, ground y 63
    bob = [0, -1, 0, -1][step] if mode == "walk" else 0
    if mode in ("walk", "jump", "nuzzle"):
        lift = 0
        if mode == "jump": lift = [0, 3, 7, 2][step]
        by = gy - 9 - lift + bob
        tail = [(ox + 7, by - 1), (ox + 3, by - 6 - (step % 2)), (ox + 2, by - 10)]
        a.l(tail, ORANGE, 2); a.x(tail[-1][0], tail[-1][1], BLACK); a.x(tail[-1][0], tail[-1][1] - 1, BLACK); a.x(tail[-1][0] + 1, tail[-1][1], BLACK)
        legs = [(-1, [0, 2, 0, -2][step]), (1, [0, -2, 0, 2][step])] if mode == "walk" else [(-1, 2 if step in (1, 2) else 0), (1, -2 if step in (1, 2) else 0)]
        for k, (fx, sw) in enumerate(((ox + 10, legs[0][1]), (ox + 20, legs[1][1]))):
            a.l([(fx, by + 3), (fx + sw, gy - lift)], WHITE if k else ORANGE, 2)
        a.e((ox + 7, by - 3, ox + 23, by + 4), WHITE)
        a.e((ox + 7, by - 3, ox + 15, by + 2), ORANGE); a.e((ox + 15, by - 3, ox + 19, by), BLACK)
        hx, hy = ox + 23, by - 6 + (2 if mode == "nuzzle" else 0)
        a.e((hx - 4, hy - 3, hx + 4, hy + 4), WHITE); a.e((hx - 4, hy - 3, hx, hy + 1), ORANGE)
        a.p([(hx - 3, hy - 2), (hx - 2, hy - 6), (hx, hy - 3)], ORANGE)
        a.p([(hx + 1, hy - 3), (hx + 3, hy - 6), (hx + 4, hy - 2)], WHITE); a.x(hx + 3, hy - 5, (0, 0, 0))
        a.im.putpixel((hx + 3, hy - 6), (0, 0, 0, 0))   # notched right ear
        a.x(hx + 2, hy, EYE if t == 0 else P["brown_sh"]); a.x(hx + 4, hy + 2, PINK)
    elif mode == "sit":
        by = gy - 4
        a.l([(ox + 10, gy - 1), (ox + 5, gy - 1), (ox + 4, gy - 4)], ORANGE, 2); a.x(ox + 4, gy - 5, BLACK); a.x(ox + 4, gy - 4, BLACK)
        a.e((ox + 9, by - 10, ox + 21, by + 3), WHITE); a.e((ox + 9, by - 10, ox + 15, by - 2), ORANGE); a.e((ox + 14, by - 5, ox + 18, by - 1), BLACK)
        hx, hy = ox + 18, by - 13 + t
        a.e((hx - 4, hy - 3, hx + 4, hy + 4), WHITE); a.e((hx - 4, hy - 3, hx, hy + 1), ORANGE)
        a.p([(hx - 3, hy - 2), (hx - 2, hy - 6), (hx, hy - 3)], ORANGE); a.p([(hx + 1, hy - 3), (hx + 3, hy - 6), (hx + 4, hy - 2)], WHITE)
        a.im.putpixel((hx + 3, hy - 6), (0, 0, 0, 0)); a.x(hx + 2, hy, EYE); a.x(hx + 4, hy + 2, PINK)
    elif mode == "sleep":
        by = gy - 4 - t
        a.e((ox + 7, by - 5, ox + 23, gy), WHITE); a.e((ox + 7, by - 5, ox + 15, gy - 2), ORANGE); a.e((ox + 15, by - 4, ox + 19, by), BLACK)
        a.l([(ox + 8, gy - 1), (ox + 20, gy - 1)], ORANGE, 2); a.x(ox + 21, gy - 1, BLACK); a.x(ox + 22, gy - 1, BLACK)
        a.e((ox + 18, by - 3, ox + 25, gy - 1), WHITE); a.e((ox + 18, by - 3, ox + 21, by + 1), ORANGE)
        a.l([(ox + 21, gy - 4), (ox + 23, gy - 4)], P["ink"])
    return crop(a)


def front(step=0, back=False):
    a = L(); cx, gy = 32, 62; bob = [0, -1, 0, -1][step]
    by = gy - 6 + bob
    for k, x in enumerate((cx - 3, cx + 3)):
        a.l([(x, by), (x, gy - [0, 2, 0, 0][step] * (k == 0) - [0, 0, 0, 2][step] * (k == 1))], WHITE, 2)
    a.e((cx - 7, by - 6, cx + 7, by + 3), WHITE)
    if back:
        a.e((cx - 5, by - 7, cx + 1, by), ORANGE); a.e((cx + 1, by - 5, cx + 5, by - 1), BLACK)
        a.l([(cx, by + 2), (cx + 3, by - 6 - step % 2), (cx + 2, by - 11)], ORANGE, 2); a.x(cx + 2, by - 11, BLACK); a.x(cx + 2, by - 12, BLACK)
    hy = by - 7 + (0 if back else 1)
    a.e((cx - 5, hy - 4, cx + 5, hy + 4), WHITE); a.e((cx - 5, hy - 4, cx, hy + 1), ORANGE)
    a.p([(cx - 5, hy - 2), (cx - 4, hy - 8), (cx - 1, hy - 4)], ORANGE); a.p([(cx + 1, hy - 4), (cx + 4, hy - 8), (cx + 5, hy - 2)], WHITE)
    a.im.putpixel((cx + 4, hy - 8), (0, 0, 0, 0)); a.im.putpixel((cx + 4, hy - 7), (0, 0, 0, 0))   # notch (right ear)
    if not back:
        a.x(cx - 2, hy, EYE); a.x(cx + 2, hy, EYE); a.x(cx, hy + 2, PINK)
    else:
        a.e((cx - 4, hy - 3, cx + 4, hy + 3), ORANGE)
    return crop(a)


def build():
    anims = {
        "walk_side": [side(i) for i in range(4)], "walk_down": [front(i) for i in range(4)], "walk_up": [front(i, True) for i in range(4)],
        "idle_side": [side(0, "sit", 0), side(0, "sit", 1)], "idle_down": [front(0), front(1)], "idle_up": [front(0, True), front(1, True)],
        "sleep": [side(0, "sleep", 0), side(0, "sleep", 1)], "jump": [side(i, "jump") for i in range(4)],
        "nuzzle": [side(0, "nuzzle"), side(2, "nuzzle")],
    }
    cols = 8; idx = {}; n = 0
    for k, v in anims.items():
        if n % cols + len(v) > cols: n += cols - n % cols
        idx[k] = list(range(n, n + len(v))); n += len(v)
    rows = (n + cols - 1) // cols
    sheet = Image.new("RGBA", (CW * cols, CH * rows), (0, 0, 0, 0))
    for k, v in anims.items():
        for i, im in zip(idx[k], v): sheet.alpha_composite(im, ((i % cols) * CW, (i // cols) * CH))
    fps = {"sleep": 1, "jump": 10, "nuzzle": 3}
    meta = {"image": "cat.png", "frame_width": CW, "frame_height": CH, "hframes": cols, "vframes": rows, "facing": "right",
            "animations": {k: {"frames": idx[k], "fps": fps.get(k, 8 if k.startswith("walk") else 2), "loop": k != "jump"} for k in anims},
            "_source": "art/ai_round2/cat_sprite.py (procedural pixel art, no AI model)"}
    meta["animations"]["idle"] = dict(meta["animations"]["idle_side"]); meta["animations"]["walk"] = dict(meta["animations"]["walk_side"])
    meta["animations"]["sit"] = dict(meta["animations"]["idle_side"]); meta["animations"]["hop_away"] = dict(meta["animations"]["jump"])
    os.makedirs(OUT, exist_ok=True); sheet.save(os.path.join(OUT, "cat.png"))
    json.dump(meta, open(os.path.join(OUT, "cat.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST).save(os.path.join(os.path.dirname(OUT), "..", "preview", "cat_preview.png"))


if __name__ == "__main__":
    build()
