# -*- coding: utf-8 -*-
"""Straw roofs, earth walls and garments for the poorer houses."""
from house_kit import *
from model_houses import bamboo, weather
STRAW = ("2b1f18", "553724", "66523a", "836b4b", "a0855e", "ab9d84"); FRESH = ("553724", "836b4b", "a0855e", "a0855e", "ab9d84", "c7a56c")


def straw(W, u, v, rng, c=STRAW, fr=.09, k=0, hole=None, moss=.5, patch=None):
    """a course of straw: strands run down, ragged lower edge; hole(W) True -> missing"""
    q = nz(np.dstack([u * 24, v * 1.5, u * 0 + k]), 1, 3) * .55 + nz(np.dstack([u * 9, v * .7, u * 0 + k]), 1, 5) * .35; t = .56 + .55 * q + .12 * nz(W, 1.1, 6) - .30 * np.clip(1 - v / .10, 0, 1); o = ramp(t, *c)
    if patch: p = patch(W); o[p] = ramp(t + .06, *FRESH)[p]
    m = nz(W, 1.3, 9, 3) > moss; o[m] = o[m] * .45 + ramp(.5 + .5 * nz(W, 9, 4), "2f3b22", "44522a", "5c6b32")[m] * .55; e = rnd(np.floor(u / .030) * 7.7 + k * 3.3); a = v < v.max() - fr * e
    if hole: a &= ~hole(W)
    return np.dstack([o, a * 255.])


def butts(W, u, v, rng, c=STRAW): j = rnd(np.floor(u / .028) * 12.9 + np.floor(v / .028) * 78.2); return ramp(.20 + .55 * j - .15 * (v > v.max() * .6), *c)


class Thatch(Roof):
    """straw laid in thick courses. sway: ridge sags in the middle; dent(x, t, side): trodden in; hole(W): rotted through; patch(W): new straw"""
    def __init__(s, RX, EZ, EY, RY, gx=None, n=5, sway=0., dent=None, hole=None, patch=None, c=STRAW, up=.0, sag=-.03, moss=.5):
        super().__init__(RX, EZ, EY, RY, gx, sag=sag, up=up); s.n, s.sway, s.dent, s.hole, s.patch, s.c, s.moss = n, sway, dent, hole, patch, c, moss

    def front(s, x, t, sd, l=0.): return super().front(x, t, sd, l) - A(0, s.sway * (1 - (x / s.RX) ** 2) * (1 - .4 * t) + (s.dent(x, t, sd) if s.dent else 0), 0)

    def build(s, m):
        H = s.gx is not None
        for sd in (1, -1):
            for face, f, t0, wd in (("front", s.front, 0., s.w), *((("side", s.side, s.tg, lambda t: s.EZ * t),) if H else ())):
                fr = face == "front"; g = np.linspace(-1, 1, 13) * (1 if (sd > 0) == fr else -1); n = s.n if fr else max(2, int(round(s.n * (1 - t0)))); T = np.linspace(t0, 1, n + 1)
                for i in range(n): m.sheet([[f(q * wd(t), t, sd, l) for q in g] for t, l in ((max(T[i] - .03, t0 + 1e-3), .06), ((T[i] + T[i + 1]) / 2, .13), (T[i + 1] + .045, .20))], straw, smooth=True, group="leafcloth", k=i + (3 if sd < 0 else 0) + 7 * (not fr), fr=.13 if i == n - 1 else .09, c=s.c, hole=s.hole, patch=s.patch, moss=s.moss)
                e = g * wd(1) * .985; m.sheet([[f(q, .995, sd, .15) for q in e], [f(q, .985, sd, -.07) for q in e]], butts, smooth=True, c=s.c)
                if s.hole:                                                                               # bare poles show through
                    for q in np.linspace(-1, 1, 11): m.beam(f(q * .97 * wd(1), .03, sd, -.03), f(q * .97 * wd(1), .99, sd, -.03), .055, .055, wood, c=LOG)
                    for t in np.linspace(.12, .92, 6): m.tube([f(q * .97 * wd(1), t, sd, .01) for q in np.linspace(-1, 1, 7)], .018, wood, n=4, along=0, c=LOG)
                else: m.sheet([[f(q * wd(t), t, sd, -.05) for q in g[::-1]] for t in np.linspace(max(t0, .01), 1, 4)], planks, tone=-.3, dens=.5, smooth=True, c=OLD)
            if H:
                for sx in (1, -1): m.tube([s.front(sx * s.w(t), t, sd, .13) for t in np.linspace(s.tg, 1.02, 5)], [.10, .12, .12, .125, .10], roll, n=7, c=s.c)
            else:                                                                                         # cut ends of the straw at the verges
                for sx in (1, -1): P = [(s.front(sx * s.RX * .995, t, sd, .16), s.front(sx * s.RX * .985, t, sd, -.07)) for t in np.linspace(0, 1, 6)]; P = P if sx * sd < 0 else P[::-1]; m.sheet([[a for a, b in P], [b for a, b in P]], butts, smooth=True, c=s.c)

    def ridge(s, m, x1, sticks=True, r=.17):
        P = [s.front(x, 0, 1) + (0, .16, 0) for x in np.linspace(-x1, x1, 7)]; m.tube(P, [r * .85, r, r, r * 1.05, r, r, r * .85], roll, n=9, c=s.c)
        for x in np.linspace(-x1 * .86, x1 * .86, max(3, int(x1 * 2.2))):
            p = s.front(x, 0, 1) + (0, .16, 0); m.tube([p + (0, (r + .012) * np.sin(a), (r + .012) * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 9)], .017, rope, n=4, cap=False, c="836b4b")
            if sticks: [m.tube([p + (k * .02, .30, -k * .20), p + (0, .13, k * .12), p + (-k * .02, -.16, k * .50)], .024, wood, n=5, along=0, c=GREY) for k in (-1, 1)]

    def gable(s, m, X, Z, y0, mat, sides=(-1, 1), **kw):
        for k in sides: zs = np.linspace(-Z, Z, 7); ring = [(k * X, y0, -Z), *[(k * X, s.front(X, abs(z) / s.EZ, 1)[1] - .03, z) for z in zs], (k * X, y0, Z)]; m.disc((k * X, (y0 + s.y(.5)) / 2, 0), ring if k > 0 else ring[::-1], mat, **kw)


def roll(W, u, v, rng, c=STRAW, **_): return ramp(.52 + .5 * nz(np.dstack([u * 22, v * 2, u * 0]), 1, 3) + .10 * nz(W, 1.5, 6), *c)


def daub(W, u, v, rng, c=("66523a", "836b4b", "a0855e", "b58c60", "c7a56c"), E=3., PL=.1, wear=0., draw=None):
    """earth and chopped straw over woven bamboo"""
    lo = np.clip((1.0 - (W[..., 1] - PL)) / .9, 0, 1); t = .60 + .16 * nz(W, 1.2, 1) + .10 * nz(W, 7, 2) - .22 * lo * (1 + .5 * nz(W, 3, 3)) - .20 * np.clip((W[..., 1] - E + .3) / .3, 0, 1); o = ramp(t, *c); h, w = u.shape; y, x = np.mgrid[0:h, 0:w]; f = rnd(np.floor((x + y) / 3) * 12.9 + (y * 2 - x) // 2 * 78.2) > .985; o[f] = C3("c7a56c")
    q = nz(W, 1.6, 8, 3) + lo * .35 + wear; er = q > .74; rim = (q > .66) & ~er; o[rim] *= .80; a = (np.floor(u / .07) + np.floor(v / .055)) % 2; o[er] = ramp(.36 + .30 * a - .3 * (v % .055 < .02) + .1 * nz(W, 8, 5), "2b1f18", "553724", "836b4b", "a0855e")[er]
    cr = (np.abs(nz(W, 1.5, 12, 3)) < .014) & (nz(W, .8, 13) > 0) & ~er; o[cr] *= .72; return draw(o, W) if draw else o


def garment(W, u, v, rng, c=("3e4f5d", "566a76", "748992", "a9b7b4"), trim="ab9d84", patch=None, kind="robe"):
    """small crossed-collar jacket spread along the pole (or a plain cloth, or trousers)"""
    U, V = u / u.max() * 2 - 1, v / v.max(); o = ramp(.58 + .22 * np.sin(u * 26 + v * 3) + .12 * nz(W, 6, 1) - .15 * V, *c)
    if kind == "cloth": return np.dstack([o, np.where(V < .97 - .05 * np.sin(U * 9), 255., 0)])
    if kind == "trousers": a = (np.abs(U) < .62) & ~((V > .30) & (np.abs(U) < .10 + .08 * V)); o[V < .10] = C3(trim); return np.dstack([o, a * 255.])
    a = (np.abs(U) < .50 + .10 * V) | ((V < .36 + .05 * np.abs(U)) & (np.abs(U) < 1)); o[(np.abs(U) > .90) & (V < .5)] = C3(trim); nk = (V < .10) & (np.abs(U) < .13)
    o[(np.abs(U - (.14 - V * .75)) < .055) & (V < .52)] = C3(trim); o[(np.abs(U + .13 - V * .8) < .045) & (V < .18)] = C3(trim); o[(np.abs(V - .56) < .03) & (np.abs(U) < .54)] *= .75      # wearer's left side on top
    if patch: o[(np.abs(U - .24) < .13) & (np.abs(V - .74) < .10)] = C3(patch)
    return np.dstack([o, (a & ~nk) * 255.])
