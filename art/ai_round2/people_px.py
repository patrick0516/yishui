# -*- coding: utf-8 -*-
"""People, batch 1: standing front pose, 48x80 cell, feet at the bottom centre. Body = FLUX source reduced to size and cleaned,
head = placed pixel by pixel here (same rules as Pei Zhao in style_assets.py). -> out/people/<id>.png"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from style_assets import key, src, shrink, quant, PAL
OUT = "out/people"; os.makedirs(OUT, exist_ok=True)
H2 = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
INK = H2("15151a")

HEADS = {
    # madder-red scarf, low bun with a bamboo pin, round sun-tanned face, small smile
    "fisher_wife": ("""
......kkkkkk
....kkllrrrrkk
...klllrrrrrrdk
..kllllrrrrrrrdk
..kllrrrrrrrrrddk
.kllrrrrrrrrrrrddkk
.krrrddddddddrrrdkbbk
.kddbbbbbbbbbbddrkbHbk
.kbbbhhhhhhhhbbbdyybbk
.kbhhhhhhhhhhhsbbkbbk
.kbhbbhhhhbbhssbbkkk
.khhwkhhhhwkhssSk
.khhwkhhhhwkhssSk
.khphhhshhhpssSk
..khhhhsshhhssSk
..kkhShhhhShsSk
....khrrrrhsSk
.....kksssSSk
......kSSSSk""", dict(l="bf674c", r="a04534", d="7c2e25", b="23160f", H="553724", y="d4bd92", h="E6B286", s="C98A62", S="96603F", w="6b6152", p="D98F6A")),
    # grey head cloth knotted behind, heavy brows, the left one cut by a scar, stubble
    "old_fisher": ("""
......kkkkkk
....kkeeeeffkk
...keeeeefffffk
..keeeefffffffgk
..keefffffffffggk
.keefffffffffggggkkk
.kffgggggggggggggkfgk
.kgkkkkkkkkkkkkgkkffgk
.kGhhhhhhhhhhssGk.kfk
.kGhhSSShhSShssGk.kk
.kGhhhhhhhhoshsGk
.khGGGGhhGGohssSk
.khhkkkhhkkokssSk
.khhSwkhhhSwkssSk
.khShhhshhhhhSsSk
..khhhhsshhhssSk
..khShGGGGGhSsSk
..kGhGhhhhhGsGSk
...kGSkkkkkSGSk
....kGhGhGsGSk
.....kGsGsGkk
......kkkkk""", dict(e="868b89", f="666c70", g="4a4f56", G="A9A69C", h="C98F66", s="A66E4A", S="744A30", w="ab9d84", o="F0CDA8")),
    # two small buns, messy fringe, big eyes, chipped front tooth
    "lookout": ("""
...kkk.....kkk
..kbHbk...kbHbk
..kHbbk...kbbbk
...krrkkkkkrrk
...kbbHHbbbbbk
..kbbHHHbbbbbbk
.kbbHHbbbbbbbbbk
.kbbbbhbbbhbbbbk
.kbbhhhhbhhhhbbk
.kbhbbhhhbbhsbbk
.khhkkhhhkkhssSk
.khhwkhhhwkhssSk
.khhwkhhhwkhssSk
.khphhhshhhpsSk
..khhShhhhShsSk
..kkhrwwwrhsSk
....khrrrhsSk
.....kkssSkk""", dict(b="23160f", H="553724", h="D99C6C", s="B5774C", S="804E32", w="f2ead2", r="a04534", p="CC7F58")),
}
SKIN = "hsSpo"


def body(n, seed, h, head, neck, bodyk, wide=1.0, sat=1.2, gain=1.1, skin=None, maps=()):
    """source -> chibi proportions (head enlarged only to find the neck position), reduced, palette, 1 px ink outline"""
    r = key(src(n, seed)); ys, xs = np.where(r[..., 3] > 100); r = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; H, W = r.shape[:2]
    low = np.arange(H)[:, None] > H * .84; ch = np.ptp(r[..., :3], axis=2); r[low & (ch < 34) & (r[..., :3].mean(2) > 105), 3] = 0        # painted floor shadow
    c = round(H * neck); p = r[c:]; k = h / (p.shape[0]); w = round(W * k * wide / bodyk)
    al = p[..., 3:] / 255; q = np.dstack([p[..., :3] * al, al * 255]); q = np.dstack([np.asarray(Image.fromarray(q[..., i].astype(np.float32)).resize((w, h), Image.BOX)) for i in range(4)])
    a = np.clip(q[..., 3:] / 255, 1e-3, 1); rgb = np.clip(q[..., :3] / a, 0, 255); on = q[..., 3] > 112
    lab, m = nd.label(on, np.ones((3, 3))); sz = nd.sum(on, lab, range(1, m + 1)); on = np.isin(lab, 1 + np.where(sz > 14)[0])
    bl = nd.gaussian_filter(rgb, (1, 1, 0)); rgb = rgb + .7 * (rgb - bl); g = rgb @ [.299, .587, .114]; rgb = (g[..., None] + (rgb - g[..., None]) * sat - 105) * 1.18 + 105 * gain
    v = q[..., :3] / a[..., :1]; mx, mn = v.max(2), v.min(2); st = (mx - mn) / np.maximum(mx, 1); hue = np.where(mx == v[..., 0], 60 * (v[..., 1] - v[..., 2]) / np.maximum(mx - mn, 1), 180)
    yy = np.arange(h)[:, None]; xx = np.arange(w)[None]; out = np.zeros((h, w, 3)); done = np.zeros((h, w), bool)
    if skin: maps = [*maps, (lambda hue, st, mx, y, x: (hue > 7) & (hue < 32) & (st > .27) & (st < .72) & (mx > 105), skin)]
    for sel, ramp in maps:
        m = on & ~done & sel(hue, st, mx, yy, xx)
        if not m.any(): continue
        lo, hi = np.percentile(mx[m], [8, 92]); t = np.clip((mx - lo) / max(hi - lo, 1), 0, .999); out[m] = np.array([H2(x) for x in ramp])[(t * len(ramp)).astype(int)][m]; done |= m
    pad = np.pad(on, 1); rd = ~pad[1:-1, 2:] | ~pad[2:, 1:-1]; rgb[on & rd] *= .72
    return np.dstack([np.where(done[..., None], out, np.where(on[..., None], quant(rgb), 0)), on * 255]).astype(np.uint8)


def build(n, b, hx, overlap, fix=None, total=64):
    """b: body, hx: x of the head's face centre in the body; head sits `overlap` rows into the collar"""
    txt, pal = HEADS[n]; rows = txt.strip("\n").split("\n"); c = np.zeros((80, 72, 4), np.uint8); foot = 78; x0 = 36 - b.shape[1] // 2; y0 = foot - b.shape[0] + 1
    c[y0:foot + 1, x0:x0 + b.shape[1]] = b; hy = y0 + overlap - len(rows); ox = x0 + hx - 8; sk = np.zeros((80, 72), bool)
    if fix: fix(c, x0, y0)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".": c[hy + j, ox + i] = (*(INK if ch == "k" else H2(pal[ch])), 255)
    m = c[..., 3] > 0; o = nd.binary_dilation(m) & ~m; c[o] = (*INK, 255)
    ys, xs = np.where(c[..., 3] > 0); mid = x0 + hx; c = c[:, max(0, mid - 24):max(0, mid - 24) + 48]; print(n, "height", np.ptp(ys) + 1, "width", np.ptp(xs) + 1)
    Image.fromarray(c).save(f"{OUT}/{n}.png"); return c


def px(c, x, y, col): c[y, x] = (*H2(col), 255)


CLOTH_WHITE = ("8d816c", "ab9d84", "c7ba9d", "ded3b7")


def skin_of(n): p = HEADS[n][1]; return (p["S"], p["s"], p["h"])


def dots(c, col, *pts):
    for x, y in pts: px(c, x, y, col)


def line(c, x0, y0, x1, y1, col):
    n = max(abs(x1 - x0), abs(y1 - y0)); [px(c, round(x0 + (x1 - x0) * t / max(n, 1)), round(y0 + (y1 - y0) * t / max(n, 1)), col) for t in range(n + 1)]


CLOTH = dict(w="ded3b7", v="c7ba9d", u="ab9d84", t="8d816c", T="6b6152", q="23160f", n="3a2418", m="553724", M="744d32", y="e0a348", Y="98591c", k="15151a",
             a="2b3845", b="3e4f5d", c="566a76", d="748992")                                       # white cloth, brown, brass, indigo


def draw(c, x0, y0, txt, pal):
    """hand-drawn patch: one letter = one pixel, '.' keeps what is there, '_' clears"""
    for j, row in enumerate(txt.strip("\n").split("\n")):
        for i, ch in enumerate(row):
            if ch == "_": c[y0 + j, x0 + i] = 0
            elif ch != ".": c[y0 + j, x0 + i] = (*H2(pal[ch]), 255)


def face(n): return {k: HEADS[n][1][k] for k in "hsS"}


def save(n, c):
    c = np.roll(c, 79 - np.where(c[..., 3].any(1))[0].max(), 0)                                      # soles on the bottom row of the cell
    Image.fromarray(c).save(f"{OUT}/{n}.png")


def alan(seed=8401):
    n = "fisher_wife"; b = body("v3_alan", seed, 45, 1, .185, 1, skin=skin_of(n))
    c = build(n, b, int(np.where(b[0:3, :, 3].any(0))[0].mean()), 2)
    # right arm with the old brass bracelet, waistband, apron with three soft folds and a hem
    draw(c, 14, 42, """
.kShhsq............
.khhhsqTTTTTTTTTq..
.khhsStttuttttutTq.
.khhsqvwwvwwwvwuq..
.khhsqvwwvwwwvwuq..
.khhsquwwvwwwvwuq..
.khhsquwwvwwvvwuq..
.khhsSuwwwvwwvwuq..
.khhsSuwwwvwwvwuq..
.khhsSuwwwvwwvwuq..
.kyyYSuwwwvwwvwtq..
.khhhsuvwwvwwvwtq..
.khhhhsuwwvwwvwtq..
.kshhsStwwvwwwvtq..
..kSsSquvwvwwwvtq..
...knnquvwvwwwvtq..
...nmnquvwwvwwvtq..
...nmnquvwwvwwvtq..
...nmnquvwwvwwvtq..
...nmnquvwwvwwutq..
...nmnquvwwvwwutq..
...nmnquuvvuvvutq..
...nmnqTTTTTTTTqq..""", {**CLOTH, **face(n)})
    # skirt: long folds; cross collar of the jacket
    draw(c, 14, 65, """
...nmnnqnmnnqmnnmnq
...nmMnqnmMnqmMnmnq
..nnmMnqnmMnqmMnmnq
..nnmmnqnmmnqmmnmnq""", CLOTH)
    # indigo jacket: cross collar closing to the right (youren), sleeves tied up with a cord
    draw(c, 14, 34, """
...kccdcqhsSqbcbq..
..kccdcchhsSebcbaq.
..kcddccchseubcbbaq
.kccdccbbbeubbbbbaq
.kcccbcbbeubbcbbbaq
.kccbaqbeubbbcbbba.
.kcbbaqeubccbbbbaq.
.kvuuuqubcbbbbbaaq.""", {**CLOTH, "e": "ab9d84", **face(n)})
    c[50, 32] = c[50, 33] = 0; dots(c, CLOTH["q"], (31, 50), (31, 51)); dots(c, CLOTH["n"], (16, 57), (16, 58)); dots(c, CLOTH["k"], (15, 57), (15, 58), (15, 56)); c[58, 14] = 0
    sh = c[72:80, :, 0].astype(int) > c[72:80, :, 1] * 1.7; c[72:80][sh & (c[72:80, :, 3] > 0)] = (*H2(CLOTH["m"]), 255)               # plain cloth shoes
    save(n, c); return c


def handmade(n, txt, pal, hx, overlap, x0, hy=0):
    """whole figure drawn by hand: body rows (feet on row 78) + head; hx = column of the face centre in the body"""
    rows = txt.strip("\n").split("\n"); c = np.zeros((80, 48, 4), np.uint8); y0 = 78 - len(rows) + 1; draw(c, x0, y0, txt, pal)
    head = HEADS[n][0].strip("\n").split("\n"); draw(c, x0 + hx - 8, y0 + overlap - len(head) + hy, HEADS[n][0], {**HEADS[n][1], "k": "15151a"})
    m = c[..., 3] > 0; ys, xs = np.where(m); print(n, "height", np.ptp(ys) + 1, "width", np.ptp(xs) + 1); return c


CHEN = """
.......kkJjjggShhgjjikk.......
.....kkJJjjjjgghggjjjiikk.....
....kJJJjjjjjjgggjjjjjiiikk...
...kJJJjjjjjjgggjjjjjjjiiiik..
..kJJJjjjijjjggjjjjjjjijiiiik.
..kJJjjjikjjgggjjjjjjikjjiiik.
.kJJjjjikjjjggjjjjjjjikkjjiik.
.kJjjjjikjjgggjjjjjjjik.kjjiik
.kJjjjikJjjggjjjjjjjiik..kkhhk
.kJjjjikJjgggjjjjjjjiik..khhhs
.kJjjikJjjggjjjjijjjiik..khhsS
.kjjjikJjjgjjjjjijjjiik..kksSk
.kjjjikrRrRrRrRrRrRrrik....kk.
.kiiiikrrrrrrRRrrrrrrik.......
..khhskJjjjijRrjjjjjiik.......
..khhskJjjjijjRrjjnfiik.......
..khsSkJjjjijjjRjjfniik.......
...kkkkjjjjijjjjjjjjiik.......
......kjjjjiijjjjjjiiik.......
......kiijjiijjjjjjiiik.......
......kkiiiikkiiiiiikkk.......
......kPPppppkkPPpppok........
......kPPpppok.kPPpppok.......
......kPpPpook.kPpPpook.......
......kPpPpook.kPpPpook.......
......kPpppook.kPppPook.......
......kPPppook.kPPppook.......
......kPpppok..kPpppook.......
......kPpppok..kPpppok........
......kPppook..kPppook........
......kPppook..kPppook........
......kppook...kppook.........
......kkkkk....kkkkkk.........
.......khSk....kWWWik.........
.......khSk....kWWiVk.........
.......khSk....kWiVVk.........
.......khSk....kiWWik.........
.......khSk....kWWiVk.........
.......khSk....kWiVik.........
......kthStk...ktVVtk.........
.....kthtSttk..kthttttk.......
.....ktttttok..ktttttok.......
......kkkkkk....kkkkkk........"""


def chen():
    n = "old_fisher"; pal = dict(k="15151a", J="ab9d84", j="8d816c", i="6b6152", g="4a4f56", n="4a4f56", f="666c70", P="836b4b", p="66523a", o="4a3b2a", W="ded3b7", V="ab9d84", R="bba075", r="836b4b", t="744d32", **face(n))
    c = handmade(n, CHEN, pal, 12, 3, 7, hy=2)
    # smooth bamboo pole used as a crutch, taller than his bent back; the fingers go round it
    for y in range(18, 79):
        node = (y - 18) % 12 == 7
        for x, col in ((35, "15151a"), (36, "d4bd92" if not node else "66523a"), (37, "a0855e" if not node else "4a3b2a"), (38, "15151a")): px(c, x, y, col)
    dots(c, "15151a", (36, 17), (37, 17), (36, 78), (37, 78))
    y = 78 - 40 + 1 + 8
    draw(c, 33, y, "khhhhk\nkhsssk\nkhhhSk\n.kkkk.", {"k": "15151a", **face(n)}); save(n, c); return c


LIU = """
.....kkOOshhSooukk.....
...kkOOOxhhSxooouukk...
..kOOOOoxhSSxooohsuuk..
..kOOkooox:xoooosSukk..
.kOOukOoo:xoooooukohsuk
.khhSkOoooYooooukkhsSk.
.khhkOooooyooOouk.khsk.
.khhkOoooooooOouk.khsk.
.khhkOooouooooouk.khsSk
.khsSkOooouoooouk..khSk
..khhkrRrRrRrRrrk..khSk
..khsSkrrrrrRrruk..kCCk
...khhkOoooRrooouk.khhk
...khskOoooorRoouk.khSk
....kkOooooooooouuk.kk.
.....kOooouooooouuk....
.....kOoouoooouoouk....
.....kuuoouuoouuuk.....
.....kPpppokkPpppok....
.....kPppok.kPpppok....
.....kPppok.kPpppok....
.....kPppok..kPppok....
.....kkkkk...kkkkkk....
......khSk...khhSk.....
......khSk...khhSk.....
......khSk....khSk.....
......khSk....khSk.....
......khSk....khSk.....
......kSSk....kSSk.....
......khSk....khSk.....
......khSk....khSk.....
......khSk....khSk.....
......khSk....khSk.....
......khSk....khSk.....
.....khhSk....khhSk....
....khhsSk....khhssk...
....kkkkkk....kkkkkk..."""


def liu():
    n = "lookout"; pal = dict(k="15151a", O="E8D08A", o="CDAE58", u="8C6C34", x="3a2418", Y="f2c974", y="98591c", R="bba075", r="836b4b", C="bf674c", P="836b4b", p="66523a", **face(n))
    txt = LIU.replace(":", "o").replace("Ppppok", "Pppppk").replace("Pppok", "Ppppk")
    c = handmade(n, txt, pal, 10, 2, 13); save(n, c); return c


def pei():
    a = np.asarray(Image.open("out/style/hero.png")); c = np.zeros((80, 48, 4), np.uint8); c[80 - a.shape[0]:, 5:5 + a.shape[1]] = a; save("hero", c)       # approved figure, feet centred on column 24


if __name__ == "__main__":
    for f in (alan, chen, liu, pei): f()
