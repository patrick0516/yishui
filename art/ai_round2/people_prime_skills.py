# -*- coding: utf-8 -*-
"""Overview of the prologue batch (out/people/batch6_actions.png) and a moving version (batch6_anim.gif), read back from the finished sheets and json the way a game would play them."""
import json
from PIL import Image, ImageDraw, ImageFont
BG = (74, 78, 66, 255); DR = dict(side="側", down="正", up="背"); FX = json.load(open("out/fx/prime/prime_fx.json", encoding="utf-8"))["effects"]; T = {}
AC = {n: json.load(open(f"out/actors/{n}.json", encoding="utf-8"))["animations"] for n in ("hero_prime", "hero_night")}
font = lambda s: ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", s)
MOVES = [k[3:] for k, e in FX.items() if e.get("attach") == "caster" and "body" in e and not k.endswith("_smoke")]
TIP = dict(tiaodeng_lian="三記上挑連斬，刀尖各帶一點燈芯火", jianzhu_san="剪燭三連：三道橫線疊成「三」", zhuzhao="直刺，刀尖點起一團燭火", wudeng="身形化霧消失，從背後一刀",
           duanjiang="斷浪的金色版，再一刀把江水劈開", wandeng="大招：四周燈火一起亮，一刀橫過，萬燈齊滅", yishui_han="夜行裝：寒風起，一刀霜白", yishui_yiqu="夜行裝：一閃而過，人已在身後")


def cell(path, i, w, h, cols):
    im = T.setdefault(path, Image.open(path).convert("RGBA")); return im.crop((i % cols * w, i // cols * h, i % cols * w + w, i // cols * h + h))


def body(n, a, k): v = AC[n][a]; return cell("out/actors/" + v["image"], v["frames"][k], 96, 80, 8)


def fx(m, d, k): e = FX["fx_" + m]; return cell("out/fx/prime/" + e["image"], e["animations"][d]["frames"][k], e["frame_width"], e["frame_height"], e["hframes"])


def comp(m, d, k):
    """the effect cell with the body put on its foot point; up = effect behind"""
    e = FX["fx_" + m]; E = fx(m, d, k); c = Image.new("RGBA", E.size); b = body(e["actor"], f"skill_{m}_{d}", k); p = (e["pivot"]["x"] - 48, e["pivot"]["y"] - 79)
    if d == "up": c.alpha_composite(E); c.alpha_composite(b, p)
    else: c.alpha_composite(b, p); c.alpha_composite(E)
    return c


def strip(L, s=2): w = sum(a.width for a in L) * s; h = max(a.height for a in L) * s; im = Image.new("RGBA", (w, h)); x = 0; [(im.alpha_composite(a.resize((a.width * s, a.height * s), 0), (x, h - a.height * s)), x := x + a.width * s) for a in L]; return im


def main():
    R = []; W = 0
    def head(t, sub=""):
        im = Image.new("RGBA", (10, 44)); R.append(("h", t, sub))
    # costumes
    for n, zh in (("hero_prime", "燭司使兼易水樓樓主・全盛（hero_prime）"), ("hero_night", "易水樓夜行裝（hero_night）")):
        L = [body(n, f"{a}_{d}", 0).crop((24, 0, 72, 80)) for a in ("idle",) for d in DR] if False else [cell(f"out/actors/{n}.png", AC[n][f"idle_{d}"]["frames"][0], 48, 80, 8) for d in DR] + [cell(f"out/actors/{n}.png", AC[n][f"walk_{d}"]["frames"][1], 48, 80, 8) for d in DR] + [body(n, f"battle_idle_{d}", 0) for d in DR]
        R.append(("h", zh, "站、走、備戰；側／正／背")); R.append(("i", strip(L, 3)))
    for m in MOVES:
        e = FX["fx_" + m]; q = e["animations"]["side"]["frames"]; n = e["hframes"]; cnt = [sum(1 for v in q if v == i) for i in range(n)]
        R.append(("h", f"{e['name']}　{TIP[m]}", f"{'夜行裝' if e['actor'] == 'hero_night' else '全盛裝'}　{n} 格・{len(q)} 拍（{len(q) / 12:.2f} 秒）　打中：第 {'、'.join(f'{s:.2f}' for s in e['contact_seconds'])} 秒　每格停拍：{' '.join(map(str, cnt))}"))
        for d in DR: R.append(("i", strip([comp(m, d, e["animations"][d]["frames"].index(e["animations"][d]["frames"][0]) * 0 + q.index(i)) for i in range(n)], 2 if m != "wandeng" else 1), DR[d]))
    s = FX["fx_seal"]; f = FX["fx_fear"]; c = FX["fx_wandeng_closeup"]
    R.append(("h", "封燈（招式被封時頭上的燈熄滅）　恐懼（敵人發抖、冒冷汗，程式另外加 ±1 px 抖動和後退）", "")); R.append(("i", strip([cell("out/fx/prime/fx_seal.png", i, 32, 48, 8) for i in range(8)] + [Image.new("RGBA", (24, 48))] + [cell("out/fx/prime/fx_fear.png", i, 48, 48, 4) for i in range(4)], 4)))
    R.append(("h", "萬燈俱滅・特寫（橫幅插入畫面，480×180，6 格）", "")); R.append(("i", strip([cell("out/fx/prime/fx_wandeng_closeup.png", i, 480, 180, 6) for i in (0, 1, 2)]), )); R.append(("i", strip([cell("out/fx/prime/fx_wandeng_closeup.png", i, 480, 180, 6) for i in (3, 4, 5)])))
    R.append(("h", "白沙澳殘招（封燈餘毒）：剪燭、斷浪刀光、斷浪浪花的灰煙版，形狀一樣、缺了幾塊", "上：原本　下：灰煙版（側視）"))
    for nm in ("fx_jianzhu_blade", "fx_hengdao_blade", "fx_hengdao_spray"):
        o = json.load(open("out/fx/fx.json", encoding="utf-8"))["effects"][nm]; k = o["hframes"]
        R.append(("i", strip([cell(f"out/fx/{nm}.png", i, 160, 112, k) for i in range(k)], 2))); R.append(("i", strip([cell(f"out/fx/prime/{nm}_smoke.png", i, 160, 112, k) for i in range(k)], 2)))
    W = max(r[1].width for r in R if r[0] == "i") + 80; H = sum(60 if r[0] == "h" else r[1].height + 6 for r in R) + 60
    im = Image.new("RGBA", (W, H), BG); g = ImageDraw.Draw(im); y = 10
    g.text((12, y), "裴照・序章全盛（第 6 批）　招式名稱和數值都是暫定　「每格停拍」= 那一格在動畫裡停幾拍（每秒 12 拍）；背視的特效畫在人物後面", font=font(22), fill="white"); y = 50
    for r in R:
        if r[0] == "h": g.line((0, y, W, y), fill=(40, 42, 34), width=2); g.text((12, y + 8), r[1], font=font(22), fill=(255, 226, 160)); g.text((W // 2 + 200, y + 12), r[2], font=font(17), fill=(225, 220, 190)); y += 60
        else: im.alpha_composite(r[1], (70, y)); len(r) > 2 and g.text((20, y + r[1].height // 2 - 16), r[2], font=font(28), fill="white"); y += r[1].height + 6
    im.convert("RGB").save("out/people/batch6_actions.png"); print("overview", im.size)
    # moving: all eight moves side by side, each on its own loop, the way they play at 12 a second
    tiles = []
    for m in MOVES:
        e = FX["fx_" + m]; q = e["animations"]["side"]["frames"]; idle = AC[e["actor"]]["battle_idle_side"]["frames"]; tiles.append((m, e, len(q)))
    out = []; N = 30
    for t in range(N):
        c = Image.new("RGBA", (4 * 320, 2 * 176), BG)
        for i, (m, e, L) in enumerate(tiles):
            o = (i % 4 * 320, i // 4 * 176); px, py = e["pivot"]["x"], e["pivot"]["y"]; k = t - 4
            if 0 <= k < L: a = comp(m, "side", k)
            else: a = Image.new("RGBA", (e["frame_width"], e["frame_height"])); a.alpha_composite(body(e["actor"], "battle_idle_side", t // 4 % 2), (px - 48, py - 79))
            T_ = Image.new("RGBA", (320, 176)); T_.alpha_composite(a, (160 - px, 167 - py)) if 160 - px >= 0 and 167 - py >= 0 else T_.paste(a.crop((px - 160 if px > 160 else 0, py - 167 if py > 167 else 0, a.width, a.height)), (max(0, 160 - px), max(0, 167 - py)))
            c.alpha_composite(T_, o)
        c = c.resize((c.width * 2, c.height * 2), 0); g = ImageDraw.Draw(c)
        for i, (m, e, L) in enumerate(tiles): g.text((i % 4 * 640 + 14, i // 4 * 352 + 8), e["name"], font=font(24), fill=(255, 226, 160))
        out.append(c.convert("RGB").quantize(128, dither=0))
    out[0].save("out/people/batch6_anim.gif", save_all=True, append_images=out[1:], duration=83, loop=0); print("gif", out[0].size, N)


if __name__ == "__main__": main()
