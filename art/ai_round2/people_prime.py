# -*- coding: utf-8 -*-
"""People, batch 6: Pei Zhao at the height of his power, for the prologue.
hero_prime = Candle Office commissioner in full dress (black futou, dark robe with gold thread, dieyie belt); hero_night = Yishui Tower night gear, masked.
Moves (provisional names): tiaodeng_lian, jianzhu_san, zhuzhao, wudeng, duanjiang, wandeng (the great move), yishui_han and yishui_yiqu (night gear).
Each move: body frames on the actor's wide sheet, effects on their own sheets (gold), cell 224 x 128, foot point (112, 119) = the figure's foot point.
The blade-light of every swing is worked out from the poses themselves (the path of the blade between two frames), so it always sits on the blade."""
import numpy as np
from people_fight import S, D, READY, BACKW, LUNGE, STEP, SPEC, at
from people_moves import M, LOW
from people_px import H2

FW, FH, OX, OY = 224, 128, 88, 40                                                                     # effect cell; 48-grid x + OX, y + OY
GOLD = ("fff8e2", "ffe7a6", "f4c75c", "d6952f", "93601f"); EMBER = ("fff6dc", "ffd98a", "e0a348", "b8562f", "6e2a20"); INKS = ("15151a", "23242a", "34373e", "4a4f56")
FROST = ("ffffff", "e8f0f2", "bcd0d6", "8aa5ad"); SMOKE = ("e6e4da", "b9bdb8", "868b89", "5d605f", "3a3c3c")
STAND = [((26, 64), (26, 70), (26, 75), "flat"), ((22, 64), (22, 70), (21, 75), "flat")]
WIDE = [((20, 64), (14, 70), (10, 75), "flat"), ((28, 64), (34, 69), (36, 75), "flat")]
TOE = [((22, 63), (19, 69), (17, 75), "toe"), ((26, 63), (29, 69), (30, 75), "toe")]
FLAT = [((18, 66), (8, 70), (2, 75), "toe"), ((28, 66), (37, 70), (38, 75), "flat")]          # flat out, the dash
JZ = lambda d: [M[("hero", "skill_jianzhu", d)](f) for f in range(6)]
HD = lambda d: [M[("hero", "skill_hengdao", d)](f) for f in range(8)]


def up(L): return [{**P, "back": 1} if P and not P.get("keep") else P for P in L]


# ---------------------------------------------------------------- poses, side and front; the back view is the front pose with the blade behind the body unless a pose says keep
P = {}
P["tiaodeng_lian", "side"] = [S(3, 1, (0, 1), READY, (3, 4), ((23, 48), (29, 53)), ((29, 46), (31, 50)), (-40, 1)), S(4, 5, (0, 0), LUNGE, (8, 7), ((30, 44), (37, 40)), ((22, 46), (16, 48)), (62, 1)),
                              S(4, 3, (0, 1), READY, (5, 5), ((25, 48), (31, 52)), ((29, 46), (31, 50)), (-52, 1)), S(3, 6, (0, -1), LUNGE, (8, 7), ((31, 40), (37, 33)), ((22, 45), (15, 45)), (76, 1)),
                              S(5, 4, (1, 1), LOW, (7, 5), ((24, 48), (30, 52)), ((29, 47), (32, 51)), (-30, 1)), S(0, 6, (1, -2), TOE, (4, 4), ((30, 37), (34, 29)), ((22, 44), (15, 42)), (86, .88)),
                              S(2, 2, (0, 0), READY, (3, 4), ((20, 47), (27, 50)), ((30, 45), (31, 49)), (-14, 1))]
P["tiaodeng_lian", "down"] = [D(3, 0, sp=3, w=2, A=(((13, 46), (13, 52)), ((34, 45), (31, 49))), W=(-110, .9)), D(2, 0, sp=4, w=3, A=(((13, 40), (15, 32)), ((34, 45), (33, 50))), W=(70, .8)),
                              D(4, 0, sp=3, w=2, A=(((13, 46), (16, 52)), ((34, 45), (31, 49))), W=(-70, .9)), D(1, 0, sp=4, w=3, A=(((14, 38), (18, 30)), ((34, 45), (33, 50))), W=(98, .75)),
                              D(5, 0, sp=5, w=3, A=(((13, 47), (18, 52)), ((34, 45), (31, 49))), W=(-92, .6)), D(-1, 0, sp=2, w=2, A=(((15, 35), (18, 28)), ((35, 43), (39, 40))), W=(96, .78)),
                              D(2, 0, sp=3, w=2, A=(((13, 46), (14, 51)), ((34, 45), (31, 49))), W=(-62, .85))]
j = JZ("side")
P["jianzhu_san", "side"] = [j[0], j[1], j[2], S(6, 6, (1, 0), LUNGE, (9, 8), ((26, 41), (21, 38)), ((29, 44), (33, 46)), (178, .95)),
                            S(8, 9, (1, 2), LOW, (9, 7), ((32, 45), (40, 47)), ((22, 47), (15, 50)), (-4, 1)), S(3, 2, (0, 1), READY, (3, 4), ((27, 45), (36, 46)), ((29, 45), (31, 49)), (204, 1, .3)),
                            S(1, 0, (0, 0), STAND, (1, 1), ((24, 46), (31, 48)), ((27, 45), (29, 50)), (207, 1, 0))]
j = JZ("down")
P["jianzhu_san", "down"] = [j[0], j[1], j[2], D(6, 1, sp=7, w=5, A=(((18, 42), (33, 40)), ((36, 44), (38, 47))), W=(4, .92)),
                            D(8, -2, sp=8, w=5, A=(((13, 46), (6, 49)), ((36, 46), (40, 50))), W=(186, .9)), D(3, 0, sp=3, w=2, A=(((15, 47), (25, 43)), ((34, 45), (32, 49))), W=(-62, 1, .3), hd=(1, 1)),
                            D(1, 0, sp=1, A=(((15, 47), (26, 46)), ((33, 45), (31, 49))), W=(-62, 1, 0))]
P["zhuzhao", "side"] = [S(3, -2, (0, 0), BACKW, (4, 3), ((16, 44), (21, 45)), ((26, 45), (30, 47)), (3, 1)), S(6, -3, (0, 2), LOW, (6, 4), ((15, 46), (19, 47)), ((25, 47), (30, 48)), (2, 1), shut=1),
                        S(6, 9, (1, 0), LUNGE, (10, 9), ((33, 42), (40, 42)), ((22, 45), (14, 45)), (0, 1)), S(5, 8, (1, 0), LUNGE, (10, 9), ((33, 42), (40, 42)), ((22, 45), (14, 45)), (0, 1)),
                        S(3, 3, (0, 1), READY, (5, 5), ((24, 46), (31, 48)), ((29, 45), (31, 49)), (-18, 1)), S(2, 1, (0, 0), READY, (3, 4), ((19, 47), (27, 50)), ((30, 45), (31, 49)), (16, 1))]
P["zhuzhao", "down"] = [D(3, 0, sp=3, w=2, A=(((12, 44), (17, 42)), ((34, 45), (31, 49))), W=(112, .45)), D(6, 0, sp=5, w=3, A=(((12, 45), (18, 44)), ((34, 46), (31, 50))), W=(100, .4), shut=1),
                        D(6, 0, sp=7, w=4, A=(((17, 44), (22, 46)), ((35, 45), (38, 49))), W=(-80, .2), hd=(0, 1)), D(5, 0, sp=7, w=4, A=(((17, 44), (22, 46)), ((35, 45), (38, 49))), W=(-80, .2), hd=(0, 1)),
                        D(3, 0, sp=4, w=3, A=(((13, 46), (14, 51)), ((34, 45), (31, 49))), W=(-80, .8)), D(2, 0, sp=3, w=2, A=(((13, 46), (14, 51)), ((34, 45), (31, 49))), W=(-62, .85))]
P["zhuzhao", "up"] = [D(3, 0, sp=3, w=2, A=(((12, 44), (17, 42)), ((34, 45), (31, 49))), W=(-70, .45)), D(6, 0, sp=5, w=3, A=(((12, 45), (18, 44)), ((34, 46), (31, 50))), W=(-80, .4)),
                      D(6, 0, sp=7, w=4, A=(((17, 42), (22, 40)), ((35, 45), (38, 49))), W=(80, .2), back=1), D(5, 0, sp=7, w=4, A=(((17, 42), (22, 40)), ((35, 45), (38, 49))), W=(80, .2), back=1),
                      D(3, 0, sp=4, w=3, A=(((13, 46), (14, 51)), ((34, 45), (31, 49))), W=(-80, .8), back=1), D(2, 0, sp=3, w=2, A=(((13, 46), (14, 51)), ((34, 45), (31, 49))), W=(118, .85))]
P["wudeng", "side"] = [S(5, 2, (0, 1), LOW, (6, 4), ((23, 46), (28, 49)), ((29, 46), (31, 50)), (196, .95)), S(9, 4, (1, 2), LOW, (7, 5), ((24, 49), (29, 52)), ((29, 48), (31, 52)), (200, .95), shut=1, fade=1),
                       None, S(7, 9, (1, 1), LUNGE, (9, 8), ((33, 43), (41, 46)), ((22, 46), (14, 47)), (-12, 1), fade=2), S(6, 7, (1, 1), LUNGE, (9, 8), ((20, 44), (12, 47)), ((29, 46), (33, 49)), (195, .95)),
                       S(2, 1, (0, 0), READY, (3, 4), ((19, 47), (26, 51)), ((30, 45), (31, 49)), (-40, 1))]
P["wudeng", "down"] = [D(5, 0, sp=4, w=3, A=(((13, 46), (19, 48)), ((34, 45), (31, 49))), W=(-30, .9)), D(9, 0, sp=5, w=4, A=(((13, 47), (20, 50)), ((34, 46), (31, 50))), W=(-25, .9), shut=1, fade=1),
                       None, D(7, -2, sp=7, w=5, A=(((13, 43), (6, 45)), ((36, 45), (40, 49))), W=(186, .92), fade=2), D(6, -1, sp=6, w=4, A=(((11, 41), (7, 37)), ((36, 45), (40, 49))), W=(150, .92)),
                       D(2, 0, sp=3, w=2, A=(((13, 46), (13, 51)), ((34, 45), (31, 49))), W=(-104, .85))]
h = HD("side")
P["duanjiang", "side"] = h[:6] + [S(4, 1, (0, -1), READY, (5, 5), ((21, 36), (25, 26)), ((27, 38), (27, 28)), (96, 1), two=1), S(9, 8, (1, 3), LUNGE, (10, 9), ((30, 46), (36, 52)), ((33, 45), (37, 53)), (-48, 1), two=1),
                                  S(8, 7, (1, 3), LUNGE, (10, 9), ((30, 47), (35, 53)), ((33, 46), (36, 54)), (-58, 1), two=1), h[7]]
h = HD("down")
P["duanjiang", "down"] = h[:6] + [D(3, 0, sp=4, w=3, A=(((15, 36), (21, 28)), ((33, 36), (27, 28))), W=(90, .95), two=1), D(9, 0, sp=8, w=5, A=(((17, 47), (21, 54)), ((31, 47), (27, 54))), W=(-90, .5), hd=(0, 2), two=1),
                                  D(8, 0, sp=8, w=5, A=(((17, 47), (21, 54)), ((31, 47), (27, 54))), W=(-90, .45), hd=(0, 2), two=1), h[7]]
h = HD("up")
P["duanjiang", "up"] = h[:6] + [D(3, 0, sp=4, w=3, A=(((15, 36), (21, 28)), ((33, 36), (27, 28))), W=(90, .95), two=1), D(9, 0, sp=8, w=5, A=(((17, 44), (21, 38)), ((31, 44), (27, 38))), W=(90, .55), hd=(0, 2), two=1, back=1),
                                D(8, 0, sp=8, w=5, A=(((17, 44), (21, 38)), ((31, 44), (27, 38))), W=(90, .5), hd=(0, 2), two=1, back=1), h[7]]
for d in ("down",): pass
P["wandeng", "side"] = [S(0, 0, (0, 0), STAND, (1, 1), ((24, 46), (31, 48)), ((27, 45), (29, 50)), (207, 1, 0), shut=1), S(8, 6, (1, 3), LOW, (6, 5), ((23, 48), (32, 47)), ((29, 47), (33, 50)), (207, 1, 0), shut=1),
                        None, S(6, 6, (1, 1), WIDE, (7, 7), ((30, 46), (38, 52)), ((24, 46), (20, 50)), (-24, 1)), S(2, 2, (0, 0), STAND, (2, 2), ((27, 45), (36, 46)), ((29, 45), (31, 49)), (205, 1, .35)),
                        S(0, 0, (0, 0), STAND, (1, 1), ((24, 46), (31, 48)), ((27, 45), (29, 50)), (207, 1, 0), shut=1)]
P["wandeng", "down"] = [D(0, 0, sp=1, A=(((15, 47), (26, 46)), ((33, 45), (31, 49))), W=(-62, 1, 0), shut=1), D(8, 2, sp=5, w=4, A=(((16, 48), (27, 46)), ((35, 45), (33, 50))), W=(-62, 1, 0), hd=(1, 3), shut=1),
                        None, D(6, -1, sp=6, w=4, A=(((12, 46), (6, 52)), ((36, 45), (40, 49))), W=(-150, .95)), D(2, 0, sp=2, w=1, A=(((15, 47), (25, 43)), ((34, 45), (32, 49))), W=(-62, 1, .35), hd=(1, 1)),
                        D(0, 0, sp=1, A=(((15, 47), (26, 46)), ((33, 45), (31, 49))), W=(-62, 1, 0), shut=1)]
P["wandeng", "up"] = [D(0, 0, sp=1, A=(((15, 47), (34, 45)), ((33, 45), (31, 49))), W=(-68, 1, 0), back=1, keep=1), D(8, 2, sp=5, w=4, A=(((14, 47), (34, 45)), ((35, 45), (32, 50))), W=(-68, 1, 0), hd=(1, 3), back=1, keep=1),
                      None, D(6, -1, sp=6, w=4, A=(((12, 46), (6, 52)), ((36, 45), (40, 49))), W=(-150, .95), keep=1), D(2, 0, sp=2, w=1, A=(((15, 47), (34, 42)), ((34, 45), (32, 49))), W=(-68, 1, .2), back=1, keep=1),
                      D(0, 0, sp=1, A=(((15, 47), (34, 45)), ((33, 45), (31, 49))), W=(-68, 1, 0), back=1, keep=1)]
# night gear: reverse grip, low and close
P["yishui_han", "side"] = [S(5, 2, (0, 2), LOW, (0, 0), ((26, 42), (29, 37)), ((28, 45), (31, 47)), (-75, .9)), S(8, 6, (1, 3), FLAT, (0, 0), ((28, 44), (32, 40)), ((27, 46), (31, 48)), (-100, .9)),
                           S(7, 10, (1, 2), FLAT, (0, 0), ((34, 42), (41, 41)), ((22, 46), (15, 47)), (170, .95)), S(6, 8, (1, 2), LUNGE, (0, 0), ((26, 44), (20, 46)), ((29, 46), (32, 49)), (160, .95)),
                           S(4, 4, (0, 1), READY, (0, 0), ((26, 45), (31, 41)), ((28, 45), (31, 48)), (-80, .9)), S(2, 2, (0, 0), READY, (0, 0), ((23, 46), (28, 44)), ((28, 45), (31, 48)), (-85, .9))]
P["yishui_han", "down"] = [D(5, 0, sp=4, w=0, A=(((14, 42), (18, 37)), ((34, 45), (31, 49))), W=(-60, .8)), D(8, 0, sp=6, A=(((14, 44), (19, 40)), ((34, 46), (31, 50))), W=(-50, .7), hd=(0, 1)),
                           D(7, -2, sp=7, A=(((12, 43), (5, 44)), ((36, 45), (40, 49))), W=(-5, .9)), D(6, 2, sp=6, A=(((18, 44), (30, 44)), ((36, 45), (40, 49))), W=(5, .9)),
                           D(4, 0, sp=4, A=(((14, 44), (17, 39)), ((34, 45), (31, 49))), W=(-70, .8)), D(2, 0, sp=3, A=(((14, 44), (18, 40)), ((34, 45), (31, 49))), W=(-80, .8))]
P["yishui_yiqu", "side"] = [S(6, 3, (0, 2), LOW, (0, 0), ((22, 46), (17, 48)), ((29, 46), (32, 49)), (192, .95)), S(9, 8, (1, 3), FLAT, (0, 0), ((19, 47), (12, 49)), ((29, 47), (33, 50)), (186, .95)),
                            None, S(5, 7, (0, 1), LUNGE, (0, 0), ((33, 43), (41, 45)), ((22, 46), (15, 48)), (-6, 1)), S(3, 3, (0, 0), READY, (0, 0), ((24, 46), (30, 51)), ((29, 45), (31, 49)), (-70, 1)),
                            S(1, 1, (0, 0), STAND, (0, 0), ((22, 46), (24, 52)), ((28, 45), (29, 51)), (-96, .9))]
P["yishui_yiqu", "down"] = [D(6, 0, sp=5, A=(((13, 46), (8, 48)), ((34, 45), (31, 49))), W=(-150, .9)), D(9, 0, sp=7, A=(((12, 47), (6, 50)), ((35, 46), (31, 50))), W=(-160, .9), hd=(0, 2)),
                            None, D(5, 0, sp=6, A=(((14, 44), (13, 38)), ((34, 45), (38, 49))), W=(110, .7)), D(3, 0, sp=3, A=(((13, 46), (16, 52)), ((34, 45), (31, 49))), W=(-70, .9)),
                            D(1, 0, sp=2, A=(((14, 46), (15, 52)), ((34, 45), (31, 49))), W=(-95, .9))]
for k in [k for k in list(P) if k[1] == "down" and (k[0], "up") not in P]: P[k[0], "up"] = up(P[k])

WHO = dict(tiaodeng_lian="hero_prime", jianzhu_san="hero_prime", zhuzhao="hero_prime", wudeng="hero_prime", duanjiang="hero_prime", wandeng="hero_prime", yishui_han="hero_night", yishui_yiqu="hero_night")
# play order at 12 a second (held cells are repeated), contact = positions in the play list where a blow lands
PLAY = dict(tiaodeng_lian=([0, 1, 1, 2, 3, 3, 4, 5, 5, 5, 6, 6], [1, 4, 7]), jianzhu_san=([0, 1, 1, 2, 3, 4, 4, 5, 6, 6, 6], [3, 4, 5]), zhuzhao=([0, 1, 1, 1, 2, 3, 3, 3, 4, 5, 5], [4]),
            wudeng=([0, 1, 2, 2, 3, 4, 4, 5, 5], [4]), duanjiang=([0, 1, 1, 2, 2, 3, 4, 4, 5, 6, 6, 7, 8, 8, 9, 9], [5, 12]), wandeng=([0, 0, 0, 1, 1, 1, 1, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5, 5], [8]),
            yishui_han=([0, 1, 2, 2, 3, 4, 5, 5], [2]), yishui_yiqu=([0, 1, 1, 2, 2, 3, 3, 4, 5, 5], [5]))
NAME = dict(tiaodeng_lian="挑燈・連", jianzhu_san="剪燭・三式", zhuzhao="燭照", wudeng="無燈", duanjiang="橫刀・斷江", wandeng="萬燈俱滅", yishui_han="易水・寒", yishui_yiqu="易水・一去")
for (k, d), L in P.items(): M[(WHO[k], "skill_" + k, d)] = (lambda L: lambda f: L[f])(L)


# ---------------------------------------------------------------- where the blade is, worked out the way the figure is drawn
def blade(n, d, P_):
    """grip (x, y), angle, scale on the 48 grid, or None"""
    if not P_ or not P_["W"]: return None
    from people_fight import mirror
    b = P_["b"] - SPEC[n].get("rise", 0); a, s = P_["W"][0], P_["W"][1]; robe = n == "hero_prime"
    if d == "side":
        e, wr = P_["N"]; hx = round(wr[0] + .6 * np.sign(wr[0] - e[0])); hy = round(wr[1] + b + ((2 if wr[1] >= e[1] else -1) if robe else (2 if wr[1] >= e[1] + 1 else 0)))
        return hx, hy, a, s
    Q = mirror(P_) if d == "up" else P_; i = 1 if d == "up" else 0; e, wr = Q["A"][i]; low = wr[1] >= e[1]
    return round(wr[0] + (i == 0 and abs(wr[0] - e[0]) < 2)), round(wr[1] + b + (3 if low else -1)), Q["W"][0], s


def px(c, x, y, col, s=1):
    for i in range(s):
        for j in range(s):
            u, v = int(round(x)) + OX + i, int(round(y)) + OY + j
            if 0 <= u < c.shape[1] and 0 <= v < c.shape[0]: c[v, u] = (*H2(col), 255)


def smear(c, A, B_, turn=0, life=0, pal=GOLD, inner=.62):
    """the blade's sweep from pose A to pose B_; turn +1 / -1 forces the way round, 0 = the short way; life 1 = what is left a moment later"""
    (x0, y0, a0, s0), (x1, y1, a1, s1) = A, B_; da = (a1 - a0 + 180) % 360 - 180
    if turn and np.sign(da) != turn: da += 360 * turn
    rng = np.random.default_rng(int(abs(a0 * 7 + a1)) + life); N = max(12, int(abs(da) / 2.5))
    for i in range(N + 1):
        t = i / N; x, y, a, s = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, a0 + da * t, s0 + (s1 - s0) * t; R = 27 * s
        r0 = R * (1 - (1 - inner) * (.25 + .75 * t ** 1.5))
        for r in np.arange(r0, R + .6, .5):
            q = (r - r0) / max(1, R - r0); k = 0 if q > .92 else 1 if q > .7 else 2 if q > .45 else 3
            k = min(4, k + (t < .35) + (t < .15)) if life == 0 else min(4, k + 2)
            if life and rng.random() < .55 + .4 * (1 - t): continue
            if life == 0 and t < .25 and rng.random() < .5 - t: continue
            px(c, *at(x, y, a, r), pal[k])


def line(c, x0, x1, y, pal=GOLD, life=0, bow=1.5, seed=3):
    n = int(abs(x1 - x0)); s = np.sign(x1 - x0); rng = np.random.default_rng(seed)
    for i in range(n + 1):
        t = i / n; yy = y + bow * (1 - (2 * t - 1) ** 2); x = x0 + s * i
        if life == 0: px(c, x, yy, pal[0] if .1 < t < .96 else pal[2]); (.25 < t < .9) and px(c, x, yy + 1, pal[1] if .45 < t < .85 else pal[2])
        elif life == 1 and t > .25 and (i // 5) % 3 != 1: px(c, x, yy, pal[2 if t > .6 else 3])
        elif life == 2 and t > .45 and i % 9 < 2: px(c, x, yy + rng.integers(-1, 2), pal[3])


def star(c, x, y, r, pal=GOLD):
    for k in range(-r, r + 1): q = 0 if abs(k) < 2 else 1 if abs(k) < r - 1 else 2; px(c, x + k, y, pal[q]); px(c, x, y + k * .8, pal[q])
    for k in (-1, 1): px(c, x + k, y + k, pal[1]); px(c, x - k, y + k, pal[1])


def wick(c, x, y): px(c, x, y, "ffffff"); px(c, x, y - 1, GOLD[1]); px(c, x - 1, y, GOLD[2]); px(c, x + 1, y, GOLD[2])


def flame(c, x, y, h, pal=EMBER, lean=0):
    """a small candle flame standing on (x, y), h tall"""
    for j in range(h):
        t = j / max(1, h - 1); w = max(0, round((1 - t) * h * .28 + (.6 if t < .6 else 0))); xc = x + lean * t
        for i in range(-w, w + 1): px(c, xc + i, y - j, pal[0] if abs(i) < w * .5 and t < .7 else pal[1] if t < .8 else pal[2])
    px(c, x, y + 1, "34373e")


def puff(c, x, y, r, pal=INKS, seed=0, holes=.0):
    rng = np.random.default_rng(seed)
    for i in range(int(r * r * 3)):
        a, q = rng.uniform(0, 2 * np.pi), np.sqrt(rng.random()) * r; u, v = x + np.cos(a) * q, y + np.sin(a) * q * .7
        if rng.random() < holes: continue
        px(c, u, v, pal[min(len(pal) - 1, int(q / r * (len(pal) - .01)) if q > r * .3 else (1 if rng.random() < .5 else 2))])


def flakes(c, x0, x1, y0, y1, n, seed, t):
    """snow-white specks of frost drifting down"""
    rng = np.random.default_rng(seed)
    for i in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1); px(c, x + 2 * np.sin(t + i), y + 3 * t, FROST[0] if i % 3 else FROST[2])
        if i % 4 == 0: px(c, x + 2 * np.sin(t + i) + 1, y + 3 * t, FROST[1])


# ---------------------------------------------------------------- effect layers
import people_fx as FX
CELL = dict(std=(224, 128, 88, 40), big=(320, 176, 136, 88), tall=(224, 200, 88, 60))


def new(kind="std"):
    global OX, OY; w, h, OX, OY = CELL[kind]; return np.zeros((h, w, 4), np.uint8)


def poses(k, d): return [M[(WHO[k], "skill_" + k, d)](f) for f in range(max(PLAY[k][0]) + 1)]


def blades(k, d): return [blade(WHO[k], d, p) for p in poses(k, d)]


def tip(b): return at(b[0], b[1], b[2], 27 * b[3])


def T(d, turn): return -turn if d == "up" else turn


def fx_tiaodeng_lian(d):
    L = [new() for _ in range(7)]; b = blades("tiaodeng_lian", d)
    for f in (1, 3, 5):
        smear(L[f], b[f - 1], b[f], T(d, 1)); smear(L[f + 1], b[f - 1], b[f], T(d, 1), life=1); wick(L[f], *tip(b[f]))
        if f + 1 < 7: wick(L[f + 1], *tip(b[f]))
    return L


def fx_jianzhu_san(d):
    L = [new() for _ in range(7)]; b = blades("jianzhu_san", d); side = d == "side"
    cuts = [(14, tip(b[2])[0], b[2][1]), (tip(b[2])[0] - 6, tip(b[3])[0], b[3][1]), (tip(b[3])[0], tip(b[4])[0], b[4][1])] if side else \
           [(40, tip(b[2])[0], b[2][1] - 1), (tip(b[2])[0] + 4, tip(b[3])[0], b[3][1]), (tip(b[3])[0], tip(b[4])[0], b[4][1])]
    for i, (x0, x1, y) in enumerate(cuts):
        for f in range(2 + i, 7): line(L[f], x0, x1, y, life=min(2, (f - 2 - i)), seed=i)
    star(L[1], *((32, 54) if side else (29, 55)), 3); star(L[6], *((29, 56) if side else (30, 56)), 2)
    return L


def fx_zhuzhao(d):
    L = [new() for _ in range(6)]; b = blades("zhuzhao", d); x, y = tip(b[2]); bx, by = tip(b[1])
    star(L[1], bx, by, 3)
    if d == "side": line(L[2], x - 30, x, y, bow=0); line(L[3], x - 30, x, y, life=1, bow=0)
    flame(L[2], x + 1, y + 4, 11); star(L[2], x, y, 6)
    flame(L[3], x + 1, y + 6, 17); star(L[3], x, y, 11); ring(L[3], x, y, 9)
    ring(L[4], x, y, 14, life=1); [px(L[4], x + 8 * np.cos(a), y + 8 * np.sin(a) * .8 + 3, EMBER[2]) for a in np.linspace(0, 6, 7)]; flame(L[4], x + 1, y + 3, 6)
    return L


def ring(c, x, y, r, life=0):
    for a in np.linspace(0, 2 * np.pi, int(r * 7)):
        if life and int(a * 9) % 3 == 0: continue
        px(c, x + r * np.cos(a), y + r * np.sin(a) * .75, GOLD[1 + life * 2])


def fx_wudeng(d):
    L = [new() for _ in range(6)]; b = blades("wudeng", d); cx, cy = 24, 56
    puff(L[1], cx, cy, 10, seed=1, holes=.25); puff(L[2], cx, cy - 2, 15, seed=2, holes=.55); puff(L[3], cx, cy - 5, 9, seed=3, holes=.8)
    rng = np.random.default_rng(4)
    for f, n in ((1, 6), (2, 10), (3, 5)): [px(L[f], cx + rng.uniform(-14, 14), cy + rng.uniform(-22, 10), GOLD[rng.integers(0, 3)]) for _ in range(n)]
    a3 = b[3]; pre = (a3[0] - 6, a3[1] - 4, a3[2] + (150 if d != "up" else -150), a3[3]); smear(L[3], pre, a3, T(d, -1)); smear(L[4], pre, a3, T(d, -1), life=1)
    smear(L[4], b[3], b[4], T(d, -1) if d == "side" else T(d, 1)); smear(L[5], b[3], b[4], T(d, -1) if d == "side" else T(d, 1), life=1)
    return L


def gold(a):
    """the wave of people_fx in gold, moved into this cell"""
    m = {H2(w): H2(g) for w, g in zip(FX.WAVE, GOLD)}; o = new(); h, w = a.shape[:2]; q = a.copy()
    for y, x in zip(*np.where(a[..., 3] > 0)): q[y, x, :3] = m.get(tuple(a[y, x, :3]), q[y, x, :3])
    o[16:16 + h, 32:32 + w] = q; return o


def fx_duanjiang(d):
    G = FX.GEO.copy(); FX.GEO.update(side=(26, 52, 70, 18), down=(24, 52, 68, 22))
    try: A = [gold(a) for a in FX.hengdao(d)]; Sp = [gold(a) for a in FX.spray(d)]
    finally: FX.GEO.clear(); FX.GEO.update(G)
    L = [np.maximum(a, s) for a, s in zip(A, Sp)] + [new() for _ in range(2)]; L[6] = np.maximum(L[6], new())
    b = blades("duanjiang", d); x = tip(b[7])[0] if d == "side" else 24
    def split(c, life):
        if d == "side":
            for y in range(4, 80): (life < 2 or y % 6 < 2) and px(c, x, y, GOLD[0 if life == 0 else 2]); life == 0 and px(c, x + 1, y, GOLD[1])
            walls(c, x, 78, life)
        else:
            y0, y1 = (52, 86) if d == "down" else (-30, 40)
            for y in range(y0, y1): (life < 2 or y % 6 < 2) and px(c, x, y, GOLD[0 if life == 0 else 2]); life == 0 and px(c, x + 1, y, GOLD[1])
            walls(c, x, 80 if d == "down" else 38, life)
    split(L[7], 0); split(L[8], 1); split(L[9], 2)
    return L


def walls(c, x, y, life):
    """two sheets of water thrown up either side of the cut, falling back as drops"""
    rng = np.random.default_rng(31)
    for k in (-1, 1):
        for i in range(70):
            t = rng.random(); h = (10 + 18 * t) * (1 - .25 * life); u = x + k * (3 + 14 * t ** .7 + 4 * life); v = y - h * (1 - (rng.random() * .9) ** 2)
            if life == 2: v = min(v + 4 + rng.uniform(0, 6), y + 6)
            if life and rng.random() < .35 * life: continue
            px(c, u + rng.uniform(-1, 1), v, GOLD[min(4, int(rng.random() * 3) + (life > 0) + (v > y - 4))], 2 if (life == 0 and rng.random() < .3) else 1)


def FX_curl(c, x, y, k, r):
    for i in range(40):
        u = i / 39; a = np.radians(90 + k * (-40 + 250 * u)); q = r * (1 - .4 * u); px(c, x + np.cos(a) * q * k * -1, y - np.sin(a) * q * .9, GOLD[0 if u < .5 else 1 if u < .8 else 2], 2 if u < .6 else 1)


def fx_wandeng(d):
    L = [new("big") for _ in range(6)]; rng = np.random.default_rng(21)
    F = [(rng.uniform(-124, 166), rng.uniform(-66, 80), rng.uniform(6, 10)) for _ in range(30)]; F = [(x, y, h) for x, y, h in F if abs(x - 24) > 26 or y < 4 or y > 80]
    for f, frac in ((0, .5), (1, 1.)):
        for i, (x, y, h) in enumerate(F):
            if i < len(F) * frac: lamp(L[f], x, y, round(h * (.7 + .3 * f)))
    star(L[1], 31 if d == "side" else 29, 54 if d == "side" else 55, 3)
    y = 50 if d == "side" else 54
    for x in range(-132, 182): q = abs(x - 24) / 156; px(L[2], x, y, GOLD[0]); px(L[2], x, y + 1, GOLD[1 if q < .7 else 2]); q < .55 and px(L[2], x, y - 1, GOLD[1]); q < .3 and px(L[2], x, y + 2, GOLD[2])
    for x in range(-132, 182, 1):
        if (x // 7) % 4 != 1: px(L[3], x, y, GOLD[2])
    for f, out in ((3, .35), (4, .8), (5, 1.01)):
        for i, (x, yy, h) in enumerate(F):
            if i / len(F) < out:
                for k in range(3 + 3 * (f - 3)): px(L[f], x + round(1.2 * np.sin(k * .8 + i)), yy - k - 2, SMOKE[min(4, 1 + k // 2)])
            else: lamp(L[f], x, yy, round(h * .8))
    return L


def lamp(c, x, y, h):
    """one of the ten thousand lights: a flame with a soft ring of gold dots round it"""
    flame(c, x, y, h)
    for a in np.linspace(0, 2 * np.pi, 10)[:-1]: px(c, x + (h * .55 + 1) * np.cos(a), y - h * .45 + (h * .5) * np.sin(a), GOLD[3])


def fx_yishui_han(d):
    L = [new() for _ in range(6)]; b = blades("yishui_han", d); pal = (FROST[0], GOLD[1], GOLD[2], GOLD[3], GOLD[4])
    puff(L[0], 30 if d == "side" else 24, 30, 2, pal=FROST[1:], seed=5)
    if d == "side":
        for k in range(6): line(L[1], -30 + k * 3, -6, 40 + 5 * k, pal=FROST, life=1, bow=0, seed=k)
    smear(L[2], b[1], b[2], T(d, -1), pal=pal); smear(L[3], b[1], b[2], T(d, -1), pal=pal, life=1)
    for f in (2, 3, 4, 5): flakes(L[f], -10, 70, 20, 60, 18, 7, f - 2)
    return L


def fx_yishui_yiqu(d):
    L = [new("tall") for _ in range(6)]; star(L[1], *tip(blades("yishui_yiqu", d)[1]), 3)
    def streak(c, life):
        if d == "side":
            for x in range(-84, 36):
                t = (x + 84) / 120
                if life == 0 or (x // 6) % 3 != life % 3: px(c, x, 50, GOLD[0 if t > .3 and life == 0 else 2 + (life > 1)]); life == 0 and t > .5 and px(c, x, 51, GOLD[1]); life == 0 and t > .8 and px(c, x, 49, GOLD[2])
        else:
            xs, rng_ = 24, (range(-58, 40) if d == "down" else range(64, 138))
            for y in rng_:
                t = (y + 58) / 98 if d == "down" else (138 - y) / 74
                if life == 0 or (y // 6) % 3 != life % 3: px(c, xs, y, GOLD[0 if t > .3 and life == 0 else 2 + (life > 1)]); life == 0 and px(c, xs + 1, y, GOLD[1])
    streak(L[2], 0); streak(L[3], 0); streak(L[4], 1); streak(L[5], 2)
    for f in (3, 4, 5): flakes(L[f], -60, 40, 20, 60, 10, 9, f - 3)
    return L


FXS = dict(tiaodeng_lian=fx_tiaodeng_lian, jianzhu_san=fx_jianzhu_san, zhuzhao=fx_zhuzhao, wudeng=fx_wudeng, duanjiang=fx_duanjiang, wandeng=fx_wandeng, yishui_han=fx_yishui_han, yishui_yiqu=fx_yishui_yiqu)
KIND = dict(wandeng="big", yishui_yiqu="tall")


# ---------------------------------------------------------------- small status effects
def cell(w, h, ox, oy):
    global OX, OY; OX, OY = ox, oy; return np.zeros((h, w, 4), np.uint8)


def fx_seal():
    """封燈: a little oil lamp over the head; its flame gutters and goes out, a thread of smoke stays. 32 x 48, foot point (16, 47)"""
    L = []
    for f in range(8):
        c = cell(32, 48, 16, 46)
        for x in range(-5, 6): px(c, x, -2, INKS[2] if abs(x) < 5 else INKS[1])                  # the dish
        for x in range(-3, 4): px(c, x, -1, INKS[1]); px(c, x, -3, "6b5a3a" if abs(x) < 3 else INKS[2])
        px(c, 0, 0, INKS[1])
        h, lean, pal = [(12, 0, EMBER), (13, 1, EMBER), (9, -3, EMBER), (6, 3, EMBER), (3, 0, FROST[1:] + ("5f858b",)), (0, 0, None), (0, 0, None), (0, 0, None)][f]
        if h: flame(c, 0, -5, h, pal, lean)
        if f == 5: px(c, 0, -5, EMBER[3]); px(c, 0, -6, EMBER[4])
        if f >= 4:                                                                                  # smoke thread
            for k in range(2 + 4 * (f - 4)):
                if f == 7 and k % 3 == 1: continue
                px(c, round(1.5 * np.sin(k * .6 + f)), -6 - k - (f - 5) * 2, SMOKE[min(4, 1 + k // 4 + (f == 7))])
        L.append(c)
    return L


def fx_fear():
    """fear: shiver lines either side of the shoulders and a drop of sweat. 48 x 48 loop of 4; foot point (24, 47) sits 24 px above the actor's feet.
    The program shakes the actor 1 px left / right every frame and backs him off."""
    L = []
    for f in range(4):
        c = cell(48, 48, 0, 0); s = 1 if f % 2 else 0
        for k, x in ((-1, 7), (1, 40)):
            for j, (dx, y0) in enumerate(((0, 14), (k * 3, 20))):
                for y in range(y0, y0 + 4): px(c, x + dx + k * s + (k if y in (y0, y0 + 3) else 0) * -1, y, "f2f0e6" if j == 0 else "b9bdb8")
        y = 6 + f * 2; x = 33                                                                       # the sweat drop slides down beside the head
        px(c, x, y, "e8f0f2"); px(c, x, y + 1, "bcd0d6"); px(c, x - 1, y + 1, "e8f0f2"); px(c, x + 1, y + 1, "8aa5ad"); px(c, x, y + 2, "8aa5ad")
        L.append(c)
    return L


def smoke(a, seed=0, drop=.22):
    """a 白沙澳 broken move: the same shape in grey smoke, with holes in it (the strength is not there)"""
    o = a.copy(); q = a[..., 3] > 0; rng = np.random.default_rng(seed); lum = a[..., :3].astype(float) @ (.3, .59, .11)
    pal = np.array([H2(c) for c in SMOKE]); k = np.clip(((255 - lum) / 255 * 6).astype(int), 0, 4)
    o[q, :3] = pal[k[q]]; o[q & (rng.random(q.shape) < drop), 3] = 0; return o


def closeup():
    """萬燈俱滅, the cut-in: a band across the screen, his shape in black edged with gold, the lamps behind; the line goes through, the lamps go out. 480 x 180, 6 frames"""
    from people_fight import draw
    def sil(n, d, f, s=2):
        a = draw("hero_prime", d, "skill_wandeng", f); m = np.kron(a[..., 3] > 0, np.ones((s, s), bool)); o = np.zeros((*m.shape, 4), np.uint8); o[m] = (*H2(INKS[0]), 255)
        e = m & ~np.roll(m, 1, 1) | m & ~np.roll(m, 1, 0); o[e] = (*H2(GOLD[2]), 255); return o
    rng = np.random.default_rng(8); F = [(rng.uniform(10, 470), rng.uniform(30, 150), rng.uniform(7, 12)) for _ in range(26)]
    L = []
    for f in range(6):
        c = cell(480, 180, 0, 0); band = [30, 90, 90, 90, 90, 60][f]
        c[90 - band:90 + band] = (*H2("1b1d24"), 255)
        for y in range(90 - band, 90 + band, 3): c[y, ::2] = (*H2("15151a"), 255)
        for x, y, h in F:
            if abs(y - 90) + h > band: continue
            if f < 3: lamp(c, x, y, round(h))
            elif f == 3: flame(c, x, y, max(2, round(h * .3)), EMBER)
            else:
                for k in range(4 + 4 * (f - 4)): px(c, x + round(1.3 * np.sin(k * .7 + x)), y - k - 1, SMOKE[min(4, 2 + k // 3)])
        if f in (1, 2, 3, 4):
            s = sil("hero_prime", "side", (1, 1, 3, 5)[f - 1], 3); top = np.where(s[..., 3].any(1))[0][0]; s = s[top:]; s = s[:min(len(s), 90 + band - 8 - (90 - band))]
            h, w = s.shape[:2]; y0, x0 = 90 - band + 8, 96; m = s[..., 3] > 0; sub = c[y0:y0 + h, x0:x0 + w]; sub[m] = s[m]
        if f in (2, 3):
            y = 112
            for x in range(4, 476): px(c, x, y, GOLD[0] if f == 2 else GOLD[2]); f == 2 and px(c, x, y + 1, GOLD[1]); f == 2 and 60 < x < 420 and px(c, x, y - 1, GOLD[1])
        L.append(c)
    return L
