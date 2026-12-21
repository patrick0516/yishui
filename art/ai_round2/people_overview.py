# -*- coding: utf-8 -*-
"""One labelled overview (out/people/<name>_actions.png) and a moving version (<name>_anim.gif) of the people of a batch, read back from the finished sheets.
people_overview.py <name> <id>..."""
import json, sys
from PIL import Image, ImageDraw, ImageFont
BG = (120, 116, 78, 255); ZH = dict(idle="待機", walk="走路", attack="攻擊", hit="受傷", down="倒地", battle_idle="持刀待機", carry_idle="扛筐站", carry_walk="扛筐走", kneel="跪地", squat="蹲著看紙條"); DR = dict(side="側", down="正", up="背")
WHO = dict(hero="裴照", pirate_blade="海寇刀手", pirate_fork="海寇叉手", xiaoqi="燭司火長 沈鐸", zhou_sao="周嫂", old_wang="王婆", he_siniang="何四娘", a_you="阿柚", peddler="鹽販", stranger="斗笠人", pirate_bow="海寇弓手", wu_san="吳三 翻江鷂", zhu_liu="褚六", ma_ping="馬平"); TAG = sys.argv[1]; WHO = {n: WHO[n] for n in sys.argv[2:]}
J = {n: json.load(open(f"out/actors/{n}.json", encoding="utf-8")) for n in WHO}; T = {}


def frames(n, a):
    v = J[n]["animations"][a]; p = v.get("image", J[n]["image"]); T.setdefault(p, Image.open("out/actors/" + p).convert("RGBA")); w = v.get("frame_width", 48)
    return [T[p].crop((i % 8 * w, i // 8 * 80, i % 8 * w + w, i // 8 * 80 + 80)) for i in v["frames"]]


def font(s): return ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", s)


if __name__ == "__main__":
    rows = []
    for n in WHO:
        A = J[n]["animations"]; sets = [("idle", "walk")] + [x for x in (("carry_idle", "carry_walk", "kneel"), ("attack", "hit"), ("down", "battle_idle"), ("squat",)) if any(a + "_side" in A for a in x)]
        for k, x in enumerate(sets):
            rows.append((WHO[n] if k == 0 else "", [(ZH[a] + DR[d], frames(n, f"{a}_{d}")) for a in x for d in DR if f"{a}_{d}" in A]))
    wd = max(sum(sum(f.width for f in F) + 6 for _, F in L) for _, L in rows); im = Image.new("RGBA", (wd * 2 + 150, len(rows) * 186), BG); g = ImageDraw.Draw(im)
    for r, (nm, L) in enumerate(rows):
        y = r * 186; x = 150
        if nm: g.line((0, y, im.width, y), fill=(60, 58, 40)); g.text((8, y + 80), nm, font=font(20), fill="white")
        for t, F in L:
            g.text((x + 4, y + 2), t, font=font(15), fill=(235, 228, 190))
            for f in F: im.alpha_composite(f.resize((f.width * 2, 160), 0), (x, y + 24)); x += f.width * 2
            x += 12
    im.convert("RGB").save(f"out/people/{TAG}_actions.png"); print(im.size)
    seq = {n: {d: [f for a, r in (("walk", 2), ("attack", 1), ("hit", 1), ("down", 1)) if f"{a}_{d}" in J[n]["animations"] for f in frames(n, f"{a}_{d}") * r] for d in DR} for n in WHO}; out = []
    for t in range(18):
        c = Image.new("RGBA", (96 * len(WHO), 80 * 3), BG)
        for i, n in enumerate(WHO):
            for j, d in enumerate(DR): S = seq[n][d]; f = S[min(t, len(S) - 1)] if len(S) > 8 else S[t % len(S)]; c.alpha_composite(f, (i * 96 + (96 - f.width) // 2, j * 80))
        out.append(c.resize((c.width * 2, c.height * 2), 0).convert("P", palette=Image.ADAPTIVE, colors=128))
    out[0].save(f"out/people/{TAG}_anim.gif", save_all=True, append_images=out[1:], duration=[140] * 17 + [900], loop=0)
