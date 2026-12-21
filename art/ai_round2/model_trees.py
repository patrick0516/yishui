# -*- coding: utf-8 -*-
"""Bamboo and trees of the fishing village (scripted low-poly models). East (+x) is the sea: wind-shaped trees lean to -x."""
import sys
from house_kit import *
from model_props import bark
CULM = ("35552e", "4f7238", "7f8a42", "97a848", "c7ba6e")


def culm(W, u, v, rng, L=.30, dry=0.): f = v / L % 1; o = ramp(.50 + .26 * np.sin(u / u.max() * 6.28) + .10 * nz(W, 5, 1) + .22 * ((f > .05) & (f < .13)) - .42 * (f < .05), *(CULM if not dry else ("553724", "836b4b", "b58c60", "c7ba6e"))); return o


def spray(W, u, v, rng, k=0, tone=0., c=("1d3322", "2f4a2a", "44672f", "6a8a3c", "97a848"), a=2.7, b=1.25, dens=11, hang=0., spot=None):
    """a spray of small pointed leaves, a x b texels; hang: 1 = all pointing down; spot: colour of a few berries"""
    h, w = u.shape; r = np.random.default_rng(70 + k); al = np.zeros((h, w), bool); t = np.zeros((h, w)); y, x = np.mgrid[0:h, 0:w]
    for i in range(int(h * w / dens)):
        an, q = r.uniform(0, 2 * np.pi), np.sqrt(r.random()) * .46; cx, cy = w * (.5 + q * np.cos(an)), h * (.5 + q * .86 * np.sin(an)); d = (np.pi / 2 + r.normal(0, .35)) if r.random() < hang else r.uniform(-.9, .9); dx, dy = x - cx, y - cy; z = ((dx * np.cos(d) + dy * np.sin(d)) / a) ** 2 + ((-dx * np.sin(d) + dy * np.cos(d)) / b) ** 2 < 1; al |= z; t[z] = .60 - .42 * cy / h + r.uniform(-.16, .20)
    o = ramp(t + tone, *c)
    if spot:
        for i in range(7): cx, cy = r.uniform(.25, .75) * w, r.uniform(.3, .8) * h; z = (x - cx) ** 2 + (y - cy) ** 2 < 2.2; o[z] = C3(spot); al |= z
    return np.dstack([o, al * 255.])


def needles(W, u, v, rng, k=0, tone=0., c=("1d3322", "233a26", "35552e", "4f7238", "7f8a42")):
    """fans of pine needles opening upwards"""
    h, w = u.shape; r = np.random.default_rng(30 + k); al = np.zeros((h, w), bool); t = np.zeros((h, w)); y, x = np.mgrid[0:h, 0:w]
    for i in range(int(h * w / 42)):
        cx, cy = w * r.uniform(.16, .84), h * r.uniform(.40, .88); L = r.uniform(5, 8); an = np.arctan2(-(y - cy), x - cx); q = np.hypot(x - cx, y - cy); z = (q < L) & (np.abs(an - np.pi / 2) < 1.35) & (np.abs(np.sin((an - .2 * i) * 6)) < .55) | (q < 1.3); al |= z; t[z] = .30 + .07 * q[z] + r.uniform(-.10, .12)
    return np.dstack([ramp(t + tone, *c), al * 255.])


def bough(m, P, R, tone=0., mat=bark, n=6, **kw): m.tube(P, R, mat, n=n, cap=False, tone=tone, **kw)


def clump(m, r, c, s, mat, flat=.72, n=14, size=(.50, .66), y0=4.2, core="2f4a2a", lev=None, top=1., seed=0, **kw):
    """rounded mass of leaf cards round a dark core; light towards the top"""
    an = np.linspace(0, 2 * np.pi, 7); m.sheet([[c + A(s * .60 * q * np.sin(a), s * .52 * flat * h, s * .60 * q * np.cos(a)) for a in an] for q, h in ((.05, .9), (.8, .45), (1, -.15), (.5, -.75), (.05, -.85))], plain, smooth=True, c=core, k=.4, f=6, dens=.5)
    for k in range(n):
        z = r.uniform(-.45, 1); a = r.uniform(0, 2 * np.pi); q = np.sqrt(max(0, 1 - z * z)); d = A(q * np.sin(a), z * flat, q * np.cos(a)); p = c + d * s * .80; nr = d * .6 + A(0, .4, .15); nr /= np.linalg.norm(nr); sz = s * r.uniform(*size); f = d + A(0, .25, .55); f /= np.linalg.norm(f); rt = np.cross((0, 1, 0), f); rt /= np.linalg.norm(rt); up = np.cross(f, rt); ro = r.uniform(-.35, .35); rt, up = rt * np.cos(ro) + up * np.sin(ro), up * np.cos(ro) - rt * np.sin(ro)
        l = int(np.clip(1.4 + z * 1.6 + (c[1] - y0) * .8 + r.uniform(-.5, .5), 0, 3)); v = int(r.integers(3)); m.quad(p - rt * sz - up * sz, p + rt * sz - up * sz, p + rt * sz + up * sz, p - rt * sz + up * sz, mat, group="leaf", N=nr, share=(mat.__name__, seed, l, v), k=v + seed, tone=(-.20, -.08, .03, .12)[l] * top, **kw)


def bamboo_leaf(W, u, v, rng, k=0, tone=0.): return spray(W, u, v, rng, k, tone, ("233a26", "35552e", "4f7238", "7f8a42", "97a848", "c7ba6e"), a=4.6, b=1.0, dens=17, hang=.75)


def bamboo(v):
    n = f"bamboo_{v}"; m = Model(n, 3); r = np.random.default_rng(dict(a=4, b=8, c=15)[v]); R = r.uniform
    def cane(x, z, H, lean, rad=.036, leaves=6, dry=False, low=.42):
        d = A(np.cos(lean), 0, np.sin(lean)); b = R(.10, .30) * H; P = [A(x, -.03, z), A(x, H * .4, z) + d * b * .10, A(x, H * .75, z) + d * b * .45, A(x, H * .97, z) + d * b]; m.tube(P, [rad, rad * .95, rad * .72, rad * .3], culm, n=6, cap=False, dry=dry); pt = lambda t: np.array([np.interp(t, (0, .4, .75, .97), [p[i] for p in P]) for i in range(3)])
        for j in range(leaves):
            t = low + (1.0 - low) * (j + .6) / leaves; a = R(0, 6.28); p = pt(min(t, .97)); s = R(.30, .46) * (1.15 - .35 * t); o = A(np.cos(a), 0, np.sin(a)); c = p + o * s * .55 + A(0, -.06, 0); m.tube([p, p + o * s * .4 + A(0, .08, 0)], [.010, .006], plain, n=3, cap=False, c="7f8a42"); l = int(np.clip(t * 4 - 1 + R(-.6, .6), 0, 3)); k = int(r.integers(4)); f = o * .5 + A(R(-.3, .3), .25, .7); f /= np.linalg.norm(f); rt = np.cross((0, 1, 0), f); rt /= np.linalg.norm(rt); up = np.cross(f, rt)
            for q in (0, 1): e = rt if q == 0 else np.cross(up, rt) * .9; m.quad(c - e * s - up * s, c + e * s - up * s, c + e * s + up * s, c - e * s + up * s, bamboo_leaf, group="leaf", N=A(o[0] * .3, .85, .45), share=("bl", l, k), k=k, tone=(-.18, -.06, .04, .12)[l])
    if v == "a":                                                                                         # tall old clump, tops hanging outwards
        for i in range(17): a = i * 2.4; q = .62 * np.sqrt((i + .3) / 17); cane(q * np.cos(a), q * np.sin(a) * .8, R(3.7, 5.0), a + R(-.4, .4), R(.032, .046), 7, low=.36)
        for i in range(3): a = R(0, 6.28); m.lathe((.72 * np.cos(a), -.02, .6 * np.sin(a)), [(.05, 0), (.045, .16), (.002, .42)], roots, n=6)
        cane(.35, .55, 2.6, 1.0, .03, 0, dry=True)
    elif v == "b":                                                                                       # a hedge two cells and a half long, for closing off the edge of the map
        for i in range(19): cane(-1.02 + i * .113 + R(-.05, .05), R(-.28, .28), R(2.7, 3.7), (np.pi / 2 if R(0, 1) < .6 else R(0, 6.28)) + R(-.5, .5), R(.024, .034), 6, low=.26)
    else:                                                                                                # young thin bamboo, new shoots, one fallen cane
        for i in range(8): a = i * 2.4; q = .55 * np.sqrt((i + .3) / 8); cane(q * np.cos(a), q * np.sin(a) * .8, R(1.9, 2.9), a, R(.018, .026), 5, low=.34)
        for x, z, h in ((.48, .34, .52), (.30, .52, .34), (-.55, .30, .60), (-.36, .50, .26), (.68, .05, .24)): m.lathe((x, -.02, z), [(.055, 0), (.052, h * .4), (.03, h * .78), (.002, h)], roots, n=6)
        m.tube([(-.95, .05, .62), (0, .07, .72), (1.0, .04, .60)], [.034, .032, .024], culm, n=6, dry=True)
    for x, z, s in ((-.7, .5, .3), (.75, .45, .34), (.1, .62, .26)): tuft(m, x, z, s, mat=blades, k=int(x * 9) + 9, n=12)
    m.lathe((0, -.02, 0), [(.95 if v != "b" else .5, 0), (.6 if v != "b" else .35, .05), (.002, .07)], litter, n=10); return save(m, n)


def roots(W, u, v, rng): return ramp(.55 + .3 * np.sin(v * 38 + np.abs(u / u.max() - .5) * 9) * .8 + .1 * nz(W, 9, 1), "3a2418", "66523a", "946a46", "c7ba6e")
def litter(W, u, v, rng): return ramp(.45 + .4 * nz(W * [2, 1, 6], 4, 2) + .15 * nz(W, 14, 3), "3a2418", "553724", "66523a", "836b4b", "a0855e")


def chinaberry_leaf(W, u, v, rng, k=0, tone=0.): return spray(W, u, v, rng, k, tone, ("233a26", "35552e", "4f7238", "7f8a42", "97a848", "c7ba6e"), a=2.2, b=.9, dens=10, spot="c7a56c" if k % 3 == 0 else None)


def chinaberry():
    """open umbrella crown, thin smooth trunk, yellow berries left on for the winter"""
    m = Model("tree_chinaberry", 3); r = np.random.default_rng(6); R = r.uniform; bk = dict(tone=.02)
    bough(m, [(0, -.05, 0), (.06, .7, .02), (-.02, 1.5, 0), (.05, 2.35, .03)], [.20, .145, .125, .11], n=8, **bk); [bough(m, [(.10 * np.cos(a), .22, .10 * np.sin(a)), (.30 * np.cos(a), .06, .30 * np.sin(a)), (.52 * np.cos(a), -.03, .52 * np.sin(a))], [.08, .06, .03], n=5) for a in (.4, 1.9, 3.3, 4.9)]
    for i in range(6):
        a = i * 1.047 + R(-.2, .2); L = R(1.15, 1.65); e = A(np.cos(a), 0, np.sin(a) * .9); y1 = R(3.7, 4.2); P = [A(.04, 2.15 + .05 * i, .02), e * L * .42 + (0, 2.95, 0), e * L * .8 + (0, 3.5, 0), e * L + (0, y1, 0)]; bough(m, P, [.085, .06, .042, .022], n=5, **bk); s = A(e[2], 0, -e[0]); bough(m, [P[1], P[1] + e * .3 + s * .35 + (0, .5, 0), P[1] + e * .4 + s * .6 + (0, .9, 0)], [.045, .03, .015], n=4)
        clump(m, r, P[-1] + (0, .12, 0), R(.60, .74), chinaberry_leaf, flat=.48, n=12, y0=4.0); clump(m, r, P[1] + e * .4 + s * .6 + (0, 1.0, 0), R(.52, .62), chinaberry_leaf, flat=.48, n=10, y0=4.0)
    for x, z in ((.1, .1), (-.5, -.2), (.5, -.35)): clump(m, r, A(x, 4.42, z), .72, chinaberry_leaf, flat=.45, n=13, y0=4.0)
    for x, z, s in ((.34, .22, .3), (-.36, .12, .26)): tuft(m, x, z, s)
    return save(m, "tree_chinaberry")


def tallow_leaf(W, u, v, rng, k=0, tone=0.): return spray(W, u, v, rng, k, tone, (("3a2418", "553724", "744d32", "946a46", "b58c60", "d9b877"), ("35552e", "66523a", "7f8a42", "a0855e", "c7a56c", "d9b877"), ("3a2418", "553724", "744d32", "98591c", "c77f2c", "d9b877"))[k % 3], a=1.9, b=1.6, dens=10)


def tallow():
    """autumn tallow tree: ochre and gold, the one warm crown in the village"""
    m = Model("tree_tallow", 3); r = np.random.default_rng(12); R = r.uniform
    bough(m, [(0, -.05, 0), (-.05, .6, .03), (.08, 1.3, -.02), (.02, 2.0, .02), (.06, 2.9, 0)], [.24, .18, .155, .13, .08], n=8, tone=-.06); [bough(m, [(.12 * np.cos(a), .26, .12 * np.sin(a)), (.34 * np.cos(a), .07, .34 * np.sin(a)), (.60 * np.cos(a), -.03, .60 * np.sin(a))], [.10, .07, .03], n=5, tone=-.06) for a in (.1, 1.4, 2.7, 4.0, 5.2)]
    for i in range(7):
        a = i * 2.4; y = 1.75 + i * .22; L = R(.80, 1.10) * (1.12 - .07 * i); e = A(np.cos(a), 0, np.sin(a) * .9); T = e * L + (0, y + R(.75, 1.0), 0); bough(m, [A(.03, y, 0), e * L * .5 + (0, y + .45, 0), T], [.085, .055, .025], n=5, tone=-.06); clump(m, r, T, R(.72, .90), tallow_leaf, flat=.80, n=14, y0=3.4, core="744d32")
    clump(m, r, A(.05, 4.05, 0), .80, tallow_leaf, flat=.85, n=16, y0=3.4, core="744d32"); clump(m, r, A(-.1, 3.1, .3), .75, tallow_leaf, flat=.8, n=12, y0=3.4, core="744d32")
    for i in range(16): a, q = R(0, 6.28), R(.4, 1.5); x, z = q * np.cos(a), q * np.sin(a); m.quad((x - .045, .012, z + .04), (x + .045, .012, z + .04), (x + .045, .012, z - .04), (x - .045, .012, z - .04), plain, c=("98591c", "c77f2c", "d9a066")[i % 3])
    tuft(m, .4, .2, .3); return save(m, "tree_tallow")


def pinebark(W, u, v, rng, tone=0.): a, b = u / .085, v / .13; q = nz(np.dstack([a * .9, b * .9 + .5 * np.floor(a), W[..., 0] * 0]), 1, 3); j = rnd(np.floor(a + .4 * np.sin(b * 1.7)) * 12.9 + np.floor(b + .5 * np.floor(a)) * 78.2); e = ((b + .5 * np.floor(a)) % 1 < .16) | ((a + .4 * np.sin(b * 1.7)) % 1 < .16); return ramp(.52 + tone + .30 * (j - .5) + .2 * q - .38 * e, "1d1512", "3a2418", "553724", "744d32", "a5643c")


def pad(m, r, c, rx, rz, n=16, y0=3.2, tilt=0.):
    """one flat layer of pine foliage"""
    an = np.linspace(0, 2 * np.pi, 9); f = lambda x, h, z: c + A(x, h + tilt * x, z); m.sheet([[f(rx * q * np.sin(a), h, rz * q * np.cos(a)) for a in an] for q, h in ((.05, .20), (.6, .16), (.88, .02), (.6, -.07), (.05, -.08))], plain, smooth=True, c="233a26", k=.4, f=6, dens=.5)
    for i in range(n):
        a = i * 2.4; q = np.sqrt((i + .5) / n) * .92; x, z = rx * q * np.sin(a), rz * q * np.cos(a); s = r.uniform(.24, .34); p = f(x, .10 + .16 * (1 - q), z); yaw = r.uniform(-.7, 1.2); d = A(np.cos(yaw), 0, -np.sin(yaw)) * s; l = int(np.clip(1.5 + (c[1] - y0) * 1.1 + r.uniform(-.8, .8), 0, 3)); v = int(r.integers(3)); u = A(-.12 * np.sin(yaw), 1, -.35) * s * 1.1; m.quad(p - d - u * .5, p + d - u * .5, p + d + u * 1.2, p - d + u * 1.2, needles, group="leaf", N=A(.1, .9, .35), share=("nd", l, v), k=v, tone=(-.16, -.04, .06, .16)[l])


def pine():
    """old coast pine: bent trunk, foliage in flat layers"""
    m = Model("tree_pine", 3); r = np.random.default_rng(9)
    T = [(0, -.05, 0), (.10, .7, .03), (.32, 1.45, 0), (.22, 2.3, -.04), (-.08, 3.1, 0), (-.02, 3.9, .03), (.06, 4.35, 0)]; bough(m, T, [.27, .20, .175, .15, .12, .08, .04], mat=pinebark, n=9); [bough(m, [(.13 * np.cos(a), .24, .13 * np.sin(a)), (.38 * np.cos(a), .08, .38 * np.sin(a)), (.68 * np.cos(a), -.03, .68 * np.sin(a))], [.10, .08, .03], mat=pinebark, n=5) for a in (.5, 1.8, 3.2, 4.6)]
    for (x0, y0, z0), (x1, y1, z1), rx, rz in (((.30, 1.75, 0), (1.45, 2.25, .35), .72, .52), ((.18, 2.35, 0), (-1.20, 2.75, .25), .80, .56), ((.05, 2.8, 0), (.95, 3.25, -.35), .74, .54), ((-.06, 3.2, 0), (-.85, 3.62, -.30), .66, .50), ((-.05, 3.5, 0), (.62, 3.98, .28), .62, .46), ((.05, 4.3, 0), (.04, 4.52, 0), .70, .52)):
        a, b = A(x0, y0, z0), A(x1, y1, z1); bough(m, [a, (a + b) / 2 + (0, -.05, 0), b], [.075, .055, .03], mat=pinebark, n=5); pad(m, r, b, rx, rz, 18)
    bough(m, [(.24, 2.05, 0), (.62, 2.0, .30), (.80, 2.12, .42)], [.05, .035, .012], mat=pinebark, n=5); tuft(m, .45, .28, .28); tuft(m, -.4, .2, .3); pebble(m, (.55, -.03, .30), .16, .8, r); return save(m, "tree_pine")


def pine_wind():
    """the pine on the shore: forty years of sea wind have laid it over towards the land"""
    m = Model("tree_pine_windswept", 3); r = np.random.default_rng(19)
    T = [(.55, -.08, 0), (.42, .45, .02), (.05, 1.05, .03), (-.55, 1.62, .0), (-1.30, 2.02, -.03), (-2.05, 2.42, 0), (-2.75, 2.62, .02)]; bough(m, T, [.30, .24, .21, .18, .14, .09, .04], mat=pinebark, n=9)
    for a, L in ((-.5, 1.25), (.35, 1.05), (1.3, .75), (2.6, .55), (-1.5, .8), (3.9, .5)): bough(m, [(.52 + .15 * np.cos(a), .30, .15 * np.sin(a)), (.55 + L * .55 * np.cos(a), .12, L * .55 * np.sin(a)), (.55 + L * np.cos(a), -.04, L * np.sin(a))], [.13, .09, .035], mat=pinebark, n=6)      # roots holding on, longest on the sea side
    for (x0, y0), (x1, y1, z1), rx, rz in (((-.35, 1.45), (-1.15, 2.45, .42), .74, .44), ((-.75, 1.72), (-1.62, 2.72, -.30), .82, .46), ((-1.30, 2.02), (-2.30, 2.40, .48), .74, .42), ((-1.7, 2.25), (-2.62, 3.02, -.12), .86, .48), ((-2.3, 2.5), (-3.35, 2.78, .10), .78, .42)):
        a, b = A(x0, y0, 0), A(x1, y1, z1); bough(m, [a, a * .45 + b * .55 + (.10, .12, 0), b], [.07, .05, .025], mat=pinebark, n=5); pad(m, r, b, rx, rz, 18, y0=2.5, tilt=-.10)
    for P in ([(.12, .95, 0), (.42, 1.45, .08), (.30, 1.95, .12), (.02, 2.25, .14)], [(-.45, 1.55, 0), (-.18, 2.0, -.12), (-.42, 2.45, -.16)], [(.25, 1.65, .10), (.42, 1.92, .16), (.30, 2.15, .2)]): bough(m, P, np.linspace(.06, .012, len(P)), mat=wood, n=5, along=0, c=GREY)     # branches the wind has stripped bare on the sea side
    for x, z, q in ((.95, .22, .26), (.60, .42, .17), (.15, -.35, .20), (1.15, -.18, .15)): pebble(m, (x, -.05, z), q, .8, r)
    for x, z, s in ((.25, .35, .4), (-.15, .1, .34), (1.2, .1, .3)): tuft(m, x, z, s, mat=blades, k=int(x * 7) + 5, n=12)
    return save(m, "tree_pine_windswept")


def bush_leaf(W, u, v, rng, k=0, tone=0.): return spray(W, u, v, rng, k, tone, ("1d3322", "233a26", "35552e", "4f7238", "7f9a48"), a=2.3, b=1.5, dens=10, spot="ded3b7" if k % 3 == 1 else None)


def bush(v):
    n = f"bush_{v}"; m = Model(n, 3); r = np.random.default_rng(dict(a=2, b=3)[v]); L = ((0, .42, 0, .58), (.42, .30, .15, .42), (-.40, .32, .10, .44), (.05, .28, .38, .38)) if v == "a" else ((-.55, .32, 0, .44), (0, .50, -.05, .58), (.58, .36, .05, .48), (.98, .24, .12, .32), (-.95, .22, .10, .30))
    for x, y, z, s in L: clump(m, r, A(x, y, z), s, bush_leaf, flat=.8, n=12, y0=.35, core="233a26")
    tuft(m, .3, .5, .26); tuft(m, -.45, .45, .24); return save(m, n)


ALL = {**{f"bamboo_{v}": (bamboo, v) for v in "abc"}, "tree_chinaberry": (chinaberry,), "tree_tallow": (tallow,), "tree_pine": (pine,), "tree_pine_windswept": (pine_wind,), **{f"bush_{v}": (bush, v) for v in "ab"}}
if __name__ == "__main__": [ALL[n][0](*ALL[n][1:]) for n in (sys.argv[1:] or ALL)]
