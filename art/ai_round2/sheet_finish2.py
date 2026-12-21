# -*- coding: utf-8 -*-
"""Finishing for the v2 (adult) hero opening sheet: clean sleeve ghosts, cloth-wrapped ring-pommel sword on the back (all views),
futou tails on the back view, cuff patches, salt stains. Input sheet/sv_seam_s6471.png -> sheet/hero_sheet_open_v2_2x.png"""
import os
from PIL import Image, ImageDraw, ImageFilter
from detail import paint
from sheet_finish import sword, rope, patch, behind, lerp
from sheet_passes import SALT, CAP, CAP_SH, R2, R2S

D = os.path.dirname(os.path.abspath(__file__))
INK = (24, 30, 34)


def main():
    im = Image.open(os.path.join(D, "sheet/sv_seam_s6471.png")).convert("RGB")
    # 1) background clean-up: near-white, low-saturation pixels -> pure white (kills the faint ghosts of the old wide sleeves)
    px = im.load(); W, H = im.size
    for y in range(H):
        for x in range(W):
            r, g, b = px[x, y]
            if min(r, g, b) > 222 and max(r, g, b) - min(r, g, b) < 18:
                px[x, y] = (255, 255, 255)
    d = ImageDraw.Draw(im)
    d.rectangle((1086, 800, 1112, 850), fill=(255, 255, 255))          # side: leftover red guard bits of the removed hip sword
    # 2) back view: cloth-wrapped huandao across the back + carrying ropes
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    top, bot = (1992, 380), (1676, 936)           # same axis as the generated wooden scabbard, wider so it covers it
    rope(dl, [lerp(top, bot, 0.16), (2030, 420), (2052, 404)], w=9)
    rope(dl, [lerp(top, bot, 0.86), (1690, 846), (1676, 830)], w=9)
    sword(lay, top, bot, w=42)
    im.paste(lay.convert("RGB"), (0, 0), lay.getchannel("A"))
    # back view: futou tails hanging from the knot at the nape
    d = ImageDraw.Draw(im)
    for pts in ([(1888, 236), (1880, 300), (1884, 336)], [(1910, 236), (1920, 300), (1916, 336)]):
        d.line(pts, fill=INK, width=15, joint="curve"); d.line(pts, fill=CAP, width=10, joint="curve")
    d.ellipse((1886, 224, 1914, 248), fill=CAP_SH, outline=INK, width=2)
    # 3) front view: pommel + grip over the wearer's right shoulder, carrying rope across the chest
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    rope(dl, [(448, 372), (520, 470), (600, 580), (652, 640)], w=9)
    sword(lay, (424, 300), (470, 470), w=24, grip_t=0.9)
    behind(im, lay); im.paste(lay.convert("RGB"), (0, 0), Image.composite(lay.getchannel("A"), Image.new("L", im.size, 0),
                              Image.new("L", im.size, 0).point(lambda v: 0)))   # (sword only behind the shoulder)
    lay2 = Image.new("RGBA", im.size, (0, 0, 0, 0)); rope(ImageDraw.Draw(lay2), [(448, 372), (520, 470), (600, 580), (652, 640)], w=9)
    im.paste(lay2.convert("RGB"), (0, 0), lay2.getchannel("A"))
    # 4) side view (facing left): sword on the back shows behind the shoulder and below the hip, only over background
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); sword(lay, (1318, 262), (1350, 560), w=24, grip_t=0.4)
    behind(im, lay)
    # 5) cuff patches (art list: pale patch at the cuff) + elbow patches, salt stains along the hems
    d = ImageDraw.Draw(im); P = (104, 126, 124)
    patch(d, [(346, 760), (404, 764), (400, 812), (342, 808)], fill=P)
    patch(d, [(1172, 756), (1222, 760), (1218, 806), (1168, 802)], fill=P)
    patch(d, [(2072, 760), (2128, 756), (2134, 806), (2078, 810)], fill=P)
    patch(d, [(640, 1150), (700, 1146), (704, 1200), (644, 1204)], fill=P)
    im = paint(im, [("stain", (360, 1180, 520, 1280), (SALT, .3, 16)), ("stain", (600, 1200, 760, 1285), (SALT, .26, 16)),
                    ("stain", (1110, 1100, 1200, 1190), (SALT, .22, 12)), ("stain", (1730, 1170, 1880, 1270), (SALT, .2, 14))])
    im.save(os.path.join(D, "sheet/hero_sheet_open_v2_2x.png")); print("ok")


if __name__ == "__main__":
    main()
