# -*- coding: utf-8 -*-
"""Well, market stall and the great banyan, scripted low-poly models (metres, origin on the ground in the middle of the foot)."""
import os, sys
import numpy as np
from kit3d import *
from kit3d import noise as nz
from model_shop import stone, cloth, glaze, dark, leaf, pot, WOOD2
A = lambda *v: np.array(v, float)
LOG = ("3a2418", "553724", "744d32", "946a46"); BAM = ("66523a", "946a46", "b58c60", "d4bd92")


def rock(W, u, v, rng, j=0.):
    c = ramp(.52 + j + .24 * nz(W, 4, 1, 3) + .10 * nz(W, 11, 2), "4a4843", "6b6152", "8d816c", "ab9d84", "c7ba9d"); m = nz(W, 2.2, 5, 3) + .35 * np.clip((.35 - W[..., 1]) / .35, 0, 1) > .40; c[m] = ramp(.5 + .5 * nz(W, 9, 4), "3c4a26", "5c6b32", "7f8a42")[m]; return c


def water(W, u, v, rng): return ramp(.35 + .3 * nz(W * [1, 1, 2.2], 3, 2) + .4 * (np.abs(nz(W, 2.2, 7)) < .03), "14303a", "1f4853", "2f656d", "7fb0a8")
def wicker(W, u, v, rng): a = (np.floor(u / .035) + np.floor(v / .035)) % 2; return ramp(.34 + .34 * a + .1 * nz(W, 9, 1), "553724", "946a46", "c79a62", "d9b877")
def save(m, n): os.makedirs(f"out/models/{n}", exist_ok=True); return m.bake(f"out/models/{n}/{n}.glb")


def well():
    m = Model("well", 2); r = np.random.default_rng(4); R, w = .74, .20
    for k, (y0, y1) in enumerate(((0, .24), (.235, .46), (.455, .66))):                               # three courses of separate stones
        n = 11; o = k * .5 + r.uniform(-.1, .1); g = np.linspace(0, 2 * np.pi, n + 1) + o * 2 * np.pi / n
        for i in range(n):
            a0, a1 = g[i] + .022, g[i + 1] - .022; ro = R + w * (1 - .12 * k) + r.uniform(-.025, .03); j = r.uniform(-.13, .13); P = lambda a, q, y: A(q * np.sin(a), y, q * np.cos(a)); am = (a0 + a1) / 2; y1_ = y1 + r.uniform(-.015, .01)
            m.sheet([[P(a0, ro - .035, y1_), P(am, ro + .01, y1_), P(a1, ro - .035, y1_)], [P(a0, ro, (y0 + y1) / 2), P(am, ro + .05, (y0 + y1) / 2), P(a1, ro, (y0 + y1) / 2)], [P(a0, ro - .03, y0), P(am, ro + .015, y0), P(a1, ro - .03, y0)]], rock, j=j)
            m.quad(P(a0, ro - .035, y1_), P(a1, ro - .035, y1_), P(a1, R, y1_), P(a0, R, y1_), rock, j=j + .08)
            for a, f in ((a0, 0), (a1, 1)): m.quad(*((P(a, R, y0), P(a, ro, y0), P(a, ro, y1_), P(a, R, y1_)) if not f else (P(a, ro, y0), P(a, R, y0), P(a, R, y1_), P(a, ro, y1_))), rock, j=-.25)
    n = 8; g = np.linspace(0, 2 * np.pi, n + 1) + .2                                                       # coping slabs worn by ropes
    for i in range(n):
        a0, a1 = g[i] + .015, g[i + 1] - .015; am = (a0 + a1) / 2; ri, ro = R - .06, R + .22; j = r.uniform(-.05, .14); y0, y1 = .65, .77 + r.uniform(-.01, .012); P = lambda a, q, y: A(q * np.sin(a), y, q * np.cos(a)); S = (a0, am, a1)
        m.sheet([[P(a, ri, y1) for a in S], [P(a, ro, y1) for a in S]], rock, j=j + .16); m.sheet([[P(a, ro, y1) for a in S], [P(a, ro + .01, y0) for a in S]], rock, j=j); m.sheet([[P(a, ri, y1) for a in S[::-1]], [P(a, ri, y0) for a in S[::-1]]], rock, j=j - .1)
        for a, f in ((a0, 0), (a1, 1)): m.quad(*((P(a, ri, y0), P(a, ro, y0), P(a, ro, y1), P(a, ri, y1)) if not f else (P(a, ro, y0), P(a, ri, y0), P(a, ri, y1), P(a, ro, y1))), rock, j=-.2)
    an = np.linspace(0, 2 * np.pi, 13); m.sheet([[A(R * np.sin(a), y, R * np.cos(a)) for a in an[::-1]] for y in (.72, .30)], rock, j=-.35, smooth=True); m.disc((0, .34, 0), [A(R * np.sin(a), .34, R * np.cos(a)) for a in an[:-1]], water)
    # two posts, bowed crossbeam, windlass with rope and bucket
    for s in (-1, 1): m.tube([(s * .93, 0, 0), (s * .92, 1.1, 0), (s * .90, 2.0, 0)], [.095, .085, .08], wood, n=6, along=0, c=LOG); m.beam((s * .90, 1.55, 0), (s * .55, 1.92, 0), .07, .07, wood); m.box(s * .93 - .16, 0, -.16, s * .93 + .16, .12, .16, stone, "FBLRT", w=2, h=2)
    m.tube([(-1.22, 2.08, 0), (-.6, 2.00, 0), (0, 1.97, 0), (.6, 2.00, 0), (1.22, 2.08, 0)], [.115, .10, .095, .10, .115], wood, n=7, along=0, c=LOG, tone=.06)
    m.tube([(-.98, 1.30, 0), (1.05, 1.30, 0)], .04, wood, n=6, along=0, c=LOG); m.tube([(-.30, 1.30, 0), (.30, 1.30, 0)], .11, wood, n=8, along=0, tone=.1)
    for x in np.linspace(-.16, .16, 6): m.tube([(x - .018, 1.30, 0), (x + .018, 1.30, 0)], .128, plain, n=8, cap=False, c="c7a56c", k=.25)
    m.beam((1.05, 1.30, 0), (1.05, 1.02, .10), .045, .045, wood); m.beam((1.03, 1.03, .10), (1.24, 1.03, .10), .045, .045, wood)
    m.tube([(.05, 1.22, .10), (.05, .98, .10)], .014, plain, n=4, cap=False, c="c7a56c", k=.25)
    def bucket(x, y, z, t=0.): m.lathe((x, y, z), [(.115, 0), (.15, .26)], wood, n=8, along=0, c=BAM, tone=-.05); m.lathe((x, y, z), [(.121, .05), (.127, .085)], plain, n=8, c="553724"); m.lathe((x, y, z), [(.143, .185), (.149, .22)], plain, n=8, c="553724"); m.disc((x, y + .20, z), [A(x + .14 * np.sin(a), y + .20, z + .14 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]], water); m.tube([(x - .145, y + .25, z), (x - .09, y + .40, z), (x + .09, y + .40, z), (x + .145, y + .25, z)], .012, plain, n=4, c="c7a56c", cap=False)
    bucket(.05, .60, .10); bucket(1.18, 0, .72)
    for x, z, s in ((-.75, .85, .34), (.35, 1.0, .28), (-1.12, .3, .30)):
        for a in (.3, 1.6): d = A(np.cos(a), 0, np.sin(a)) * s / 2; b = A(x, 0, z); m.quad(b - d, b + d, b + d + (0, s, 0), b - d + (0, s, 0), leaf, kind="fern", group="leaf", N=A(0, .8, .6))
    return save(m, "well")


def basket(m, x, y, z, r, h, items, cols, rng):
    m.lathe((x, y, z), [(r * .72, 0), (r, h)], wicker, n=9); m.lathe((x, y, z), [(r * 1.0, h - .01), (r * 1.06, h + .02), (r * .95, h + .035)], plain, n=9, c="946a46"); m.disc((x, y + h * .8, z), [A(x + r * .96 * np.sin(a), y + h * .8, z + r * .96 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 10)[:-1]], dark, c="3a2418")
    for i in range(items):
        a, q = i * 2.4, r * .62 * np.sqrt(i / items); s = r * .30 * rng.uniform(.85, 1.15); m.lathe((x + q * np.sin(a), y + h * .72 + (.7 - q / r) * .08, z + q * np.cos(a)), [(.001, 0), (s * .85, s * .4), (s, s * .95), (s * .6, s * 1.6), (.001, s * 1.85)], glaze, n=6, c=cols)


def stall():
    m = Model("shop_stall", 5); r = np.random.default_rng(8); X, z0, z1, H = .98, -.30, .34, .86
    m.box(-X, .06, z0, X, H - .06, z1, wood, "FBLR", along=0, c=WOOD2, tone=.08); m.box(-X - .08, H - .06, z0 - .07, X + .08, H, z1 + .08, wood, "FBLRTD", tone=.12)
    for x in np.linspace(-X, X, 5): m.box(x - .035, .0, z1, x + .035, H - .06, z1 + .03, wood, "FLR", along=0, tone=.12)
    for y in (.08, H - .13): m.box(-X, y, z1, X, y + .07, z1 + .025, wood, "FTD", tone=.05)
    # bamboo poles, sagging patched awning with a torn front edge
    Q = [(-1.20, .52, 2.02), (1.20, .52, 2.06), (-1.20, -.52, 2.38), (1.20, -.52, 2.34)]
    for x, z, h in Q: m.tube([(x, y, z) for y in (0, h * .5, h + .12)], [.042, .038, .034], wood, n=6, along=0, c=BAM); [m.tube([(x, y - .012, z), (x, y + .012, z)], .05, plain, n=6, cap=False, c="66523a") for y in np.arange(.45, h, .45)]
    m.tube([(-1.42, 2.05, .52), (1.42, 2.08, .52)], .034, wood, n=6, along=0, c=BAM); m.tube([(-1.40, 2.37, -.52), (1.38, 2.35, -.52)], .034, wood, n=6, along=0, c=BAM)
    top = []
    for t in np.linspace(0, 1, 6): top.append([A(x, (2.40 - .33 * t) - .14 * np.sin(np.pi * t) * (1 - .3 * abs(x)) - .05 * np.cos(x * 3.4) * np.sin(np.pi * t) + .012, -.56 + 1.12 * t) for x in np.linspace(-1.27, 1.27, 11)])
    CL = ("1f4853", "2f656d", "478488", "7fb0a8")
    def awn(W, u, v, rng, edge=False):
        c = ramp(.50 + .16 * np.cos(u * 9.5) + .16 * nz(W, 2.2, 1) + .05 * ((np.floor(u / .55) % 2) - .5), *CL); a = np.full(u.shape, 255.)
        if not edge:
            for px, pz, s, k in ((-.62, .05, .15, "ab9d84"), (.55, -.2, .12, "748992")): q = (np.abs(W[..., 0] - px) < s) & (np.abs(W[..., 2] - pz) < s); c[q] = C3(k) * (1 + .08 * nz(W, 9, 2)[q])[..., None]; e = q & ((np.abs(np.abs(W[..., 0] - px) - s) < .03) | (np.abs(np.abs(W[..., 2] - pz) - s) < .03)); c[e] *= .72
        else: a[v / v.max() > .62 + .32 * np.sin(u * 13 + 2 * np.sin(u * 5)) * .8 + .2 * nz(W, 9, 3)] = 0
        return np.dstack([c, a])
    m.sheet(top, awn, smooth=True, group="leafcloth"); fr = top[-1]; m.sheet([fr, [p + (0, -.26, .05 + .02 * np.sin(i * 1.9)) for i, p in enumerate(fr)]], awn, smooth=True, group="leafcloth", edge=True)
    for s in (-1, 1): e = [row[0 if s < 0 else -1] for row in top]; m.sheet([e, [p + (s * .03, -.2, 0) for p in e]], awn, smooth=True, group="leafcloth", edge=True)
    # goods
    CE = ("2f656d", "478488", "7fb0a8", "c7ddd0"); PE = ("98591c", "c77f2c", "e0a348", "f2c974"); CLAM = ("6b6152", "ab9d84", "ded3b7", "f2ead2"); TARO = ("3a2418", "553724", "836b4b", "ab9d84")
    basket(m, -.68, H, .02, .24, .14, 8, PE, r); basket(m, -.20, H, .10, .19, .09, 9, CLAM, r)
    m.lathe((.36, H, -.04), [(.07, 0), (.15, .10), (.165, .19), (.10, .30), (.05, .36), (.05, .44), (.075, .47)], glaze, n=9, c=CE); m.lathe((.68, H, .08), [(.06, 0), (.13, .09), (.13, .16), (.06, .25), (.035, .33), (.055, .37)], glaze, n=9, c=CE); m.tube([(.42, H + .42, -.04), (.55, H + .40, -.04), (.55, H + .28, -.04), (.50, H + .24, -.04)], .014, plain, n=4, c="478488", cap=False)
    for i in range(3): m.lathe((.12, H + i * .035, .14), [(.05, 0), (.095, .045)], glaze, n=8, c=CLAM)
    basket(m, -.80, 0, .72, .27, .20, 11, CLAM, r); basket(m, .82, 0, .74, .29, .19, 10, TARO, r)
    m.lathe((-1.42, 0, .10), [(.17, 0), (.215, .22), (.215, .38), (.18, .60)], wood, n=9, along=0, tone=-.05); [m.lathe((-1.42, 0, .10), [(q + .006, y), (q + .008, y + .04)], plain, n=9, c="2b2622") for q, y in ((.20, .10), (.205, .46))]; m.disc((-1.42, .60, .10), [A(-1.42 + .18 * np.sin(a), .60, .10 + .18 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 10)[:-1]], wood, tone=.1)
    # scale and a string of dried fish under the awning
    for i, x in enumerate((-.78, -.52, -.26)): m.quad((x - .085, 1.42, .50), (x + .085, 1.42, .50), (x + .085, 1.92, .50), (x - .085, 1.92, .50), fish, group="leafcloth", N=A(0, .4, .9))
    return save(m, "shop_stall")


def fish(W, u, v, rng):
    U, V = u / u.max() * 2 - 1, v / v.max(); b = np.abs(U) < .72 * np.sin(np.pi * np.clip(V * 1.18 - .12, 0, 1)); t = (V > .82) & (np.abs(U) < (V - .8) * 4.2); s = (V < .13) & (np.abs(U) < .22); return np.dstack([ramp(.62 - .45 * U - .3 * s + .15 * nz(W, 20, 1), "553724", "836b4b", "ab9d84", "c7ba9d"), (b | t | s) * 255.])


# ---------------------------------------------------------------------- banyan
def bark(W, u, v, rng, tone=0.):
    q = nz(np.dstack([u * 9, v * 1.3 + .3 * np.sin(u * 7), W[..., 0] * .4]), 1, 3) * .6 + nz(np.dstack([u * 20, v * 2.5, u * 0]), 1, 4) * .3; c = ramp(.50 + tone + .44 * q, "3a2418", "553724", "744d32", "946a46", "b58c60"); m = nz(W, 1.5, 6, 3) - .12 * np.clip(W[..., 1] - 1.2, 0, 3) > .42; c[m] = ramp(.5 + .5 * nz(W, 9, 4), "2f3b22", "44522a", "5c6b32")[m]; return c


def foliage(W, u, v, rng, k=0, tone=0.):
    """a spray of small pointed leaves"""
    h, w = u.shape; r = np.random.default_rng(50 + k); a = np.zeros((h, w), bool); t = np.zeros((h, w)); y, x = np.mgrid[0:h, 0:w]; n = int(h * w / 11)
    for i in range(n):
        an, q = r.uniform(0, 2 * np.pi), np.sqrt(r.random()) * .46; cx, cy = w * (.5 + q * np.cos(an)), h * (.5 + q * .86 * np.sin(an)); d = r.uniform(-.9, .9) + (0 if r.random() < .5 else np.pi); dx, dy = x - cx, y - cy; e = (dx * np.cos(d) + dy * np.sin(d)) / 2.7, (-dx * np.sin(d) + dy * np.cos(d)) / 1.25; z = e[0] ** 2 + e[1] ** 2 < 1; a |= z; t[z] = .60 - .42 * cy / h + r.uniform(-.16, .20)
    return np.dstack([ramp(t + tone, "1d3322", "2f4a2a", "44672f", "6a8a3c", "97a848", "c5bf5e"), a * 255.])


def banyan():
    m = Model("banyan", 7); r = np.random.default_rng(21); R = lambda a, b: r.uniform(a, b)
    # trunk: a core with strands wound round it, buttress roots running out over the ground
    m.tube([(0, -.05, 0), (.03, .8, 0), (-.05, 1.8, .02), (.04, 2.7, 0), (0, 3.4, 0)], [.92, .72, .62, .60, .50], bark, n=11, cap=False)
    for i in range(11):
        a = i * 2 * np.pi / 11 + R(-.2, .2); tw = R(.35, .9); L = R(1.5, 2.5); q = [(a + tw * t, .62 * (1 - .25 * t) + (.0 if t > .35 else (.35 - t) * 1.0), 3.0 * t) for t in (1, .8, .6, .42, .25, .12)]; P = [A(b * np.sin(c), y, b * np.cos(c)) for c, b, y in q]; e = A(np.sin(a), 0, np.cos(a)); s = A(np.cos(a), 0, -np.sin(a)); wob = R(-.3, .3)
        P += [e * 1.15 + (0, .16, 0), e * (L * .72) + s * wob * .5 + (0, .07, 0), e * L + s * wob + (0, -.03, 0)]; w = R(.8, 1.15); m.tube(P, np.array([.10, .13, .15, .17, .19, .20, .17, .11, .04]) * w, bark, n=6, cap=False, tone=R(-.08, .10))
    # boughs, low and wide
    tips = []
    for i in range(9):
        a = i * 2 * np.pi / 9 + R(-.2, .2); L = R(2.7, 3.7); e = A(np.sin(a), 0, np.cos(a) * .82); y1 = R(4.2, 5.0); P = [A(0, 2.5, 0) + e * .2, e * L * .32 + (0, 3.35, 0), e * L * .62 + (0, 3.95 + R(-.1, .2), 0), e * L + (0, y1, 0)]; m.tube(P, [.34, .25, .17, .07], bark, n=6, cap=False); tips.append(P[-1])
        s = A(e[2], 0, -e[0]); m.tube([P[2], P[2] + e * .5 + s * .55 + (0, .5, 0), P[2] + e * .8 + s * 1.1 + (0, .9, 0)], [.12, .08, .04], bark, n=5, cap=False); m.tube([P[1], P[1] + e * .4 - s * .4 + (0, .9, 0), P[1] + e * .6 - s * .7 + (0, 1.9, 0)], [.16, .11, .05], bark, n=5, cap=False)
    # crown: flattened clumps of leaf sprays on a wide dome, warm and light on top, dark below
    cl = []
    for ring, cnt, rad, y in ((0, 13, 4.05, 4.75), (1, 12, 3.2, 5.6), (2, 10, 2.25, 6.35), (3, 6, 1.15, 6.95), (6, 7, 2.75, 6.0), (7, 4, .7, 6.3), (4, 1, 0, 7.25), (5, 8, 2.2, 5.0)):
        for i in range(cnt): a = 2 * np.pi * (i + .5 * (ring % 2)) / cnt + R(-.12, .12); cl.append((A(rad * np.sin(a) * R(.92, 1.08), y + .22 + R(-.22, .22), rad * np.cos(a) * .86 * R(.92, 1.08)), R(.82, 1.12), ring))
    for c, s, ring in cl:
        inner = ring == 5; an = np.linspace(0, 2 * np.pi, 7); m.sheet([[c + A(s * .62 * q * np.sin(a), s * .40 * h, s * .62 * q * np.cos(a)) for a in an] for q, h in ((.05, .9), (.8, .45), (1, -.15), (.5, -.75), (.05, -.85))], plain, smooth=True, c="35552e", k=.4, f=6, dens=.5)
        for k in range(5 if inner else 15):
            z = R(-.45, 1); a = R(0, 2 * np.pi); q = np.sqrt(max(0, 1 - z * z)); d = A(q * np.sin(a), z * .72, q * np.cos(a)); p = c + d * s * .80; nrm = d * .55 + (c - A(0, 4.2, 0)) / 4 * .6 + (0, .35, 0); nrm /= np.linalg.norm(nrm); sz = s * R(.50, .66); f = d + A(0, .25, .55); f /= np.linalg.norm(f); rt = np.cross((0, 1, 0), f); rt /= np.linalg.norm(rt); up = np.cross(f, rt); ro = R(-.5, .5); rt, up = rt * np.cos(ro) + up * np.sin(ro), up * np.cos(ro) - rt * np.sin(ro)
            lev = int(np.clip((p[1] - 4.3) / 1.0 + z * .8 + R(-.4, .4), 0, 3)); v = int(r.integers(3)); m.quad(p - rt * sz - up * sz, p + rt * sz - up * sz, p + rt * sz + up * sz, p - rt * sz + up * sz, foliage, group="leaf", N=nrm, share=("leaf", lev, v), k=v, tone=(-.20, -.08, .03, .11)[lev])
    # aerial roots: curtains from the boughs, some have reached the ground and thickened
    RT = lambda W, u, v, rng: ramp(.55 + .35 * nz(W * [6, 1, 6], 2, 3), "553724", "744d32", "946a46", "b58c60")
    for i in range(20):
        a = (-1.45 + i * .2417) if i < 13 else R(1.8, 4.5); q = R(2.7, 3.9) if i < 13 else R(1.6, 3.6); c = A(q * np.sin(a), 0, q * np.cos(a) * .85)
        for _ in range(int(R(5, 9))): x, z = c[0] + r.normal(0, .20), c[2] + r.normal(0, .12); y = 4.70 - .05 * q; L = min(R(1.1, 3.4), y - .4); m.tube([(x, y, z), (x + R(-.05, .05), y - L * .5, z + R(-.05, .05)), (x + R(-.07, .07), y - L, z)], [.026, .022, .014], RT, n=3, cap=False)
    for x, z, w in ((-2.3, .55, .10), (-2.05, .75, .05), (2.05, .8, .12), (2.35, .55, .06), (1.4, -1.6, .11), (-1.3, -1.7, .09), (2.75, -.5, .07)): m.tube([(x * 1.03, 4.4, z), (x + R(-.1, .1), 2.9, z + R(-.08, .08)), (x + R(-.12, .12), 1.4, z + R(-.08, .08)), (x, .35, z), (x + R(-.05, .05), -.03, z)], np.array([.8, .8, 1, 1.25, 2.0]) * w, bark, n=5, cap=False, tone=.06)
    for x, z, s in ((-1.7, 1.5, .5), (1.3, 1.9, .42), (2.6, .9, .45), (-2.6, .5, .4)):
        for a in (.3, 1.4, 2.4): d = A(np.cos(a), 0, np.sin(a)) * s / 2; b = A(x, 0, z); m.quad(b - d, b + d, b + d + (0, s, 0), b - d + (0, s, 0), leaf, kind="fern", group="leaf", N=A(0, .8, .6))
    return save(m, "banyan")


if __name__ == "__main__": [dict(well=well, shop_stall=stall, banyan=banyan)[n]() for n in (sys.argv[1:] or ("well", "shop_stall", "banyan"))]
