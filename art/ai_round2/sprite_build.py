# -*- coding: utf-8 -*-
"""Hand-authored, layer-based 64x96 pixel sprite of the protagonist (side view, facing right),
redrawn from the AI side reference (body_01_side_stand.png / sprite_side_64x96.png auto-pixelization).
Layers are drawn as small primitives so idle / walk frames reuse exactly the same design.

Outputs (next to this file):
  sprite_side_64x96_v2.png      static standing frame (fixed face, jade belt plaques, Tang huandao hilt + ring pommel)
  hero_sheet_64x96.png          spritesheet, 64x96 cells: row 0 = idle x4, row 1 = walk x8
  hero_sheet_64x96.json         frame size / rows / fps / pivot / mirroring notes (for Godot)
  hero_sheet_preview.png        x4 preview with labels
Usage: python sprite_build.py
"""
import json, os
from PIL import Image, ImageDraw

D = os.path.dirname(os.path.abspath(__file__))
W, H = 64, 96

# ---------------- palette (22 colours) ----------------
INK = (20, 27, 30)          # outer outline
INK_SKIN = (104, 60, 48)    # outline next to skin
CAP, CAP_HI, HAIR = (30, 30, 36), (72, 74, 84), (24, 22, 26)
SKIN, SKIN_SH, LIP, EYE, BROW = (238, 200, 166), (200, 150, 120), (184, 112, 100), (16, 16, 20), (52, 38, 36)
ROBE, ROBE_HI, ROBE_SH, ROBE_DEEP = (50, 102, 95), (74, 130, 119), (34, 74, 71), (22, 52, 52)
WORN = (112, 142, 130)      # salt-faded patches / frayed hem
WHITE = (226, 220, 198)
LEATHER, JADE = (82, 52, 38), (206, 228, 210)
TROUSER = (86, 92, 92)
BOOT, BOOT_HI, BOOT_FAR = (34, 30, 30), (66, 60, 56), (26, 23, 24)
SCAB, IRON, HILT = (28, 25, 29), (128, 122, 108), (64, 44, 34)


class C:
    def __init__(self):
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def px(self, x, y, c):
        if 0 <= x < W and 0 <= y < H: self.im.putpixel((int(x), int(y)), c + (255,))

    def poly(self, pts, c, dx=0, dy=0):
        self.d.polygon([(x + dx, y + dy) for x, y in pts], fill=c + (255,))

    def line(self, pts, c, dx=0, dy=0, w=1):
        self.d.line([(x + dx, y + dy) for x, y in pts], fill=c + (255,), width=w)

    def rect(self, x0, y0, x1, y1, c, dx=0, dy=0):
        self.d.rectangle([x0 + dx, y0 + dy, x1 + dx, y1 + dy], fill=c + (255,))

    def ell(self, box, c, dx=0, dy=0):
        x0, y0, x1, y1 = box; self.d.ellipse([x0 + dx, y0 + dy, x1 + dx, y1 + dy], fill=c + (255,))


def boot(cv, ax, lift, far):
    """boot with heel at ax-4, toe at ax+4, sole on row 95-lift"""
    g = 95 - lift; col = BOOT_FAR if far else BOOT
    cv.rect(ax - 3, g - 10, ax, g - 4, TROUSER if far else (98, 104, 104))         # trouser leg just above the boot (mostly under the hem)
    cv.poly([(ax - 3, g - 6), (ax + 1, g - 6), (ax + 1, g - 3), (ax + 4, g - 2), (ax + 5, g), (ax - 4, g), (ax - 4, g - 3)], col)
    if not far:
        cv.px(ax - 2, g - 4, BOOT_HI); cv.px(ax + 2, g - 2, BOOT_HI)


def skirt(cv, front, back, dy, sway):
    """robe from the belt to the hem; front/back = hem x extents; sway = hem shift (walk)"""
    top = 38 + dy
    pts = [(26, top), (40, top), (41, 50 + dy), (42 + sway // 2, 70), (front, 86), (back, 86), (23 + sway // 2, 70), (25, 50 + dy)]
    cv.poly(pts, ROBE)
    # back shadow + front light + folds
    cv.line([(25, top + 1), (24, 52 + dy), (23 + sway // 2, 70), (back + 1, 85)], ROBE_SH, w=2)
    cv.line([(40, top + 1), (41, 52 + dy), (42 + sway // 2, 70), (front - 1, 85)], ROBE_HI)
    cv.poly([(37, top + 1), (40, top + 1), (41, 52 + dy), (42 + sway // 2, 70), (front - 2, 85), (front - 6, 85), (38 + sway // 2, 70)], ROBE_HI)
    cv.line([(30, top + 6), (29 + sway // 3, 66), (28 + sway // 2, 84)], ROBE_SH)
    cv.line([(35, top + 10), (36 + sway // 3, 68), (37 + sway // 2, 84)], ROBE_SH)
    cv.line([(33, top + 14), (33 + sway // 3, 60)], ROBE_DEEP)
    # salt-faded wear near the hem, frayed hem edge
    for x, y in ((27, 82), (28, 83), (33, 81), (38, 83), (39, 84), (31, 85), (35, 85), (25, 80)):
        cv.px(x + sway // 2, y, WORN)
    for x in range(back, front + 1, 3):
        cv.px(x, 86, WORN)
    for x in range(back + 1, front + 1, 5):
        cv.im.putpixel((x, 86), (0, 0, 0, 0))


def body(cv, dy, ribbon_back=0, breath=0):
    """head, torso, belt, arm, sword: everything that moves with the body bob"""
    # cap ribbons (behind)
    cv.line([(26, 10), (24 - ribbon_back, 21)], CAP, dy=dy)
    cv.line([(27, 11), (26 - ribbon_back, 19)], HAIR, dy=dy)
    # torso
    cv.poly([(27, 20), (36, 20), (38, 22), (39, 27 - breath), (39, 37), (26, 37), (25, 30), (26, 23)], ROBE, dy=dy)
    cv.line([(26, 23), (25, 30), (26, 36)], ROBE_SH, dy=dy, w=2)
    cv.line([(38, 23), (39, 34)], ROBE_HI, dy=dy)
    cv.line([(37, 24), (37, 35)], ROBE_HI, dy=dy)
    cv.px(37, 22 + dy, ROBE_HI)
    # round collar: deep band around the base of the neck, ivory inner rim at the front
    cv.rect(32, 17, 35, 20, SKIN_SH, dy=dy)
    cv.line([(30, 20), (37, 20)], ROBE_DEEP, dy=dy)
    cv.line([(33, 19), (36, 19)], WHITE, dy=dy)
    cv.line([(31, 19), (32, 19)], ROBE_DEEP, dy=dy)
    cv.px(37, 21 + dy, ROBE_DEEP)
    # head ------------------------------------------------------------
    cv.rect(27, 10, 29, 14, HAIR, dy=dy)                                   # hair at the nape under the cap
    cv.poly([(29, 10), (37, 10), (37, 11), (38, 12), (39, 14), (38, 15), (38, 16), (37, 17), (36, 18), (32, 18), (30, 16), (29, 14)], SKIN, dy=dy)
    for x, y in ((30, 15), (31, 16), (31, 17), (30, 16), (32, 17)): cv.px(x, y + dy, SKIN_SH)   # jaw shadow
    cv.px(31, 12 + dy, SKIN_SH); cv.px(31, 13 + dy, SKIN_SH); cv.px(32, 13 + dy, SKIN_SH)       # ear
    cv.px(30, 12 + dy, INK_SKIN); cv.px(30, 13 + dy, INK_SKIN)
    cv.px(35, 12 + dy, BROW); cv.px(36, 12 + dy, BROW)                      # straight brow
    cv.px(36, 13 + dy, EYE); cv.px(35, 13 + dy, SKIN_SH)                    # black eye, lid shadow
    cv.px(38, 15 + dy, SKIN_SH)                                             # nostril / under-nose
    cv.px(37, 16 + dy, LIP)                                                 # closed mouth
    cv.px(36, 17 + dy, SKIN_SH)                                             # chin shadow
    # futou cap: smooth rounded black silk dome + rounded knob on top
    cv.poly([(26, 12), (25, 9), (26, 7), (28, 6), (31, 5), (34, 6), (36, 7), (37, 9), (37, 10), (30, 10), (28, 12)], CAP, dy=dy)
    cv.ell((27, 2, 34, 7), CAP, dy=dy)                                      # wide rounded knob (jinzi) over the topknot
    for x, y in ((29, 3), (30, 3), (31, 3), (28, 4), (33, 7), (34, 7), (35, 8)): cv.px(x, y + dy, CAP_HI)
    cv.line([(27, 7), (33, 7)], (44, 44, 52), dy=dy)                        # crease between knob and dome
    cv.line([(26, 9), (36, 9)], (44, 44, 52), dy=dy)                        # band seam of the wrap
    # belt (diexie) with jade plaques + hanging strap
    cv.rect(26, 36, 40, 38, LEATHER, dy=dy)
    for x in (28, 31, 34, 38): cv.px(x, 37 + dy, JADE)
    cv.line([(30, 39), (30, 44)], LEATHER, dy=dy); cv.px(30, 45 + dy, JADE)
    # sword: scabbard behind the hand, slung back-down from the near hip
    cv.line([(37, 39), (16, 53)], SCAB, dy=dy, w=2)
    cv.line([(36, 39), (17, 52)], (52, 48, 54), dy=dy)                     # lacquer highlight
    for x, y in ((33, 41), (33, 42), (25, 47), (25, 48)): cv.px(x, y + dy, IRON)   # suspension bands
    cv.px(15, 53 + dy, IRON); cv.px(16, 54 + dy, IRON); cv.px(16, 53 + dy, IRON)   # chape
    # hilt (forward-up), small iron guard, ring pommel (huandao)
    cv.line([(38, 37), (42, 33)], HILT, dy=dy, w=2)
    cv.px(39, 35 + dy, (92, 66, 50)); cv.px(41, 33 + dy, (92, 66, 50))
    cv.px(37, 38 + dy, IRON); cv.px(38, 38 + dy, IRON)
    for x, y in ((43, 30), (44, 30), (45, 31), (45, 32), (44, 33), (43, 33), (42, 32), (42, 31)): cv.px(x, y + dy, IRON)
    # near arm: narrow Tang sleeve, hand resting on the hilt
    cv.poly([(30, 22), (35, 22), (35, 30), (34, 32), (31, 32), (30, 29)], ROBE_HI, dy=dy)
    cv.line([(30, 23), (30, 31)], ROBE_SH, dy=dy)
    cv.poly([(31, 30), (34, 29), (38, 34), (37, 36), (35, 36), (32, 33)], ROBE_HI, dy=dy)
    cv.line([(32, 33), (35, 36)], ROBE_SH, dy=dy)
    cv.px(37, 35 + dy, ROBE_DEEP); cv.px(36, 36 + dy, ROBE_DEEP)          # cuff
    cv.poly([(38, 34), (40, 34), (40, 36), (38, 37)], SKIN, dy=dy)        # hand
    cv.px(38, 36 + dy, SKIN_SH)


def outline(im):
    a = im.load(); out = im.copy(); o = out.load()
    for y in range(H):
        for x in range(W):
            if a[x, y][3]: continue
            nb = [a[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < W and 0 <= y + dy < H]
            nb = [p for p in nb if p[3]]
            if nb:
                skin = any(p[:3] in (SKIN, SKIN_SH) for p in nb)
                o[x, y] = (INK_SKIN if skin else INK) + (255,)
    return out


def frame(dy=0, near=(34, 0), far=(30, 0), ribbon_back=0, breath=0, sway=0):
    cv = C()
    boot(cv, far[0], far[1], True)
    boot(cv, near[0], near[1], False)
    front = max(near[0], far[0]) + 8; back = min(near[0], far[0]) - 8
    skirt(cv, min(front, 48), max(back, 16), dy, sway)
    body(cv, dy, ribbon_back, breath)
    return outline(cv.im)


def main():
    still = frame()
    still.save(os.path.join(D, "sprite_side_64x96_v2.png"))
    # idle: slow breathing (torso settles 1px), ribbons drift
    idle = [frame(0, ribbon_back=0), frame(0, ribbon_back=1, breath=1), frame(1, ribbon_back=1, breath=1), frame(0, ribbon_back=0)]
    # walk, 8 frames: contact / down / passing / up, both sides
    n_off = [6, 3, -1, -5, -6, -3, 1, 5]; n_lift = [0, 0, 0, 0, 1, 2, 2, 1]
    f_off = n_off[4:] + n_off[:4];       f_lift = n_lift[4:] + n_lift[:4]
    bob = [0, 1, 0, -1, 0, 1, 0, -1]
    walk = []
    for i in range(8):
        walk.append(frame(bob[i], near=(32 + n_off[i], n_lift[i]), far=(31 + f_off[i], f_lift[i]),
                          ribbon_back=2 if bob[i] <= 0 else 1, sway=(n_off[i] - f_off[i]) // 3))
    sheet = Image.new("RGBA", (W * 8, H * 2), (0, 0, 0, 0))
    for i, f in enumerate(idle): sheet.paste(f, (W * i, 0))
    for i, f in enumerate(walk): sheet.paste(f, (W * i, H))
    sheet.save(os.path.join(D, "hero_sheet_64x96.png"))
    meta = {
        "image": "hero_sheet_64x96.png", "frame_width": W, "frame_height": H, "hframes": 8, "vframes": 2,
        "facing": "right",
        "pivot": {"x": 32, "y": 95, "note": "feet on bottom row; use offset (0,-48) with centered=true, or centered=false + position at feet"},
        "animations": {
            "idle": {"row": 0, "frames": [0, 1, 2, 3], "fps": 4, "loop": True},
            "walk": {"row": 1, "frames": [8, 9, 10, 11, 12, 13, 14, 15], "fps": 10, "loop": True}
        },
        "mirroring": "Only right-facing frames are drawn. For left: Sprite2D/AnimatedSprite2D flip_h = true. The sword then appears on the other hip; acceptable for a 2D side view (common convention). Draw separate left frames later if the sword side must stay correct.",
        "frame_index_formula": "index = row * hframes + column",
        "palette_colours": None
    }
    cols = {p[:3] for p in sheet.convert("RGBA").get_flattened_data() if p[3]} if hasattr(sheet, "get_flattened_data") else {p[:3] for p in sheet.getdata() if p[3]}
    meta["palette_colours"] = len(cols)
    with open(os.path.join(D, "hero_sheet_64x96.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    # preview x4 on a dark ground + the auto-pixelized v1 for comparison
    z = 4; v1 = Image.open(os.path.join(D, "sprite_side_64x96.png")).convert("RGBA")
    prev = Image.new("RGBA", (W * 9 * z + 40, H * 2 * z + 60), (44, 56, 60, 255)); dp = ImageDraw.Draw(prev)
    prev.alpha_composite(sheet.resize((W * 8 * z, H * 2 * z), Image.NEAREST), (0, 40))
    prev.alpha_composite(v1.resize((W * z, H * z), Image.NEAREST), (W * 8 * z + 30, 40))
    dp.text((4, 4), "row0 idle x4 (4fps)   row1 walk x8 (10fps)   64x96 cells, x4 zoom", fill=(230, 230, 230, 255))
    dp.text((W * 8 * z + 30, 4), "old auto v1", fill=(230, 230, 230, 255))
    prev.convert("RGB").save(os.path.join(D, "hero_sheet_preview.png"))
    print("colours", len(cols))


if __name__ == "__main__":
    main()


