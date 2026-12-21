# -*- coding: utf-8 -*-
"""Small things that fill the fishing village: net racks, fish racks, crates, creels, grass, steps, fences, stone lamp (scripted low-poly models)."""
import sys
from house_kit import *
from model_houses import bamboo
BL = ("23323e", "3e4f5d", "566a76", "748992"); TAN = ("3a2418", "744d32", "a5643c", "c79a62"); GR = ("3a3833", "553724", "836b4b", "ab9d84")
pole = lambda m, p, r=.035, c=GR, mat=wood, **k: m.tube(p, r, mat, n=6, **({"along": 0} if mat is wood else {}), c=c, **k)


def lash(m, p, r=.05): m.tube([A(*p) - (0, .035, 0), A(*p) + (0, .035, 0)], r, rope, n=6, cap=False)


def hang(m, x0, x1, top, bot, z, k, amp=.06, n=13, bow=.0, sag=.10, waist=0., **kw):
    """net hung over a pole: scalloped along the top, folds opening downwards"""
    P = []
    for t in np.linspace(0, 1, 7):
        row = []
        for s in np.linspace(0, 1, n): xc = (x0 + x1) / 2; x = x0 + (x1 - x0) * s; x = xc + (x - xc) * (1 - waist * np.sin(np.pi * t)); y1 = top - sag * np.sin(np.pi * s * 4) ** 2 * (1 - t); y0 = bot + .10 * np.sin(s * 6 + k); row.append(A(x, y1 + (y0 - y1) * t, z + bow * t + amp * np.sin(s * 17 + k + 1.5 * t) * (.25 + .75 * t)))
        P.append(row)
    m.sheet(P, net, smooth=True, group="leafcloth", **kw); return P


def net_rack(v):
    n = f"net_rack_{v}"; m = Model(n, 3); r = np.random.default_rng(5)
    if v == "a":                                                                                         # two forked posts, one big net, floats still on it
        for x, h in ((-.72, 1.92), (.74, 1.78)): pole(m, [(x, -.02, 0), (x * 1.01, h * .5, .01), (x, h, 0)], [.055, .048, .04]); pole(m, [(x, h - .06, 0), (x + .07, h + .14, .02)], .026); pole(m, [(x, h - .06, 0), (x - .07, h + .12, -.02)], .026); pole(m, [(x, h * .72, 0), (x * 1.05, 0, -.42)], .03)
        pole(m, [(-1.0, 1.96, 0), (0, 1.86, 0), (1.0, 1.82, 0)], .032, BAM, bamboo); hang(m, -.70, .68, 1.90, .28, .05, 0, fold=.22, seed=1); hang(m, -.52, .60, 1.88, .75, -.06, 2, fold=.12, seed=5)
        floats(m, [(-.66, .34, .12), (-.2, .25, .16), (.25, .32, .14), (.62, .27, .12)], .055, ("744d32", "a5643c", "946a46")); lash(m, (-.72, 1.9, 0)); lash(m, (.74, 1.8, 0)); coil(m, .42, .30, .15, 3)
    elif v == "b":                                                                                       # lower, two bars, blue-dyed net gathered to one side, a creel under it
        for x, h in ((-.70, 1.50), (.68, 1.62)): pole(m, [(x, -.02, -.02), (x * 1.02, h * .5, 0), (x, h, 0)], [.055, .05, .04], LOG)
        pole(m, [(-.95, 1.46, .03), (.92, 1.56, .03)], .03, BAM, bamboo); pole(m, [(-.85, .84, -.03), (.85, .80, -.03)], .026, BAM, bamboo); hang(m, -.62, .22, 1.48, .16, .08, 1, amp=.085, waist=.25, c=BL, fold=.05, seed=2); hang(m, .10, .64, 1.54, .62, .05, 3, amp=.05, c=TAN, fold=.15, seed=9); lash(m, (-.70, 1.46, 0)); lash(m, (.68, 1.54, 0)); creel(m, .40, 0, .18, .19, .33, yaw=30)
        for x in (-.5, -.3, -.1): pebble(m, (x, .02, .16), .05, 1, r)
    else:                                                                                                # tripod with a net thrown over it, half of it on the ground
        T = A(.05, 1.98, 0)
        for x, z in ((-.62, .30), (.66, .34), (.05, -.55)): pole(m, [(x, -.02, z), (A(x, 0, z) + T) / 2, T + (T - A(x, 0, z)) * .07], [.045, .04, .032], GR)
        lash(m, (.05, 1.95, 0), .085); an = np.linspace(-1.25, 1.15, 13); m.sheet([[A(.05 + q * np.sin(a) * (1 + .08 * np.sin(a * 9 + e)), y, q * np.cos(a) * .8 * (1 + .10 * np.cos(a * 9 + e))) for a in an] for e, (q, y) in enumerate(((.06, 1.98), (.24, 1.45), (.40, .95), (.58, .45), (.74, .10), (.86, .02)))], net, smooth=True, group="leafcloth", c=("3a2418", "66523a", "946a46", "b58c60"), fold=.08, seed=3)
        an = np.linspace(0, 2 * np.pi, 13); m.sheet([[A(.42 + .46 * q * np.sin(a) * (1 + .1 * np.sin(3 * a)), .24 * e, .50 + .30 * q * np.cos(a)) for a in an] for q, e in ((.02, 1), (.5, .9), (.8, .5), (1, 0))], heap, smooth=True); floats(m, [(-.42, .10, .62), (-.12, .07, .74), (.14, .16, .74)], .06, ("744d32", "a5643c"))
    tuft(m, -.78, .10, .26); tuft(m, .80, -.12, .22, yaw=(.5, 2.0)); return save(m, n)


def fish_rack(full=True):
    n = "fish_rack" if full else "fish_rack_empty"; m = Model(n, 2); r = np.random.default_rng(7)
    for x in (-.40, .40): pole(m, [(x, 0, .34), (x * .98, .82, .06), (x * .97, 1.70, -.22)], [.034, .03, .026], BAM, bamboo); pole(m, [(x, 0, -.36), (x * .98, .82, -.05), (x * .97, 1.66, .20)], [.034, .03, .026], BAM, bamboo); lash(m, (x * .98, .95, .0), .055)
    bars = [(1.52, .15), (1.54, -.16), (1.10, .05), (.52, .18)]
    for y, z in bars: pole(m, [(-.56, y, z), (.56, y + .015, z)], .022, BAM, bamboo)
    if full:
        for b, (y, z) in enumerate(bars[:3]):
            for i in range(5): x = -.34 + .17 * i + r.uniform(-.02, .02); s = r.uniform(.40, .50); w = .085; q = r.uniform(-.05, .05); m.quad((x - w, y - s, z + .03 + q), (x + w, y - s, z + .03 - q), (x + w, y + .02, z + .02), (x - w, y + .02, z + .02), fish, group="leafcloth", N=A(0, .45, .9))
    m.lathe((0, .53, .05), [(.02, .0), (.30, .015), (.36, .06)], wicker, n=11, group="cloth")                   # flat drying tray
    if full: [m.lathe((.24 * np.sin(a) * q, .55 + .012 * i % .02, .05 + .2 * np.cos(a) * q), [(.05, 0), (.062, .012), (.02, .024)], glaze, n=6, c=("836b4b", "ab9d84", "c7ba9d", "ded3b7")) for i, (a, q) in enumerate(((0, .2), (1, .9), (2.1, .9), (3.2, .95), (4.2, .9), (5.3, .9)))]
    tuft(m, .46, -.34, .2, yaw=(.4, 1.9)); return save(m, n)


def crate_at(m, x, y, z, w, h, d, yaw=0, lid=True, c=LOG, open_=False):
    i0 = len(m.S); w, d = w / 2, d / 2; m.box(-w, 0, -d, w, h, d, planks, "FBLR", along=1, w=.115, c=c)
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(sx * w - .035, 0, sz * d - .035, sx * w + .035, h, sz * d + .035, wood, "FBLR", along=0, c=c, tone=.12)
    if open_: m.quad((-w, h - .10, d), (w, h - .10, d), (w, h - .10, -d), (-w, h - .10, -d), heap, c=("66523a", "a0855e", "c7a56c", "d9b877")); [m.box(*q, wood, "FBLRT", c=c, tone=.1) for q in ((-w, h - .1, d - .03, w, h, d + .012), (-w, h - .1, -d - .012, w, h, -d + .03), (-w - .012, h - .1, -d, -w + .03, h, d), (w - .03, h - .1, -d, w + .012, h, d))]
    else: m.box(-w - .03, h, -d - .03, w + .03, h + .035, d + .03, planks, "FBLRT", along=1, w=.13, c=c, tone=.1); [m.box(sx * w * .62 - .035, h + .035, -d - .02, sx * w * .62 + .035, h + .06, d + .02, wood, "FBLRT", along=0, c=c) for sx in (-1, 1)]
    move(m, i0, rot("y", yaw), (x, y, z))


def crate(v):
    n = f"crate_{v}"; m = Model(n, 3)
    if v == "a": crate_at(m, 0, 0, 0, .66, .46, .50, 8); m.tube([(-.10, .47, .30), (-.12, .54, .1), (-.14, .54, -.1), (-.10, .47, -.30)], .014, rope, n=4, cap=False)
    else: crate_at(m, -.08, 0, 0, .70, .44, .52, -5, c=GR); crate_at(m, -.02, .50, -.02, .52, .36, .42, 14, c=LOG); crate_at(m, .58, 0, .16, .42, .34, .42, 24, c=("553724", "744d32", "946a46", "b58c60"), open_=True); [m.lathe((.58 + a, .25, .16 + b), [(.02, 0), (.055, .05), (.06, .09), (.02, .13)], glaze, n=6, c=("2f656d", "478488", "7fb0a8", "c7ddd0")) for a, b in ((-.08, .05), (.07, .03), (0, -.09))]
    return save(m, n)


def creels(v):
    n = f"creel_{v}"; m = Model(n, 3)
    if v == "a": creel(m, 0, 0, 0, .24, .46, lid=True); m.tube([(-.15, .44, 0), (-.13, .60, 0), (.13, .60, 0), (.15, .44, 0)], .013, rope, n=4, cap=False)
    elif v == "b": creel(m, -.27, 0, 0, .24, .43, yaw=20); creel(m, .24, 0, -.06, .25, .44, yaw=70, lid=True); creel(m, -.02, .40, -.05, .21, .37, yaw=10, tilt=6); creel(m, .22, .17, .40, .17, .34, tilt=84, yaw=-35)
    else:                                                                                                # broken one upside down: the hermit crab's house
        creel(m, 0, .36, 0, .24, .38, tilt=172); [m.beam((.18, .20, .10 + i * .03), (.33 + .02 * i, .06 + .05 * i, .16 + i * .03), .012, .012, plain, c="946a46") for i in range(4)]; tuft(m, -.22, .12, .2, yaw=(.4, 1.8))
    return save(m, n)


def grass(v):
    n = f"grass_{v}"; m = Model(n, 3); r = np.random.default_rng(dict(a=1, b=2, c=3)[v])
    def clump(x, z, s, k, h=1., **kw):
        for j, a in enumerate((.2, 1.25, 2.3)): d = A(np.cos(a), 0, np.sin(a)) * s / 2; b = A(x, -.015, z); m.quad(b - d, b + d, b + d + (0, s * h, 0), b - d + (0, s * h, 0), blades, group="leaf", N=A(0, .8, .6), k=k + j, share=(v, k, j, round(s, 1)), **kw)
    if v == "a":
        for i, (x, z, s) in enumerate(((-.22, .05, .50), (.20, -.05, .58), (.05, .22, .42), (.38, .20, .34), (-.42, -.12, .36))): clump(x, z, s, i, .95, n=10)
    elif v == "b":                                                                                       # silvergrass with plumes
        for i, (x, z, s) in enumerate(((0, 0, 1.15), (.30, .12, .90), (-.34, .10, .78))): clump(x, z, s, 10 + i, 1.15, n=26, plume=4 if i < 2 else 2, c=("35552e", "4f7238", "7f8a42", "97a848", "c7ba6e"))
        clump(.05, .32, .45, 20, .8, n=18); clump(-.15, -.28, .5, 21, .8, n=18)
    else:                                                                                                # stones, fern, small pale flowers
        for x, z, q in ((-.20, .0, .20), (.10, .12, .13), (-.02, -.16, .15)): pebble(m, (x, -.03, z), q, .8, r)
        tuft(m, .26, -.02, .46); tuft(m, -.36, .14, .34); clump(.02, .26, .38, 30, .8, n=16); clump(-.12, -.22, .52, 31, .9, n=18)
        for x, z in ((.18, .20), (.30, .14), (-.05, .30), (-.44, .02), (.08, .34)): h = r.uniform(.20, .32); m.tube([(x, 0, z), (x + .02, h, z)], .008, plain, n=3, cap=False, c="4f7238"); m.lathe((x + .02, h - .01, z), [(.012, 0), (.042, .018), (.03, .035), (.002, .038)], plain, n=5, c="f2ead2")
    return save(m, n)


def steps(v):
    """three risers up a bank 0.51 m high; the foot is on +z, the top edge at z = -0.45"""
    n = f"stone_steps_{v}"; m = Model(n, 6); r = np.random.default_rng(3); W = .85 if v == "a" else .43; H = .17
    for i in range(3):
        z1 = .45 - .30 * i; y1 = H * (i + 1); g = np.linspace(-W, W, 9); wear = lambda x, f: -.028 * f * np.exp(-(x / (W * .5)) ** 2); lip = .015
        m.sheet([[A(x, y1 + wear(x, .4), z1 - .32) for x in g], [A(x, y1 + wear(x, .8), z1 - .15) for x in g], [A(x, y1 - .006 + wear(x, 1.2), z1 + lip) for x in g]], slab, smooth=True, L=.8, w=.6); m.sheet([[A(x, y1 - .006 + wear(x, 1.2), z1 + lip) for x in g], [A(x, y1 - H - .02, z1) for x in g]], stone, smooth=True, w=.8, h=.3)
    for k in (-1, 1):
        if v == "a":                                                                                     # cheek stones
            x0, x1 = sorted((k * W, k * (W + .17))); pr = [(.52, 0), (.52, .10), (-.47, .58), (-.47, 0)]; [m.quad((x0, y0, z0), (x1, y0, z0), (x1, y1, z1_), (x0, y1, z1_), stone, w=2, h=.5) for (z0, y0), (z1_, y1) in zip(pr, pr[1:-1])]
            for x, s in ((x1, 1), (x0, -1)): m.disc((x, .22, -.05), [A(x, 0, .52), A(x, 0, -.47), A(x, .58, -.47), A(x, .10, .52)][::s], rubble, sz=.3)
        else: [pebble(m, (k * (W + .10 + r.uniform(0, .06)), .06 + .15 * i, .34 - .28 * i), r.uniform(.13, .19), .9, r) for i in range(3)]; m.disc((k * W, .2, 0), [A(k * W, 0, .45), A(k * W, 0, -.47), A(k * W, .5, -.47), A(k * W, .12, .45)][::k], rubble, sz=.3)
    tuft(m, W + .20, .42, .32); tuft(m, -W - .22, .10, .28, y=.05); tuft(m, -W * .6, .50, .16, yaw=(.4, 1.9)); return save(m, n)


def fence(v):
    """driftwood and bamboo fence, 2 cells long; a, b: whole; gap: a broken stretch the cat can slip through"""
    n = f"fence_{v}"; m = Model(n, 4); r = np.random.default_rng(dict(a=2, b=5, gap=9)[v]); L = .85
    for x in ((-.80, .02, .80) if v != "gap" else (-.80, .80)): h = r.uniform(.92, 1.12); pole(m, [(x, -.03, 0), (x + r.uniform(-.03, .03), h * .5, 0), (x + r.uniform(-.03, .03), h, 0)], [.055, .05, .046], LOG, end=rings)
    if v == "a":
        for y in (.34, .74): pole(m, [(-.92, y + r.uniform(-.03, .03), .055), (0, y, .06), (.92, y + r.uniform(-.03, .03), .055)], .024, BAM, bamboo)
        for i in range(12): x = -.72 + i * .131; h = r.uniform(.78, 1.04); pole(m, [(x, 0, .02), (x + r.uniform(-.04, .04), h, .02)], .021, GR if i % 4 == 2 else BAM, wood if i % 4 == 2 else bamboo)
    elif v == "b":                                                                                       # flat boards from a broken-up boat, one still carries paint
        for y in (.36, .76): m.beam((-.90, y + r.uniform(-.03, .03), -.03), (.90, y + r.uniform(-.03, .03), -.03), .035, .07, wood, c=LOG)
        x = -.74
        for i in range(9):
            w = r.uniform(.12, .17); h = r.uniform(.74, 1.02); i0 = len(m.S); m.box(0, .02, 0, w, h, .028, wood, "FBLRT", along=0, c=("23323e", "3e4f5d", "566a76", "748992") if i == 3 else (GR if i % 2 else GREY), tone=r.uniform(-.1, .1)); move(m, i0, rot("z", r.uniform(-3, 3)), (x, 0, .01)); x += w + r.uniform(.008, .03)
    else:
        pole(m, [(-.92, .74, .05), (-.2, .70, .06), (.10, .52, .06)], .024, BAM, bamboo); pole(m, [(-.60, .02, .20), (.2, .06, .16), (.86, .40, .05)], .030, GR)
        for i in range(4): x = -.70 + i * .125; h = r.uniform(.55, .98); pole(m, [(x, 0, .02), (x + r.uniform(-.05, .07), h, .02)], .021, BAM, bamboo)
        for x, a in ((.62, .10), (.72, -.02)): pole(m, [(x, 0, .02), (x + a, .82, .02)], .021, BAM, bamboo)
        pole(m, [(-.1, .02, .30), (.42, .03, .12)], .02, BAM, bamboo)
    for x in (-.80, .80): lash(m, (x, .74, .02), .066)
    for x, z, s in ((-.62, .14, .30), (.34, .12, .24), (.80, .10, .32)): tuft(m, x, z, s, yaw=(.4, 1.9), **({"mat": blades, "k": 3, "n": 16} if x > 0.5 else {}))
    return save(m, n)


def stone_lamp():
    m = Model("stone_lamp", 3); R = dict(w=3, h=3); L = lambda at, p, n=6, mat=stone, **k: m.lathe(at, p, mat, n=n, **(k or R)); L((0, 0, 0), [(.30, 0), (.30, .10), (.22, .15), (.20, .20)]); L((0, .2, 0), [(.105, 0), (.09, .30), (.105, .56)], 8); L((0, .76, 0), [(.11, 0), (.23, .08), (.24, .13)]); m.disc((0, .89, 0), [A(.24 * np.sin(a), .89, .24 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 7)[:-1]], stone, w=3, h=3)
    for a in np.linspace(0, 2 * np.pi, 7)[:-1]: p = A(.17 * np.sin(a), .89, .17 * np.cos(a)); m.box(*(p - A(.028, 0, .028)), *(p + A(.028, .27, .028)), stone, "FBLR", w=2, h=2)
    m.lathe((0, .90, 0), [(.12, 0), (.13, .12), (.12, .25)], glaze, n=6, group="glow", c=("98591c", "c77f2c", "e0a348", "f2c974")); L((0, 1.16, 0), [(.20, 0), (.36, .03), (.34, .075), (.15, .20), (.06, .25)]); L((0, 1.40, 0), [(.05, 0), (.085, .05), (.05, .11), (.002, .15)]); tuft(m, .26, .16, .22, yaw=(.4, 1.9)); return save(m, "stone_lamp")


def small(n):
    m = Model(n, 2)
    if n == "rope_coil": coil(m, 0, 0, .27, 5, w=.036); m.tube([(.27, .04, 0), (.42, .03, .12), (.40, .03, .34), (.18, .03, .40)], .034, rope, n=5)
    elif n == "lamp_oil":                                                                                # oil jar and the small box of spare lanterns at the lamp post
        m.lathe((-.22, 0, 0), [(.12, 0), (.19, .14), (.20, .28), (.12, .42), (.13, .46)], glaze, n=9, c=("2b1f18", "3a2418", "744d32", "b58c60")); m.lathe((-.22, .46, 0), [(.14, 0), (.13, .04), (.03, .07)], cloth, n=8); crate_at(m, .24, 0, .02, .46, .28, .34, 10, open_=True)
        from model_harbor import lantern
        for x, z, t in ((.14, .02, 12), (.34, .04, -20)): lantern(m, x, .62, z, .12, lit=False, tilt=t)
    else: r = np.random.default_rng(5); C = ("7c2e25", "744d32", "a5643c", "946a46"); [m.lathe((x, y, z), [(.02, 0), (.10, .06), (.125, .13), (.10, .20), (.02, .26)], glaze, n=8, c=("3a2418", C[i % 4], C[i % 4], "c7a56c")) for i, (x, y, z) in enumerate(((-.28, 0, 0), (-.02, 0, .10), (.25, 0, .02), (-.14, 0, -.22), (.13, 0, -.20), (-.14, .19, -.02), (.12, .19, -.04), (0, .37, -.05), (.42, 0, .24)))]; m.tube([(-.38, .13, .06), (-.15, .10, .22), (.12, .13, .22), (.36, .16, .12), (.52, .02, .36)], .014, rope, n=4, cap=False)
    return save(m, n)


ALL = {**{f"net_rack_{v}": (net_rack, v) for v in "abc"}, "fish_rack": (fish_rack, True), "fish_rack_empty": (fish_rack, False), **{f"crate_{v}": (crate, v) for v in "ab"}, **{f"creel_{v}": (creels, v) for v in "abc"}, **{f"grass_{v}": (grass, v) for v in "abc"},
       **{f"stone_steps_{v}": (steps, v) for v in "ab"}, **{f"fence_{v}": (fence, v) for v in ("a", "b", "gap")}, "stone_lamp": (lambda _: stone_lamp(), 0), **{n: (small, n) for n in ("rope_coil", "lamp_oil", "float_pile")}}
if __name__ == "__main__": [ALL[n][0](ALL[n][1]) for n in (sys.argv[1:] or ALL)]
