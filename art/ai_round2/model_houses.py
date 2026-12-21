# -*- coding: utf-8 -*-
"""Shrine, the Zheng house, the net shed (scripted low-poly models; metres, origin = middle of the footprint on the ground, front = +z)."""
import sys
from house_kit import *


def shrine():
    m = Model("shrine", 3); P, X, zf, zb = .43, 2.30, .80, -1.55; R = Roof(3.28, 2.50, 3.62, 5.12, gx=2.02, sag=.12, up=.17)
    # stone platform with a proud coping, three treads and sloping cheek stones
    m.box(-2.86, 0, -2.0, 2.86, P - .09, 1.95, stone, "FBLR", w=.62, h=.17); m.box(-2.93, P - .09, -2.07, 2.93, P, 2.02, stone, "FBLR", w=.95, h=.2); m.quad((-2.93, P, 2.02), (2.93, P, 2.02), (2.93, P, -2.07), (-2.93, P, -2.07), slab, L=.85, w=.52)
    for i, h in enumerate((.325, .217, .108)): z = 2.02 + .30 * i; m.box(-1.27, 0, z, 1.27, h, z + .30, stone, "FLR", w=.85, h=.2); m.quad((-1.27, h, z + .30), (1.27, h, z + .30), (1.27, h, z), (-1.27, h, z), slab, L=.9, w=.5)
    for k in (-1, 1): x0, x1 = sorted((k * 1.27, k * 1.50)); m.quad((x0, .05, 2.98), (x1, .05, 2.98), (x1, P, 2.02), (x0, P, 2.02), stone, w=2, h=.4); m.quad((x0, 0, 2.98), (x1, 0, 2.98), (x1, .05, 2.98), (x0, .05, 2.98), stone, w=2, h=2); [m.disc((x, .15, 2.35), ring, rubble, sz=.4) for x, ring in ((x1, [(x1, 0, 2.98), (x1, 0, 2.02), (x1, P, 2.02), (x1, .05, 2.98)]), (x0, [(x0, 0, 2.02), (x0, 0, 2.98), (x0, .05, 2.98), (x0, P, 2.02)]))]
    # brick body on a stone course, deep door bay
    D, DT, T = .66, P + 2.55, 4.25; nb = zf - .8
    for a, b in ((-X, -D), (D, X)): m.quad((a, P, zf), (b, P, zf), (b, T, zf), (a, T, zf), brick, PL=P)
    m.quad((-D, DT, zf), (D, DT, zf), (D, T, zf), (-D, T, zf), brick, PL=P); m.quad((X, P, zb), (-X, P, zb), (-X, 3.9, zb), (X, 3.9, zb), brick, PL=P)
    for k in (-1, 1): m.quad((k * X, P, zf if k > 0 else zb), (k * X, P, zb if k > 0 else zf), (k * X, 3.9, zb if k > 0 else zf), (k * X, 3.9, zf if k > 0 else zb), brick, PL=P)
    m.box(-X - .05, P, zb - .05, X + .05, P + .20, zf + .05, stone, "BLR", w=.7, h=.3); [m.box(a, P, zf, b, P + .20, zf + .05, stone, "FT", w=.7, h=.3) for a, b in ((-X - .05, -D), (D, X + .05))]
    m.quad((-D, P, nb), (D, P, nb), (D, DT, nb), (-D, DT, nb), dark); m.quad((-D, P + .004, zf), (D, P + .004, zf), (D, P + .004, nb), (-D, P + .004, nb), slab, L=.7, w=.4); m.quad((-D, DT, nb), (D, DT, nb), (D, DT, zf), (-D, DT, zf), dark)
    leafm = lambda W, u, v, rng: studs(planks(W, u, v, rng, w=.2, tone=-.06, c=OCHRE), u, v)
    m.quad((-D, P, zf), (-D, P, nb), (-D, DT, nb), (-D, DT, zf), leafm); m.quad((D, P, nb), (D, P, zf), (D, DT, zf), (D, DT, nb), leafm)
    # inside: altar table, tablets, one small light
    m.box(-.5, P + .72, nb + .02, .5, P + .80, nb + .36, wood, "FT", tone=.1, c=OCHRE); m.box(-.46, P, nb + .06, .46, P + .72, nb + .32, planks, "F", c=OLD)
    for i, x in enumerate((-.36, -.22, -.08, .08, .22, .36)): h = .30 + .05 * (i in (2, 3)); m.box(x - .045, P + .80, nb + .10, x + .045, P + .80 + h, nb + .14, wood, "FT", along=0, tone=.25, c=("3a2418", "744d32", "a5643c", "d9a066"))
    m.lathe((0, P + .80, nb + .28), [(.05, 0), (.06, .04), (.02, .07)], glaze, n=6, c=("98591c", "c77f2c", "e0a348", "f2c974"), group="glow")
    for x in (-D - .06, D + .06): m.box(x - .08, P, zf - .02, x + .08, DT + .16, zf + .10, wood, "FLR", along=0, tone=-.02, c=OCHRE)
    m.box(-D - .34, DT, zf - .02, D + .34, DT + .17, zf + .13, wood, "FLRTD", tone=.04, c=OCHRE); m.box(-D, P, zf - .06, D, P + .11, zf + .06, wood, "FBT", tone=.12)
    # upright-bar windows, corner posts, ground beam
    for cx in (-1.52, 1.52): lattice(m, cx, P + .95, P + 1.95, .42, zf, 7); m.box(cx - .6, P + .82, zf, cx + .6, P + .90, zf + .1, stone, "FLRT", w=2, h=2)
    # porch: four stout columns, tie beam, bracket sets with struts between
    zc = 1.62; cx_ = (-2.36, -.98, .98, 2.36); B = 3.12
    for x in cx_: column(m, x, zc, P, B, .125)
    for a, b in ((-2.62, 2.62),): m.box(a, B - .17, zc - .06, b, B, zc + .06, wood, "FBLRTD", tone=0, c=OCHRE); m.box(a - .04, B, zc - .11, b + .04, B + .07, zc + .11, wood, "FBLRTD", tone=.08, c=OCHRE)
    for k in (-1, 1):
        x = k * 2.36; m.beam((x, B - .085, zf - .1), (x, B - .085, zc), .12, .17, wood, c=OCHRE)
        column(m, k * 2.30, zb + .02, P, 3.2, .11); column(m, k * 2.32, zf - .02, P, 3.2, .115); m.beam((k * 2.33, 3.12, zb), (k * 2.33, 3.12, zc), .12, .18, wood, c=OCHRE)
    Y = B + .07
    for x in cx_: bracket(m, x, zc, Y, (0, 1), out=.44)
    m.box(-2.95, Y + .34, zc + .32, 2.95, Y + .46, zc + .44, wood, "FBLRD", tone=.02, c=OCHRE); m.box(-2.8, Y + .34, zc - .06, 2.8, Y + .50, zc + .06, wood, "FBLRD", c=OCHRE)
    for x in (-1.67, 0, 1.67): [m.beam((x + k * .02, Y + .30, zc), (x + k * .27, Y + .02, zc), .07, .085, wood, tone=.08, c=OCHRE) for k in (-1, 1)]; m.box(x - .07, Y + .26, zc - .07, x + .07, Y + .35, zc + .07, wood, "FBLRD", tone=.14, c=OCHRE)
    for k in (-1, 1):
        for z in (zb + .05, -.36, .80): bracket(m, k * 2.32, z, 3.2, (k, 0), out=.42)
        m.box(*np.minimum((k * 2.66, 3.54, -2.2), (k * 2.78, 3.54, -2.2)), *np.maximum((k * 2.66, 3.66, 2.1), (k * 2.78, 3.66, 2.1)), wood, "FBLRD", c=OCHRE); m.beam((k * 2.33, 3.6, zb), (k * 2.33, 3.6, zc), .12, .16, wood, c=OCHRE)
    # plaque under the eave, surnames on the two middle columns
    i0 = len(m.S); m.box(-.66, 0, 0, .66, .50, .05, sign(["六姓祠"], 16, fg="d9a066", step=16, rim="98591c"), "F"); m.box(-.66, 0, 0, .66, .50, .05, wood, "BLRTD", c=OLD); move(m, i0, rot("x", -4), (0, 2.46, zc + .20))
    for x, t in ((-.98, "鄭林陳"), (.98, "周何王")): m.box(x - .20, P + .82, zc + .125, x + .20, P + 2.05, zc + .155, sign(list(t), 12, fg="c7a56c", step=14), "F"); m.box(x - .20, P + .82, zc + .125, x + .20, P + 2.05, zc + .155, wood, "LRTD", c=OLD)
    R.build(m); R.ridge(m, 2.05, tails=True, tail=1.12)
    # gables of the upper part
    for k in (-1, 1):
        zs = np.linspace(-R.tg * R.EZ, R.tg * R.EZ, 7); yb = R.y(R.tg) - .02; ring = [(k * 1.90, yb, -1.2), *[(k * 1.90, R.y(max(abs(z) / R.EZ, .001)) - .05, z) for z in zs], (k * 1.90, yb, 1.2)]; m.disc((k * 1.90, 4.6, 0), ring if k > 0 else ring[::-1], planks, w=.2, c=OCHRE, tone=-.1)
    R.barge(m, .20, x=2.0); R.hangfish(m, 2.03); [m.box(*np.minimum((k * 1.9, R.y(R.tg), -1.2), (k * 2.0, R.y(R.tg), -1.2)), *np.maximum((k * 1.9, R.y(R.tg) + .13, 1.2), (k * 2.0, R.y(R.tg) + .13, 1.2)), tileline, "FBLRT") for k in (-1, 1)]
    # incense burner crowded with short sticks, bronze gong on its frame
    bz = ("23323e", "3e4f5d", "65798a", "a9b7b4"); x, z = -1.72, 1.72; m.lathe((x, P + .16, z), [(.09, 0), (.19, .10), (.21, .22), (.15, .30), (.20, .35)], glaze, n=9, c=("2b2622", "4a4843", "66523a", "a0855e")); m.disc((x, P + .47, z), [A(x + .17 * np.sin(a), P + .47, z + .17 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]], plain, c="ab9d84", k=.2); r = np.random.default_rng(2)
    for a in (.4, 2.5, 4.6): m.beam((x + .13 * np.sin(a), P + .20, z + .13 * np.cos(a)), (x + .17 * np.sin(a), P, z + .17 * np.cos(a)), .05, .05, plain, c="4a4843")
    for i in range(15): a, q = i * 2.4, .13 * np.sqrt(i / 15); h = r.uniform(.12, .26); p = A(x + q * np.sin(a), P + .47, z + q * np.cos(a)); m.beam(p, p + (r.uniform(-.02, .02), h, .001), .02, .02, plain, c="a5643c" if i % 3 else "7c2e25")
    x, z = 1.72, 1.70
    for k in (-.28, .28): m.beam((x + k, P, z), (x + k, P + 1.02, z), .055, .055, wood, up=(0, 0, 1), c=OCHRE); m.box(x + k - .04, P, z - .16, x + k + .04, P + .06, z + .16, wood, "FBLRT", c=OCHRE)
    m.beam((x - .36, P + 1.02, z), (x + .36, P + 1.02, z), .06, .07, wood, c=OCHRE); m.tube([(x, P + .62, z - .03), (x, P + .62, z + .03)], .21, plain, n=10, end=gong, c="98591c"); [m.beam((x + k, P + .80, z), (x + k, P + 1.0, z), .018, .018, plain, up=(0, 0, 1), c="66523a") for k in (-.1, .1)]
    for x, z, s in ((-2.7, 2.15, .34), (2.75, 2.12, .40), (3.0, -.8, .36), (1.68, 2.4, .26)): tuft(m, x, z, s)
    return save(m, "shrine")


def studs(c, u, v):
    for y in (.45, 1.0, 1.55, 2.1): q = (np.abs(v - y) < .03) & (np.abs(u % .2 - .1) < .03); c[q] = C3("a0855e")
    return c


def gong(W, u, v, rng): q = np.hypot(u - u.max() / 2, v - v.max() / 2) / (u.max() / 2); return ramp(.55 + .3 * np.exp(-(q / .25) ** 2) - .3 * (np.abs(q - .72) < .07) + .15 * nz(W, 9, 1) - .2 * (u + v > u.max() * 1.25), "66523a", "98591c", "c77f2c", "e0a348")


def zheng(lit=False):
    from model_harbor import lampskin
    m = Model("zheng_lit" if lit else "zheng", 5); r = np.random.default_rng(12); PL, X, Z, E = .10, 2.62, 1.26, 2.93; R = Roof(2.98, 1.98, 2.70, 4.06, sag=.11, up=.05, old=.22); D, DT = .60, PL + 2.55; nb = Z - .95
    wall = lambda **k: dict(PL=PL, E=E, **k); m.box(-X - .1, 0, -Z - .1, X + .1, PL, Z + .12, stone, "FBLRT", w=.4, h=.12)
    # rubble footing up to the sill, mud plaster above, patched where it fell off
    B = .88
    for a, b in ((-X, -D), (D, X)): m.quad((a, B, Z), (b, B, Z), (b, E, Z), (a, E, Z), plaster, **wall(wear=.10)); m.box(a - .03 * (a < 0), PL, Z - .1, b + .03 * (b > 0), B, Z + .07, rubble, "FT")
    m.quad((-D, DT, Z), (D, DT, Z), (D, E, Z), (-D, E, Z), plaster, **wall()); m.quad((X, B, -Z), (-X, B, -Z), (-X, E, -Z), (X, E, -Z), plaster, **wall(wear=.12)); m.box(-X - .03, PL, -Z - .07, X + .03, B, -Z + .1, rubble, "BT")
    def boat(c, W):                                                                                        # the boy's little boat scratched into the wall
        y, z = W[..., 1] - 1.22, .74 - W[..., 2]; hull = (np.abs(y - .10 * (z / .22) ** 2) < .016) & (np.abs(z) < .24); top = (np.abs(y - .10) < .014) & (np.abs(z) < .22); mast = (np.abs(z - .01) < .014) & (y > .1) & (y < .46); sail = (np.abs(y - .44 + (z - .01) * 1.6) < .022) & (z > 0) & (y > .15); c[hull | top | mast | sail] = C3("744d32"); return c
    for k in (-1, 1): R.gable(m, X, Z, B, plaster, sides=(k,), **wall(wear=.08, draw=boat if k > 0 else None)); m.box(*((X - .1, PL, -Z - .07, X + .07, B, Z + .07) if k > 0 else (-X - .07, PL, -Z - .07, -X + .1, B, Z + .07)), rubble, "RT" if k > 0 else "LT")
    # frame
    for x in (-X, -D - .08, D + .08, X): m.box(x - .075, PL + (.0 if abs(x) < 1 else B - PL), Z - .07, x + .075, E, Z + .085, wood, "FLR", along=0, tone=-.02)
    m.box(-X - .12, E - .16, Z - .06, X + .12, E, Z + .10, wood, "FLRTD", tone=-.08)
    for x in np.linspace(-X, X, 9): m.beam((x, E + .02, Z - .1), (x, E - .10, Z + .52), .08, .09, wood, tone=-.1)
    for k in (-1, 1):
        o = k * (X + .015); post = lambda y0, y1, z, w=.11: m.box(o - .04, y0, z - w / 2, o + .04, y1, z + w / 2, wood, "FBLR", along=0, tone=-.02); post(B, R.y(0) - .1, 0, .13); m.beam((o, E - .1, -Z), (o, E - .1, Z), .08, .15, wood); m.beam((o, 1.78, -Z), (o, 1.78, Z), .07, .09, wood); [post(E - .1, 3.42, z) for z in (-.62, .62)]; m.beam((o, 3.44, -.78), (o, 3.44, .78), .08, .11, wood); [post(B, E, z) for z in (-Z + .03, Z - .03)]
    # door: one leaf shut, one swung in; hollowed step before the sill; small unlit lamp
    m.quad((-D, PL, nb), (D, PL, nb), (D, DT, nb), (-D, DT, nb), dark); m.quad((-D, PL + .004, Z), (D, PL + .004, Z), (D, PL + .004, nb), (-D, PL + .004, nb), plain, c="66523a", k=.2); m.quad((-D, DT, nb), (D, DT, nb), (D, DT, Z), (-D, DT, Z), dark)
    m.quad((-D, PL, Z), (-D, PL, nb), (-D, DT, nb), (-D, DT, Z), dark, c="2b1f18"); m.box(-D, PL + .08, Z - .10, 0, DT, Z - .05, planks, "FR", w=.2, tone=.06); m.quad((D - .02, PL, nb + .25), (D - .02, PL, Z), (D - .02, DT, Z), (D - .02, DT, nb + .25), planks, w=.2)
    for y in (.62, 1.95): m.box(-D, PL + y, Z - .05, 0, PL + y + .08, Z - .02, wood, "FTD", tone=.15)
    m.box(-D, PL, Z - .1, D, PL + .10, Z + .03, wood, "FTB", tone=.1); m.box(-D - .3, DT, Z - .02, D + .3, DT + .11, Z + .13, wood, "FLRTD", tone=.02)
    g = np.linspace(-.42, .42, 7); m.sheet([[(x, .115 - .055 * np.exp(-(x / .2) ** 2) * (1 if 0 < j < 3 else .5), Z + .13 + .15 * j) for x in g] for j in range(4)], slab, smooth=True, L=3, w=3); m.sheet([[(x, .115 - .0275 * np.exp(-(x / .2) ** 2), Z + .58) for x in g], [(x, 0, Z + .60) for x in g]], rock); [m.quad(*(((.42, 0, Z + .58), (.42, 0, Z + .13), (.42, .11, Z + .13), (.42, .11, Z + .58)) if k > 0 else ((-.42, 0, Z + .13), (-.42, 0, Z + .58), (-.42, .11, Z + .58), (-.42, .11, Z + .13))), rock) for k in (-1, 1)]
    x, y, z = .98, 1.92, Z + .42; m.tube([(x, y + .36, z), (x, E - .16, z)], .012, plain, n=4, cap=False, c="66523a"); m.lathe((x, y, z), [(.06, 0), (.115, .05), (.125, .20), (.07, .29), (.035, .36)], *((lampskin,) if lit else (cloth,)), n=7, c=("98591c", "e0a348", "f2c974", "f7e3a6") if lit else ("6b6152", "8d816c", "ab9d84", "c7ba9d"), group="glow" if lit else "body"); [m.lathe((x, y + q, z), [(.085 + .03 * (q > .01) * 0, 0), (.09, .035)], plain, n=7, c="3a2418") for q in (-.01, .27)]
    # pair of straw sandals set straight, by the door
    for k in (.78, .92): m.quad((k - .05, PL + .03, Z + .36), (k + .05, PL + .03, Z + .36), (k + .05, PL + .03, Z + .10), (k - .05, PL + .03, Z + .10), sandal, group="leafcloth", N=A(0, 1, 0))
    m.box(.64, 0, Z + .12, 1.10, PL + .02, Z + .42, slab, "FLRT", L=3, w=3)
    # windows: bars on the left; a board shutter propped open on the right
    lattice(m, -1.72, 1.32, 2.08, .42, Z, 7, c=LOG); lattice(m, 1.72, 1.32, 2.08, .42, Z, 5, c=LOG, back="2b1f18"); i0 = len(m.S); m.box(-.50, -.80, 0, .50, 0, .045, planks, "FBLRTD", w=.25, tone=.12, c=LOG); m.box(-.46, -.62, .045, .46, -.55, .07, wood, "FTD", c=LOG); m.box(-.46, -.2, .045, .46, -.13, .07, wood, "FTD", c=LOG); move(m, i0, rot("x", -48), (1.72, 2.14, Z + .10)); m.beam((1.34, 1.36, Z + .09), (1.34, 1.66, Z + .62), .03, .03, wood, tone=.2)
    # the old oar under the window
    i0 = len(m.S); m.tube([(0, .55, 0), (0, 1.4, 0), (0, 2.25, 0)], [.036, .032, .028], wood, n=6, along=0, c=GREY); m.beam((-.09, 2.24, 0), (.09, 2.24, 0), .04, .04, wood, c=GREY); m.box(-.085, 0, -.018, .085, .72, .018, wood, "FBLRT", along=0, c=GREY, tone=.05); m.box(-.03, .95, .028, .03, 1.12, .04, plain, "F", c="3a2418"); move(m, i0, rot("z", -13) @ rot("x", -9), (-2.52, 0, Z + .46))
    # east side: water jar with a lid, bamboo poles, creel, broken pot
    jar = ("2b1f18", "553724", "7c4a30", "b58c60"); x, z = X + .42, .92; m.lathe((x, 0, z), [(.17, 0), (.27, .22), (.28, .42), (.20, .60), (.22, .66)], glaze, n=10, c=jar); m.lathe((x, .66, z), [(.25, 0), (.25, .04), (.002, .06)], planks, n=10, w=.12); m.lathe((x - .02, .70, z), [(.05, 0), (.08, .06), (.07, .07)], glaze, n=7, c=("6b6152", "ab9d84", "ded3b7", "f2ead2"))
    for i, (z, t) in enumerate(((-.35, .10), (-.42, -.05), (-.52, .16), (-.60, .02))): m.tube([(X + .50 + .03 * i, 0, z), (X + .28, 1.3, z + t * .5), (X + .10, 2.45 + .12 * (i % 2), z + t)], [.034, .03, .024], bamboo, n=6)
    creel(m, X + .45, 0, .28, .19, .34, yaw=30); pebble(m, (X + .75, 0, .55), .12, .6, r)
    # roof held down against the sea wind
    R.build(m); R.ridge(m, 2.86, tails=False, h=.72, bow=.04); R.barge(m, .18)
    for t, n, o in ((.86, 7, .0), (.44, 6, .3)):
        for sd in (1, -1):
            m.tube([R.front(x, t + .045, sd, .13) for x in np.linspace(-2.75, 2.75, 7)], .028, bamboo, n=5, c=GREY, cap=False)
            for i in range(n): x = -2.45 + 4.9 * (i + .5) / n + o * .4 + r.uniform(-.2, .2); pebble(m, R.front(x, t + r.uniform(-.012, .012), sd, .045), r.uniform(.12, .175), .75, r, j=r.uniform(-.1, .12))
    for x, z, s in ((-2.85, 1.30, .34), (2.35, 1.62, .30), (-1.15, 1.58, .22), (2.95, -1.0, .4)): tuft(m, x, z, s)
    return save(m, m.name)


def sandal(W, u, v, rng): U, V = u / u.max() * 2 - 1, v / v.max(); a = np.abs(U) < .95 - .25 * np.abs(V - .3) - .5 * (V < .08); c = ramp(.62 - .5 * ((v / .04) % 1 < .3), "a0855e", "c7a56c", "d9b877"); c[(np.abs(np.abs(U) - (V * 1.6)) < .3) & (V < .55)] = C3("66523a"); return np.dstack([c, a * 255.])
def bamboo(W, u, v, rng, L=.38, c=BAM): f = (v / L) % 1; return ramp(.56 + .26 * np.sin(u / u.max() * 6.28) + .12 * nz(W, 5, 1) - .5 * (f < .07) + .15 * ((f > .07) & (f < .15)), *c)


def net_shed():
    m = Model("net_shed", 8); r = np.random.default_rng(31); X, Z, E = 3.12, 1.36, 3.22; R = Roof(3.52, 2.04, 3.02, 4.72, sag=.13, up=.06, old=.18)
    m.box(-X - .15, 0, -Z - .12, X + .15, .10, Z + .15, stone, "FBLR", w=.6, h=.14); m.quad((-X - .15, .10, Z + .15), (X + .15, .10, Z + .15), (X + .15, .10, -Z - .12), (-X - .15, .10, -Z - .12), lambda W, u, v, rng: ramp(.5 + .3 * nz(W, 2, 1, 3) + .12 * nz(W, 9, 2), "66523a", "836b4b", "a0855e", "b58c60"))
    # board walls on three sides (weathered to grey), braces
    WD = ("3a2418", "553724", "744d32", "8d816c"); bd = lambda W, u, v, rng: weather(planks(W, u, v, rng, w=.21, c=WD), W)
    m.quad((X, .1, -Z), (-X, .1, -Z), (-X, E + .3, -Z), (X, E + .3, -Z), bd); m.quad((-X, .1, -Z + .03), (X, .1, -Z + .03), (X, E + .3, -Z + .03), (-X, E + .3, -Z + .03), planks, w=.21, tone=-.28, c=OLD)
    for k in (-1, 1):
        R.gable(m, X, Z, .1, bd, sides=(k,))
        i0 = len(m.S); m.quad((-Z, .1, 0), (Z, .1, 0), (Z, E, 0), (-Z, E, 0), planks, w=.21, tone=-.26, c=OLD); move(m, i0, rot("y", -90 * k), (k * (X - .03), 0, 0))
        o = k * (X + .03); m.beam((o, .28, -Z), (o, .28, Z), .08, .16, wood, c=LOG); m.beam((o, E - .08, -Z), (o, E - .08, Z), .09, .17, wood, c=LOG); m.beam((o, 1.62, -Z), (o, 1.62, Z), .07, .11, wood, c=LOG); m.beam((o, .3, -Z + .1), (o, 1.6, 0), .06, .10, wood, tone=.05, c=LOG); m.beam((o, .3, Z - .1), (o, 1.6, 0), .06, .10, wood, tone=.05, c=LOG)
        for z, t in ((0, R.y(0) - .12), (-.72, 3.9), (.72, 3.9)): m.box(o - .045, 1.6 if z == 0 else E, z - .06, o + .045, t, z + .06, wood, "FBLR", along=0, c=LOG)
        m.beam((o, 3.92, -.86), (o, 3.92, .86), .09, .12, wood, c=LOG); tuft(m, k * 3.3, -1.5, .4)
    # round posts, tie beam, knee braces
    px = (-X, -1.10, 1.10, X)
    for x in px: column(m, x, Z, .1, E, .115, c=LOG); column(m, x, -Z + .12, .1, E, .09, c=OLD, base=False, n=6)
    m.tube([(-X - .3, E + .03, Z), (0, E + .0, Z), (X + .3, E + .03, Z)], .115, wood, n=7, along=0, c=LOG)
    for x in px:
        for k in (-1, 1):
            if abs(x + k * .5) < X: m.beam((x, E - .55, Z), (x + k * .5, E - .06, Z), .07, .09, wood, tone=.04, c=LOG)
    for x in np.linspace(-X, X, 11): m.beam((x, R.y(.60) - .10, Z - .15), (x, R.y(.94) - .17, 1.92), .08, .09, wood, tone=-.12, c=LOG)
    for x in (-1.1, 1.1): m.beam((x, E - .05, -Z), (x, E - .05, Z), .13, .15, wood, c=OLD)
    m.box(-X, .1, Z - .1, -1.2, .20, Z + .06, wood, "FBT", c=LOG); m.box(1.2, .1, Z - .1, X, .20, Z + .06, wood, "FBT", c=LOG)
    # west bay: a net let down like a curtain, gathered to one side
    def drape(x0, x1, y0, y1, z, amp, k, gather=0., **kw):
        P = []
        for t in np.linspace(0, 1, 7): a, b = x0 + gather * t, x1 - gather * .4 * t; P.append([A(a + (b - a) * s, y1 - .12 * np.sin(np.pi * s * 3) ** 2 * (1 - t) - (y1 - y0) * t * (1 - .10 * np.sin(s * 5 + k)), z + amp * np.sin(s * 14 + t * 2 + k) * (.3 + .7 * t)) for s in np.linspace(0, 1, 15)])
        m.sheet(P, net, smooth=True, group="leafcloth", **kw)
    drape(-3.0, -1.35, .55, E - .10, Z - .05, .07, 0, .35, fold=.12); drape(-2.9, -1.3, 1.0, E - .2, Z - .42, .06, 2, .1, c=("23323e", "3e4f5d", "566a76", "748992"), fold=.2, seed=4)
    drape(1.25, 2.1, 1.75, E - .1, Z - .1, .05, 1, .12, c=("3a2418", "744d32", "a5643c", "c79a62"), fold=.1, seed=7); drape(-.95, .95, 2.62, E - .05, Z - .3, .05, 3, 0., fold=.2, seed=2)
    floats(m, [(-1.02, E - .12, Z + .12), (-1.03, 1.35, Z + .15)], .085); floats(m, [(1.2, E - .15, Z + .10), (1.21, 1.75, Z + .15)], .07, ("a5643c", "744d32", "946a46")); floats(m, [(1.12, 2.75, Z + .16), (1.7, 2.42, Z + .2), (2.4, 2.40, Z + .2), (3.0, 2.75, Z + .16)], .075)
    # names board on the east post, bench with a pipe, rope coils, heaps of net, creels
    m.box(2.12, 1.10, Z + .02, 2.80, 2.18, Z + .07, sign(["周鄭", "何林", "王陳"], 12, fg="ded3b7", step=13, bg=("3a2418", "553724", "744d32")), "F"); m.box(2.12, 1.10, Z + .02, 2.80, 2.18, Z + .07, wood, "BLRTD"); [m.beam((x, 2.18, Z + .04), (x, 2.46, Z + .10), .02, .02, plain, up=(0, 0, 1), c="66523a") for x in (2.25, 2.67)]
    m.box(1.45, .46, .52, 2.95, .53, .86, wood, "FBLRT", tone=.16, c=LOG); [m.box(x - .05, .1, .56, x + .05, .46, .82, wood, "FBLR", along=0, c=LOG) for x in (1.62, 2.78)]; m.beam((2.05, .55, .72), (2.36, .56, .64), .022, .022, wood, tone=.1); m.lathe((2.38, .53, .64), [(.02, 0), (.035, .05), (.03, .06)], plain, n=6, c="98591c")
    coil(m, -.62, .72, .27, 4, .1); coil(m, -.10, .30, .22, 3, .1, c="a0855e"); coil(m, .72, .92, .24, 5, .1); coil(m, .55, .15, .25, 3, .1, c="c7a56c")
    def mound(x, z, a, b, h, y=.1, **kw): an = np.linspace(0, 2 * np.pi, 13); m.sheet([[A(x + a * q * np.sin(t) * (1 + .1 * np.sin(3 * t + x)), y + h * e, z + b * q * np.cos(t) * (1 + .1 * np.cos(2 * t))) for t in an] for q, e in ((.02, 1), (.45, .92), (.78, .6), (1, .15), (1.02, 0))], heap, smooth=True, **kw)
    mound(-2.2, .15, .72, .55, .62); mound(-2.65, .85, .40, .36, .34, c=("23323e", "3e4f5d", "566a76", "748992")); mound(1.95, -.25, .62, .45, .50, c=("3a2418", "744d32", "a5643c", "c79a62")); mound(-.2, -.75, .8, .4, .55)
    creel(m, 2.55, .1, 1.16, .19, .34, yaw=40, lid=True); creel(m, 2.92, .1, .98, .16, .29); creel(m, 2.45, .53, .70, .15, .24, yaw=10); creel(m, -1.45, .1, 1.05, .20, .36, yaw=70)
    # east wall outside: carrying poles, an anchor stone, a spare oar
    m.tube([(X + .56, 0, .62), (X + .34, 1.1, .50), (X + .12, 2.15, .40)], [.026, .034, .026], bamboo, n=6); m.tube([(X + .60, 0, .30), (X + .36, 1.2, .36), (X + .12, 2.35, .30)], .03, wood, n=6, along=0, c=GREY); i0 = len(m.S); m.box(-.08, 0, -.018, .08, .75, .018, wood, "FBLRT", along=0, c=GREY); m.tube([(0, .6, 0), (0, 2.1, 0)], .03, wood, n=6, along=0, c=GREY); move(m, i0, rot("y", 90) @ rot("x", -13), (X + .62, 0, -.45))
    pebble(m, (X + .42, 0, -.05), .19, 1.0, r); m.tube([(X + .23, .12, -.05), (X + .42, .15, .14), (X + .61, .12, -.05), (X + .42, .15, -.24), (X + .23, .12, -.05)], .025, rope, n=5, cap=False)
    R.build(m); R.barge(m, .22, c=LOG); R.ridge(m, 3.40, tails=False, h=1., bow=.06)
    # thatch patches where the tiles went, tied down with bamboo
    for a, b, t0, t1, sd in ((-2.75, -1.55, .40, .86, 1), (.95, 1.75, .10, .52, 1), (2.35, 3.25, .58, 1.03, 1), (-1.2, .3, .45, .95, -1)):
        for lift, k in ((.115, 0), (.155, 1)):
            q = np.linspace(a + .06 * k, b - .04 * k, 5); q = q if sd > 0 else q[::-1]; m.sheet([[R.front(x, t, sd, lift + .05 * np.sin(np.pi * j / 4)) for j, x in enumerate(q)] for t in np.linspace(t0 + .05 * k, t1 - .07 * k, 4)], thatch, smooth=True, group="leafcloth", k=k)
        for t in (t0 + .1, t1 - .13): m.tube([R.front(x, t, sd, .23) for x in np.linspace(a - .1, b + .1, 4)], .022, bamboo, n=5)
    # smoke vent riding on the ridge
    V = Roof(1.12, .62, 5.10, 5.46, sag=.03, up=.03, old=.1)
    for sd in (1, -1): m.quad(*((-.92, 4.45, .34 * sd), (.92, 4.45, .34 * sd), (.92, 5.32, .34 * sd), (-.92, 5.32, .34 * sd))[::1] if sd > 0 else ((.92, 4.45, -.34), (-.92, 4.45, -.34), (-.92, 5.32, -.34), (.92, 5.32, -.34)), dark); [m.box(x - .035, 4.6, min(.34 * sd, .38 * sd), x + .035, 5.32, max(.34 * sd, .38 * sd), wood, "FBLR", along=0, tone=.1, c=LOG) for x in np.linspace(-.9, .9, 9)]
    for k in (-1, 1): V.gable(m, .92, .34, 4.45, planks, sides=(k,), w=.2, c=LOG)
    V.build(m, 2); V.ridge(m, 1.06, tails=False, h=.6, bow=.02); V.barge(m, .12, c=LOG)
    for x, z, s in ((-3.3, 1.5, .36), (3.4, 1.35, .42), (-1.9, 1.62, .24)): tuft(m, x, z, s)
    return save(m, "net_shed")


def weather(c, W): q = np.clip(nz(W * [3, .7, 3], 1, 4) * .8 + .15 + .5 * np.clip((.7 - W[..., 1]) / .7, 0, 1) * 0, 0, .6)[..., None]; c = c * (1 - q) + C3("8d816c") * q * .8; m = nz(W, 1.8, 5, 3) + .6 * np.clip((.55 - W[..., 1]) / .55, 0, 1) > .55; c[m] = c[m] * .4 + C3("44522a") * .6; return c


if __name__ == "__main__": [dict(shrine=shrine, zheng=zheng, net_shed=net_shed, zheng_lit=lambda: zheng(True))[n]() for n in (sys.argv[1:] or ("shrine", "zheng", "net_shed"))]
