# -*- coding: utf-8 -*-
"""Overview of Pei Zhao's two moves (out/people/batch5_actions.png) and a moving version (batch5_anim.gif), read back from the finished sheets and their json, the way a game would play them."""
import json
from PIL import Image, ImageDraw, ImageFont, ImageOps
BG = (86, 88, 70, 255); DR = dict(side="側", down="正", up="背"); A = json.load(open("out/actors/hero.json", encoding="utf-8"))["animations"]; X = json.load(open("out/fx/fx.json", encoding="utf-8"))["effects"]; T = {}
NAME = dict(jianzhu=("剪燭", ["起手：刀歸鞘", "蓄力：閉眼沉身", "出招：橫切一線", "出招：刀過身後", "收招：垂刀", "收招：回架勢"]),
            hengdao=("橫刀・斷浪", ["起手：雙手立刀", "蓄力：拖刀向後", "蓄力：沉到最低", "出招：刀掃過身前", "出招：浪頭到位", "出招：餘勢上揚", "收招：壓刀", "收招：回架勢"]))
font = lambda s: ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", s)


def cell(path, i, w, h, cols):
    im = T.setdefault(path, Image.open(path).convert("RGBA")); return im.crop((i % cols * w, i // cols * h, i % cols * w + w, i // cols * h + h))


def body(a, k): v = A[a]; return cell("out/actors/" + v["image"], v["frames"][k], 96, 80, 8)


def fx(n, d, k): e = X[n]; return cell("out/fx/" + e["image"], e["animations"][d]["frames"][k], e["frame_width"], e["frame_height"], e["hframes"])


def layers(m, d, k, what="both"):
    """160 x 112, foot point (80, 103); k = position in the play list"""
    c = Image.new("RGBA", (160, 112)); E = [fx(n, d, k) for n in X if X[n]["attach"] == "caster" and n.startswith("fx_" + m)] if what != "body" else []; b = body(f"skill_{m}_{d}", k)
    if what != "fx" and d == "up": [c.alpha_composite(e) for e in E]; c.alpha_composite(b, (32, 24)); return c
    if what != "fx": c.alpha_composite(b, (32, 24))
    [c.alpha_composite(e) for e in E]; return c


def main():
    im = Image.new("RGBA", (8 * 320 + 120, 40 + 2 * 40 + 18 * 200), BG); g = ImageDraw.Draw(im); y = 8
    g.text((12, y), "上：人物本體（hero_wide.png）　中：特效圖層（out/fx）　下：兩者疊起來", font=font(20), fill="white"); y = 40
    for m, (zh, ph) in NAME.items():
        g.line((0, y, im.width, y), fill=(50, 52, 40)); g.text((12, y + 6), zh, font=font(20), fill=(255, 226, 160)); q = A[f"skill_{m}_side"]["frames"]
        first = [q.index(v) for v in sorted(set(q))]
        for i, t in enumerate(ph): g.text((150 + i * 320, y + 10), f"{t}（{q.count(sorted(set(q))[i])} 拍）", font=font(18), fill=(235, 228, 190))
        y += 40
        for d in DR:
            for w in ("body", "fx", "both"):
                if w == "body": g.text((40, y + 90), DR[d], font=font(26), fill="white")
                for i, k in enumerate(first): L = layers(m, d, k, w).crop((0, 12, 160, 112)); im.alpha_composite(L.resize((320, 200), 0), (120 + i * 320, y))
                y += 200
    im.convert("RGB").save("out/people/batch5_actions.png"); print(im.size)
    foe = json.load(open("out/actors/pirate_blade.json", encoding="utf-8"))["animations"]; out = []; n = 24
    fb = lambda a, k: ImageOps.mirror(cell("out/actors/pirate_blade_wide.png", foe[a]["frames"][k], 96, 80, 8)); fi = lambda k: ImageOps.mirror(cell("out/actors/pirate_blade.png", foe["idle_side"]["frames"][k % 4], 48, 80, 8))
    for t in range(n):
        c = Image.new("RGBA", (3 * 176, 3 * 116 + 14), BG)
        for i, m in enumerate((None, "jianzhu", "hengdao")):
            for j, d in enumerate(DR):
                o = (i * 176, 14 + j * 116); k = t - 4; idle = body(f"battle_idle_{d}", t // 4 % 2); L = 4 if not m else len(A[f"skill_{m}_{d}"]["frames"]); kk = int(k * 10 / 12) if not m else k; hit = 3 if not m else round(X[f"fx_{m}_spark"]["start_seconds"] * 12)
                P = c.crop((*o, o[0] + 176, o[1] + 116))
                if d == "side": h = k - hit; f = fb("hit_side", min(1, h // 3)) if 0 <= h < 6 else fi(t // 4); P.alpha_composite(f, (80 + 58 - f.width // 2, 24))
                if k < 0 or kk >= L: P.alpha_composite(idle, (32, 24))
                elif m: P.alpha_composite(layers(m, d, k))
                else: P.alpha_composite(body(f"attack_{d}", kk), (32, 24))
                if m:
                    s = X[f"fx_{m}_spark"]; v = int((k - hit) * 15 / 12)
                    if d == "side" and k >= hit and v < 6: e = cell("out/fx/" + s["image"], v, s["frame_width"], s["frame_height"], 6); ox, oy = s["offset_from_feet"][d]; P.alpha_composite(e, (max(0, 80 + ox - e.width // 2), max(0, 103 + oy - e.height // 2)))
                c.paste(P, o)
        c = c.resize((c.width * 2, c.height * 2), 0); g = ImageDraw.Draw(c)
        for i, s in enumerate(("普通攻擊", "剪燭", "橫刀・斷浪")): g.text((i * 352 + 110, 4), s, font=font(18), fill=(255, 226, 160))
        out.append(c.convert("RGB").quantize(96, dither=0))
    out[0].save("out/people/batch5_anim.gif", save_all=True, append_images=out[1:], duration=80, loop=0)
    out[10].convert("RGB").save("out/tmp/g10.png"); [out[i].convert("RGB").save(f"out/tmp/g{i}.png") for i in (8, 12)]


if __name__ == "__main__": main()
