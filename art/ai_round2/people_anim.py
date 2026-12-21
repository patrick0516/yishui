# -*- coding: utf-8 -*-
"""People, batch 2: idle and walk of the four, side / down / up, 48x80 cells, soles on the bottom row, feet centred on column 24.
-> out/people/<id>.png (standing), out/actors/<id>.png + .json (sheet in the game's format)"""
import json, os
from PIL import Image
from people_brush import *
OUT = "out/actors"; os.makedirs(OUT, exist_ok=True)

TEAL = ("14303a", "1f4853", "2f656d", "478488"); CREAM = ("8d816c", "ab9d84", "c7ba9d", "ded3b7"); BOOT = ("23160f", "3a2418", "553724", "744d32")
INDIGO = ("2b3845", "3e4f5d", "566a76", "748992"); SKIRT = ("23160f", "3a2418", "553724", "744d32"); HEMP = ("4f473c", "6b6152", "8d816c", "ab9d84")
BROWN = ("3a2f24", "4a3b2a", "66523a", "836b4b"); OCHRE = ("8C6C34", "B08F48", "CDAE58", "E8D08A"); SASH = ("744d32", "98591c", "c77f2c", "e0a348")
STRAW = ("4a3b2a", "744A30", "A66E4A", "C98F66")
SK = {"hero": ("A0684E", "D99577", "ECC49C", "ECC49C"), "fisher_wife": ("96603F", "C98A62", "E6B286", "E6B286"),
      "old_fisher": ("744A30", "A66E4A", "C98F66", "C98F66"), "lookout": ("804E32", "B5774C", "D99C6C", "D99C6C")}
SWING = (1, 0, -1, 0)                                             # which leg leads in the four walk frames (contact, passing, contact, passing)


def shade(r): return (r[0], r[1], r[2], r[2])


def soles(walk, f, s, up=3):
    """front / back view: sole rows of the viewer-left and viewer-right foot"""
    if not walk: return 79, 79
    return (79, 79 - up) if s > 0 else (79 - up, 79) if s < 0 else (79, 77) if f == 1 else (77, 79)


# ---------------------------------------------------------------- Pei Zhao
def sabre(c, x0, y0, x1, y1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))); p = [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]
    for dx, dy in ((-1, 0), (1, 0), (2, 0), (0, -1), (0, 1), (1, 1), (1, -1)): dot(c, INK, *[(x + dx, y + dy) for x, y in p])
    dot(c, "744d32", *p); dot(c, "553724", *[(x + 1, y) for x, y in p]); dot(c, "c77f2c", p[int(n * .3)], p[int(n * .62)], p[-1], p[-2])


def belt(c, x0, x1, y, kx, lag, d):
    seg(c, x0, y - 1, x1, y - 1, TEAL[0]); seg(c, x0, y, x1, y, SASH[2]); seg(c, x0, y + 1, x1, y + 1, SASH[1]); seg(c, x0, y + 2, x1, y + 2, TEAL[0])
    dot(c, SASH[3], *[(x, y) for x in range(x0 + 1, x1 - 4, 3)]); dot(c, SASH[0], *[(x, y + 1) for x in range(x0 + 2, x1, 3)])
    if d == "up": return
    art(c, kx - 1, y - 1, "kkkk\nkABk\nkBCk\nkkkk", dict(k=TEAL[0], A=SASH[3], B=SASH[2], C=SASH[1]))
    seg(c, kx - 1, y + 3, kx - 2 + lag, y + 10, SASH[1]); seg(c, kx, y + 3, kx - 1 + lag, y + 10, SASH[2]); seg(c, kx + 2, y + 3, kx + 2 + lag, y + 8, SASH[2])
    dot(c, SASH[0], (kx - 2 + lag, y + 11), (kx - 1 + lag, y + 11), (kx + 2 + lag, y + 9))


def mend(c, x, y):
    """an old tear mended with undyed hemp thread"""
    dot(c, "ab9d84", (x, y), (x + 1, y + 1), (x, y + 2), (x + 2, y), (x + 2, y + 2)); dot(c, TEAL[0], (x + 1, y), (x + 1, y + 2))


def hero(d, walk, f):
    n = "hero"; c = new(); sk = SK[n]; s = SWING[f] if walk else 0; b = (0, -1, 0, -1)[f] if walk else (0, 0, 1, 1)[f]; k = SWING[f - 1] if walk else (0, 0, 0, 1)[f]
    if d == "side":
        sabre(c, 31, 48 + b, 7, 61 + b + s)                                                         # far hip: the scabbard shows behind the robe
        if walk and s: legs = [(((20, 64), (16, 70), (12, 74)), "toe"), (((26, 64), (29, 70), (31, 75)), "flat")]
        elif walk: legs = [(((25, 64), (26, 70), (19, 73)), "toe"), (((23, 64), (23, 70), (23, 75)), "flat")]
        else: legs = [(((26, 64), (26, 70), (26, 75)), "flat"), (((22, 64), (22, 70), (21, 75)), "flat")]
        if s < 0: legs = legs[::-1]
        for i, (p, kd) in enumerate(legs):
            far = i == 0; q = p[2]; limb(c, p, (7, 5, 5), dark(CREAM) if far else CREAM)
            limb(c, ((p[1][0] * .4 + q[0] * .6, 72), (q[0], q[1] + 1)), (5, 5), dark(BOOT) if far else BOOT); foot(c, q[0] - 3, 79 if kd == "flat" else q[1] + 4, dark(BOOT) if far else BOOT, kd)
        limb(c, ((26, 38 + b), (26 + 2 * s, 45 + b), (27 + 6 * s, 51 + b)), (5, 6, 6), dark(TEAL)); hand(c, 28 + 7 * s, 54 + b - abs(s), sk)
        w = 5 * abs(s)
        form(c, [(35, 19, 26), (37, 17, 28), (42, 17, 29), (48, 18, 29), (52, 17, 30), (59, 16 - w // 2, 31 + w // 2), (67, 15 - w, 31 + w)], TEAL,
             [(53, .2, 67, .1, -1), (52, .45, 67, .4 + .1 * k, -1), (54, .52, 67, .5 + .1 * k, 1), (53, .75, 67, .82, -1), (40, .75, 47, .6, -1)], b, 1)
        belt(c, 18, 29, 49 + b, 26, k, d); mend(c, 18 - w // 2, 61 + b); dot(c, "ded3b7", (25, 36 + b), (26, 36 + b), (27, 37 + b)); dot(c, "8d816c", (24, 36 + b))
        limb(c, ((22, 38 + b), (21 - 2 * s, 45 + b), (22 - 6 * s, 51 + b - abs(s))), (6, 7, 8), TEAL); hand(c, 23 - 7 * s, 54 + b - abs(s), sk)
        seg(c, 21 - s, 41 + b, 21 - 5 * s, 50 + b - abs(s), TEAL[1]); head(c, n, d, 24, 16 + b); return c
    up = d == "up"; m = -1 if up else 1; fl, fr = soles(walk, f, s)
    if not up: sabre(c, 31, 50 + b, 40, 69 + b)
    for x, y in ((19, fl), (28, fr)):
        far = y < 79; limb(c, ((x, 64), (x, y - 6)), (7, 6), dark(CREAM) if far else CREAM); limb(c, ((x, y - 7), (x, y - 2)), (5, 5), dark(BOOT) if far else BOOT); foot(c, x - 3, y, dark(BOOT) if far else BOOT, "down")
    form(c, [(35, 21, 27), (37, 19, 29), (42, 18, 30), (48, 19, 29), (52, 18, 30), (60, 16, 32), (67, 15 + min(0, k), 33 + max(0, k))], TEAL,
         [(53, .18, 67, .12, -1), (52, .38, 67, .34 + .05 * k, -1), (54, .43, 67, .4 + .05 * k, 1), (52, .62, 67, .62 + .05 * k, -1), (56, .68, 67, .7 + .05 * k, 1), (53, .82, 67, .88, -1), (42, .3, 48, .4, -1), (41, .72, 48, .6, -1)], b, 1)
    if up:
        seg(c, 24, 39 + b, 24, 48 + b, TEAL[1]); seg(c, 24, 53 + b, 24 + k, 66 + b, TEAL[0]); seg(c, 25, 54 + b, 25 + k, 66 + b, TEAL[3])
    else:
        art(c, 19, 35 + b, "Dkwwwvukd\nDkwwwvukd\nDdkwwvkcd\nDdkwvkcbd\n.bkwkcbb.\n.bkkcbb..\n.bkcbb...\n.kcbb....", dict(k=TEAL[0], w="ded3b7", v="c7ba9d", u="8d816c", c=TEAL[3], d=TEAL[2], D=TEAL[3], b=TEAL[1]))
    belt(c, 19, 29, 49 + b, 22, k, d); mend(c, 28, 60 + b)
    if up: sabre(c, 17, 51 + b, 8, 69 + b)
    for side, o in ((0, 1), (1, -1)):
        q = s * o * m; x0, x1 = (19, 16) if side == 0 else (29, 32); r = TEAL if side == 0 else shade(TEAL); lift = 2 * (q < 0)
        if not walk and side == 0 and not up:                                                       # one hand rests on the sash, as in the approved figure
            form(c, [(37, 17, 20), (41, 15, 19), (46, 13, 19), (50, 12, 18), (57, 12, 15)], r, [(40, .5, 49, .75, -1), (44, .4, 56, .45, -1), (48, .1, 54, .2, -1)], b); hand(c, 21, 49 + b, sk); continue
        xe = x1 + o * (q < 0); limb(c, ((x0, 38 + b), (x1, 45 + b), (xe, 51 + b - lift)), (4, 5, 7), r); seg(c, x1, 42 + b, xe, 50 + b - lift, r[1]); hand(c, xe + (side == 0), 55 + b - lift, sk)
    head(c, n, d, 24, 16 + b); return c


# ---------------------------------------------------------------- A-Lan-sao
def wife(d, walk, f):
    n = "fisher_wife"; c = new(); sk = SK[n]; s = SWING[f] if walk else 0; b = (0, -1, 0, -1)[f] if walk else (0, 0, 1, 1)[f]; k = SWING[f - 1] if walk else 0; a = abs(s)
    if d == "side":
        ft = ([(10, 78, "toe"), (28, 79, "flat")] if s else [(15, 77, "toe"), (20, 79, "flat")] if walk else [(23, 79, "flat"), (19, 79, "flat")])[::-1 if s < 0 else 1]
        for i, (x, y, kd) in enumerate(ft): foot(c, x, y, SKIRT if i else dark(SKIRT), kd)
        w = 4 * a
        limb(c, ((25, 38 + b), (25 + 3 * s, 46 + b), (27 + 6 * s, 52 + b - a)), (4, 4, 3), dark(sk)); hand(c, 28 + 6 * s, 54 + b - a, dark(sk))
        form(c, [(47, 18, 29), (54, 17, 30), (64, 16 - w // 2, 31 + w // 2), (75, 15 - w, 32 + w)], SKIRT,
             [(48, .15, 75, .12, -1), (50, .3, 75, .27 + .06 * k, -1), (50, .36, 75, .34 + .06 * k, 1), (52, .52, 75, .52 + .06 * k, -1), (54, .58, 75, .6 + .06 * k, 1), (50, .74, 75, .76, -1)], 0, 1)
        form(c, [(44, 25, 30), (52, 25, 31), (64, 25 + w // 3, 32 + w // 2)], CREAM, [(46, .4, 64, .4, -1)], 0, 1)
        form(c, [(34, 20, 26), (36, 18, 28), (41, 17, 29), (46, 18, 29)], INDIGO, [(38, .6, 45, .5, -1), (39, .85, 45, .7, -1)], b)
        seg(c, 18, 44 + b, 29, 44 + b, CREAM[1]); seg(c, 18, 45 + b, 29, 45 + b, CREAM[0]); art(c, 14, 44 + b, "kkkk\nkABk\nkkAk\n.kBk\n.kkk", dict(k=INK, A=CREAM[2], B=CREAM[1])); dot(c, "ab9d84", (26, 35 + b), (27, 36 + b), (28, 37 + b))
        X = 23 - 6 * s; Y = 53 + b - a; limb(c, ((22, 42 + b), (22 - 3 * s, 46 + b), (X, Y)), (5, 4, 4), sk); hand(c, X, Y + 2, sk); dot(c, "e0a348", (X - 1, Y - 1), (X, Y - 1)); dot(c, "98591c", (X + 1, Y - 1))
        limb(c, ((22, 37 + b), (22 - 2 * s, 42 + b)), (6, 7), INDIGO); seg(c, 19 - 2 * s, 43 + b, 24 - 2 * s, 43 + b, CREAM[1]); head(c, n, d, 24, 16 + b); return c
    up = d == "up"; m = -1 if up else 1; fl, fr = soles(walk, f, s, 2)
    for x, y in ((17, fl), (26, fr)): foot(c, x, y, SKIRT if y == 79 else dark(SKIRT), "down")
    form(c, [(45, 18, 30), (50, 17, 31), (62, 15, 33), (75, 14 + min(0, k), 34 + max(0, k))], SKIRT,
         [(48, .1, 75, .1, -1), (48, .24, 75, .22 + .04 * k, -1), (49, .29, 75, .28 + .04 * k, 1), (48, .45, 75, .44 + .04 * k, -1), (50, .5, 75, .5 + .04 * k, 1), (48, .68, 75, .68 + .04 * k, -1), (52, .74, 75, .75 + .04 * k, 1), (50, .88, 75, .9, -1)], 0, 1)
    if not up:
        form(c, [(45, 19, 28), (54, 18, 29), (65, 18 + min(k, 0), 30 + max(k, 0))], CREAM, [(47, .3, 65, .26 + .05 * k, -1), (47, .52, 65, .55 + .05 * k, -1), (50, .6, 65, .63 + .05 * k, 1), (47, .82, 65, .84, -1)], 0, 1, lit=.55, dim=.86, deep=1)
        art(c, 25, 58, "utuu\ntvvu\nuvvt\nuutu", dict(u=CREAM[1], t=CREAM[0], v=CREAM[2]))                                  # patched corner
    form(c, [(34, 21, 27), (36, 19, 29), (40, 18, 30), (45, 19, 29)], INDIGO, [(38, .3, 44, .38, -1), (39, .75, 44, .62, -1)], b)
    seg(c, 18, 44 + b, 30, 44 + b, CREAM[1]); seg(c, 18, 45 + b, 30, 45 + b, CREAM[0])
    if up: seg(c, 24, 38 + b, 24, 43 + b, INDIGO[1]); art(c, 21, 43 + b, "kkk.kkk\nkABkBAk\nkkBABkk\n.kAkBk.\n.kAkBk.\nkAk.kBk\nkBk.kBk\n.k...k.", dict(k=INK, A=CREAM[3], B=CREAM[2]))
    else: art(c, 20, 34 + b, "chhssSe.\nchhsSeb.\n.chhebb.\n.cbebb..\n..ebb...\n.ebb....\nebb.....", dict(h=sk[2], s=sk[1], S=sk[0], e="c7ba9d", b=INDIGO[1], c=INDIGO[3]))
    for side, o in ((0, 1), (1, -1)):
        q = s * o * m; x = 16 if side == 0 else 32; lift = 2 * (q < 0)
        if not walk and side == 1 and not up: limb(c, ((32, 41 + b), (35, 45 + b), (31, 50 + b)), (4, 4, 4), sk); hand(c, 31, 51 + b, sk)      # hand on the hip
        else:
            wipe = not walk and side == 0 and not up; Y = 53 + b - lift + (f > 1) * wipe; X = x + o * 2 * (q < 0) + 2 * wipe                      # the other wipes on the apron
            limb(c, ((x, 41 + b), (x - o, 47 + b), (X, Y)), (5, 4, 4), sk); hand(c, X + (side == 0), Y + 2, sk)
            if (side == 0) != up: dot(c, "e0a348", (X - 1, Y - 1), (X, Y - 1)); dot(c, "98591c", (X + 1, Y - 1))
        limb(c, ((x + 2 * o, 37 + b), (x, 42 + b)), (4, 6), INDIGO if side == 0 else shade(INDIGO)); seg(c, x - 3, 43 + b, x + 2, 43 + b, CREAM[1])
    head(c, n, d, 24, 16 + b); return c


# ---------------------------------------------------------------- Old Chen: bent back, bad left leg, bamboo crutch in the left hand
def pole(c, x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        x = round(x0 + (x1 - x0) * (y - y0) / (y1 - y0)); nd_ = (y - y0) % 11 == 6; dot(c, INK, (x - 1, y), (x + 2, y)); dot(c, "66523a" if nd_ else "d4bd92", (x, y)); dot(c, "4a3b2a" if nd_ else "a0855e", (x + 1, y))
    dot(c, INK, (x0, y0 - 1), (x0 + 1, y0 - 1), (x1, y1), (x1 + 1, y1))


def fisher(d, walk, f):
    n = "old_fisher"; c = new(); sk = SK[n]; s = SWING[f] if walk else 0; b = (0, 0, 1, 0)[f] if walk else (0, 0, 1, 1)[f]
    if d == "side":
        px0, px1 = {1: (40, 36), 0: (40, 40), -1: (41, 44)}[s]; pole(c, px0, 28 + b, px1, 79)
        near = {1: ((22, 58), (25, 66), (28, 75), "flat"), 0: ((21, 58), (21, 66), (20, 75), "flat"), -1: ((20, 58), (17, 66), (12, 74), "toe")}[s]
        far = {1: ((21, 58), (18, 66), (14, 74), "toe"), 0: ((24, 58), (26, 66), (25, 75), "flat"), -1: ((23, 58), (26, 66), (27, 75), "flat")}[s]
        if walk and f == 1: far = ((22, 58), (23, 66), (17, 74), "toe")
        if walk and f == 3: near = ((21, 58), (25, 65), (18, 72), "toe")
        for (h0, k0, a0, kd), fr in ((far, 1), (near, 0)):
            limb(c, (k0, a0), (4, 4), dark(sk) if fr else sk)
            if fr: limb(c, ((k0[0] * .5 + a0[0] * .5, k0[1] * .5 + a0[1] * .5), (k0[0] * .1 + a0[0] * .9, a0[1] - 1)), (5, 5), CREAM)
            foot(c, a0[0] - 3, 79 if kd == "flat" else a0[1] + 4, dark(STRAW) if fr else STRAW, kd); limb(c, (h0, k0), (8, 7), dark(BROWN) if fr else BROWN)
        ax = round(px0 + (px1 - px0) * .4); limb(c, ((26, 40 + b), (30, 46 + b), (ax - 2, 48 + b)), (5, 5, 4), dark(HEMP)); hand(c, ax, 49 + b, sk)
        form(c, [(36, 19, 29), (39, 15, 31), (43, 13, 31), (48, 14, 29), (52, 15, 28), (59, 15, 28)], HEMP, [(41, .3, 50, .5, -1), (52, .3, 59, .25, -1), (53, .6, 59, .62, -1), (44, .8, 50, .6, -1)], b, 1)
        seg(c, 15, 51 + b, 28, 51 + b, "bba075"); seg(c, 15, 52 + b, 28, 52 + b, "836b4b"); dot(c, "744d32", *[(x, 51 + b) for x in range(16, 28, 2)])
        art(c, 16, 54 + b, "CDDC\nDAAB\nCBBC", dict(A="566a76", B="3e4f5d", C="4f473c", D="748992"))
        limb(c, ((21, 41 + b), (20 - 2 * s, 47 + b), (22 - 5 * s, 53 + b)), (6, 6, 5), HEMP); hand(c, 23 - 6 * s, 56 + b, sk); head(c, n, d, 28, 17 + b); return c
    up = d == "up"; m = -1 if up else 1; bad = 0 if up else 1; pxx = 8 if up else 38; fl, fr = soles(walk, f, s, 2)
    pb = 79 - 2 * (walk and s * m > 0)                                                               # the crutch goes forward with the bad leg
    if up: pole(c, pxx, 27 + b, pxx, pb)
    for i, (x, y) in enumerate(((19, fl), (28, fr))):
        far = y < 79; x1 = x + (i == bad and not walk) * (-1 if up else 1); limb(c, ((x, 64), (x1, y - 3)), (4, 4), dark(sk) if far else sk)
        if i == bad: limb(c, ((x1, y - 10), (x1, y - 5)), (5, 5), CREAM); dot(c, "8d816c", *[(x1 - 2 + (2 * j + q) % 5, y - 10 + j) for j in range(6) for q in (0, 1)][::2])
        foot(c, x1 - 3, y, dark(STRAW) if far else STRAW, "down"); limb(c, ((x, 57), (x, 66 - far)), (8, 8), dark(BROWN) if far else BROWN); seg(c, x + 1, 61, x, 65 - far, BROWN[1])
    form(c, [(37, 19, 29), (39, 16, 32), (43, 16, 32), (50, 17, 31), (60, 16, 32)], HEMP,
         [(41, .25, 50, .4, -1), (42, .3, 49, .45, 1), (41, .8, 50, .62, -1), (53, .25, 60, .2, -1), (53, .5, 60, .48, -1), (54, .55, 60, .54, 1), (53, .75, 60, .8, -1)], b, 1)
    seg(c, 17, 51 + b, 31, 51 + b, "bba075"); seg(c, 17, 52 + b, 31, 52 + b, "836b4b"); dot(c, "744d32", *[(x, 51 + b) for x in range(18, 31, 2)]); patch = dict(A="566a76", B="3e4f5d", C="4f473c", D="748992")
    if up: seg(c, 24, 42 + b, 24, 49 + b, HEMP[1]); art(c, 26, 43 + b, "CDDC\nDAAB\nDAAB\nCBBC", patch)
    else:
        art(c, 19, 39 + b, "....Sss.dd\n....sSsdd.\n.....sdd..\n.....dd...\n....dd....\n...dd.....\n..dd......\n.dd.......", dict(s=sk[1], S=sk[0], d="4f473c")); art(c, 27, 54 + b, "CDDC\nDAAB\nCBBC", patch)
        seg(c, 22, 53 + b, 21, 57 + b, "bba075"); seg(c, 24, 53 + b, 24, 56 + b, "836b4b")
    for side, o in ((0, 1), (1, -1)):
        x = 16 if side == 0 else 32; r = HEMP if side == 0 else shade(HEMP); q = s * o * m; lift = 2 * (q < 0)
        if (side == 1) != up:
            if not up: pole(c, pxx, 27 + b, pxx, pb)
            limb(c, ((x + o, 41 + b), (x - 2 * o, 46 + b), (pxx + 2 * o, 47 + b)), (6, 5, 4), r); art(c, pxx - 2, 45 + b, ".kkkk.\nkhhhsk\nkhsssk\nkhhsSk\n.kkkk.", dict(k=INK, h=sk[2], s=sk[1], S=sk[0]))
        else: X = x - o + 2 * o * (q < 0); limb(c, ((x + o, 41 + b), (x - o, 47 + b), (X, 53 + b - lift)), (5, 5, 5), r); seg(c, x - o, 44 + b, X, 50 + b - lift, r[1]); hand(c, X, 56 + b - lift, sk)
    head(c, n, d, 24, 18 + b + up); return c


# ---------------------------------------------------------------- Xiao Liu: weight on one leg, the other knee out, playing with the bone whistle
PT = ("4a3b2a", "66523a", "836b4b", "a0855e")


def cordbelt(c, x0, x1, y):
    seg(c, x0, y, x1, y, "836b4b"); dot(c, "bba075", *[(x, y) for x in range(x0, x1 + 1, 2)]); seg(c, x0, y + 1, x1, y + 1, OCHRE[0])


def kid(d, walk, f):
    n = "lookout"; c = new(); sk = SK[n]; s = SWING[f] if walk else 0; b = (0, -2, 0, -2)[f] if walk else (0, 0, 1, 1)[f]; a = abs(s); k = SWING[f - 1] if walk else 0
    if d == "side":
        if s: L = [((21, 64), (17, 70), (11, 74), "toe"), ((26, 64), (30, 69), (32, 75), "flat")][::s]
        elif walk: L = [((25, 64), (28, 68), (20, 72), "toe"), ((23, 64), (23, 70), (23, 75), "flat")]
        else: L = [((25, 64), (28, 70), (28, 75), "flat"), ((22, 64), (22, 70), (21, 75), "flat")]
        for i, (h0, k0, a0, kd) in enumerate(L):
            r = sk if i else dark(sk); limb(c, (h0, k0, a0), (5, 4, 3), r); foot(c, a0[0] - 3, 79 if kd == "flat" else a0[1] + 4, r, kd); limb(c, (h0, ((h0[0] + k0[0]) / 2, 67)), (7, 7), PT if i else dark(PT))
        limb(c, ((25, 46 + b), (26 + 3 * s, 51 + b), (28 + 7 * s, 55 + b - 2 * a)), (4, 4, 3), dark(sk)); hand(c, 28 + 7 * s, 57 + b - 2 * a, dark(sk))
        form(c, [(43, 20, 26), (45, 18, 28), (50, 18, 28), (55, 18, 28), (63, 16 - a, 29 + a)], OCHRE, [(47, .7, 54, .5, -1), (57, .3, 63, .25, -1), (57, .62, 63, .66, -1), (57, .4, 63, .38, 1)], b, 1)
        cordbelt(c, 18, 28, 55 + b); dot(c, "3a2418", (25, 44 + b), (26, 45 + b), (27, 46 + b)); dot(c, "f2ead2", (28, 47 + b), (28, 48 + b))
        limb(c, ((22, 47 + b), (21 - 3 * s, 51 + b), (22 - 7 * s, 55 + b - 2 * a)), (4, 4, 4), sk); hand(c, 23 - 8 * s, 57 + b - 2 * a, sk); limb(c, ((22, 46 + b), (22 - s, 49 + b)), (5, 6), OCHRE); head(c, n, d, 24, 26 + b); return c
    up = d == "up"; m = -1 if up else 1; fl, fr = soles(walk, f, s, 4); sh = 0 if walk else -m                       # hips pushed over the standing leg
    if walk: LG = [((20, 64), (20, fl - 3)), ((28, 64), (28, fr - 3))]
    elif up: LG = [((21, 64), (18, 70), (18, 76)), ((28, 64), (28, 71), (28, 76))]
    else: LG = [((20, 64), (20, 71), (20, 76)), ((27, 64), (30, 70), (30, 76))]
    for i, p in enumerate(LG):
        h0, a0 = p[0], p[-1]; y = a0[1] + 3; far = y < 79; r = dark(sk) if far else sk; limb(c, p, (5, 4, 4)[-len(p):], r); loose = not walk and not up and i == 1
        dot(c, sk[1], (p[-2][0] - 1, 70 - (79 - y) // 2), (p[-2][0], 71 - (79 - y) // 2)); foot(c, a0[0] - 3 + loose, y, r, "flat" if loose else "down")
        limb(c, (h0, (h0[0] + (0 if walk else (p[1][0] - h0[0]) / 2), 67 - (79 - y) // 2)), (7, 7), dark(PT) if far else PT); seg(c, h0[0] + 1, 65, h0[0] + 1, 66, PT[1])
    form(c, [(43, 21, 27), (45, 19, 29), (50, 19, 29), (55, 19 + sh, 29 + sh), (63, 16 + sh + min(k, 0), 32 + sh + max(k, 0))], OCHRE,
         [(47, .25, 54, .4, -1), (48, .78, 54, .6, -1), (57, .2, 63, .15, -1), (57, .42, 63, .4, -1), (58, .48, 63, .47, 1), (57, .68, 63, .72, -1)], b, 1)
    cordbelt(c, 19 + sh, 29 + sh, 55 + b)
    if up: seg(c, 24, 46 + b, 24 + sh, 53 + b, OCHRE[1])
    else: art(c, 20, 43 + b, "dhhssSu.\n.dhhsu..\n.xdhu.x.\n..xdux..\n...xx...", dict(h=sk[2], s=sk[1], S=sk[0], d=OCHRE[3], u=OCHRE[0], x="3a2418"))
    if walk and not up: dot(c, "f2ead2", (23, 48 + b), (23, 49 + b)); dot(c, "3a2418", (24, 48 + b), (24, 49 + b))
    art(c, 27 + sh, 59 + b, "RR\nRr", dict(R="a04534", r="7c2e25"))
    for side, o in ((0, 1), (1, -1)):
        x = 16 if side == 0 else 32; q = s * o * m; lift = 3 * (q < 0); r = OCHRE if side == 0 else shade(OCHRE)
        if not walk and not up and side == 1:                                                                 # whistle held up at the chest
            Y = 50 + b - (f > 1); limb(c, ((32, 48 + b), (34, 53 + b), (29, Y + 1)), (4, 4, 3), sk); hand(c, 27, Y, sk); art(c, 24, Y - 4, ".k.\nkWk\nkWk", dict(k=INK, W="f2ead2"))
        elif not walk and side == 0 and not up: limb(c, ((16, 48 + b), (12, 53 + b), (16, 57 + b)), (4, 4, 4), sk); hand(c, 17, 58 + b, sk)          # other hand on the hip
        else: X = x - o + 3 * o * (q < 0); limb(c, ((x, 48 + b), (x - o, 52 + b), (X, 57 + b - lift)), (4, 4, 4), sk); hand(c, X, 59 + b - lift, sk)
        limb(c, ((x + 2 * o, 46 + b), (x + o * (not walk), 49 + b)), (4, 5), r)
    head(c, n, d, 24 + (not walk and not up), 26 + b); return c


WHO = dict(hero=hero, fisher_wife=wife, old_fisher=fisher, lookout=kid)
ORDER = [("idle", "side"), ("idle", "down"), ("idle", "up"), ("walk", "side"), ("walk", "down"), ("walk", "up")]


def sheet(n):
    im = Image.new("RGBA", (W * 8, H * 3)); an = {}; i = 0
    for a, d in ORDER:
        an[f"{a}_{d}"] = dict(frames=list(range(i, i + 4)), fps=3 if a == "idle" else 8)
        for f in range(4): im.paste(Image.fromarray(WHO[n](d, a == "walk", f)), (i % 8 * W, i // 8 * H)); i += 1
    an["idle"] = an["idle_side"]; an["walk"] = an["walk_side"]; im.save(f"{OUT}/{n}.png")
    json.dump(dict(frame_width=W, frame_height=H, hframes=8, vframes=3, facing="right", pivot=dict(x=24, y=79), animations=an), open(f"{OUT}/{n}.json", "w", encoding="utf-8", newline="\n"), indent=1)
    Image.fromarray(WHO[n]("down", False, 0)).save(f"out/people/{n}.png"); return im


def cell(s, i): return s.crop((i % 8 * W, i // 8 * H, i % 8 * W + W, i // 8 * H + H))


if __name__ == "__main__":
    S = [sheet(n) for n in WHO]; bg = (120, 116, 78, 255)
    c = Image.new("RGBA", (W * 6, H * 2), bg)
    for r, s in enumerate(S):
        for j, i in enumerate((4, 0, 8)): c.alpha_composite(cell(s, i), ((j + r % 2 * 3) * W, r // 2 * H))
    c.resize((c.width * 5, c.height * 5), 0).save("out/preview/b2_stand.png")
    c = Image.new("RGBA", (W * 12, H * 4), bg)
    for r, s in enumerate(S):
        for j in range(12): c.alpha_composite(cell(s, 12 + j), (j * W, r * H))
    c.resize((c.width * 3, c.height * 3), 0).save("out/preview/b2_walk.png")
    fr = []
    for f in range(8):
        c = Image.new("RGBA", (W * 6, H * 4), bg)
        for r, s in enumerate(S):
            for j in range(6): c.alpha_composite(cell(s, j * 4 + (f // 2 if j < 3 else f) % 4), (j * W, r * H))
        fr.append(c.resize((c.width * 3, c.height * 3), 0).convert("P", palette=Image.ADAPTIVE, colors=128))
    fr[0].save("out/people/batch2_anim.gif", save_all=True, append_images=fr[1:], duration=130, loop=0)
    for n, s in zip(WHO, S):
        for i in range(24):
            a = np.asarray(cell(s, i))[..., 3]; assert a[79].any() and not a[:, 0].any() and not a[:, 47].any() and set(np.unique(a)) <= {0, 255}, (n, i)
            if i in (0, 4, 8): print(n, i, "height", 80 - np.where(a.any(1))[0][0])
