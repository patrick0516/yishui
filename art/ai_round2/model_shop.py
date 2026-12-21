# -*- coding: utf-8 -*-
"""Tang village shop, scripted low-poly model. Footprint 9 x 4 cells (7.65 x 3.40 m), origin = middle of the footprint on the ground."""
import os
import numpy as np
from kit3d import *
from kit3d import noise as nz
X, Z, PL, E, RY = 3.38, 1.42, .16, 3.02, 4.42                                    # wall half length / half depth, plinth, wall top, ridge
RX, EZ, EY = 3.80, 2.02, 2.80                                                  # roof half length, eave line


def slope(x, t, side=1, lift=0.):
    """point on the roof: t 0 ridge -> 1 eave; hollow slope, eaves rise a little to the ends"""
    n = np.array([0, .80, .6 * side]); return np.array([x, RY + (EY - RY) * t - .13 * np.sin(np.pi * t) + .11 * abs(x / RX) ** 3 * t, side * EZ * t]) + n * lift


def pan(W, u, v, rng):
    p = .155; f = (v / p + .22 * np.cos((u / .292) * 2 * np.pi)) % 1; row = np.floor(v / p); col = np.floor(u / .292 + .5)
    j = np.sin(row * 12.9 + col * 78.2) * 43758.5; j -= np.floor(j); c = ramp(.50 - .44 * (f < .2) - .12 * f + .16 * (j - .5) + .10 * nz(W, 3, 1), "15151a", "23323e", "3e4f5d", "566a76", "748992"); return moss(c, W, v)


def moss(c, W, v, k=0.):
    m = nz(W, 1.7, 9, 3) + .30 * np.clip((RY - .22 - W[..., 1]) < .12, 0, 1) + .25 * (W[..., 1] < EY + .3) + k > .52; c[m] = c[m] * .35 + ramp(.5 + .5 * nz(W, 9, 4), "2f3b22", "44522a", "5c6b32")[m] * .65; return c


def tube_tile(W, u, v, rng):
    f = v / .33 % 1; t = u / u.max(); c = ramp(.40 + .34 * np.exp(-((t - .42) / .2) ** 2) - .5 * (f < .10) + .12 * (f > .9) + .1 * nz(W, 5, 2), "23323e", "3e4f5d", "566a76", "748992", "a9b7b4"); return moss(c, W, v, -.12)


def plaster(W, u, v, rng, shade=1.):
    y = W[..., 1] - PL; s = nz(W * [7, .55, 7], 1, 6); hi, lo = np.clip((y - 1.7) / 1.1, 0, 1), np.clip((.75 - y) / .6, 0, 1); k = 1 + .05 * nz(W, 1.3, 1) + .03 * nz(W, 7, 2) - .16 * np.clip(s - .12, 0, 1) * hi - .20 * lo * (1 + .6 * nz(W, 3, 3)); c = C3("ebe0c6") * k[..., None]
    c *= (1 - .26 * np.clip((W[..., 1] - (E - .28)) / .2, 0, 1) * (W[..., 1] < E + .02))[..., None]; er = nz(W, 1.9, 8, 3) + lo * .75 > .86; rim = (nz(W, 1.9, 8, 3) + lo * .75 > .80) & ~er; c[rim] *= .86; c[er] = ramp(.5 + .5 * nz(W, 8, 5), "836b4b", "a0855e", "b58c60")[er]
    cr = (np.abs(nz(W, 1.5, 12, 3)) < .012) & (nz(W, .8, 13) > .1) & ~er; c[cr] *= .7; return c * shade


def stone(W, u, v, rng, w=.52, h=.2):
    r = np.floor(v / h); q = u / w + .5 * (r % 2); j = np.sin(np.floor(q) * 12.9 + r * 78.2) * 43758.5; j -= np.floor(j); e = np.minimum(np.minimum(q % 1, 1 - q % 1) * w, np.minimum(v % h, h - v % h)); c = ramp(.52 + .32 * (j - .5) + .22 * nz(W, 6, 1) - .34 * (e < .016), "3a3833", "6b6152", "8d816c", "ab9d84", "c7ba9d"); m = (nz(W, 2.4, 3, 3) > .42) & (e < .06); c[m] = C3("5c6b32"); return c


def cloth(W, u, v, rng, c=("8d816c", "ab9d84", "ded3b7", "f2ead2")): return ramp(.62 + .34 * np.cos(u * 38 + v * 2) + .08 * nz(W, 9, 1), *c)
def glaze(W, u, v, rng, c=("3a2418", "744d32", "a5643c", "d9a066")): return ramp(.45 + .32 * np.exp(-(((u / u.max() + .92) % 1 - .5) / .16) ** 2) + .1 * nz(W, 8, 1) - .25 * (v / v.max() > .8), *c)
def dark(W, u, v, rng, c="1d1512"): return np.broadcast_to(C3(c), u.shape + (3,)).copy() * (1 + .1 * nz(W, 5, 1))[..., None]


def leaf(W, u, v, rng, kind="fern", c=("233a26", "35552e", "4f7238", "7f9a48")):
    U, V = u / u.max() * 2 - 1, 1 - v / v.max(); a = np.zeros(u.shape, bool); t = np.zeros(u.shape)
    for i, an in enumerate(np.linspace(-1.15, 1.15, 7 if kind == "fern" else 5)):
        L = (.95 - .28 * abs(an)); s = np.clip((V * np.cos(an) + U * np.sin(an)) / L, 0, 1); px, py = np.sin(an) * s * L * (1 + .25 * s), np.cos(an) * s * L - .22 * abs(an) * s ** 2; d = np.hypot(U - px, V - py); w = (.05 + .07 * np.sin(np.pi * s)) * (1 + .5 * (np.sin(s * 34) > 0)) if kind == "fern" else .17 * np.sin(np.pi * np.clip(s * .92 + .06, 0, 1)); h = d < w; a |= h; t[h] = .35 + .5 * s[h] + .12 * (i % 2)
    return np.dstack([ramp(t, *c), a * 255.])


def rings(W, u, v, rng): q = np.hypot(u - u.max() / 2, v - v.max() / 2); return ramp(.62 + .25 * np.sin(q * 150) - .5 * (q > .072), "553724", "946a46", "c79a62", "d9b877")


WOOD2 = ("23160f", "3a2418", "553724", "744d32")


def pot(m, x, z, r, h, c, plant=None, y=0.):
    m.lathe((x, y, z), [(r * .62, 0), (r * .95, h * .38), (r, h * .62), (r * .7, h * .92), (r * .78, h)], glaze, n=8, c=c); m.disc((x, y + h * .93, z), [(x + r * .7 * np.sin(a), y + h * .93, z + r * .7 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]], dark)
    if plant:
        k, s = plant
        for a in (0.25, 1.35, 2.4): d = np.array([np.cos(a), 0, np.sin(a)]) * s / 2; b = np.array([x, y + h * .9, z]); m.quad(b - d, b + d, b + d + (0, s, 0), b - d + (0, s, 0), leaf, kind=k, group="leaf", N=np.array([0, .8, .6]))


def build():
    from house_kit import rubble
    m = Model("shop", 3); DADO = .82                                             # lime-plastered walls over a dry-stone skirt; posts and level tie beams only, no braces
    # plinth and steps
    m.box(-X - .14, 0, -Z - .14, X + .14, PL, Z + .14, stone, "FBLRT"); m.box(-.95, 0, Z + .14, .95, PL * .5, Z + .44, stone, "FLRT", w=.63)
    # front wall in pieces, door niche
    D, DT = .78, PL + 2.55
    for a, b in ((-X, -D), (D, X)): m.quad((a, PL, Z), (b, PL, Z), (b, E, Z), (a, E, Z), plaster)
    m.quad((-D, DT, Z), (D, DT, Z), (D, E, Z), (-D, E, Z), plaster); nb = Z - 1.05
    for a, b in ((-X, -D), (D, X)): m.box(a, PL, Z - .05, b, DADO, Z + .06, rubble, "FT")
    m.box(-X, PL, -Z - .06, X, DADO, -Z + .05, rubble, "BT"); m.box(X - .05, PL, -Z, X + .06, DADO, Z, rubble, "RT"); m.box(-X - .06, PL, -Z, -X + .05, DADO, Z, rubble, "LT")
    m.quad((-D, PL, nb), (D, PL, nb), (D, DT, nb), (-D, DT, nb), dark); m.quad((-D, PL, Z), (-D, PL, nb), (-D, DT, nb), (-D, DT, Z), dark, c="2b1f18"); m.quad((D, PL, nb), (D, PL, Z), (D, DT, Z), (D, DT, nb), dark, c="2b1f18"); m.quad((-D, PL + .005, Z), (D, PL + .005, Z), (D, PL + .005, nb), (-D, PL + .005, nb), wood, along=1); m.quad((-D, DT, nb), (D, DT, nb), (D, DT, Z), (-D, DT, Z), dark)
    # shelves with jars, counter
    r = np.random.default_rng(6); cols = [("2f656d", "478488", "7fb0a8", "c7ddd0"), ("3a2418", "744d32", "a5643c", "d9a066"), ("6b6152", "ab9d84", "ded3b7", "f2ead2"), ("2b3845", "3e4f5d", "748992", "a9b7b4")]
    for y in (1.12, 1.56, 2.0):
        m.box(-D, y, nb, D, y + .045, nb + .3, wood, "FT", tone=.05); x = -D + .16
        while x < D - .1: q = r.uniform(.055, .095); hh = r.uniform(.16, .30); m.lathe((x, y + .045, nb + .16), [(q * .7, 0), (q, hh * .45), (q * .45, hh * .85), (q * .6, hh)], glaze, n=6, c=cols[r.integers(4)]); x += q * 2 + r.uniform(.03, .1)
    m.box(-.1, PL, Z - .75, D, PL + .82, Z - .42, wood, "FLT", along=0, c=WOOD2); m.box(-.16, PL + .82, Z - .80, D, PL + .88, Z - .37, wood, "FLT")
    for x, c in ((.12, 0), (.36, 1), (.60, 2)): m.lathe((x, PL + .88, Z - .58), [(.07, 0), (.12, .05), (.13, .08)], glaze, n=7, c=cols[c])
    # curtain drawn to the left
    P = []
    for t in np.linspace(0, 1, 7):
        w = .95 - .62 * np.sin(np.pi * min(t * 1.35, 1) * .5) ** 2 + (.12 * (t - .74) if t > .74 else 0); P.append([(-D + .05 + w * s, DT - .1 - 2.0 * t, Z - .10 + .045 * np.sin(s * 15 + t * 2)) for s in np.linspace(0, 1, 9)])
    m.sheet(P, cloth, smooth=True, group="cloth"); m.beam((-D, DT - .08, Z - .1), (D, DT - .08, Z - .1), .04, .04, wood)
    # timber frame, front and back
    for zz, s in ((Z, 1), (-Z, -1)):
        for x in (-X, X) if s < 0 else (-X, -D - .08, D + .08, X): m.box(x - .085, PL, zz - .085, x + .085, E, zz + .085, wood, "FBLR", along=0, tone=-.05); m.box(x - .13, PL, zz - .13, x + .13, PL + .14, zz + .13, stone, "FBLRT", w=2, h=2)
        m.box(-X - .1, E - .17, zz - .07, X + .1, E, zz + .07, wood, "FBT", tone=-.12)
        for x in np.linspace(-X, X, 6): m.box(x - .06, E - .06, zz - .1, x + .06, E + .04, zz + s * .26 if s > 0 else zz + .1, wood, "FBLRD", tone=-.1) if s > 0 else m.box(x - .06, E - .06, zz - .26, x + .06, E + .04, zz + .1, wood, "BLRD", tone=-.1)
    for x in (-D - .08, D + .08, -X, X): m.box(x - .2, E - .30, Z + .03, x + .2, E - .17, Z + .15, wood, "FLRD", tone=.02); m.box(x - .1, E - .40, Z + .03, x + .1, E - .30, Z + .14, wood, "FLRD", tone=.02)
    m.box(-D - .5, DT, Z + .02, D + .5, DT + .13, Z + .15, wood, "FLRTD", tone=-.1)
    # upright-bar windows
    for cx in (-2.12, 2.12):
        w, y0, y1 = .50, 1.18, 2.08; m.quad((cx - w, y0, Z + .012), (cx + w, y0, Z + .012), (cx + w, y1, Z + .012), (cx - w, y1, Z + .012), dark)
        for y in (y0, y1): m.box(cx - w - .2, y - .05, Z, cx + w + .2, y + .05, Z + .09, wood, "FLRTD", tone=.12)
        for x in (cx - w, cx + w): m.box(x - .05, y0 - .16, Z, x + .05, y1 + .16, Z + .08, wood, "FLRT", along=0, tone=.12)
        for x in np.linspace(cx - w, cx + w, 9)[1:-1]: m.box(x - .021, y0, Z + .012, x + .021, y1, Z + .05, wood, "FLR", along=0, tone=.1)
    # back wall; gables plastered, the frame shows only in the triangle above the wall top
    m.quad((X, PL, -Z), (-X, PL, -Z), (-X, E, -Z), (X, E, -Z), plaster)
    for s in (-1, 1):
        g = lambda z: RY + (EY - RY) * abs(z) / EZ - .13 * np.sin(np.pi * abs(z) / EZ) - .06; zs = np.linspace(-Z, Z, 5); ring = [(s * X, PL, -Z), *[(s * X, g(z), z) for z in zs], (s * X, PL, Z)]; ring = ring if s > 0 else ring[::-1]; m.disc((s * X, 1.9, 0), ring, plaster)
        o = s * (X + .02); B = lambda a, b, w=.12: m.beam((o, *a), (o, *b), .09, w, wood, tone=-.02) if a[1] != b[1] else m.box(o - .045, a[0], a[1] - w / 2, o + .045, b[0], a[1] + w / 2, wood, "FBLR", along=0, tone=-.02)
        B((E - .08, 0), (g(0) - .02, 0), .13); B((E - .08, -Z), (E - .08, Z), .16); B((3.62, -.86), (3.62, .86), .12)
        for z in (-.72, .72): B((E, z), (3.62, z), .10)
        if s > 0:
            m.quad((o + .005, 1.85, 1.0), (o + .005, 1.85, .42), (o + .005, 2.5, .42), (o + .005, 2.5, 1.0), dark)
            for z in (1.0, .81, .61, .42): m.box(o, 1.80, z - .025, o + .06, 2.55, z + .025, wood, "RFB", along=0, tone=.1)
            for y in (1.82, 2.5): m.box(o, y - .03, .36, o + .07, y + .03, 1.06, wood, "RTDFB", tone=.1)
        # the hanging fish under the ridge
        fx = s * (RX + .015); f = [(fx, RY - .16, .13), (fx, RY - .16, -.13), (fx, RY - .42, -.11), (fx, RY - .60, 0), (fx, RY - .42, .11)]; m.disc((fx, RY - .36, 0), f if s > 0 else f[::-1], wood, tone=.05)
    # roof: pan tiles as a sheet, cover tiles as half round ribs with end caps
    for sd in (1, -1):
        xs = np.linspace(-RX, RX, 11); xs = xs if sd > 0 else xs[::-1]; ts = np.linspace(0, 1, 6); m.sheet([[slope(x, t, sd) for x in xs] for t in ts], pan, smooth=True); m.sheet([[slope(x, 1, sd) for x in xs], [slope(x, 1, sd, -.10) for x in xs]], wood, tone=-.2, smooth=True); m.sheet([[slope(x, t, sd, -.1) for x in xs[::-1]] for t in (0, 1)], wood, tone=-.3, dens=.5, smooth=True)
        n = 26
        for i in range(n + 1):
            x = -RX + .03 + (2 * RX - .06) * i / n; an = np.linspace(np.pi, 0, 5) if sd > 0 else np.linspace(0, np.pi, 5); r_ = .082; P = [[slope(x + r_ * np.cos(a), t, sd, .005 + r_ * 1.05 * np.sin(a)) for a in an] for t in np.linspace(.02, 1.012, 5)]; m.sheet(P, tube_tile, smooth=True)
            c = slope(x, 1.014, sd, .035); ring = [c + np.array([.085 * np.cos(a) * sd, .085 * np.sin(a), .004 * sd]) for a in np.linspace(0, 2 * np.pi, 7)[:-1]]; m.disc(c + (0, 0, .004 * sd), ring, plain, c="566a76", k=.2)
    # ridge, owl tails curling inwards
    m.box(-RX, RY - .08, -.13, RX, RY + .10, .13, plain, "FBLR", c="3e4f5d", k=.18); m.box(-RX - .02, RY + .10, -.17, RX + .02, RY + .17, .17, plain, "FBLRTD", c="65798a", k=.14); m.box(-RX, RY + .17, -.10, RX, RY + .27, .10, plain, "FBLRT", c="566a76", k=.18)
    for s in (-1, 1):
        q = [(RX - .10, RY + .12), (RX - .02, RY + .36), (RX - .04, RY + .58), (RX - .18, RY + .72), (RX - .34, RY + .70), (RX - .40, RY + .60)]; m.tube([(s * a, b, 0) for a, b in q], [.17, .15, .115, .085, .06, .03], plain, n=6, squash=.75, c="4a5a66", k=.2)
    # life round the shop: jars and plants at the front, firewood and a ladder at the gable
    T = ("553724", "98591c", "c77f2c", "e0a348"); R_ = ("3a2418", "7c2e25", "a5643c", "d9a066"); G = ("3e4f5d", "566a76", "868b89", "c7ddd0"); f = Z + .42
    pot(m, -3.15, f, .24, .36, R_, ("broad", .85)); pot(m, -2.72, f + .12, .15, .22, T, ("fern", .42)); pot(m, -1.35, f - .02, .16, .30, T); pot(m, 1.22, f, .19, .32, T, ("fern", .95)); pot(m, 1.78, f + .02, .27, .42, G); pot(m, 2.32, f + .05, .22, .38, R_); pot(m, 2.95, f, .27, .36, R_, ("broad", 1.0))
    k = np.random.default_rng(3)
    for row, cnt in ((0, 6), (1, 5), (2, 4)):
        for i in range(cnt): z = -1.15 + i * .19 + row * .095; y = .1 + row * .165; m.tube([(X + .17, y, z), (X + .72 + k.uniform(-.05, .05), y, z)], .088, wood, n=6, end=rings, along=0, tone=k.uniform(-.1, .15), c=("553724", "744d32", "946a46", "c79a62"))
    for z in (.98, 1.30): m.beam((X + .62, .0, z), (X + .16, 2.5, z), .05, .06, wood, tone=.2)
    for i in range(7): t = .1 + i * .13; m.beam((X + .62 - .46 * t, 2.5 * t, .96), (X + .62 - .46 * t, 2.5 * t, 1.32), .04, .04, wood, tone=.2)
    os.makedirs("out/models/shop", exist_ok=True); m.bake("out/models/shop/shop.glb"); return m


if __name__ == "__main__": build()
