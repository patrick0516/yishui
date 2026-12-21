# -*- coding: utf-8 -*-
"""Stone pier, plank jetty, two fishing boats, lamp post (scripted low-poly models). Pier and jetty: y = 0 is the walking level, the sea
lies about 0.75 m lower. Boats: y = 0 is the waterline, bow towards +x."""
import sys
from house_kit import *
from model_houses import bamboo
SEA = -.75


def tide(W): return np.clip((SEA + .55 - W[..., 1]) / .5 + .25 * nz(W, 2, 7), 0, 1)
def wetstone(W, u, v, rng, h=.25, w=.72):
    r = np.floor(-W[..., 1] / h); q = u / w + .5 * (r % 2) + .13 * r; j = rnd(np.floor(q) * 12.9 + r * 78.2); e = np.minimum(np.minimum(q % 1, 1 - q % 1) * w, np.minimum(-W[..., 1] % h, h - (-W[..., 1] % h))); k = tide(W)
    c = ramp(.62 + .30 * (j - .5) + .24 * nz(W, 5, 1, 3) - .36 * (e < .018) - .36 * k, "2b2622", "3a3f42", "4a5a4a", "6b6152", "8d816c", "ab9d84"); g = (nz(W, 2.4, 3, 3) + .5 * k > .42); c[g] = c[g] * .45 + ramp(.5 + .5 * nz(W, 9, 4), "233a26", "2f3b22", "44522a")[g] * .55
    b = (nz(W, 13, 21, 1) + .5 * nz(W, 2.2, 22) > .62) & (W[..., 1] < SEA + .34) & (W[..., 1] > SEA - .1); c[b] = C3("c7ba9d"); return c                          # barnacles along the tide line
def deck(W, u, v, rng): ed = np.minimum(v, v.max() - v); return slab(W, u, v, rng, L=.95, w=.57, c=("3a3833", "4a4843", "6b6152", "8d816c", "ab9d84"), wet=lambda W: np.clip((.20 - ed) / .16 + .5 * nz(W, 3, 8), 0, 1))
def weed(W, u, v, rng): h, w = u.shape; y, x = np.mgrid[0:h, 0:w]; r = rnd(x * 12.9 + 3); return np.dstack([ramp(.6 - .5 * y / h + .2 * nz(W, 9, 1), "1d3322", "2f3b22", "44522a", "5c6b32"), ((y / h < .3 + .7 * r) & (rnd(x * 5.1) > .35)) * 255.])


def bollard(m, x, z, r=.085, h=.52, ropes=True, c=OLD, yb=-.2):
    m.tube([(x, yb, z), (x + .01, h * .6, z), (x, h, z)], [r * 1.08, r, r * 1.05], wood, n=7, along=0, c=c, end=rings)
    if ropes: [m.tube([(x + (r + .022) * np.cos(t), h * .52 + i * .042 + .012 * np.sin(t), z + (r + .022) * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 9)], .022, rope, n=5, cap=False) for i in range(3)]


def stone_pier():
    """12 x 2 cells, runs along x"""
    m = Model("stone_pier", 4); L, Wd, D = 6 * .85, .85, -1.55; b = .16
    for k in (-1, 1):
        for a, c in ((-L, 0), (0, L)):
            q = [(a, D, k * (Wd + b)), (c, D, k * (Wd + b)), (c, -.12, k * (Wd - .02)), (a, -.12, k * (Wd - .02))]; m.quad(*(q if k > 0 else [q[1], q[0], q[3], q[2]]), wetstone)
            m.box(a, -.12, min(k * (Wd - .3), k * (Wd + .04)), c, 0, max(k * (Wd - .3), k * (Wd + .04)), slab, "FD" if k > 0 else "BD", L=.95, w=.3, c=("3a3833", "4a4843", "6b6152", "8d816c", "ab9d84"))
    for a, c in ((-L, 0), (0, L)): m.quad((a, 0, Wd + .04), (c, 0, Wd + .04), (c, 0, -Wd - .04), (a, 0, -Wd - .04), deck)
    m.quad((L + b, D, Wd + b), (L + b, D, -Wd - b), (L, 0, -Wd - .04), (L, 0, Wd + .04), wetstone); m.quad((-L, D, -Wd - b), (-L, D, Wd + b), (-L, 0, Wd + .04), (-L, 0, -Wd - .04), wetstone)
    r = np.random.default_rng(3)
    for i, x in enumerate((-3.83, -1.28, 1.28, 3.83)):                                                    # a post every three cells, both sides
        for k in (-1, 1): bollard(m, x + r.uniform(-.06, .06), k * .70, ropes=(i + (k > 0)) % 2 == 0)
    for i in range(16):                                                                                  # fallen stones and weed at the foot
        x, k = r.uniform(-L + .3, L - .2), (-1, 1)[i % 2]; pebble(m, (x, SEA - .28, k * (Wd + .26)), r.uniform(.2, .32), .9, r, j=-.28)
    for i in range(14): x, k = -L + .4 + i * .72 + r.uniform(-.2, .2), 1 if i % 3 else -1; s = r.uniform(.3, .55); y0 = SEA + r.uniform(-.02, .2); z = lambda y: k * (Wd + .02 + (b + .02) * (-.12 - y) / (D + .12) * -1 + .02); m.quad((x, y0 - .3, z(y0 - .3) + .02 * k), (x + s, y0 - .3, z(y0 - .3) + .02 * k), (x + s, y0, z(y0)), (x, y0, z(y0)), weed, group="leaf")
    for x, z, s in ((-4.4, .84, .22), (.4, -.8, .2), (2.7, .86, .2)): tuft(m, x, z, s)
    # worn landing steps along the south side, for getting into a boat
    for i in range(3): x0, y = -2.75 + .32 * i, -.17 * (i + 1); m.box(x0, D, Wd, x0 + .32 if i < 2 else x0 + .8, y, Wd + .44, wetstone, "FR" if i < 2 else "FR"); m.quad((x0, y, Wd + .44), (x0 + (.32 if i < 2 else .8), y, Wd + .44), (x0 + (.32 if i < 2 else .8), y, Wd), (x0, y, Wd), slab, L=2, w=2, c=("3a3833", "4a4843", "6b6152", "8d816c"))
    m.quad((-2.75, D, Wd), (-2.75, D, Wd + .44), (-2.75, -.17, Wd + .44), (-2.75, -.17, Wd), wetstone)
    return save(m, "stone_pier")


def jetty():
    """6 x 2 cells, runs along x"""
    m = Model("wood_jetty", 6); r = np.random.default_rng(9); L, Wd = 3 * .85, .80; G = ("3a3833", "553724", "836b4b", "ab9d84"); x = -L; i = 0
    while x < L - .05:                                                                                  # planks of uneven width and length, one gone, one new
        w = min(r.uniform(.17, .26), L - x); a, b = Wd + r.uniform(-.06, .08), Wd + r.uniform(-.06, .08); y = r.uniform(-.012, .012); new = i in (6, 15)
        if i != 10:
            i0 = len(m.S); m.box(0, -.055, -a, w - .018, 0, b, wood, "FBLR", c=G, along=1); m.quad((0, 0, b), (w - .018, 0, b), (w - .018, 0, -a), (0, 0, -a), greywood, c=("553724", "946a46", "b58c60", "c7a56c") if new else G, tone=r.uniform(-.12, .14)); move(m, i0, rot("x", r.uniform(-.8, .8)), (x, y, 0))
        x += w; i += 1
    for k in (-1, 1): m.tube([(-L, -.14, k * .58), (0, -.15, k * .58), (L + .08, -.14, k * .58)], .085, wood, n=6, along=0, c=LOG)
    for i, x in enumerate((-2.2, -.75, .75, 2.32)):
        for k in (-1, 1): h = (.05, .62, .10, .78)[i] if k > 0 else (.55, .06, .70, .72)[i]; m.tube([(x, -1.6, k * .90), (x + .02, -.6, k * .885), (x, h, k * .875)], [.10, .09, .08], pile, n=7, end=rings)
        m.beam((x, -.26, -.98), (x, -.26, .98), .11, .13, wood, c=LOG); m.beam((x + .03, -1.15, -.88), (x + .03, -.35, .88), .06, .09, pile)
    P = [(.75, .52, -.875), (1.2, .30, -.89), (1.75, .33, -.89), (2.32, .56, -.875)]; m.tube(P, .022, rope, n=5, cap=False)
    for x, k, h in ((2.32, 1, .60), (-.75, 1, .45)): [m.tube([(x + .105 * np.cos(t), h - .16 + j * .042, k * .875 + .105 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 9)], .021, rope, n=5, cap=False) for j in range(3)]
    for z in (-.28, .28): m.tube([(L + .12, -1.4, z), (L + .09, .28, z)], .036, wood, n=5, along=0, c=LOG)
    for y in (-1.0, -.72, -.44, -.16): m.tube([(L + .11, y, -.32), (L + .11, y, .32)], .026, wood, n=5, along=0, c=LOG)
    return save(m, "wood_jetty")


def greywood(W, u, v, rng, tone=0., c=GREY): o = wood(W, u, v, rng, along=0, tone=tone, c=c); q = (np.abs(np.abs(W[..., 2]) - .58) < .03) & (np.abs(u - u.max() / 2) < .03); o[q] = C3("2b2622"); m = nz(W, 1.8, 5, 3) > .5; o[m] = o[m] * .5 + C3("5c6b32") * .5; return o
def pile(W, u, v, rng, **_): k = tide(W); o = ramp(.60 + .35 * nz(np.dstack([u * 14, v * 1.3, u * 0]), 1, 3) - .45 * k, "1d1512", "2f3b22", "553724", "744d32", "946a46"); b = (nz(W, 14, 21, 1) > .45) & (W[..., 1] < SEA + .3) & (W[..., 1] > SEA - .1); o[b] = C3("c7ba9d"); return o


# ---------------------------------------------------------------------- boats
def hull(m, L, B, bow, stern, mid, c, eye=True, band=None, D=-.24):
    """broad Tang coastal boat: flat bottom, square raking bow and higher square stern, plank strakes. returns inner floor level, half beam and sheer"""
    n = 13; xs = np.linspace(-1, 1, n)
    hb = lambda t: B / 2 * (1 - (.52 if t > 0 else .30) * abs(t) ** 2.6); sh = lambda t: mid + (bow - mid) * max(t, 0) ** 2.2 + (stern - mid) * max(-t, 0) ** 2.4; kl = lambda t: D + (.62 * bow if t > 0 else .55 * stern) * abs(t) ** 3.2; X = lambda t: L / 2 * t
    def sec(t, k): b, s, y = hb(t), sh(t), kl(t); return [A(X(t), s, k * b), A(X(t) * .985, y + (s - y) * .52, k * b * .93), A(X(t) * .96, y + (s - y) * .16, k * b * .74), A(X(t) * .95, y, k * b * .52)]
    def side(W, u, v, rng, k=1):
        y = v / v.max(); st = np.floor(y * 4); j = rnd(st * 12.9 + np.floor(u / 1.35 + st * .43) * 7.7); q = nz(np.dstack([u * 1.4, v * 22, u * 0]), 1, 3); o = ramp(.56 + .3 * (j - .5) + .34 * q, *c); g = (y * 4 % 1 < .13) & (y > .1); o[g] = C3("1d1512"); wl = np.clip((.16 - W[..., 1]) / .14 + .4 * nz(W, 3, 3), 0, 1)[..., None]; o = o * (1 - .42 * wl) + C3("2f3b22") * .32 * wl
        if band: z = (y < .15); o[z] = C3(band) * (1 + .14 * nz(W, 5, 2))[z][..., None]
        if eye:
            ex = L * .385; ey = .56 * sh(.77) + .44 * kl(.77) + .06; a = (W[..., 0] - ex) / .155; b_ = (W[..., 1] - ey - .10 * a * .3) / .088; q2 = a * a + b_ * b_; o[q2 < 1.75] = C3("1d1512"); o[q2 < 1.0] = C3("f2ead2"); p = ((W[..., 0] - ex - .03) / .062) ** 2 + ((W[..., 1] - ey - .005) / .066) ** 2; o[p < 1] = C3("1d1512")
        return o
    for k in (1, -1): S = [sec(t, k) for t in (xs if k > 0 else xs[::-1])]; m.sheet([[s[i] for s in S] for i in range(4)], side, smooth=True, k=k)
    m.sheet([[sec(t, 1)[3] for t in xs], [sec(t, -1)[3] for t in xs]], wood, c=OLD)
    IN = .045; fl = lambda t: max(kl(t) + .10, .045); Q = np.linspace(-.93, .93, 9)
    for k in (1, -1): S = [(A(X(t), sh(t), k * (hb(t) - IN)), A(X(t), fl(t), k * (hb(t) * .74))) for t in (Q[::-1] if k > 0 else Q)]; m.sheet([[s[i] for s in S] for i in (0, 1)], planks, along=1, w=.12, tone=-.12, c=c, smooth=True)
    m.sheet([[A(X(t), fl(t), -hb(t) * .74) for t in Q], [A(X(t), fl(t), hb(t) * .74) for t in Q]], planks, w=.16, along=1, tone=-.05, c=c, smooth=True)
    for e, k in ((1, 1), (-1, -1)):                                                                       # square ends: outer board, inner board, cap
        a, b = sec(e, 1), sec(e, -1); T = [[b[i], a[i]] if e < 0 else [a[i], b[i]] for i in range(4)]; m.sheet(T, planks, along=1, w=.12, c=c, smooth=True); t = e * .93; q = [A(X(t), sh(t), -hb(t) + IN), A(X(t), sh(t), hb(t) - IN), A(X(t), fl(t), hb(t) * .74), A(X(t), fl(t), -hb(t) * .74)]; m.quad(*([q[2], q[3], q[0], q[1]] if e < 0 else [q[3], q[2], q[1], q[0]]), planks, along=1, w=.12, tone=-.12, c=c)
        m.sheet([[A(X(.93 * e), sh(.93 * e) + .02, k * (hb(.93 * e) + .02)), A(X(.93 * e), sh(.93 * e) + .02, -k * (hb(.93 * e) + .02))], [A(X(e) + .05 * e, sh(e) + .03, k * (hb(e) + .03)), A(X(e) + .05 * e, sh(e) + .03, -k * (hb(e) + .03))]], wood, c=c, tone=.1) if e > 0 else m.sheet([[A(X(.93 * e), sh(.93 * e) + .02, -(hb(.93 * e) + .02)), A(X(.93 * e), sh(.93 * e) + .02, hb(.93 * e) + .02)], [A(X(e) - .05, sh(e) + .03, -(hb(e) + .03)), A(X(e) - .05, sh(e) + .03, hb(e) + .03)]], wood, c=c, tone=.1)
        m.beam((X(e) + .02 * e, sh(e), -hb(e) - .06), (X(e) + .02 * e, sh(e), hb(e) + .06), .09, .10, wood, c=c, tone=.12)
    for k in (1, -1):                                                                                     # gunwale and a rubbing strake
        for a, b in zip(xs, xs[1:]): pa, pb = (A(X(t), sh(t) + .012, k * (hb(t) - .01)) for t in (a, b)); m.beam(pa, pb, .085, .06, wood, c=c, tone=.16)
    return fl, hb, sh


def thwart(m, x, hb, sh, L, c, y=-.05): t = 2 * x / L; m.beam((x, sh(t) + y, -hb(t) + .03), (x, sh(t) + y, hb(t) - .03), .17, .045, wood, c=c, tone=.12)
def mat_weave(W, u, v, rng, c=("66523a", "836b4b", "a0855e", "c7a56c"), old=.0): a = (np.floor(u / .08) + np.floor(v / .08)) % 2; q = np.where(a > 0, u % .08 < .02, v % .08 < .02); return ramp(.56 + .10 * a - .26 * q + .30 * nz(W, 2.2, 1, 3) - old, *c)


def boat_a():
    """with a woven bamboo canopy, stern oar, nets; the older, darker boat"""
    m = Model("fishing_boat_a", 4); L, B = 4.25, 1.30; c = ("23160f", "3a2418", "553724", "836b4b"); fl, hb, sh = hull(m, L, B, .66, .86, .40, c, band="3e4f5d"); f = .05
    for x in (1.30, .82, -1.02): thwart(m, x, hb, sh, L, c)
    # canopy: three overlapping mats on bamboo hoops
    for i, (a, b, R) in enumerate(((-.92, -.18, .58), (-.30, .44, .61), (.32, .70, .575))):
        an = np.linspace(0, np.pi, 9); hoop = lambda x, q: [A(x, .36 + 1.32 * .62 * q * np.sin(t), q * np.cos(t)) for t in an]; m.sheet([hoop(b, R), hoop((a + b) / 2, R + .012), hoop(a, R)], mat_weave, smooth=True, group="cloth", old=.06 * i); [m.tube(hoop(x, R + .012), .02, bamboo, n=5, cap=False) for x in (a + .02, b - .02)]
    for t in (.55, np.pi / 2, np.pi - .55): m.tube([(-.95, .36 + .82 * .61 * np.sin(t) + .035, .62 * np.cos(t)), (.73, .36 + .82 * .61 * np.sin(t) + .035, .62 * np.cos(t))], .018, bamboo, n=5)
    # long sculling oar over the stern, bow lantern pole left empty, net heap, creels, rope
    m.tube([(-1.35, 1.06, .16), (-2.0, .88, .22), (-3.0, .20, .30)], [.028, .034, .03], wood, n=6, along=0, c=GREY); i0 = len(m.S); m.box(-.5, -.012, -.075, .5, .012, .075, wood, "FBLRTD", c=GREY); move(m, i0, rot("z", 34), (-3.18, .06, .315)); m.beam((-1.98, .80, .22), (-1.98, .98, .22), .05, .05, wood, up=(0, 0, 1), c=c)
    an = np.linspace(0, 2 * np.pi, 13); m.sheet([[A(1.06 + .22 * q * np.sin(t), f + .40 * e + .02, .02 + .42 * q * np.cos(t)) for t in an] for q, e in ((.02, 1), (.5, .92), (.85, .55), (1, .0))], heap, smooth=True); floats(m, [(.92, .30, -.34), (1.05, .36, 0), (.95, .30, .34)], .06, ("744d32", "a5643c"))
    creel(m, -1.30, f, .20, .17, .30, lid=True); creel(m, -1.36, f + .05, -.20, .15, .27, yaw=60); coil(m, 1.66, .0, .15, 3, .44)
    return save(m, "fishing_boat_a")


def boat_b():
    """open boat with one short mast and a furled mat sail; newer, warmer timber"""
    m = Model("fishing_boat_b", 5); L, B = 4.25, 1.24; c = ("3a2418", "553724", "946a46", "b58c60"); fl, hb, sh = hull(m, L, B, .60, .74, .36, c, band="7c2e25"); f = .05
    for x in (1.42, .62, -.45, -1.25): thwart(m, x, hb, sh, L, c)
    x = .62; m.tube([(x, f, 0), (x - .02, 1.4, 0), (x - .06, 3.05, 0)], [.065, .056, .036], wood, n=7, along=0, c=LOG); m.box(x - .13, .26, -.13, x + .13, .36, .13, wood, "FBLRT", c=c)
    # furled mat sail lying along its yard, battens showing, tied at five points
    a, b = A(.86, 1.02, .10), A(-1.66, 1.28, .16); d = (b - a) / np.linalg.norm(b - a); P = [a + (b - a) * t for t in np.linspace(0, 1, 8)]; m.tube([p + (0, .012 * np.sin(i * 2.1), 0) for i, p in enumerate(P)], [.09, .125, .14, .135, .145, .13, .12, .08], furled, n=9); m.tube([a - d * .15 + (0, .15, 0), b + d * .15 + (0, .15, 0)], .03, bamboo, n=6); m.tube([a - d * .1 + (0, -.12, .02), b + d * .1 + (0, -.12, .02)], .024, bamboo, n=6)
    for t in (.08, .29, .5, .71, .92): p = a + (b - a) * t; m.tube([p + (0, .185 * np.sin(q), .155 * np.cos(q)) for q in np.linspace(0, 2 * np.pi, 9)], .016, rope, n=4, cap=False)
    m.beam((-1.52, .55, .15), (-1.60, 1.12, .15), .05, .05, wood, up=(0, 0, 1), c=LOG); m.beam((-1.52, .55, -.15), (-1.60, 1.16, .20), .045, .045, wood, up=(0, 0, 1), c=LOG)
    for p, q in (((x - .06, 2.98, 0), (2.02, .60, 0)), ((x - .06, 2.98, 0), (-1.70, .60, -.42)), ((x - .06, 2.98, 0), (-1.55, 1.42, .16)), ((x - .05, 2.9, 0), (.45, .38, -.55))): m.tube([p, (A(*p) + A(*q)) / 2 + (0, -.05, 0), q], .012, rope, n=4, cap=False)
    m.quad((x - .06, 2.80, .002), (x - .52, 2.74, .10), (x - .50, 2.96, .12), (x - .06, 3.0, .002), lambda W, u, v, rng: np.dstack([ramp(.5 + .3 * np.sin(u * 14) + .1 * nz(W, 9, 1), "5d1f1c", "7c2e25", "a5443a"), (v < v.max() * (.55 + .42 * (1 - u / u.max())) + .02) * 255.]), group="leafcloth")
    # two oars shipped, fish basket, coil, folded blue net over the side
    for k in (-1, 1): m.tube([(-1.1, .42, k * .30), (1.5, .50, k * .22)], .024, wood, n=6, along=0, c=GREY); m.box(1.10, .49, k * .25 - .06, 1.66, .515, k * .25 + .06, wood, "FBLRTD", c=GREY)
    from model_props import basket
    basket(m, .12, f, -.02, .25, .22, 8, ("3e4f5d", "748992", "a9b7b4", "c7ddd0"), np.random.default_rng(1)); creel(m, -.86, f, .18, .17, .30, yaw=20); coil(m, 1.70, .0, .16, 4, .40)
    m.sheet([[A(q, y, z + .012 * np.sin(q * 30)) for q in np.linspace(-1.12, -.42, 9)] for y, z in ((.12, .30), (.41, .54), (.43, .60), (.26, .615), (.08, .585))], net, smooth=True, group="leafcloth", c=("23323e", "3e4f5d", "566a76", "748992"), fold=.05)
    return save(m, "fishing_boat_b")


def furled(W, u, v, rng): o = mat_weave(W, u, v, rng, c=("553724", "744d32", "946a46", "b58c60")); g = np.abs((u / u.max() * 5) % 1 - .5) < .08; o[g] *= .55; return o


# ---------------------------------------------------------------------- lamp post
def lantern(m, x, y, z, r=.17, lit=True, tilt=None):
    i0 = len(m.S); c = ("c77f2c", "e0a348", "f2c974", "f7e3a6") if lit else ("6b6152", "8d816c", "ab9d84", "c7ba9d"); m.lathe((0, -.46, 0), [(r * .55, .03), (r * .92, .09), (r, .19), (r * .92, .29), (r * .55, .35)], lampskin, n=10, group="glow" if lit else "body", c=c); [m.lathe((0, -.46, 0), [(r * .60, a), (r * .60, a + .045)], plain, n=8, c="2b1f18") for a in (0, .335)]; m.disc((0, -.08, 0), [A(r * .6 * np.sin(a), -.08, r * .6 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]], plain, c="2b1f18")
    m.tube([(0, -.09, 0), (0, 0, 0)], .010, plain, n=4, cap=False, c="66523a"); m.tube([(0, -.46, 0), (.01, -.66, 0)], [.018, .010], plain, n=4, cap=False, c="7c2e25"); move(m, i0, rot("z", tilt) if tilt else None, (x, y, z))
def lampskin(W, u, v, rng, c=()): return ramp(.62 + .26 * np.cos((v / v.max() - .5) * 2.6) - .24 * ((u / u.max() * 8) % 1 < .13) + .06 * nz(W, 9, 1) - .12, *c)
def lacquer(W, u, v, rng, along=1, **_): a, b = (u, v) if along else (v, u); o = ramp(.42 + .5 * nz(np.dstack([a * 1.2, b * 14, u * 0]), 1, 3) + .25 * np.exp(-((b / b.max() - .3) / .12) ** 2), "15151a", "1d1512", "2b2622", "4a4843"); w = nz(W * [1, .6, 1], 3, 5, 3) > .50; o[w] = C3("553724"); return o


def lamp(state="empty"):
    """black-lacquered post, five hooks, 5.1 m, standing on its own block at the end of the pier"""
    n = {"empty": "lamp_post", "lit": "lamp_post_lit", "fallen": "lamp_post_fallen"}[state]; m = Model(n, 3)
    m.box(-.42, -1.55, -.42, .42, .02, .42, wetstone, "FBLR"); m.quad((-.42, .02, .42), (.42, .02, .42), (.42, .02, -.42), (-.42, .02, -.42), slab, L=2, w=2)
    for k in (-1, 1): m.box(k * .20 - .07, .02, -.15, k * .20 + .07, .78, .15, stone, "FBLRT", w=2, h=2); m.box(k * .20 - .055, .78, -.12, k * .20 + .055, .85, .12, stone, "FBLRT", w=2, h=2)
    for y in (.30, .62): m.tube([(-.32, y, 0), (.32, y, 0)], .032, plain, n=6, c="4a4843")
    hooks = [(-.95, 3.62, 0), (.95, 3.62, 0), (-.62, 4.50, 0), (.62, 4.50, 0), (0, 4.12, .62)]; cut = 1.05 if state == "fallen" else 0; i0 = len(m.S)
    def top():
        m.tube([(0, cut or .02, 0), (0, 2.6, 0), (0, 4.86, 0)], [.118, .105, .085], lacquer, n=8, along=0)
        for y in (1.55, 3.05): m.tube([(0, y, 0), (0, y + .09, 0)], .128, plain, n=8, c="98591c", k=.2)
        for y, a in ((3.80, .98), (4.68, .65)):
            m.beam((-a, y, 0), (a, y, 0), .085, .10, lacquer); [m.beam((k * .06, y - .42, 0), (k * a * .55, y - .04, 0), .05, .06, lacquer) for k in (-1, 1)]
            for k in (-1, 1): m.tube([(k * a, y, 0), (k * (a + .10), y + .03, 0), (k * (a + .13), y + .13, 0), (k * (a + .07), y + .19, 0)], [.045, .04, .032, .02], lacquer, n=5)
        m.beam((0, 4.30, 0), (0, 4.30, .66), .075, .09, lacquer); m.beam((0, 3.98, .06), (0, 4.27, .38), .05, .05, lacquer); m.tube([(0, 4.30, .66), (0, 4.34, .75), (0, 4.43, .73)], [.04, .034, .02], lacquer, n=5)
        for x, y, z in hooks: m.tube([(x, y + .15, z), (x, y + .03, z), (x + .035, y - .03, z), (x + .07, y + .02, z)], .015, plain, n=4, c="868b89")
        for sd in (1, -1):                                                                              # little tiled cap keeps the rain off
            a = .40; m.quad(*[(k * a * sd, y, z * sd) for k, y, z in ((-1, 4.86, .30), (1, 4.86, .30), (1, 5.05, 0), (-1, 5.05, 0))], pan, pitch=.14); m.quad(*[(-k * a * sd, y, z * sd) for k, y, z in ((-1, 4.84, .30), (1, 4.84, .30), (1, 5.0, 0), (-1, 5.0, 0))], wood, c=OLD)
        for k in (-1, 1): m.disc((k * .36, 4.92, 0), [(k * .36, 4.85, -.28 * k), (k * .36, 5.04, 0), (k * .36, 4.85, .28 * k)], wood, c=OLD)
        m.box(-.42, 5.03, -.035, .42, 5.10, .035, tileline, "FBLRT")
        if state == "lit": [lantern(m, x + .035, y - .02, z) for x, y, z in hooks]
    top()
    if state == "fallen":                                                                               # snapped above the stones, lying along the pier
        R = rot("y", 4) @ rot("z", 88.5) @ rot("y", 82); move(m, i0, R, (.62, .22, .0)); m.tube([(0, .02, 0), (.02, .8, 0), (-.03, 1.06, 0)], [.118, .117, .09], lacquer, n=8, along=0)
        for a, h in ((.3, .30), (1.7, .20), (2.9, .36), (4.4, .16), (5.4, .26)): p = A(-.03 + .06 * np.cos(a), .98, .06 * np.sin(a)); m.beam(p, p + (.05 * np.cos(a) - .06, h, .03 * np.sin(a) + .001), .04, .03, wood, c=("744d32", "946a46", "b58c60", "c7a56c"))
        r = np.random.default_rng(4)
        for x, z, t in ((-2.6, .42, 84), (-3.3, -.38, 96), (-1.7, .50, 70)): lantern(m, x, .16, z, lit=False, tilt=t)
        for i in range(9): x, z = r.uniform(-3.6, -.6), r.uniform(-.6, .6); a = r.uniform(0, 6); d = A(np.cos(a), 0, np.sin(a)) * .12; m.beam(A(x, .02, z) - d, A(x, .025, z) + d, .035, .02, wood, c=("553724", "744d32", "946a46"))
    return save(m, n)


ALL = dict(stone_pier=stone_pier, wood_jetty=jetty, fishing_boat_a=boat_a, fishing_boat_b=boat_b, lamp_post=lamp, lamp_post_lit=lambda: lamp("lit"), lamp_post_fallen=lambda: lamp("fallen"))
if __name__ == "__main__": [ALL[n]() for n in (sys.argv[1:] or ALL)]
