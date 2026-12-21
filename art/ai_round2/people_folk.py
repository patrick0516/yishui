# -*- coding: utf-8 -*-
"""People, batch 3b: the other villagers of the opening script. folk() = skirted figure built like A-Lan-sao of batch 2, with a height factor and add-ons;
the salt pedlar (and the same man without his load) wears the short jacket of people_fight.py."""
import numpy as np
import people_brush as B
from people_brush import *
import people_fight as PF
from people_fight import SK, REDC, WOOD, SLATE, tie, side_pose, front_pose, dress, S
from people_anim import CREAM, SKIRT, STRAW, SWING, soles, shade
RUST = ("4a2a1a", "7a4526", "a3612f", "c78447"); RUSTD = ("3a2418", "5e3a22", "844e2a", "a3693c"); ASH = ("23242a", "34373e", "4a4f56", "666c70"); PALEG = ("6b6152", "8d816c", "b5ab95", "d6cbb2")
MAIZE = ("8C6C34", "B08F48", "d9ae4c", "efd07c"); BARK = ("3a2418", "553724", "744d32", "8f6846"); CAPE = ("4a3b2a", "836b4b", "a0855e", "c8ae80")
SK.update(zhou_sao=("96603F", "C98A62", "E6B286", "E6B286"), old_wang=("804E32", "B5774C", "D9A67C", "D9A67C"), he_siniang=("A0684E", "D99577", "ECC49C", "ECC49C"), a_you=("96603F", "C98A62", "E6B286", "E6B286"), stranger=SK["peddler"])
BABY = dict(k=INK, U="8ea3ac", u="566a76", d="3e4f5d", h="ECC49C", s="D99577", p="D98F6A")


def baby(c, x, y, d):
    if d == "side": art(c, x, y, "..kkkkk..\n.kUUuuuk.\nkUUuuuudk\nkUuukkkkk\nkUukhhhhk\nkuukhkhhk\n.kdkphhk.\n..kkkkkk.", BABY)
    elif d == "up": art(c, x, y, "...kkkkk...\n..kUUuuuk..\n.kUUuuuudk.\n.kUuuuuudk.\n.kuuuuuddk.\n..kuuuddk..\n...kkkkk...", BABY)
    else: art(c, x, y, "..kkkkk.\n.kUUuuuk\nkUukkkuk\nkukhhhkk\nkukkhkhk\nkdkphhpk\n.kkkkkk.", BABY)


def swaddle(c, x, y, w, h):
    """checked cloth that ties the child on"""
    form(c, [(y, x + 2, x + w - 2), (y + 2, x, x + w), (y + h - 3, x, x + w), (y + h, x + 2, x + w - 2)], ("7c2e25", "a04534", "bf674c", "d98a66"), [(y + 1, .35, y + h, .3, -1), (y + 1, .7, y + h, .72, -1)])
    dot(c, "ded3b7", *[(x + 2 + i, y + 2 + j) for i in range(0, w - 2, 3) for j in range(0, h - 2, 3)])


def shells(c, x, y): dot(c, "3a2418", (x, y - 1), (x - 1, y), (x + 2, y)); dot(c, "f2ead2", (x - 2, y + 1), (x, y + 3), (x + 2, y + 2)); dot(c, "c7ba9d", (x - 1, y + 2), (x + 1, y + 3), (x + 3, y + 1)); dot(c, INK, (x - 3, y + 1), (x - 2, y + 3), (x, y + 4), (x + 1, y + 4), (x + 3, y + 3), (x + 4, y + 1))


def keys(c, x, y): art(c, x, y, "..k....\n.kyk...\nkykyk..\nkkykkkk\nkskskBk\nkskkBAk\nkkskBBk\n.kkkkk.", dict(k=INK, y="c77f2c", s="b9bdb8", A="a0855e", B="744d32"))


def shuttle(c, x, y): art(c, x - 2, y - 6, "k.k.k\nkRkWk\n.RWR.\n.kRk.\n.kYk.\n.kkk.", dict(k=INK, R="a04534", W="f2ead2", Y="e0a348"))


F = dict(
    zhou_sao=dict(top=RUST, skirt=RUSTD, sash=SLATE, k=1., head=16, cuff=1, feet=SKIRT, arms=("hang", "back")),
    he_siniang=dict(top=REDC, skirt=ASH, sash=("3a2418", "553724", "744d32", "a0855e"), k=1., head=13, long=1, feet=ASH, arms=("chest", "hip")),
    old_wang=dict(top=PALEG, skirt=PALEG, sash=("4a3b2a", "66523a", "836b4b", "a0855e"), k=.86, head=25, long=1, feet=STRAW, arms=("beads", "hang"), stoop=3, cape=1),
    a_you=dict(top=MAIZE, skirt=BARK, sash=REDC, k=.66, head=34, long=1, feet=STRAW, arms=("toss", "hang"), sx=.84, short=1))


def folk(n, d, walk, f):
    q = F[n]; K = q["k"]; sx = q.get("sx", 1); B.frame(48, 80, 0, sx); c = new(); sk = SK[n]; s = SWING[f] if walk else 0; b = (0, -1, 0, -1)[f] if walk else (0, 0, 1, 1)[f]; k = SWING[f - 1] if walk else 0; a = abs(s)
    T, SR, hem = q["top"], q["skirt"], 75; Y = lambda y: 79 - (79 - y) * K; st = q.get("stoop", 0); X = lambda y: round(B.sq(24 + y) - 24) if sx != 1 else y; U = lambda y: round(Y(y)); aw = 4 if q.get("long") else 3
    KY = lambda L, tilt=0: [(U(y), l + tilt * max(0, 60 - y) / 24, r + tilt * max(0, 60 - y) / 24) for y, l, r in L]; low = 66 if q.get("short") else 75

    def folds(*L): return [(U(y0), t0, U(y1), t1, v) for y0, t0, y1, t1, v in L]

    def arm(p, far, side=False):
        r = T if not far else dark(T) if side else shade(T); m = sk if not far else dark(sk); p = [(x, Y(y) + b) for x, y in p]
        if q.get("long"): limb(c, p, (5, 5, aw), r); seg(c, round(B.sq(p[2][0])) - 2, round(p[2][1]), round(B.sq(p[2][0])) + 1, round(p[2][1]), r[1])
        else: limb(c, p, (5, 4, 4), m); h = ((p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2 + 1); limb(c, (p[0], h), (5, 7), r); seg(c, round(h[0]) - 3, round(h[1]) + 1, round(h[0]) + 2, round(h[1]) + 1, r[0])
        hand(c, round(B.sq(p[2][0])) + (not far), round(p[2][1]) + 2, m if not (far and not side) else sk); return round(B.sq(p[2][0])), round(p[2][1]) + 2

    if d == "side":
        t = st; ft = ([(10, 78, "toe"), (28, 79, "flat")] if s else [(15, 77, "toe"), (20, 79, "flat")] if walk else [(23, 79, "flat"), (19, 79, "flat")])[::-1 if s < 0 else 1]
        for i, (x, y, kd) in enumerate(ft):
            x = round(B.sq(x + 3)) - 3; r = q["feet"] if i else dark(q["feet"])
            if low < 75: limb(c, ((23, U(62)), (x + 3, y - 3)), (6, 4), SR if i else dark(SR))
            foot(c, x, y, r, kd)
        w = 4 * a; hx = 28 + 6 * s
        arm(((25 + t, 38), (25 + t + 3 * s, 46), (27 + t + 5 * s, 51 - a)), True, True)
        if n == "zhou_sao": swaddle(c, 10, 41 + b, 10, 13); baby(c, 8, 33 + b, "side")
        form(c, KY([(47, 18, 29), (54, 17, 30), (64, 16 - w // 2, 31 + w // 2)]) + [(U(low), 15 - w, 32 + w)], SR, folds((48, .15, low, .12, -1), (50, .3, low, .27 + .06 * k, -1), (50, .36, low, .34 + .06 * k, 1), (52, .52, low, .52 + .06 * k, -1), (54, .58, low, .6 + .06 * k, 1), (50, .74, low, .76, -1)), 0, 1)
        if n == "old_wang": art(c, 25, 66, "CDDC\nDAAB\nCBBC", dict(A="8d816c", B="6b6152", C="4f473c", D="b5ab95"))
        form(c, KY([(34, 20, 26), (36, 18, 28), (41, 17, 29), (46, 18, 29)], t), T, folds((38, .6, 45, .5, -1), (39, .85, 45, .7, -1)), b)
        tie(c, round(B.sq(18)) + t // 2, round(B.sq(29)) + t // 2, U(45) + b, q["sash"]); dot(c, "ded3b7", *[(round(B.sq(26 + i)) + t, U(35) + i + b) for i in range(3)])
        if n == "zhou_sao": seg(c, 20, 37 + b, 28, 43 + b, "a04534"); seg(c, 20, 38 + b, 28, 44 + b, "7c2e25")
        if n == "he_siniang": keys(c, 24, 48 + b)
        A = ((22 + t, 38), (22 + t - 3 * s, 46), (23 + t - 6 * s, 52 - a)); mode = q["arms"][0]
        if not walk and mode == "toss": A = ((22, 40), (22, 47), (29, 45))
        if not walk and mode == "chest": A = ((22, 38), (21, 46), (28, 45))
        if mode == "beads": A = ((22 + t, 40), (23 + t - 2 * s, 47), (29 + t - 4 * s, 48))
        x, y = arm(A, False)
        if q.get("cape"): cape(c, d, b, U, t)
        if mode == "beads": shells(c, x + 1, y + 2)
        if mode == "toss": shuttle(c, x + 1, y - 3 - (0 if walk else (0, 7, 10, 5)[f]))
        head(c, n, d, round(B.sq(24)) + round(t * 1.4), q["head"] + b); B.frame(); return c
    up = d == "up"; m = -1 if up else 1; fl, fr = soles(walk, f, s, 2)
    for x, y in ((17, fl), (26, fr)):
        far = y < 79; x = round(B.sq(x + 3)) - 3
        if low < 75: limb(c, ((x + 3, U(62)), (x + 3, y - 3)), (6, 5), dark(SR) if far else SR)
        foot(c, x, y, dark(q["feet"]) if far else q["feet"], "down")
    form(c, KY([(45, 18, 30), (50, 17, 31), (62, 15, 33)]) + [(U(low), 14 + min(0, k), 34 + max(0, k))], SR,
         folds((48, .1, low, .1, -1), (48, .24, low, .22 + .04 * k, -1), (49, .29, low, .28 + .04 * k, 1), (48, .45, low, .44 + .04 * k, -1), (50, .5, low, .5 + .04 * k, 1), (48, .68, low, .68 + .04 * k, -1), (52, .74, low, .75 + .04 * k, 1), (50, .88, low, .9, -1)), 0, 1)
    if n == "old_wang": art(c, 27, 64, "CDDC\nDAAB\nCBBC", dict(A="8d816c", B="6b6152", C="4f473c", D="b5ab95")); art(c, 18, 70, "CDC\nDAB\nCBC", dict(A="566a76", B="3e4f5d", C="4f473c", D="748992"))
    form(c, KY([(34, 21, 27), (36, 19, 29), (40, 18, 30), (45, 19, 29)]), T, folds((38, .3, 44, .38, -1), (39, .75, 44, .62, -1)), b)
    tie(c, round(B.sq(18)), round(B.sq(30)), U(44) + b, q["sash"])
    if up: seg(c, 24, U(38) + b, 24, U(43) + b, T[1])
    else:
        art(c, 20, U(34) + b, "chhssSe.\nchhsSeb.\n.chhebb.\n.cbebb..\n..ebb...\n.ebb...."[:None if K > .8 else 35], dict(h=sk[2], s=sk[1], S=sk[0], e="ded3b7", b=T[1], c=T[3]))
        x, y = 23, U(46) + b; seg(c, x, y, x - 1, y + round(8 * K), q["sash"][2]); seg(c, x + 2, y, x + 3, y + round(6 * K), q["sash"][1])
        if n == "he_siniang": keys(c, 26, 46 + b)
    if n == "zhou_sao":
        if up: seg(c, 18, 38 + b, 30, 49 + b, "7c2e25"); seg(c, 30, 38 + b, 18, 49 + b, "7c2e25"); swaddle(c, 17, 41 + b, 14, 13)
        else:
            for i in (0, 1): seg(c, 19, 37 + b + i, 28, 44 + b + i, ("bf674c", "7c2e25")[i]); seg(c, 29, 37 + b + i, 20, 44 + b + i, ("a04534", "7c2e25")[i])
            baby(c, 28, 31 + b, "down")
    for side, o in ((0, 1), (1, -1)):
        z = s * o * m; x = 16 if side == 0 else 32; far = side == 1; mode = q["arms"][side if not up else 1 - side]; A = ((x + 2 * o, 38), (x - o, 46), (x + 2 * o * (z < 0), 52 - 2 * (z < 0)))
        if not walk and mode == "hip": A = ((x + 2 * o, 38), (x - 3 * o, 45), (x + o, 49))
        if mode == "back": A = ((x + 2 * o, 38), (x - 3 * o, 45), (x + 1 * o, 50)) if not up else ((x + 2 * o, 38), (x - o, 48), (x + 2 * o, 53))
        if not walk and mode == "chest" and not up: A = ((x + 2 * o, 38), (x - o, 46), (x + 5 * o, 46))
        if mode == "beads": A = ((x + 2 * o, 40), (x - 2 * o, 46), (x + (3 if not up else 0) * o, 49))
        if mode == "toss" and not up: A = ((x + 2 * o, 40), (x - 2 * o, 48), (x + 3 * o, 47))
        x, y = arm(A, far)
        if mode == "beads" and not up: shells(c, x, y + 2)
        if mode == "toss" and not up: shuttle(c, x, y - 3 - (0 if walk else (0, 7, 10, 5)[f]))
    if q.get("cape"): cape(c, d, b, U, 0)
    if n == "zhou_sao" and up: head(c, n, d, 24, q["head"] + b); baby(c, 19, 35 + b, "up")
    else: head(c, n, d, 24, q["head"] + b)
    B.frame(); return c


def cape(c, d, b, U, t):
    """short straw rain cape, mended many times: layered straw, ragged edge"""
    L = [(U(36), 19, 27), (U(38), 15, 31), (U(42), 13, 34), (U(46), 11, 36)] if d != "side" else [(U(36), 17 + t, 25 + t), (U(38), 14 + t, 27 + t), (U(42), 13 + t, 28 + t), (U(47), 11 + t // 2, 28 + t // 2)]
    form(c, L, CAPE, [(U(37), v, L[-1][0], v * 1.02, -1 if i % 2 else 1) for i, v in enumerate(np.arange(.06, 1, .085))], b); y = L[-1][0] + b
    for i, x in enumerate(range(L[-1][1], L[-1][2] + 1)):
        if i % 3: dot(c, CAPE[1 + i % 2], (x, y + 1))
        dot(c, INK, (x, y + (2 if i % 3 else 1)))
    for i, x in enumerate(range(L[2][1] + 1, L[2][2], 2)): dot(c, CAPE[0], (x, U(42) + b + i % 2))
    art(c, L[1][2] - 5, U(41) + b, "ADA\nDBC\nACA", dict(A="4f473c", B="8d816c", C="6b6152", D="b5ab95"))
    if d == "down": art(c, 21, U(37) + b, "k...k\n.kRk.\n..R..\n.R.r.", dict(k=INK, R="a04534", r="7c2e25"))


# ---------------------------------------------------------------- the salt pedlar: carrying pole and two baskets of salt; the same man without them behind the net shed
def basket(c, x, y):
    art(c, x, y, "...kkkkkk...\n.kkWWWWwwkk.\nkWWWWwWwwwwk\nkkkkkkkkkkkk\nkTtTtTttcckk\nkkTckTckcTck\nkTtTttTtcckk\nkkckTckTcckk\n.kTttTttcck.\n.kkTckTccck.\n..kkkkkkkk..", dict(k=INK, W="f2ead2", w="c7ba9d", T="d4bd92", t="bba075", c="836b4b"))


def rope(c, x0, y0, x1, y1): seg(c, x0, y0, x1, y1, "66523a")


def pack(d, sway):
    def over(c, b):
        y = 55 + b
        if d == "side":
            for x in (2 + sway, 34 + sway): rope(c, x + 6 - sway, 38 + b, x + 1, y + 2); rope(c, x + 6 - sway, 38 + b, x + 10, y + 2); basket(c, x, y)
            PF.bar(c, [(5, 38 + b), (14, 37 + b), (32, 37 + b), (43, 38 + b)], .5, WOOD); hand(c, 32, 38 + b, SK["peddler"])
        else:
            x = 6 if d == "down" else 30; rope(c, x + 6, 39 + b, x + 1, y + 1); rope(c, x + 6, 39 + b, x + 10, y + 1); basket(c, x, y - (d == "up")); PF.bar(c, [(x + 6, 40 + b), (x + 6 + (2 if d == "down" else -2), 35 + b)], .8, WOOD); hand(c, x + 7 + (3 if d == "down" else -3), 41 + b, SK["peddler"])
    return over


PF.SPEC["stranger"] = PF.SPEC["peddler"]
from people_heads import HEAD
for k_ in [k for k in HEAD if k[0] == "peddler"]: HEAD["stranger", k_[1]] = HEAD[k_]


def salt(n, d, walk, f):
    B.frame(); c = new(); a = "walk" if walk else "idle"; P = side_pose(a, f, None) if d == "side" else front_pose(a, f, None, d == "up")
    if n == "peddler":
        P["over"] = pack(d, (1, 0, -1, 0)[f] if walk else 0)
        if d == "side": P["N"] = ((24, 45), (31, 39))
        else: P["A"] = (((12, 44), (15, 40)), P["A"][1])
    dress(c, n, d, P); B.frame(); return c


def squat(f):
    """behind the net shed: on his heels over a slip of paper"""
    B.frame(); c = new(); y = f; P = S(15 + y, 3, (1, 0), [((23, 72), (34, 66), (29, 75), "flat"), ((20, 72), (32, 68), (26, 75), "flat")], N=((26, 47), (33, 48 - y)), F=((29, 45), (35, 47 - y)))
    dress(c, "stranger", "side", P); art(c, 34, 57, "kkkkk\nkWwWk\nkWWwk\nkkkkk", dict(k=INK, W="ded3b7", w="8d816c")); B.frame(); return c


FOLK = ("zhou_sao", "old_wang", "he_siniang", "a_you", "peddler", "stranger")


def person(n, d, walk, f): return (folk if n in F else salt)(n, d, walk, f)


if __name__ == "__main__":
    from PIL import Image
    im = Image.new("RGBA", (48 * 16, 80 * 6), (120, 116, 78, 255))
    for r, n in enumerate(FOLK):
        for j, d in enumerate(("down", "side", "up")):
            im.alpha_composite(Image.fromarray(person(n, d, False, 0)), (j * 48, r * 80))
            for f in range(4): im.alpha_composite(Image.fromarray(person(n, d, True, f)), ((3 + j * 4 + f) * 48, r * 80))
        if n == "stranger": im.alpha_composite(Image.fromarray(squat(0)), (15 * 48, r * 80))
    im.crop((0, 0, 768, 240)).resize((2304, 720), 0).save("out/tmp/folk1.png"); im.crop((0, 240, 768, 480)).resize((2304, 720), 0).save("out/tmp/folk2.png")
