# -*- coding: utf-8 -*-
"""People, batch 3a: one skeleton, many costumes. A pose is a set of joints on the 48-wide grid of batch 2 (feet centred on column 24, soles on row 79);
robe_*() dresses it in a round-collar robe (Pei Zhao, Shen Duo), short_*() in a short jacket and trousers (raiders, the salt pedlar)."""
import numpy as np
import people_brush as B
from people_brush import *
import people_heads2                                                                                # registers the new heads
from people_anim import TEAL, CREAM, BOOT, INDIGO, HEMP, BROWN, SASH, STRAW, SK, belt, mend, sabre, shade
NIGHT = ("15151a", "23242a", "34373e", "4a4f56"); STEEL = ("4a4f56", "868b89", "b9bdb8", "e6e4da"); WOOD = ("4a3b2a", "66523a", "836b4b", "a0855e")
SLATE = ("2b3845", "3e4f5d", "566a76", "748992"); DUSK = ("23160f", "3a2418", "4a3b2a", "66523a"); CLAY = ("5a4322", "7d6030", "a58344", "c4a35c"); REDC = ("5c211b", "7c2e25", "a04534", "bf674c")
SK.update(pirate_blade=("804E32", "B5774C", "D99C6C", "D99C6C"), pirate_fork=("744A30", "A66E4A", "C98F66", "C98F66"), xiaoqi=("A0684E", "D99577", "ECC49C", "ECC49C"), peddler=("744A30", "A66E4A", "C98F66", "C98F66"))


# ---------------------------------------------------------------- weapons: a grip point, a direction (degrees, 0 = right, 90 = up), a scale
def bar(c, pts, half, ramp):
    """steel or wood along points; half = half width; lit on the upper side"""
    m = np.zeros((B.H, B.W), bool); ix = np.zeros((B.H, B.W), int); P_ = [(x + B.OX, y) for x, y in pts]
    for j, ((x0, y0), (x1, y1)) in enumerate(zip(P_, P_[1:])):
        L = max(1e-6, np.hypot(x1 - x0, y1 - y0)); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        if ny > 0 or (ny == 0 and nx > 0): nx, ny = -nx, -ny                                          # normal towards the light
        for t in np.linspace(0, 1, int(L * 3) + 2):
            hw = half if not callable(half) else half((j + t) / (len(P_) - 1))
            for q in np.arange(-hw, hw + .01, .5):
                x, y = round(x0 + (x1 - x0) * t + nx * q), round(y0 + (y1 - y0) * t + ny * q)
                if 0 <= x < B.W and 0 <= y < B.H: m[y, x] = True; ix[y, x] = max(ix[y, x], 3 if q > 0 else 2 if q > -.4 else 1)
    put(c, ix, m, ramp)


def at(x, y, a, r): return x + np.cos(np.radians(a)) * r, y - np.sin(np.radians(a)) * r


def weapon(c, kind, x, y, a, s=1.):
    """s < 1: seen end on"""
    if kind == "sabre":                                                                             # straight ring-pommel sabre
        bar(c, [at(x, y, a, -5 * s), at(x, y, a, 3 * s)], .5, WOOD); rx, ry = at(x, y, a, -7 * s); rx, ry = round(rx), round(ry)
        dot(c, INK, *[(rx + i, ry + j) for i in range(-2, 3) for j in range(-2, 3) if abs(i) + abs(j) < 4]); dot(c, "c77f2c", (rx - 1, ry), (rx + 1, ry), (rx, ry + 1)); dot(c, "e0a348", (rx, ry - 1))
        bar(c, [at(x, y, a, 5 * s), at(x, y, a, 27 * s)], .5, STEEL); gx, gy = at(x, y, a, 4 * s); bar(c, [at(gx, gy, a + 90, 2), at(gx, gy, a - 90, 2)], .3, SASH)
    elif kind == "dao":                                                                             # sea raider's curved broad blade
        bar(c, [at(x, y, a, -4 * s), at(x, y, a, 3 * s)], .5, REDC); p = [at(*at(x, y, a, r * s), a + 90, -5 * ((r - 4) / 21) ** 2) for r in range(4, 26, 3)]
        bar(c, p, lambda t: .5 + 1.0 * min(1, t / .45) - (0 if t < .72 else (t - .72) * 5.2), STEEL); gx, gy = at(x, y, a, 4 * s); bar(c, [at(gx, gy, a + 90, 2), at(gx, gy, a - 90, 2)], .3, SASH)
    elif kind == "fork":                                                                            # fish spear: long pole, three prongs
        bar(c, [at(x, y, a, -26 * s), at(x, y, a, 27 * s)], .5, WOOD); hx, hy = at(x, y, a, 28 * s); z = min(1, .3 + .75 * s)
        for o in (-3, 3): bar(c, [(hx, hy), at(*at(hx, hy, a, 3 * z), a + 90, o), at(*at(hx, hy, a, 10 * z), a + 90, o)], .2, STEEL)
        bar(c, [(hx, hy), at(hx, hy, a, 12 * z)], .2, STEEL); bar(c, [at(x, y, a, 24 * s), at(x, y, a, 27 * s)], .8, REDC)


# ---------------------------------------------------------------- poses
STAND = [((26, 64), (26, 70), (26, 75), "flat"), ((22, 64), (22, 70), (21, 75), "flat")]
READY = [((21, 63), (16, 69), (13, 75), "flat"), ((27, 63), (31, 69), (31, 75), "flat")]            # near (right) leg in front
BACKW = [((21, 63), (15, 69), (13, 75), "flat"), ((25, 63), (28, 69), (27, 75), "flat")]
LUNGE = [((20, 63), (13, 70), (7, 74), "toe"), ((28, 63), (36, 68), (37, 75), "flat")]
STEP = [[((20, 64), (16, 70), (12, 74), "toe"), ((26, 64), (29, 70), (31, 75), "flat")], [((25, 64), (26, 70), (19, 73), "toe"), ((23, 64), (23, 70), (23, 75), "flat")],
        [((26, 64), (29, 70), (31, 75), "flat"), ((20, 64), (16, 70), (12, 74), "toe")], [((23, 64), (23, 70), (23, 75), "flat"), ((25, 64), (26, 70), (19, 73), "toe")]]


def S(b=0, tx=0, hd=(0, 0), L=None, w=(0, 0), N=((21, 45), (22, 51)), F=((26, 45), (27, 51)), W=None, H=None, k=0, **o):
    """side. b body drop, tx shoulders forward, L legs far / near (hip, knee, ankle, foot), w hem spread, N / F near / far arm (elbow, wrist), W weapon (angle, scale)"""
    return dict(b=b, tx=tx, hd=hd, L=L or STAND, w=w, N=N, F=F, W=W, H=H, k=k, **o)


def side_pose(a, f, kind):
    pole = kind == "fork"; s = (1, 0, -1, 0)[f % 4]; bb = (0, 0, 1, 1)[f % 4]
    if a == "idle":
        if pole: return S(bb, N=((25, 46), (31, 48)), W=(90, 1), gx=33, gy=52 - bb)
        if kind is None: return S(bb)
        return S(bb, 1, L=READY, w=(2, 3), N=((19, 46), (24, 51)), F=((29, 45), (31, 49)), W=(-14 if kind == "sabre" else -44, .95), k=f > 1)
    if a == "walk":
        b = (0, -1, 0, -1)[f]; w = 5 * abs(s); q = dict(b=b, L=STEP[f], w=(w, w), k=(0, 1, 0, -1)[f], F=((26 - 2 * s, 45), (27 - 6 * s, 51)))
        if pole: return S(N=((25, 46), (31 + s, 47)), W=(84 - 3 * s, 1), gx=33 + s, gy=49, **q)
        if kind is None: return S(N=((21 + 2 * s, 45), (22 + 6 * s, 51 - abs(s))), **q)
        return S(N=((20 + s, 46), (22 + 3 * s, 52)), W=(-52 + 4 * s, .95), **q)
    if a in ("carry_idle", "carry_walk"):
        q = side_pose("idle" if a == "carry_idle" else "walk", f if a == "carry_walk" else 2 * f, None); q.update(N=((15, 48), (11, 41)), tx=1, load=clams, F=((27, 45), (28, 51)) if a == "carry_idle" else q["F"]); q["b"] += 1; return q
    if a == "ready": return S(1 + f, 1, L=READY, w=(3, 4), N=((19, 47), (27, 50)), F=((30, 45), (31, 49)), W=(24, 1))
    if a == "attack" and pole:
        return [S(2, -3, (0, 0), BACKW, (4, 2), ((13, 45), (14, 48)), ((25, 45), (29, 46)), (6, 1)), S(2, 2, (0, 0), READY, (4, 4), ((16, 47), (22, 48)), ((32, 44), (36, 46)), (4, 1)),
                S(4, 6, (1, 1), LUNGE, (9, 8), ((21, 46), (28, 45)), ((34, 43), (41, 43)), (3, 1)), S(2, 2, (0, 0), READY, (4, 4), ((15, 47), (21, 50)), ((31, 45), (34, 49)), (8, 1))][f]
    if a == "attack":
        return [S(2, -3, (0, 0), BACKW, (4, 2), ((13, 36), (13, 28)), ((29, 44), (34, 44)), (132, 1)), S(1, 2, (0, 0), READY, (4, 4), ((22, 33), (31, 28)), ((25, 46), (22, 50)), (62, 1)),
                S(4, 6, (1, 1), LUNGE, (9, 8), ((33, 41), (42, 44)), ((22, 46), (15, 48)), (-24, 1)), S(3, 4, (0, 1), READY, (6, 5), ((27, 47), (31, 53)), ((25, 46), (21, 50)), (-68, 1))][f]
    if a == "hit":
        return [S(1, -6, (-2, 1), BACKW, (2, 4), ((13, 46), (18, 52)), ((27, 42), (31, 38)), (20, 1) if not pole else (62, 1), shut=1),
                S(3, -2, (1, 2), BACKW, (3, 3), ((15, 46), (22, 49)), ((27, 47), (25, 51)), (-34, 1) if not pole else (70, 1), shut=1)][f]
    if a == "down":
        if f == 0: return S(3, -8, (-3, 2), [((21, 63), (17, 69), (10, 75), "flat"), ((26, 63), (32, 67), (34, 74), "heel")], (3, 6), ((11, 41), (6, 37)), ((25, 41), (31, 37)), (150, 1) if not pole else (120, 1), shut=1)
        return S(15, -12, (-3, 1), [((24, 72), (34, 64), (39, 75), "flat"), ((22, 73), (32, 67), (42, 75), "heel")], (0, 0), ((5, 47), (2, 57)), ((24, 47), (29, 50)), None, shut=1, sit=1)
    if a == "kneel":                                                                                 # one knee down, a fist on the ground, the other hand on the raised knee
        return S(11 + f, 4 + f, (1, 1 + f), [((26, 68), (35, 65), (36, 75), "flat"), ((22, 68), (21, 76), (11, 77), "toe")], (0, 0), ((22, 48), (25, 63 - f)), ((31, 46), (35, 50 - f)), None,
                 H=[(64, 15, 31), (70, 13, 30), (74, 11, 28), (78, 8, 26)], shut=1, up=1)


def clams(c, x, y):
    """Granny Wang's basket of clams, 15 x 13"""
    art(c, x, y, "...kkkkkkkkk...\n.kkAaBAbAaBkk..\nkAaBbAaBbAaBbk.\nkaBAaBbAaBAabk.\nkkkkkkkkkkkkkkk\nkTtTttTttTtcckk\nkkTckTckTckcckk\n.kTtTttTttcTck.\n.kckTckTckcckk.\n.kTtTttTtcTcck.\n..kckTckTcckk..\n..kttTttcTcck..\n...kkkkkkkkk...",
        dict(k=INK, A="ded3b7", a="ab9d84", B="868b89", b="6b6152", T="d4bd92", t="bba075", c="836b4b"))


def lean(P, y): return P["tx"] * min(1.15, max(0, (60 - y) / 22))                                    # shoulders lean, hips stay


def shoe(c, x, y, r, kd):
    if kd == "low": foot(c, round(x) - 3, 83, r, "flat")                                             # lying figures: soles four rows lower
    elif kd == "heel": art(c, round(x) - 1, round(y) - 3, "..kkk\n.kABk\nkABBk\nkBBCk\nkBCk.\n.kkk.", dict(k=INK, A=r[3], B=r[2], C=r[1]))
    else: foot(c, round(x) - 3, 79 if kd == "flat" else round(y) + 4, r, kd)


SPEC = dict(
    hero=dict(top=TEAL, leg=CREAM, boot=BOOT, belt="sash", cuff=8, kind="sabre", lapel="ded3b7"),
    xiaoqi=dict(top=NIGHT, leg=NIGHT, boot=("0f0f13", "15151a", "23242a", "34373e"), belt="plaque", cuff=6, kind="sabre", lapel="a04534"),
    pirate_blade=dict(top=SLATE, leg=DUSK, bare=1, sleeve=0, open=1, kind="dao", sash=REDC),
    pirate_fork=dict(top=CLAY, leg=DUSK, bare=1, sleeve=0, kind="fork", big=1, sash=("4a3b2a", "66523a", "8d816c", "ab9d84")),
    peddler=dict(top=HEMP, leg=BROWN, bare=0, sleeve=1, kind=None, sash=("23160f", "3a2418", "553724", "744d32")))


def girdle(c, x0, x1, y, kx, lag, d, sp):
    if sp["belt"] == "sash": belt(c, x0, x1, y, kx, lag, d); return
    seg(c, x0, y - 1, x1, y - 1, INK); seg(c, x0, y, x1, y, "553724"); seg(c, x0, y + 1, x1, y + 1, "3a2418"); seg(c, x0, y + 2, x1, y + 2, INK); dot(c, "c77f2c", *[(x, y) for x in range(x0 + 2, x1, 3)]); dot(c, "98591c", *[(x, y + 1) for x in range(x0 + 2, x1, 3)])
    if d != "up": art(c, kx - 1, y + 2, "..k...\n.kOk..\nkOYOk.\nkyWok.\nkOYOk.\n.kkk..", dict(k=INK, O="98591c", o="744d32", Y="c77f2c", y="e0a348", W="f2ead2"))      # the small copper lamp of the Candle Office


def flame(c, x, y): art(c, x - 3, y, "...r...\n..rR...\n..rRr..\n.rRlRr.\n.rRlRr.\n..rRr..\nr..d..r\n.dddd..", dict(r="7c2e25", R="a04534", l="bf674c", d="7c2e25"))      # dark-red candle flame on the chest


# ---------------------------------------------------------------- the robe
def robe_side(c, n, P):
    sp = SPEC[n]; sk = SK[n]; T = sp["top"]; b = P["b"]; X = lambda y: lean(P, y); hold = P["W"] is not None; w0, w1 = P["w"]; k = P["k"]; q = P.get("sit")
    if q: sabre(c, 26, 70, 6, 77)
    elif not P.get("lie"): sabre(c, 31 + X(48) * .5, 48 + b, 7, min(76, 61 + b))
    for i, (h, kn, a, kd) in enumerate(P["L"]):
        r, bt = (dark(sp["leg"]), dark(sp["boot"])) if i == 0 else (sp["leg"], sp["boot"])
        if q: limb(c, (h, kn, (kn[0] * .45 + a[0] * .55, kn[1] * .45 + a[1] * .55)), (11, 8, 8), dark(T) if i == 0 else T)
        else: limb(c, (h, kn, a), (7, 5, 5), r)
        limb(c, ((kn[0] * .4 + a[0] * .6, kn[1] * .3 + a[1] * .7), (a[0], a[1] + (kd == "flat"))), (5, 5), bt); shoe(c, a[0], a[1], bt, kd)
    e, wr = P["F"]; limb(c, ((26 + X(38), 38 + b), (e[0], e[1] + b), (wr[0], wr[1] + b)), (5, 6, 6), dark(T)); hand(c, round(wr[0] + np.sign(wr[0] - e[0])), round(wr[1] + b + 2), sk)
    low = P["H"] or [(59 + b, 16 - w0 // 2, 31 + w1 // 2), (67 + min(b, 2), 15 - w0, 31 + w1)]
    if q: low = [(60 + b, 14, 29), (78, 13, 28)]
    bt = low[-1][0]
    form(c, [(y + b, xl + X(y), xr + X(y)) for y, xl, xr in ((35, 19, 26), (37, 17, 28), (42, 17, 29), (48, 18, 29), (52, 17, 30))] + low, T,
         [(53 + b, .2, bt, .1, -1), (52 + b, .45, bt, .4 + .1 * k, -1), (54 + b, .52, bt, .5 + .1 * k, 1), (53 + b, .75, bt, .82, -1), (40 + b, .75, 47 + b, .6, -1)], 0, 1)
    if n == "xiaoqi": seg(c, round(low[-1][1]) + 1, bt - 1, round(low[-1][2]) - 1, bt - 1, "7c2e25")
    gx = round(X(49)); girdle(c, 18 + gx, 29 + gx, 49 + b, 26 + gx, k, "side", sp)
    if P.get("up"):                                                                                  # thigh under the robe, boot planted
        limb(c, ((36, 67), (36, 76)), (6, 5), sp["boot"]); foot(c, 33, 79, sp["boot"]); limb(c, ((25, 67), (35, 65), (36, 69)), (9, 8, 7), T); seg(c, 27, 70, 33, 69, T[1])
    if n == "hero": mend(c, round(low[-1][1]) + 3, bt - 6)
    else: art(c, 25 + round(X(41)), 38 + b, "..r\n.rR\nrRl\nrRl\n.rR", dict(r="7c2e25", R="a04534", l="bf674c"))
    u = round(X(36)); dot(c, sp["lapel"], (25 + u, 36 + b), (26 + u, 36 + b), (27 + u, 37 + b)); dot(c, "8d816c" if n == "hero" else "7c2e25", (24 + u, 36 + b))
    e, wr = P["N"]; hx, hy = round(wr[0] + .6 * np.sign(wr[0] - e[0])), round(wr[1] + b + (2 if wr[1] >= e[1] else -1))
    if P.get("load"): head(c, n, "side", 24 + round(X(30)), 16 + b); P["load"](c, 4, 25 + b)
    limb(c, ((22 + X(38), 38 + b), (e[0], e[1] + b), (wr[0], wr[1] + b)), (6, 7, sp["cuff"]), T)
    if hold: weapon(c, sp["kind"], hx, hy, *P["W"])
    hand(c, hx, hy, sk)
    if not P.get("load"): head(c, n, "side_shut" if P.get("shut") else "side", 24 + round(X(30)) + P["hd"][0], 16 + b + P["hd"][1])


# ---------------------------------------------------------------- front and back
REST = (((16, 45), (16, 51)), ((32, 45), (32, 51)))


def D(b=0, tx=0, fl=79, fr=79, sp=0, A=None, W=None, back=0, w=0, k=0, hd=(0, 0), **o):
    """front view, viewer-left arm (his right, the weapon hand) first; the back view is the mirror image. fl / fr soles, sp stance"""
    return dict(b=b, tx=tx, fl=fl, fr=fr, sp=sp, A=A or REST, W=W, back=back, w=w, k=k, hd=hd, **o)


def front_pose(a, f, kind, up):
    pole = kind == "fork"; s = (1, 0, -1, 0)[f % 4]; bb = (0, 0, 1, 1)[f % 4]; R_ = REST[1]
    if a == "idle":
        if pole: return D(bb, sp=1, A=(((13, 45), (10, 48)), R_), W=(90, 1), gx=7, gy=52 - bb)
        if kind is None: return D(bb)
        return D(bb, sp=1, A=(((14, 45), (13, 51)), ((33, 45), (34, 51))), W=(-104, .85))
    if a == "walk":
        b = (0, -1, 0, -1)[f]; fl, fr = [(79, 76), (79, 77), (76, 79), (77, 79)][f]; k = (0, 1, 0, -1)[f]; q = -s if up else s
        if up: fl, fr = fr, fl                                                                         # after mirroring, the same leg leads
        ql, qr = q, -q; A = [((16, 45), (16 + (ql < 0), 51 - 2 * (ql < 0))), ((32, 45), (32 - (qr < 0), 51 - 2 * (qr < 0)))]
        if pole: A[0] = ((13, 45), (10, 47)); return D(b, fl=fl, fr=fr, k=k, A=A, W=(90, 1), gx=7, gy=50)
        if kind is None: return D(b, fl=fl, fr=fr, k=k, A=A)
        A[0] = ((14, 45), (13, 51 - (ql < 0))); return D(b, fl=fl, fr=fr, k=k, A=A, W=(-104, .85))
    if a in ("carry_idle", "carry_walk"):
        q = front_pose("idle" if a == "carry_idle" else "walk", f if a == "carry_walk" else 2 * f, None, up); q.update(A=(((11, 48), (9, 41)), q["A"][1]), load=clams); q["b"] += 1; return q
    if a == "ready": return D(1 + f, sp=3, w=2, A=(((13, 46), (14, 51)), ((34, 45), (31, 49))), W=(-62 if not up else 118, .85))
    if a == "attack" and pole:
        if up: return [D(2, 0, sp=3, w=2, A=(((12, 45), (13, 50)), ((33, 42), (28, 40))), W=(100, .95), back=1), D(1, 0, sp=3, w=2, A=(((13, 40), (15, 36)), ((33, 36), (28, 28))), W=(96, .78), back=1),
                       D(2, 0, sp=4, w=3, A=(((13, 36), (15, 29)), ((33, 32), (27, 22))), W=(92, .6), back=1), D(2, 0, sp=3, w=2, A=(((12, 44), (13, 48)), ((33, 42), (28, 38))), W=(98, .9), back=1)][f]
        return [D(1, 0, sp=3, w=2, A=(((11, 42), (12, 36)), ((33, 45), (26, 46))), W=(-42, .9)), D(2, 0, sp=3, w=2, A=(((12, 45), (15, 44)), ((33, 46), (25, 50))), W=(-62, .8)),
                D(4, 0, sp=5, w=4, A=(((13, 46), (18, 45)), ((33, 47), (22, 51))), W=(-76, .5)), D(2, 0, sp=3, w=2, A=(((12, 45), (14, 46)), ((33, 46), (25, 50))), W=(-58, .85))][f]
    if a == "attack":
        if up: return [D(1, -1, sp=3, w=2, A=(((11, 37), (9, 30)), ((33, 45), (33, 50))), W=(98, 1)), D(1, 0, sp=3, w=2, A=(((13, 30), (16, 21)), ((34, 45), (35, 50))), W=(66, .7), back=1),
                       D(3, 2, sp=5, w=4, A=(((14, 42), (24, 45)), ((35, 45), (37, 49))), W=(16, 1), back=1), D(2, 1, sp=3, w=3, A=(((14, 46), (22, 50)), ((34, 46), (34, 51))), W=(-10, .9), back=1)][f]
        return [D(1, -1, sp=3, w=2, A=(((11, 37), (9, 30)), ((33, 45), (30, 48))), W=(100, 1)), D(1, 0, sp=3, w=2, A=(((11, 40), (11, 45)), ((34, 45), (34, 50))), W=(-128, .8)),
                D(4, 2, sp=5, w=4, A=(((16, 47), (26, 51)), ((35, 44), (38, 48))), W=(-28, 1)), D(2, 1, sp=3, w=3, A=(((15, 47), (22, 52)), ((34, 46), (34, 51))), W=(-52, .9))][f]
    if a == "hit":
        return [D(-1, 2, sp=2, w=2, A=(((12, 42), (8, 38)), ((36, 42), (41, 40))), W=(122, .8) if not pole else (104, .78), hd=(2, 0), shut=1),
                D(3, 1, sp=3, w=2, A=(((13, 46), (15, 51)), ((33, 47), (27, 48))), W=(-118, .8) if not pole else (96, .9), hd=(0, 2), shut=1)][f]
    if a == "down":
        if f == 0: return D(5, 3, sp=4, w=3, A=(((11, 42), (6, 40)), ((37, 43), (42, 45))), W=(140, .8) if not pole else (112, .9), hd=(2, 1), shut=1)
        return D(17, 3, sp=7, w=4, A=(((12, 45), (9, 53)), ((37, 45), (40, 52))), hd=(2, 2), shut=1, sit=1)
    if a == "kneel": return D(11 + f, A=(((14, 47), (15, 60 - f)), ((34, 46), (31, 52 - f))), hd=(0, 1 + f), shut=1, kneel=1)


def mirror(P):
    q = lambda p: (48 - p[0], p[1]); W = P["W"]
    return {**P, "A": tuple((q(e), q(w)) for e, w in P["A"])[::-1], "fl": P["fr"], "fr": P["fl"], "tx": -P["tx"], "hd": (-P["hd"][0], P["hd"][1]), "W": W and (180 - W[0], W[1]), "gx": 48 - P["gx"] if "gx" in P else None}


def arms_front(c, n, P, up, sleeve, order):
    sk = SK[n]; sp = SPEC[n]; b = P["b"]; wi = 1 if up else 0
    for i in order:
        e, wr = P["A"][i]; x0 = (19 if i == 0 else 29) + lean(P, 38); low = wr[1] >= e[1]; armed = i == wi and P["W"]
        hx, hy = round(wr[0] + (i == 0 and abs(wr[0] - e[0]) < 2)), round(wr[1] + b + (3 if low else -1)); gx, gy = P.get("gx") or hx, P["gy"] + b if P.get("gy") else hy
        if armed and not low: weapon(c, sp["kind"], gx, gy, *P["W"])
        sleeve(c, i, ((x0, 38 + b), (e[0], e[1] + b), (wr[0], wr[1] + b)))
        if armed and low: weapon(c, sp["kind"], gx, gy, *P["W"])
        hand(c, gx if armed else hx, hy, sk)


def robe_front(c, n, P, up):
    sp = SPEC[n]; T = sp["top"]
    if up: P = mirror(P)
    b = P["b"]; X = lambda y: lean(P, y); w = P["w"]; k = P["k"]; s = P["sp"]; wi = 1 if up else 0; behind = [wi] if P.get("back") else []
    def sleeve(c, i, p): r = T if i == 0 else shade(T); limb(c, p, (4, 6, sp["cuff"] - 1), r); seg(c, round(B.sq(p[1][0])), round(p[1][1]) - 2, round(B.sq(p[2][0])), round(p[2][1]) - 1, r[1])
    arms_front(c, n, P, up, sleeve, behind)
    if not up and not P.get("lie"): sabre(c, 31 + s // 2, 50 + b, 40 + s // 2, min(77, 69 + b))
    if not P.get("sit") and not P.get("kneel"):
        for x, y in ((19 - s, P["fl"]), (28 + s, P["fr"])):
            far = y < 79; hx = 19 if x < 24 else 28; limb(c, ((hx, 64), (x, y - 6)), (7, 6), dark(sp["leg"]) if far else sp["leg"]); limb(c, ((x, y - 7), (x, y - 2)), (5, 5), dark(sp["boot"]) if far else sp["boot"]); foot(c, round(B.sq(x)) - 3, y, dark(sp["boot"]) if far else sp["boot"], "down")
    low = [(60 + b, 16, 32), (67 + min(b, 2), 15 + min(0, k) - w, 33 + max(0, k) + w)]
    if P.get("sit"): low = [(58 + b, 15, 33), (77, 10, 38)] if not up else [(58 + b, 15, 33), (78, 11, 37)]
    if P.get("kneel"): low = [(57 + b, 15, 34), (78, 12, 34)]
    if P.get("lie"): low = [(60 + b, 16, 32), (72, 15, 33)]
    bt = low[-1][0]
    form(c, [(y + b, xl + X(y), xr + X(y)) for y, xl, xr in ((35, 21, 27), (37, 19, 29), (42, 18, 30), (48, 19, 29), (52, 18, 30))] + low, T,
         [(53 + b, .18, bt, .12, -1), (52 + b, .38, bt, .34 + .05 * k, -1), (54 + b, .43, bt, .4 + .05 * k, 1), (52 + b, .62, bt, .62 + .05 * k, -1), (54 + b, .68, bt, .7 + .05 * k, 1), (53 + b, .82, bt, .88, -1), (42 + b, .3, 48 + b, .4, -1), (41 + b, .72, 48 + b, .6, -1)], 0, 1)
    if n == "xiaoqi": seg(c, round(B.sq(low[-1][1])) + 1, bt - 1, round(B.sq(low[-1][2])) - 1, bt - 1, "7c2e25")
    q = round(X(38))
    if up: seg(c, 24 + q, 39 + b, 24 + round(X(48)), 48 + b, T[1]); seg(c, 24, 53 + b, 24 + k, bt - 1, T[0]); seg(c, 25, 54 + b, 25 + k, bt - 1, T[3])
    elif n == "hero": art(c, 19 + q, 35 + b, "Dkwwwvukd\nDkwwwvukd\nDdkwwvkcd\nDdkwvkcbd\n.bkwkcbb.\n.bkkcbb..\n.bkcbb...\n.kcbb....", dict(k=T[0], w="ded3b7", v="c7ba9d", u="8d816c", c=T[3], d=T[2], D=T[3], b=T[1]))
    else: seg(c, 20 + q, 36 + b, 27 + q, 36 + b, "a04534"); seg(c, 20 + q, 37 + b, 28 + q, 37 + b, "0f0f13"); flame(c, 24 + q, 39 + b)
    g = round(X(49)); girdle(c, round(B.sq(19)) + g, round(B.sq(29)) + g, 49 + b, (22 if n == "hero" else 27) + g, k, "up" if up else "down", sp)
    if n == "hero": mend(c, 28, bt - 7)
    if P.get("sit") and not up:
        for x in (12, 36): foot(c, x - 3, 79, sp["boot"], "down")
    if P.get("kneel") and not up: limb(c, ((30, 66), (31, 76)), (9, 6), T); limb(c, ((31, 75), (31, 77)), (5, 5), sp["boot"]); foot(c, 28, 79, sp["boot"], "down")
    if up and not P.get("lie"): sabre(c, 17, 51 + b, 8, min(77, 69 + b))
    if P.get("load"): head(c, n, "up" if up else "down", 24, 16 + b); P["load"](c, 30 if up else 3, 25 + b)
    arms_front(c, n, P, up, sleeve, [i for i in (0, 1) if i not in behind])
    if not P.get("load"): head(c, n, ("up" if up else "down") + ("_shut" if P.get("shut") else ""), 24 + round(X(30)) + P["hd"][0], 16 + b + P["hd"][1])


# ---------------------------------------------------------------- short jacket, trousers, bare feet or straw sandals
def tie(c, x0, x1, y, r): seg(c, x0, y, x1, y, r[3]); seg(c, x0, y + 1, x1, y + 1, r[2]); seg(c, x0, y + 2, x1, y + 2, r[0])


def short_side(c, n, P):
    sp = SPEC[n]; sk = SK[n]; T = sp["top"]; b = P["b"]; X = lambda y: lean(P, y); g = sp.get("big", 0); hold = P["W"] is not None; hem = 60 + b
    for i, (h, kn, a, kd) in enumerate(P["L"]):
        far = i == 0; r = dark(sk) if far else sk; limb(c, (kn, a), (4, 4), r)
        if not sp["bare"]: limb(c, ((kn[0] * .5 + a[0] * .5, kn[1] * .5 + a[1] * .5), a), (5, 5), dark(INDIGO) if far else INDIGO); r = dark(STRAW) if far else STRAW
        shoe(c, a[0], a[1], r, kd); limb(c, ((h[0], min(h[1], 59 + b)), kn, (kn[0] * .75 + a[0] * .25, kn[1] * .75 + a[1] * .25)), (9, 8, 7), dark(sp["leg"]) if far else sp["leg"])
    def arm(p, far):
        r = dark(sk) if far else sk; t = dark(T) if far else T
        if sp["sleeve"]: limb(c, p, (5, 6, 5), t); return
        limb(c, p, (5, 5 + g, 4), r); limb(c, (p[0], (p[0][0] * .45 + p[1][0] * .55, p[0][1] * .45 + p[1][1] * .55)), (6, 7), t)
        if n == "pirate_blade" and not far: seg(c, round(p[2][0]) - 1, round(p[2][1]), round(p[2][0]) + 2, round(p[2][1]), "a04534")
    e, wr = P["F"]; arm(((26 + X(38), 38 + b), (e[0], e[1] + b), (wr[0], wr[1] + b)), 1); fh = (round(wr[0] + np.sign(wr[0] - e[0])), round(wr[1] + b + (2 if wr[1] >= e[1] + 3 else 0))); hand(c, *fh, sk if hold else dark(sk))
    form(c, [(y + b, xl + X(y) - (g if y > 36 else 0), xr + X(y) + (g if y > 36 else 0)) for y, xl, xr in ((35, 19, 26), (37, 17, 28), (42, 17, 29), (48, 18, 28), (52, 17, 28), (60, 15, 29))], T,
         [(40 + b, .75, 47 + b, .55, -1), (53 + b, .25, hem, .2, -1), (53 + b, .6, hem, .64, -1), (54 + b, .48, hem, .46, 1)], 0, 1)
    q = round(X(41)); z = round(X(50))
    if sp.get("open"): form(c, [(37 + b, 25 + q, 28 + q), (42 + b, 25 + q, 29 + q), (48 + b, 26 + z, 28 + z)], sk, [(43 + b, .3, 46 + b, .3, -1)], 0)
    for x in range(16 - g, 30 + g, 3): dot(c, INK, (x + (x % 2), hem))                                 # frayed hem
    tie(c, 17 + z - g, 28 + z + g, 50 + b, sp["sash"]); seg(c, 25 + z, 53 + b, 24 + z, 57 + b, sp["sash"][2]); seg(c, 27 + z, 53 + b, 27 + z, 56 + b, sp["sash"][1])
    e, wr = P["N"]; hx, hy = round(wr[0] + .6 * np.sign(wr[0] - e[0])), round(wr[1] + b + (2 if wr[1] >= e[1] + 1 else 0)); gx = P.get("gx") or hx
    if hold and sp["kind"] == "fork": weapon(c, "fork", gx, P["gy"] + b if P.get("gy") else hy, *P["W"])
    arm(((22 + X(38), 38 + b), (e[0], e[1] + b), (wr[0], wr[1] + b)), 0)
    if hold and sp["kind"] == "dao": weapon(c, "dao", hx, hy, *P["W"])
    hand(c, gx, hy, sk)
    if hold and sp["kind"] == "fork" and not P.get("gx"): hand(c, *fh, sk)
    if P.get("over"): P["over"](c, b)
    head(c, n, "side_shut" if P.get("shut") else "side", 24 + round(X(30)) + P["hd"][0], 17 + b + P["hd"][1])


def short_front(c, n, P, up):
    sp = SPEC[n]; sk = SK[n]; T = sp["top"]
    if up: P = mirror(P)
    b = P["b"]; X = lambda y: lean(P, y); g = sp.get("big", 0); s = P["sp"]; wi = 1 if up else 0; pole = sp["kind"] == "fork"; behind = ([0, 1] if pole else [wi]) if P.get("back") else []; hem = 60 + b
    def sleeve(c, i, p):
        r = sk if i == 0 else shade(sk); t = T if i == 0 else shade(T)
        if sp["sleeve"]: limb(c, p, (5, 6, 5), t); return
        limb(c, p, (4, 5 + g, 4), r); limb(c, (p[0], (p[0][0] * .45 + p[1][0] * .55, p[0][1] * .45 + p[1][1] * .55)), (5, 7), t)
        if n == "pirate_blade" and i == wi: seg(c, round(B.sq(p[2][0])) - 2, round(p[2][1]), round(B.sq(p[2][0])) + 1, round(p[2][1]), "a04534")
    arms_front(c, n, P, up, sleeve, behind); sit = P.get("sit")
    for x, y in ((19 - s, P["fl"]), (28 + s, P["fr"])):
        far = y < 79; hx = 19 if x < 24 else 28; r = dark(sk) if far else sk; kn = (x, y - 11) if not sit else (x + (-2 if x < 24 else 2), 68); lg = dark(sp["leg"]) if far else sp["leg"]
        if up and sit: limb(c, ((hx, 70), (x, 76)), (10, 9), dark(sp["leg"])); continue
        limb(c, (kn, (x, y - 3)), (5, 4), r)
        if not sp["bare"]: limb(c, ((x, y - 9), (x, y - 4)), (5, 5), INDIGO); r = STRAW
        foot(c, round(B.sq(x)) - 3, y, r, "down"); limb(c, ((hx, min(58 + b, 70)), kn, (kn[0], kn[1] + 1 - far)), (9, 8, 8), lg); seg(c, round(B.sq(hx)) + 1, min(74, 61 + b), round(B.sq(kn[0])), kn[1] - far, sp["leg"][1])
    form(c, [(y + b, xl + X(y) - (g if y > 36 else 0), xr + X(y) + (g if y > 36 else 0)) for y, xl, xr in ((35, 21, 27), (37, 19, 29), (42, 18, 30), (48, 19, 29), (52, 18, 30), (60, 16, 32))], T,
         [(42 + b, .3, 48 + b, .42, -1), (41 + b, .75, 48 + b, .6, -1), (53 + b, .22, hem, .16, -1), (53 + b, .45, hem, .42, -1), (54 + b, .5, hem, .48, 1), (53 + b, .72, hem, .78, -1)], 0, 1)
    q = round(X(41)); z = round(X(50))
    if up: seg(c, 24 + q, 39 + b, 24 + z, 48 + b, T[1]); art(c, 26 + q, 42 + b, "CDDC\nDAAB\nCBBC", dict(A=T[2], B=T[1], C=T[0], D=T[3]))
    elif sp.get("open"): form(c, [(36 + b, 22 + q, 26 + q), (40 + b, 21 + q, 27 + q), (49 + b, 22 + z, 26 + z)], sk, [(38 + b, .55, 48 + b, .55, -1)], 0); dot(c, sk[1], (22 + q, 42 + b), (23 + q, 42 + b), (25 + q, 42 + b), (26 + q, 42 + b)); dot(c, sk[0], (26 + q, 38 + b), (25 + q, 39 + b))
    else: art(c, 20 + q, 35 + b, "hhhssSd\nhhhsSdd\n.hhsdd.\n.hsdd..\n.sdd...\n.dd....\n.d.....", dict(h=sk[2], s=sk[1], S=sk[0], d=T[0]))
    for x in range(17 - g, 32 + g, 3): dot(c, INK, (round(B.sq(x)) + (x % 2), hem))
    tie(c, round(B.sq(18 - g)) + z, round(B.sq(30 + g)) + z, 50 + b, sp["sash"])
    if not up: art(c, 26 + z, 50 + b, "kkkk\nkAAk\nkBCk\n.BC.\n.BC.\n.B..", dict(k=sp["sash"][0], A=sp["sash"][3], B=sp["sash"][2], C=sp["sash"][1]))
    arms_front(c, n, P, up, sleeve, [i for i in (0, 1) if i not in behind])
    if pole and P["W"] and not P.get("gx") and not behind: e, wr = P["A"][0 if up else 1]; hand(c, round(wr[0]), round(wr[1] + b + (3 if wr[1] >= e[1] else -1)), sk)
    if P.get("over"): P["over"](c, b)
    head(c, n, ("up" if up else "down") + ("_shut" if P.get("shut") else ""), 24 + round(X(30)) + P["hd"][0], 17 + b + P["hd"][1])


def dress(c, n, d, P):
    robe = n in ("hero", "xiaoqi")
    if d == "side": (robe_side if robe else short_side)(c, n, P)
    else: (robe_front if robe else short_front)(c, n, P, d == "up")


# ---------------------------------------------------------------- flat on the ground: drawn upright on a tall canvas, then turned a quarter (head to the left)
def lying(n, d):
    B.frame(80, 96, 16, .82 if d != "side" else 1, True); c = new(); kind = SPEC[n]["kind"]
    if d == "side": P = S(4, 0, (0, 0), [((26, 64), (31, 71), (27, 78), "low"), ((22, 64), (22, 71), (21, 78), "low")], (0, 1), ((16, 45), (15, 54)), ((29, 45), (31, 51)), shut=1, lie=1)
    else: P = D(4, 0, 83, 83, 1, A=(((13, 47), (10, 55)), ((34, 46), (29, 52))) if d == "down" else (((13, 40), (12, 31)), ((34, 46), (35, 53))), shut=1, lie=1)
    dress(c, n, d, P); B.frame(96, 80, 24); a = np.rot90(c).copy(); r = np.where(a[..., 3].any(1))[0][-1]; a = np.roll(a, 79 - r, 0); a[:79 - r] = 0
    q = np.where(a[..., 3].any(0))[0]; a = np.roll(a, 48 - (q[0] + q[-1]) // 2, 1)
    if kind == "fork": weapon(a, kind, 22, 77, 2)
    elif kind: weapon(a, kind, 34, 77, 3 if kind == "sabre" else 8)
    return a


def draw(n, d, a, f, wide=True):
    if a == "down" and f == 2: im = lying(n, d); B.frame(); return im
    B.frame(96, 80, 24) if wide else B.frame(); kind = None if n in ("xiaoqi", "hero") and a in ("idle", "walk") else SPEC[n]["kind"]; c = new(); dress(c, n, d, side_pose(a, f, kind) if d == "side" else front_pose(a, f, kind, d == "up")); B.frame(); return c


ACTS = (("attack", 4, 10), ("hit", 2, 8), ("down", 3, 7))


if __name__ == "__main__":
    import sys
    from PIL import Image
    for n in sys.argv[1:]:
        A = [("idle", 1), ("walk", 4)] + [(a, k) for a, k, _ in ACTS] + ([("ready", 2), ("kneel", 2), ("carry_idle", 1), ("carry_walk", 4)] if n == "hero" else []); w = sum(k for _, k in A); im = Image.new("RGBA", (w * 96, 240), (120, 116, 78, 255))
        for j, d in enumerate(("side", "down", "up")):
            x = 0
            for a, k in A:
                for f in range(k):
                    if not (a == "kneel" and d == "up"): im.alpha_composite(Image.fromarray(draw(n, d, a, f)), (x, j * 80))
                    x += 96
        im.crop((480, 0, im.width, 240)).resize(((im.width - 480) * 2, 480), 0).save(f"out/tmp/act_{n}.png"); im.crop((0, 0, 480, 240)).resize((1440, 720), 0).save(f"out/tmp/iw_{n}.png")
