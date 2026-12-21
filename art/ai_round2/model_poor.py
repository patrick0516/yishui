# -*- coding: utf-8 -*-
"""Old Chen's house, Zhou's house, granny Wang's house, and the things that belong to them (scripted low-poly models)."""
import sys
from thatch_kit import *
from model_props import basket
SHIP = ("23160f", "3a2418", "553724", "836b4b"); DRY = ("3a3833", "553724", "836b4b", "ab9d84")


def door_bay(m, D, PL, DT, Z, nb, floor="66523a"):
    m.quad((-D, PL, nb), (D, PL, nb), (D, DT, nb), (-D, DT, nb), dark); m.quad((-D, PL + .004, Z), (D, PL + .004, Z), (D, PL + .004, nb), (-D, PL + .004, nb), plain, c=floor, k=.2); m.quad((-D, DT, nb), (D, DT, nb), (D, DT, Z), (-D, DT, Z), dark)
    m.quad((-D, PL, Z), (-D, PL, nb), (-D, DT, nb), (-D, DT, Z), dark, c="2b1f18"); m.quad((D, PL, nb), (D, PL, Z), (D, DT, Z), (D, DT, nb), dark, c="2b1f18")


def mound(m, x, z, a, b, h, y=0., mat=heap, **kw):
    an = np.linspace(0, 2 * np.pi, 13); m.sheet([[A(x + a * q * np.sin(t) * (1 + .12 * np.sin(3 * t + x)), y + h * e, z + b * q * np.cos(t) * (1 + .1 * np.cos(2 * t + z))) for t in an] for q, e in ((.02, 1), (.45, .92), (.78, .6), (1, .15), (1.02, 0))], mat, smooth=True, **kw)


def ship(W, u, v, rng, seed=0, eye=False):
    """lapped strakes, every length from another part of the ship"""
    st = np.floor(v / .215); L = 1.5; j = rnd(st * 12.9 + np.floor(u / L + st * .43 + seed) * 7.7); q = nz(np.dstack([u * 1.4, v * 20, u * 0 + seed]), 1, 3); o = ramp(.54 + .40 * (j - .5) + .36 * q, *DRY); f = v % .215; p = j > .80; o[p] = o[p] * .45 + ramp(.5 + .5 * q, "23323e", "3e4f5d", "566a76")[p] * .55
    o[f < .030] = C3("1d1512"); o[f > .185] *= .80; o[(u / L + st * .43 + seed) % 1 < .018] = C3("1d1512"); o[(np.abs(f - .10) < .02) & (u % .37 < .035)] = C3("7c4a30")
    if eye:                                                                                              # a bow plank with its painted eye, still looking at the sea
        a, b = (W[..., 2] - .42) / .40, (W[..., 1] - 1.30) / .20; q2 = a * a + b * b; w = nz(W, 5, 4) < .42; o[(q2 < 1.55) & w] = C3("1d1512"); o[(q2 < 1.) & w] = C3("c7ba9d"); o[((a + .12) / .42) ** 2 + (b / .78) ** 2 < 1] = C3("15151a"); o[((a + .02) / .13) ** 2 + ((b - .3) / .22) ** 2 < 1] = C3("a9b7b4")
    g = nz(W, 1.8, 5, 3) + .5 * np.clip((1.0 - W[..., 1]) / .5, 0, 1) > .60; o[g] = o[g] * .4 + C3("44522a") * .6; return o


def chen():
    """an old navigator's den: walls of planks from a broken-up ship, hipped straw roof held down by nets, door barred, a rope to hold on to"""
    m = Model("chen", 7); r = np.random.default_rng(17); PL, X, Z, E = .10, 2.74, 1.28, 3.06; D, DT = .56, PL + 2.55; R = Thatch(3.22, 2.12, 2.78, 4.20, gx=1.62, n=5, sag=-.04, moss=.42)
    m.box(-X - .12, 0, -Z - .12, X + .12, PL, Z + .14, stone, "FBLRT", w=.42, h=.12); B = .55
    for i, (a, b) in enumerate(((-X, -D), (D, X))): m.quad((a, B, Z), (b, B, Z), (b, E, Z), (a, E, Z), ship, seed=i * .37)
    m.quad((-D, DT, Z), (D, DT, Z), (D, E, Z), (-D, E, Z), ship); m.quad((X, B, -Z), (-X, B, -Z), (-X, E, -Z), (X, E, -Z), ship, seed=.6); m.quad((X, B, Z), (X, B, -Z), (X, E, -Z), (X, E, Z), ship, seed=.2, eye=True); m.quad((-X, B, -Z), (-X, B, Z), (-X, E, Z), (-X, E, -Z), ship, seed=.8)
    H0, H1 = 2.20, 2.58                                                                                  # the dog hole, front right corner
    for a, b in ((-X - .06, -D), (D, H0), (H1, X + .06)): m.box(a, PL, Z - .12, b, B, Z + .08, rubble, "FTLR")
    m.quad((H0, PL, Z + .01), (H1, PL, Z + .01), (H1, B - .02, Z + .01), (H0, B - .02, Z + .01), dark, c="15151a"); m.beam((H0 - .06, B + .02, Z + .05), (H1 + .06, B - .01, Z + .05), .07, .07, wood, c=OLD)
    m.box(X - .1, PL, -Z - .08, X + .08, B, Z + .08, rubble, "RT"); m.box(-X - .08, PL, -Z - .08, -X + .1, B, Z + .08, rubble, "LT"); m.box(-X - .06, PL, -Z - .08, X + .06, B, -Z + .1, rubble, "BT")
    # corner posts are lengths of old mast
    for x, z in ((-X, Z), (X, Z), (X, -Z), (-X, -Z)): m.tube([(x, PL, z), (x, 1.6, z), (x, E, z)], [.125, .12, .11], wood, n=8, along=0, c=LOG, cap=False); [m.tube([(x, y, z), (x, y + .07, z)], .137, plain, n=8, cap=False, c="4a4843") for y in (.75, 2.2)]
    for x in (-D - .07, D + .07): m.box(x - .07, PL, Z - .05, x + .07, DT + .1, Z + .10, wood, "FLR", along=0, c=LOG)
    m.box(-D - .30, DT, Z - .02, D + .30, DT + .14, Z + .14, wood, "FLRTD", c=LOG); m.box(-X, E - .14, Z - .03, X, E, Z + .09, wood, "FD", c=LOG)
    # the door is shut: heavy planks, a brace nailed on, an iron ring
    m.quad((-D, PL, Z - .05), (D, PL, Z - .05), (D, DT, Z - .05), (-D, DT, Z - .05), planks, w=.23, c=SHIP, tone=.02); [m.box(-D, PL + y, Z - .05, D, PL + y + .11, Z, wood, "FTD", c=SHIP, tone=.14) for y in (.50, 1.85)]; m.beam((-D + .04, PL + .62, Z - .015), (D - .04, PL + 1.84, Z - .015), .05, .09, wood, c=SHIP, tone=.10)
    m.tube([(.36 + .055 * np.cos(a), 1.28 + .055 * np.sin(a), Z + .02) for a in np.linspace(0, 2 * np.pi, 9)], .013, plain, n=4, cap=False, c="4a4843"); m.box(-D, PL, Z - .06, D, PL + .07, Z + .05, wood, "FT", c=LOG)
    for cx in (-1.72, 1.50):                                                                              # shutters, one slit open
        m.quad((cx - .34, 1.35, Z + .015), (cx + .34, 1.35, Z + .015), (cx + .34, 2.05, Z + .015), (cx - .34, 2.05, Z + .015), dark); [m.box(cx + a, 1.33, Z + .01, cx + b, 2.07, Z + .05, planks, "FLRTD", w=.15, c=SHIP, tone=.10) for a, b in ((-.36, -.02), (.03, .36))]; m.box(cx - .44, 1.27, Z, cx + .44, 1.34, Z + .11, wood, "FLRTD", c=LOG); m.beam((cx - .40, 1.62, Z + .07), (cx + .40, 1.66, Z + .07), .04, .05, wood, c=GREY)
    # rope along the front wall at hand height, knotted at every peg
    K = dict(c="d4bd92"); pegs = [(-2.62, 1.02), (-1.72, 1.00), (-.76, 1.05)]; [m.beam((x, y, Z), (x, y + .02, Z + .20), .045, .045, wood, c=LOG) for x, y in pegs]; P = []
    for (a, ya), (b, yb) in zip(pegs, pegs[1:]): P += [(a, ya + .04, Z + .16), ((a + b) / 2, (ya + yb) / 2 - .05, Z + .16)]
    m.tube(P + [(pegs[-1][0], pegs[-1][1] + .04, Z + .16)], .026, rope, n=5, cap=False, **K); [m.lathe((x, y - .02, Z + .16), [(.01, 0), (.05, .04), (.05, .08), (.01, .12)], rope, n=6, **K) for x, y in pegs]; m.tube([(-.76, 1.0, Z + .16), (-.77, .72, Z + .17)], .02, rope, n=5, **K)
    R.build(m); R.ridge(m, 1.62)
    for k in (-1, 1):                                                                                      # smoke openings under the ridge ends
        zs = np.linspace(-R.tg * R.EZ, R.tg * R.EZ, 5); yb = R.y(R.tg) - .05; ring = [(k * 1.56, yb, -R.tg * R.EZ), *[(k * 1.56, R.y(max(abs(z) / R.EZ, .001)) + .04, z) for z in zs], (k * 1.56, yb, R.tg * R.EZ)]; m.disc((k * 1.56, 3.98, 0), ring if k > 0 else ring[::-1], dark)
    # two old nets over the straw, stones along the hem
    NC = ("23323e", "3a3833", "566a76", "868b89"); N2 = ("3a2418", "553724", "744d32", "a5643c")
    for x0, x1, t0, t1, c, sd in ((-2.2, -.25, .05, .93, NC, 1), (.35, 2.15, .12, .97, N2, 1), (-1.6, 1.2, .05, .9, NC, -1)):
        q = np.linspace(x0, x1, 9); q = q if sd > 0 else q[::-1]; lim = lambda x, t: np.clip(x, -R.w(t) + .05, R.w(t) - .05); m.sheet([[R.front(lim(x + .10 * np.sin(t * 9), t), t, sd, .235 + .02 * np.sin(x * 9 + t * 7)) for x in q] for t in np.linspace(t0, t1, 7)], net, smooth=True, group="leafcloth", c=c, n=6, fold=.42, seed=x0)
        m.tube([R.front(lim(x, t1), t1, sd, .24) for x in np.linspace(x0, x1, 6)], .022, rope, n=5, cap=False, c="836b4b"); [pebble(m, R.front(lim(x, t1), t1 + .005, sd, .20), r.uniform(.10, .15), .8, r) for x in np.linspace(x0 + .1, x1 - .1, 5)]
    # under the eave: a string of chillies, a rusty candle holder without a candle
    x, z = .92, Z + .50; m.tube([(x, 2.72, z), (x, 1.98, z)], .010, rope, n=4, cap=False); [m.beam((x + .045 * np.cos(i * 2.4), 2.56 - i * .036, z + .045 * np.sin(i * 2.4)), (x + .085 * np.cos(i * 2.4), 2.47 - i * .036, z + .085 * np.sin(i * 2.4)), .028, .028, plain, c=("7c2e25", "a5443a", "7c2e25", "98591c")[i % 4]) for i in range(16)]
    x = -.98; m.tube([(x, 2.72, z), (x, 2.34, z)], .010, plain, n=4, cap=False, c="4a4843"); m.lathe((x, 2.20, z), [(.10, 0), (.115, .02), (.03, .035), (.028, .10), (.045, .12)], glaze, n=8, c=("2b1f18", "553724", "7c4a30", "98591c")); m.tube([(x, 2.32, z), (x, 2.42, z)], .008, plain, n=4, c="4a4843")
    # the untidiest heap of torn nets in the village, a half-mended piece, a stool
    mound(m, -2.05, 1.92, .62, .42, .52); mound(m, -1.45, 2.05, .42, .34, .30, c=("23323e", "3e4f5d", "566a76", "748992")); mound(m, -2.50, 2.08, .34, .28, .24, c=("3a2418", "744d32", "a5643c", "c79a62")); q = np.linspace(-2.55, -1.15, 9)
    m.sheet([[A(x, y + .05 * np.sin(x * 7 + z * 5), z) for x in q] for y, z in ((.60, 1.70), (.54, 2.02), (.22, 2.40), (.03, 2.62), (.02, 2.80))], net, smooth=True, group="leafcloth", c=("66523a", "946a46", "b58c60", "d4bd92"), n=6, fold=.35, seed=3); floats(m, [(-1.2, .10, 2.42), (-.95, .08, 2.52), (-.75, .08, 2.42)], .06, ("744d32", "946a46"))
    m.box(-1.02, .24, 1.68, -.72, .29, 1.92, wood, "FBLRT", c=LOG, tone=.15); [m.beam((x, 0, z), (x + .01, .25, z), .04, .04, wood, up=(0, 0, 1), c=LOG) for x in (-.98, -.76) for z in (1.72, 1.88)]; m.beam((-.93, .30, 1.78), (-.76, .30, 1.84), .03, .015, wood, c=("946a46", "b58c60", "d4bd92"))
    # sealed jars; on the east side an old rudder and a spar
    for x, z, q, h, c in ((1.16, 1.72, .19, .40, ("2b1f18", "3a2418", "744d32", "b58c60")), (1.54, 1.66, .14, .28, ("3e4f5d", "566a76", "868b89", "c7ddd0"))): m.lathe((x, 0, z), [(q * .62, 0), (q * .95, h * .35), (q, h * .65), (q * .62, h * .94), (q * .66, h)], glaze, n=9, c=c); m.lathe((x, h, z), [(q * .72, -.02), (q * .70, .03), (.01, .07)], cloth, n=8)
    i0 = len(m.S); m.box(-.36, .0, -.03, .20, .95, .03, planks, "FBLRT", w=.19, c=SHIP, tone=.08); [m.box(-.38, y, -.045, .22, y + .07, .045, wood, "FBLRT", c=OLD) for y in (.18, .68)]; m.tube([(.10, .3, 0), (.10, 1.95, 0)], .05, wood, n=7, along=0, c=LOG); move(m, i0, rot("y", 90) @ rot("x", -14), (X + .62, 0, -.55)); m.tube([(X + .50, 0, -1.05), (X + .16, 2.7, -1.0)], [.06, .04], wood, n=6, along=0, c=GREY)
    for x, z, s in ((2.80, 1.70, .42), (2.05, 1.78, .30), (-2.95, 1.5, .36), (3.05, .8, .34), (3.0, -1.4, .4), (.70, 1.52, .20)): tuft(m, x, z, s)
    return save(m, "chen")


def doodle(o, W):
    """what three children did to the wall with charcoal and small hands"""
    x, y = W[..., 0], W[..., 1]
    def L(x0, y0, x1, y1, w=.014): dx, dy = x1 - x0, y1 - y0; s = (x - x0) * dx + (y - y0) * dy; return (np.abs((x - x0) * dy - (y - y0) * dx) / np.hypot(dx, dy) < w) & (s > -.004) & (s < dx * dx + dy * dy)
    f = ((x + 1.36) / .17) ** 2 + ((y - .74) / .085) ** 2; k = ((f < 1) & (f > .66)) | L(-1.20, .74, -1.10, .83) | L(-1.20, .74, -1.10, .65) | L(-1.10, .83, -1.10, .65) | (np.hypot(x + 1.44, y - .76) < .016)
    for cx, h in ((-.90, .60), (-.76, .44)): k |= (np.abs(np.hypot(x - cx, y - .30 - h) - .05) < .013) | L(cx, .25 + h, cx, .10 + h) | L(cx, .10 + h, cx - .05, .02 + h) | L(cx, .10 + h, cx + .05, .02 + h) | L(cx - .07, .20 + h, cx + .07, .20 + h)
    o[k] = C3("3a2418")
    for hx, hy in ((.86, .92), (1.02, .80)):
        p = np.hypot(x - hx, y - hy) < .045
        for q in (-1.4, -.5, .4, 1.3): p |= L(hx + .03 * q, hy + .02, hx + .055 * q, hy + .105, .011)
        o[p] = C3("e4d6b8") if hx < 1 else C3("7c4a30")
    return o


def marks(W, u, v, rng):
    """door post with a notch for every child, every year"""
    o = wood(W, u, v, rng, along=0, c=LOG)
    for y in (.80, .92, 1.02, 1.10, 1.19): o[(np.abs(W[..., 1] - y) < .014) & (u < u.max() * .7)] = C3("d9b877")
    return o


def dyed(W, u, v, rng): o = ramp(.40 + .22 * np.sin(u * 22 + v) + .1 * nz(W, 7, 1), "23323e", "2b3845", "3e4f5d", "566a76"); p = np.abs(np.hypot((u + .09 * (np.floor(v / .10) % 2)) % .18 - .09, v % .10 - .10) - .075) < .016; o[p & (v > .1)] = C3("a9b7b4"); return o


def zhou():
    """three children and a baby: warm earth walls, scribbles, gourds on the roof and one corner of the straw trodden in"""
    m = Model("zhou", 9); r = np.random.default_rng(23); PL, X, Z, E = .08, 1.94, .98, 2.98; D, DT = .52, PL + 2.55; nb = Z - .8; k_ = dict(PL=PL, E=E)
    dent = lambda x, t, sd: .62 * np.exp(-((x - 1.70) / .48) ** 2 - ((t - .84) / .30) ** 2) * (sd > 0); R = Thatch(2.34, 1.66, 2.74, 3.98, n=5, dent=dent, c=("553724", "66523a", "836b4b", "a0855e", "b58c60", "c7a56c"), moss=.62, hole=lambda W: ((W[..., 0] - 1.66) / .30) ** 2 + ((W[..., 2] - 1.30) / .24) ** 2 + .7 * nz(W, 6, 2) < 1, patch=lambda W: (np.abs(W[..., 0] + .15) < .34 + .16 * rnd(np.floor(W[..., 2] / .05))) & (W[..., 2] > .55) & (W[..., 2] < 1.2))
    m.box(-X - .12, 0, -Z - .12, X + .12, PL, Z + .14, stone, "FBLRT", w=.36, h=.1)
    for a, b in ((-X, -D), (D, X)): m.quad((a, PL, Z), (b, PL, Z), (b, E, Z), (a, E, Z), daub, draw=doodle, wear=-.02, **k_); m.box(a - .03 * (a < 0), PL, Z - .05, b + .03 * (b > 0), .42, Z + .06, rubble, "FT")
    m.quad((-D, DT, Z), (D, DT, Z), (D, E, Z), (-D, E, Z), daub, **k_); m.quad((X, PL, -Z), (-X, PL, -Z), (-X, E, -Z), (X, E, -Z), daub, **k_); R.gable(m, X, Z, PL, daub, wear=.06, E=9., PL=PL); m.box(-X, PL, -Z - .06, X, .42, -Z + .05, rubble, "BT"); m.box(X - .05, PL, -Z, X + .06, .42, Z, rubble, "RT"); m.box(-X - .06, PL, -Z, -X + .05, .42, Z, rubble, "LT"); door_bay(m, D, PL, DT, Z, nb, "836b4b")
    for x in (-X, X): m.tube([(x, PL, Z + .02), (x * 1.01, 1.5, Z + .03), (x, E, Z + .02)], [.085, .078, .07], wood, n=7, along=0, c=LOG, cap=False)
    m.box(-D - .12, PL, Z - .04, -D, DT + .08, Z + .10, marks, "FLR"); m.box(D, PL, Z - .04, D + .12, DT + .08, Z + .10, wood, "FLR", along=0, c=LOG)
    m.box(-D - .24, DT, Z - .02, D + .24, DT + .11, Z + .12, wood, "FLRTD", c=LOG); m.box(-D, PL, Z - .06, D, PL + .07, Z + .05, wood, "FT", c=LOG)
    for k in (-1, 1): o = k * (X + .02); m.beam((o, E - .12, -Z), (o, E - .12, Z), .07, .11, wood, c=LOG); m.box(o - .04, E - .12, -.05, o + .04, R.y(0) - .06, .05, wood, "FBLR", along=0, c=LOG)
    # blue half curtain with a fish-scale pattern
    for a, b, h in ((-D + .02, -.03, 1.12), (.03, D - .02, 1.02)): m.sheet([[A(a + (b - a) * s, DT - .10 - h * t, Z - .02 + .035 * np.sin(s * 13 + t * 2)) for s in np.linspace(0, 1, 7)] for t in np.linspace(0, 1, 4)], dyed, smooth=True, group="cloth")
    m.tube([(-D, DT - .07, Z - .02), (D, DT - .07, Z - .02)], .02, bamboo, n=5)
    for cx in (-1.23, 1.23): lattice(m, cx, 1.42, 2.02, .29, Z, 5, c=BAM, tone=-.05, back="2b1f18")
    R.build(m); R.ridge(m, 2.26, r=.15); [m.beam(R.front(1.35 + .12 * i, .68 + .03 * i, 1, .20), R.front(1.42 + .16 * i, 1.06, 1, .17 + .05 * (i % 2)), .02, .02, plain, c=("a0855e", "c7a56c")[i % 2]) for i in range(6)]
    # gourd vine up the west end and over the straw
    V = [A(-X - .22, 0, .75), A(-X - .20, 1.3, .80), A(-X - .22, 2.5, 1.05), R.front(-2.1, .85, 1, .24), R.front(-1.75, .5, 1, .24), R.front(-1.15, .32, 1, .24), R.front(-.7, .42, 1, .24)]; m.tube(V, [.035, .03, .028, .024, .022, .018, .012], plain, n=5, cap=False, c="5c6b32", k=.2); m.tube([V[4], R.front(-1.5, .72, 1, .24), R.front(-1.1, .85, 1, .24)], .016, plain, n=4, cap=False, c="5c6b32")
    def broad(p, s, k): n = A(.0, .82, .57); a = r.uniform(0, 6.3); t = A(np.cos(a), 0, np.sin(a)); t -= n * (t @ n); t /= np.linalg.norm(t); b = np.cross(n, t); p = np.asarray(p); m.quad(p - t * s - b * s, p + t * s - b * s, p + t * s + b * s, p - t * s + b * s, gourdleaf, group="leaf", N=n, share=("gl", k % 3), k=k % 3)
    for i in range(46): x = -2.15 + 1.75 * r.random() ** 1.2; t = np.clip(.52 + r.normal(0, .20), .12, .98); broad(R.front(x, t, 1, .26 + .05 * r.random()), r.uniform(.12, .19), i)
    for y in np.linspace(.3, 2.5, 9): [broad((-X - .24 + r.uniform(-.1, .1), y, .85 + r.uniform(-.2, .25)), r.uniform(.11, .16), int(y * 7) + j) for j in range(2)]
    for x, t in ((-1.62, .62), (-1.05, .50), (-1.95, .86), (-1.28, .82)): m.lathe(R.front(x, t, 1, .24), [(.03, 0), (.12, .05), (.125, .12), (.055, .20), (.075, .26), (.05, .31), (.01, .34)], glaze, n=8, c=("5c6b32", "97a848", "c7ba6e", "ded3b7"))
    # pickling vat with stones on the lid, stool, rattle drum, toy boat, hen coop, broom
    m.lathe((1.36, 0, 1.42), [(.20, 0), (.31, .20), (.34, .42), (.26, .62), (.28, .68)], glaze, n=11, c=("2b1f18", "553724", "7c4a30", "b58c60")); m.lathe((1.36, .68, 1.42), [(.30, 0), (.30, .045), (.002, .055)], planks, n=11, w=.13); [pebble(m, (1.36 + a, .73, 1.42 + b), q, .9, r) for a, b, q in ((-.07, .02, .11), (.10, -.05, .08))]
    m.box(-1.12, .20, 1.30, -.84, .25, 1.52, wood, "FBLRT", c=LOG, tone=.2); [m.beam((x, 0, z), (x, .21, z + .001), .04, .04, wood, up=(0, 0, 1), c=LOG) for x in (-1.08, -.88) for z in (1.34, 1.48)]; m.tube([(-1.0, .27, 1.41), (-.86, .275, 1.46)], .012, wood, n=5, c=BAM); m.tube([(-1.05, .25, 1.37), (-1.02, .32, 1.40)], .062, plain, n=8, c="7c2e25", end=lambda W, u, v, rng: np.broadcast_to(C3("ded3b7"), u.shape + (3,)).copy())
    m.box(-.62, .0, 1.62, -.40, .045, 1.71, wood, "FBLRT", c=("744d32", "946a46", "b58c60")); m.beam((-.51, .04, 1.665), (-.51, .20, 1.666), .015, .015, wood, up=(0, 0, 1)); m.quad((-.51, .07, 1.666), (-.42, .07, 1.666), (-.42, .17, 1.666), (-.51, .19, 1.666), plain, c="ded3b7", group="cloth")
    x, z = X + .30, .40; m.box(x - .2, 0, z - .32, x + .2, .34, z + .32, planks, "FBLR", w=.075, c=BAM); m.quad((x - .24, .32, z + .37), (x + .24, .32, z + .37), (x + .24, .46, z), (x - .24, .46, z), straw, group="leafcloth", c=FRESH); m.quad((x + .24, .32, z - .37), (x - .24, .32, z - .37), (x - .24, .46, z), (x + .24, .46, z), straw, group="leafcloth", c=FRESH); m.quad((x + .203, .02, z + .10), (x + .203, .02, z - .10), (x + .203, .22, z - .10), (x + .203, .22, z + .10), dark)
    i0 = len(m.S); m.tube([(0, .42, 0), (0, 1.55, 0)], .018, bamboo, n=5); m.lathe((0, 0, 0), [(.15, 0), (.10, .25), (.035, .46)], roll, n=7, c=FRESH); move(m, i0, rot("z", 9), (X + .34, 0, -.35))
    for x, z, s in ((-2.0, 1.25, .30), (.80, 1.22, .18), (2.25, 1.1, .30), (2.1, -1.1, .36)): tuft(m, x, z, s)
    return save(m, "zhou")


def gourdleaf(W, u, v, rng, k=0): U, V = u / u.max() * 2 - 1, v / v.max() * 2 - 1; a = np.arctan2(V, U); q = np.hypot(U, V); e = .80 + .14 * np.cos(5 * a + k); s = np.abs(np.sin(2.5 * a + k * .5)) < .10; return np.dstack([ramp(.62 - .20 * q + .10 * (k - 1) - .22 * s + .12 * nz(W, 9, k), "233a26", "35552e", "4f7238", "7f9a48", "97a848"), (q < e) * 255.])


def laundry():
    """Zhou's washing: three sizes of children's clothes, a cloth and the baby's trousers. The clothes are one node, so they can sway"""
    m = Model("laundry", 3)
    for x, h in ((-.92, 2.10), (.94, 2.22)): m.tube([(x, -.02, 0), (x * 1.01, h * .5, .01), (x, h, 0)], [.05, .045, .038], wood, n=6, along=0, c=LOG); m.tube([(x, h - .10, 0), (x + .09, h + .10, 0)], .024, wood, n=5, along=0, c=LOG); m.tube([(x, h - .10, 0), (x - .08, h + .10, 0)], .024, wood, n=5, along=0, c=LOG)
    y = lambda x: 2.02 + .06 * x - .03 * np.cos(x * 1.6); m.tube([(x, y(x), 0) for x in (-1.12, 0, 1.12)], .026, bamboo, n=6)
    for x, w, h, kw in ((-.60, .27, .70, dict(c=("3e4f5d", "566a76", "748992", "a9b7b4"), trim="ded3b7", patch="8d816c")), (-.10, .22, .56, dict(c=("744d32", "98591c", "c79a62", "d9b877"), trim="553724")), (.33, .17, .43, dict(c=("7c4a30", "a5643c", "c08a78", "d9b0a0"), trim="ded3b7", patch="748992")), (.67, .13, .46, dict(c=("8d816c", "ab9d84", "ded3b7", "f2ead2"), kind="cloth")), (.88, .085, .28, dict(c=("6b6152", "8d816c", "c7ba9d", "ded3b7"), kind="trousers"))):
        m.sheet([[A(x + w * s, y(x + w * s) + .015 - h * t, .03 + .05 * t * np.sin(s * 5 + x * 6) + .06 * t) for s in np.linspace(-1, 1, 7)] for t in (0, .35, .7, 1)], garment, smooth=True, group="leafcloth", **kw)
    m.lathe((.42, 0, .42), [(.18, 0), (.25, .16)], wood, n=9, along=0, c=BAM); m.disc((.42, .13, .42), [A(.42 + .235 * np.sin(a), .13, .42 + .235 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 10)[:-1]], water); tuft(m, -.95, .10, .26); tuft(m, .98, .08, .22)
    return save(m, "laundry")


def rush(W, u, v, rng, c=("66523a", "836b4b", "a0855e", "c7a56c")):
    """rush mat with frayed edges"""
    a = (np.floor(u / .08) + np.floor(v / .08)) % 2; e = np.minimum(np.minimum(u, u.max() - u), np.minimum(v, v.max() - v)) > .035 * rnd(np.floor(u / .03) * 7.7 + np.floor(v / .03) * 3.1); return np.dstack([ramp(.55 + .12 * a - .24 * np.where(a > 0, u % .08 < .02, v % .08 < .02) + .3 * nz(W, 2.2, 1, 3), *c), e * 255.])


def wang():
    """the poorest hut, leaning, patched with mats; but the lamp by the door is lit"""
    m = Model("wang", 13); r = np.random.default_rng(29); PL, X, Z, E = .05, 1.86, 1.24, 2.92; D, DT = .50, PL + 2.55; nb = Z - 1.0; k_ = dict(PL=PL, E=E); C = ("553724", "66523a", "836b4b", "a0855e", "ab9d84")
    hole = lambda W: ((W[..., 0] - 1.02) / .46) ** 2 + ((W[..., 2] - .92) / .36) ** 2 + .5 * nz(W, 5, 2) < 1; patch = lambda W: (np.abs(W[..., 0] + 1.15) < .30 + .16 * rnd(np.floor(W[..., 2] / .05))) & (np.abs(W[..., 2] - 1.35) < .42); R = Thatch(2.22, 1.92, 2.68, 3.92, n=5, sway=.24, hole=hole, patch=patch, moss=.30, c=("23160f", "3a2418", "66523a", "6b6152", "8d816c", "ab9d84"))
    m.box(-X - .06, 0, -Z - .06, X + .06, PL, Z + .08, rubble, "FBLRT")
    for a, b in ((-X, -D), (D, X)): m.quad((a, PL, Z), (b, PL, Z), (b, E, Z), (a, E, Z), daub, c=C, wear=.20, **k_)
    m.quad((-D, DT, Z), (D, DT, Z), (D, E, Z), (-D, E, Z), daub, c=C, **k_); m.quad((X, PL, -Z), (-X, PL, -Z), (-X, E, -Z), (X, E, -Z), daub, c=C, wear=.2, **k_); R.gable(m, X, Z, PL, lambda W, u, v, rng: daub(W, u, v, rng, c=C, wear=.22, PL=PL, E=9.)); door_bay(m, D, PL, DT, Z, nb, "553724"); m.quad((-X, E - .02, Z), (X, E - .02, Z), (X, E - .02, -Z), (-X, E - .02, -Z), dark)
    for x in (-X, X): m.tube([(x, 0, Z + .02), (x * .985, 1.5, Z + .04), (x, E, Z + .02)], [.08, .075, .065], wood, n=6, along=0, c=GREY, cap=False)
    for x in (-D - .05, D + .05): m.tube([(x, 0, Z + .02), (x * 1.03, 1.3, Z + .03), (x, DT + .06, Z + .02)], [.065, .06, .058], wood, n=6, along=0, c=GREY)
    m.beam((-D - .28, DT + .02, Z + .04), (D + .26, DT + .09, Z + .04), .11, .10, wood, c=GREY)
    def mat(x0, y0, x1, y1, z, tilt=0., **kw): m.quad((x0, y0, z), (x1, y0 + tilt, z), (x1, y1 + tilt, z), (x0, y1, z), rush, group="leafcloth", **kw); [m.beam((a, b, z), (a, b + .001, z + .03), .03, .03, plain, c="3a2418") for a, b in ((x0 + .06, y1 - .06), (x1 - .06, y1 + tilt - .06))]
    mat(.98, .42, 1.72, 1.26, Z + .03, tilt=.05); i0 = len(m.S); mat(-.85, .55, .05, 1.65, 0, tilt=-.06); mat(-.10, 1.45, .62, 2.25, .02, c=("553724", "744d32", "946a46", "b58c60")); move(m, i0, rot("y", 90), (X + .03, 0, .1))
    # door leaf hanging from one hinge, always half open
    i0 = len(m.S); m.box(-D * 1.9, 0, -.025, 0, DT - .12, .025, planks, "FBLRTD", w=.19, c=DRY); [m.box(-D * 1.9, y, .025, 0, y + .1, .055, wood, "FTD", c=DRY, tone=.15) for y in (.5, 1.75)]; move(m, i0, rot("y", -66) @ rot("z", 2.2), (D - .04, PL + .03, Z - .02))
    m.quad((-1.45, 1.40, Z + .012), (-.95, 1.44, Z + .012), (-.95, 1.98, Z + .012), (-1.45, 1.94, Z + .012), dark); [m.beam((x, 1.36, Z + .03), (x + .02, 2.02, Z + .03), .035, .03, wood, up=(0, 0, 1), c=GREY) for x in (-1.42, -1.27, -1.12, -.98)]; [m.beam((-1.52, y, Z + .05), (-.88, y + .05, Z + .05), .05, .055, wood, c=GREY) for y in (1.38, 1.96)]
    # a row of dried kelp nailed to the wall
    for i, x in enumerate((-1.74, -1.60, -.80, -.67)): h = (.78, .62, .85, .70)[i]; m.sheet([[A(x + s, 1.86 - h * t, Z + .06 + .02 * np.sin(t * 7 + i)) for s in (-.055, .055)] for t in np.linspace(0, 1, 4)], kelp, smooth=True, group="leafcloth", k=i)
    R.build(m); R.ridge(m, 2.08, sticks=False, r=.13)
    for x0, x1, t in ((-1.6, .5, .55), (-1.9, -.2, .86)): m.tube([R.front(x, t, 1, .235) for x in np.linspace(x0, x1, 5)], .026, bamboo, n=5, c=GREY)
    for x, t in ((-1.4, .62), (-.35, .60), (.35, .85), (-1.75, .92)): pebble(m, R.front(x, t, 1, .17), r.uniform(.11, .15), .8, r)
    # everything so far leans to the west; two props hold it up
    move(m, 0, np.array([[1, -.055, 0], [0, 1, 0], [0, 0, 1]])); m.tube([(-X - .78, 0, .62), (-X - .16, 2.25, .55)], [.06, .05], wood, n=6, along=0, c=LOG); m.tube([(-X - .72, 0, -.55), (-X - .17, 2.3, -.5)], [.055, .045], wood, n=6, along=0, c=LOG); pebble(m, (-X - .86, -.02, .62), .14, .7, r)
    # shell wind chime beside the door
    x, y, z = -.86, 2.30, Z + .52; m.tube([(x, 2.62, z), (x, y, z)], .010, rope, n=4, cap=False); m.tube([(x + .13 * np.cos(a), y, z + .13 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)], .014, wood, n=4, cap=False, c=GREY)
    for i in range(7):
        px, pz = x + .125 * np.cos(i * .9), z + .125 * np.sin(i * .9); h = .30 + .16 * ((i * 3) % 4) / 3; m.tube([(px, y, pz), (px, y - h, pz)], .006, plain, n=3, cap=False, c="ab9d84")
        for j, q in enumerate(np.arange(.07, h, .105)): m.quad((px - .045, y - q - .075, pz + .012), (px + .045, y - q - .075, pz + .012), (px + .045, y - q, pz + .012), (px - .045, y - q, pz + .012), shell, group="leafcloth", N=A(0, .4, .9), k=(i + j) % 3)
    # the lamp on its bracket by the door, oil nearly gone, still burning; the oil jar below
    x, y, z = .80, 1.62, Z + .16; m.beam((x, y - .02, Z), (x, y - .02, z + .10), .05, .05, wood, c=GREY); m.lathe((x, y, z), [(.05, 0), (.095, .035), (.10, .06), (.06, .055)], glaze, n=8, c=("2b1f18", "553724", "7c4a30", "a5643c")); m.lathe((x + .03, y + .05, z), [(.012, 0), (.032, .035), (.022, .08), (.002, .13)], flame, n=6, group="glow"); m.lathe((.84, 0, Z + .24), [(.07, 0), (.11, .09), (.11, .16), (.05, .24), (.06, .28)], glaze, n=8, c=("2b1f18", "3a2418", "744d32", "b58c60"))
    # table of broken ship planks with a bowl of clam shells, a straw seat facing the road, the shells of many years
    i0 = len(m.S); m.box(-.42, .36, -.24, .40, .41, .22, planks, "FBLRTD", along=1, w=.15, c=SHIP, tone=.16); [m.beam((a, 0, b), (a * .92, .37, b * .9), .055, .055, wood, up=(0, 0, 1), c=SHIP) for a in (-.36, .34) for b in (-.18, .16)]; move(m, i0, rot("y", 10), (-1.30, 0, Z + .62)); m.lathe((-1.28, .41, Z + .60), [(.07, 0), (.14, .06), (.15, .09)], glaze, n=9, c=("6b6152", "8d816c", "c7ba9d", "ded3b7")); m.lathe((-1.28, .47, Z + .60), [(.135, 0), (.08, .05), (.01, .07)], shells, n=8)
    m.lathe((-.62, 0, Z + .78), [(.13, 0), (.12, .20), (.15, .24), (.01, .25)], roll, n=9, c=FRESH); mound(m, 1.42, Z + .52, .40, .26, .20, mat=shells); mound(m, 1.02, Z + .72, .20, .15, .08, mat=shells); basket(m, 1.62, 0, Z + .92, .22, .18, 9, ("6b6152", "ab9d84", "ded3b7", "f2ead2"), r)
    # straw rain cape on a peg, east wall
    m.sheet([[A(X - .055 * (2.1 - .95 * t) + .08 + .07 * t, 2.12 - .95 * t, -.52 + s * (.10 + .30 * t ** .6)) for s in (1, .5, 0, -.5, -1)] for t in np.linspace(0, 1, 5)], straw, smooth=True, group="leafcloth", c=("3a2418", "66523a", "836b4b", "a0855e"), fr=.16, moss=.9)
    for x, z, s in ((-1.95, 1.55, .46), (2.05, 1.35, .40), (2.1, .2, .34), (2.0, -1.2, .5), (-2.35, -.2, .46), (.58, Z + .22, .18)): tuft(m, x, z, s)
    tuft(m, -2.2, 1.1, .7, mat=blades, k=4, n=16); tuft(m, 2.25, -.6, .7, mat=blades, k=8, n=16); return save(m, "wang")


def kelp(W, u, v, rng, k=0): U, V = u / u.max() * 2 - 1, v / v.max(); return np.dstack([ramp(.45 + .3 * np.sin(v * 22 + k) + .15 * nz(W, 9, 1) - .2 * (np.abs(U) < .2), "15151a", "1d3322", "2f3b22", "44522a", "5c6b32"), (np.abs(U) < .82 + .18 * np.sin(v * 30 + k * 2)) * (V < .97) * 255.])
def shell(W, u, v, rng, k=0): U, V = u / u.max() * 2 - 1, v / v.max(); a = np.arctan2(U, V + .05); return np.dstack([ramp(.70 - .32 * (np.abs(np.sin(a * 6)) < .35) + .1 * (k - 1), "8d816c", "c7ba9d", "ded3b7", "f2ead2"), ((np.hypot(U * .9, V) < 1) & (np.abs(a) < 1.35)) * 255.])
def shells(W, u, v, rng): j = rnd(np.floor(u / .06) * 12.9 + np.floor(v / .05) * 78.2); e = np.hypot(u % .06 - .03, v % .05 - .025); return ramp(.35 + .6 * j - .5 * (e > .028), "4a4843", "8d816c", "ab9d84", "ded3b7", "f2ead2")
def flame(W, u, v, rng): return ramp(.95 - .55 * v / v.max(), "c77f2c", "e0a348", "f2c974", "f7e3a6")


def canes():
    """the crutch rack beside Chen's steps: one new, one worn shiny"""
    m = Model("crutch_rack", 3)
    for x in (-.28, .28): m.tube([(x, -.02, 0), (x, .86, 0)], .04, wood, n=6, along=0, c=LOG, end=rings)
    m.beam((-.34, .72, .03), (.34, .72, .03), .05, .07, wood, c=LOG); m.beam((-.34, .20, .03), (.34, .20, .03), .05, .06, wood, c=LOG)
    for x, c, t in ((-.11, ("946a46", "b58c60", "d4bd92"), .0), (.12, ("3a2418", "744d32", "a5643c", "d9b877"), .1)): m.tube([(x, 0, .22), (x + .01, .6, .12), (x, 1.22, .04)], [.026, .024, .024], wood, n=6, along=0, c=c, tone=t); m.beam((x - .10, 1.23, .04), (x + .10, 1.23, .04), .045, .045, wood, c=c, tone=t)
    tuft(m, -.34, .08, .24); return save(m, "crutch_rack")


ALL = dict(chen=chen, zhou=zhou, wang=wang, laundry=laundry, crutch_rack=canes)
if __name__ == "__main__": [ALL[n]() for n in (sys.argv[1:] or ALL)]
