# -*- coding: utf-8 -*-
"""Seamless ground textures for the 3D village: 128 x 128 px = 4 x 4 cells = 3.4 m, same texel size as houses and people, 60 colours.
All variants of one ground share the same outermost pixels, so any variant can sit next to any other (and itself).
usage: ground_tex.py  -> out/ground/<id>.png, sheet.png"""
import os
import numpy as np
from PIL import Image
from style_assets import quant
from kit3d import ramp, C3
N = 128; Y, X = np.mgrid[0:N, 0:N]; D = np.minimum(np.minimum(X, N - 1 - X), np.minimum(Y, N - 1 - Y)).astype(float)       # distance to the border
M = np.clip((D - 5) / 18, 0, 1); M = M * M * (3 - 2 * M); OUT = "out/ground"


def pn(n, seed, oct=2, m=None):
    """periodic value noise, n (x m) lattice cells across the tile, -1..1"""
    m = m or n; r = np.random.default_rng(seed); o = 0; a = 1; tot = 0
    for k in range(oct):
        nx, ny = n << k, m << k; L = r.random((ny, nx)); fx, fy = X * nx / N, Y * ny / N; i, j = fx.astype(int), fy.astype(int); u, v = fx - i, fy - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda a_, b_: L[(j + b_) % ny, (i + a_) % nx]
        o = o + a * ((g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v); tot += a; a *= .5
    o = o / tot; return np.clip((o - o.mean()) / (o.std() * 2.2), -1, 1)


def mix(n, seed, v, oct=2, m=None):
    """noise that is the shared one at the border and the variant's own inside"""
    return (pn(n, seed, oct, m) * (1 - M) + pn(n, seed + 100 * (v + 1), oct, m) * M) / np.sqrt(M * M + (1 - M) ** 2)


def blob(cx, cy, rad, seed, sq=.8):
    """soft irregular patch well inside the tile: > 0 inside"""
    return rad - np.hypot(X - cx, (Y - cy) / sq) + rad * (.42 * pn(4, seed, 3) + .14 * pn(14, seed + 1))


def spots(k, seed, v, rim=16, k0=None):
    """scattered points: shared ones near the border, own ones inside; k = how many over the whole tile"""
    o = []
    for s, inner, n in ((seed, 0, k0 or k), (seed + 100 * (v + 1), 1, k)):
        r = np.random.default_rng(s)
        for x, y, q, w in r.random((int(n), 4)):
            x, y = int(x * N), int(y * N)
            if (D[y, x] >= rim) == bool(inner): o.append((x, y, q, w))
    return o


def put(c, x, y, h): c[y % N, x % N] = C3(h)


def pebbles(c, k, seed, v, cols=("ab9d84", "8d816c", "4a3b2a"), big=.3, k0=None):
    for x, y, q, w in spots(k, seed, v, k0=k0):
        n = 2 + (q < big) + (q < big * .4)
        for i in range(n): put(c, x + i, y, cols[0] if w < .6 else cols[1]); put(c, x + i, y + 1, cols[1] if n > 2 else cols[2])
        if n > 2: [put(c, x + i, y + 2, cols[2]) for i in range(n)]


# ------------------------------------------------------------------------------------------ the five grounds
def grass(v):
    t = .52 + .15 * M * mix(3, 1, v) + .15 * mix(9, 2, v, 3) + .06 * mix(43, 3, v, 1); c = ramp(t, "2b4530", "3d5c3a", "3d5c3a", "547546", "547546", "547546")
    ol = mix(6, 4, v, 3) + .35 * mix(22, 5, v, 1); q = (ol > .44) & (t > .40); c[q] = C3("65692b"); q = (ol > .44) & (t <= .40); c[q] = C3("48501f")                       # olive, sun-dried drifts
    if v == 2:                                                                                          # trodden, dry, earth showing
        q = blob(60, 62, 24, 77, .6) - 9 * (pn(16, 80) > .25); z = q > 0; c[(q > -4) & ~z & (pn(30, 81, 1) > -.3)] = C3("65692b"); c[z] = ramp(.5 + .4 * pn(16, 78)[z], "66523a", "836b4b", "836b4b", "a0855e")
    for x, y, q, w in spots((250, 330, 230)[v], 11, v, k0=250):                                                   # tufts: two or three blades from one dark foot
        L = 2 + int(q * 3); a, b = (("85873c", "6f8f54") if w < .35 else ("6f8f54", "547546")); put(c, x, y + 1, "2b4530"); put(c, x + 1, y + 1, "2b4530")
        for i in range(L): put(c, x - (i > 1), y - i, a if i == L - 1 else b); put(c, x + 2 + (i > 0), y - i + 1, b) if i < L - 1 else None
    for x, y, q, w in spots((5, 34, 6)[v], 12, v, k0=5):
        f = "ded3b7" if q < .6 else "cbc573"; put(c, x, y, f); put(c, x + 1, y, f); put(c, x, y + 1, "2b4530")
        if w < .4: put(c, x + 3, y + 2, f); put(c, x + 3, y + 3, "2b4530")
    if v == 1:
        for x, y, q, w in spots(16, 13, v, k0=1):                                                               # clover-like broad leaves
            for i, j in ((0, 0), (1, 0), (-1, 1), (2, 1), (0, 2), (1, 2)): put(c, x + i, y + j, "3d5c3a" if w < .5 else "547546")
            put(c, x, y, "6f8f54")
    if v == 2: pebbles(c, 12, 14, v, k0=1)
    return c


def dirt(v):
    t = .47 + .16 * M * mix(3, 21, v, 3) + .19 * mix(8, 22, v, 3, 11) + .05 * mix(50, 23, v, 1); c = ramp(t, "66523a", "836b4b", "836b4b", "836b4b", "a0855e", "a0855e", "bba075")
    if v == 2:                                                                                          # two cart ruts along x: repeats left-right with itself, joins a and b above and below
        mid = 64 + 1.8 * np.sin(X * 2 * np.pi / N) + .9 * np.sin(X * 6 * np.pi / N + 1); n = pn(24, 24)
        for o in (-22, 22):
            d = np.abs(Y - mid - o) + .9 * n; c[d < 6.0] = c[d < 6.0] * .4 + C3("a0855e") * .6; c[d < 4.2] = C3("836b4b"); c[d < 2.8] = C3("66523a"); c[(d < 1.6) & (pn(9, 25, 2, 3) > -.1)] = C3("4a3b2a")
        q = (np.abs(Y - mid) < 9 + 4 * pn(8, 26)) & (pn(20, 27) > .25); c[q] = C3("65692b")
        for x, y, w, z in spots(70, 28, v):
            if abs(y - 64) < 9: [put(c, x, y - i, "6f8f54" if i > 1 else "3d5c3a") for i in range(3)]
        for i in range(7): x, y = int(9 + i * 18.3), 64 + (-9 if i % 2 else 8); [put(c, x + a, y + b, "66523a") for a, b in ((0, 0), (1, -1), (2, -1), (3, 0), (3, 1), (0, 1))]    # hoof marks
    elif v == 1:                                                                                          # dried puddle with cracks, more stones
        q = np.maximum(blob(56, 62, 20, 31, .6), blob(84, 74, 11, 35, .6)); z = q > 0; c[(q > -2.2) & ~z] = C3("a0855e"); c[z] = ramp(.5 + .3 * pn(12, 36)[z], "66523a", "836b4b", "836b4b"); r = np.random.default_rng(33); P = r.uniform(24, 104, (60, 2)); e = np.sort(np.hypot(X[..., None] - P[:, 0], (Y[..., None] - P[:, 1]) * 1.3), axis=2); c[z & (q > 2) & (e[..., 1] - e[..., 0] < .9)] = C3("66523a")
    pebbles(c, (46, 90, 26)[v], 29, v, big=.35, k0=46)
    for x, y, q, w in spots(26, 30, v): put(c, x, y, "4a3b2a"); put(c, x + 1, y, "66523a")
    if v == 0:
        for x, y, q, w in spots(9, 34, v):                                                                # old footprints
            for i in range(5): put(c, x + i, y, "836b4b"); put(c, x + i, y + 1, "66523a" if 0 < i < 4 else "836b4b")
    return c


def slab(v, gx=5, gy=6):
    """irregular paving stones sunk into the earth; b overgrown and broken, c worn bright by feet"""
    r0, r1 = np.random.default_rng(41), np.random.default_rng(141 + v * 100); S = r0.random((gy, gx, 4)); T = r1.random((gy, gx, 4)); S[1:-1, 1:-1] = T[1:-1, 1:-1]; fx, fy = (X + 2.2 * pn(8, 42)) * gx / N, (Y + 2.2 * pn(8, 43)) * gy / N
    i, j = np.floor(fx).astype(int), np.floor(fy).astype(int); d1 = np.full((N, N), 9.); d2 = d1.copy(); tone = np.zeros((N, N)); kind = tone.copy(); ly = tone.copy(); lx = tone.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            s = S[(j + b) % gy, (i + a) % gx]; ex, ey = fx - (i + a + .24 + .52 * s[..., 0]), fy - (j + b + .24 + .52 * s[..., 1]); d = (np.abs(ex) ** 2.6 + np.abs(ey) ** 2.6) ** (1 / 2.6); n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); tone, kind, lx, ly = (np.where(n, p, q) for p, q in ((s[..., 2], tone), (s[..., 3], kind), (ex, lx), (ey, ly))); d1 = np.where(n, d, d1)
    e = (d2 - d1) * 22; f = mix(16, 44, v, 2); t = .46 + .30 * (tone - .5) + .15 * f + .07 * mix(5, 45, v) + (0, -.05, .12)[v] * M + .10 * ((e > 2.4) & (e < 4.4) & (ly < 0)) - .10 * ((e < 4.4) & (ly > .1)); c = np.where((kind * 7 % 1 < .36)[..., None], ramp(t - .02, "34373e", "4a4f56", "666c70", "666c70", "868b89", "9babac"), ramp(t, "4a4843", "6b6152", "8d816c", "8d816c", "ab9d84", "c7ba9d"))
    cr = (np.abs(lx * .8 + ly * (kind * 3 - 1.5) + .12 * pn(10, 46)) < .028) & (kind > .80 - .2 * (v == 1) * (M > .5)); c[cr] = C3("4a4843"); gap = e < 2.4 + .6 * pn(20, 47); c[gap] = C3("4a3b2a"); c[gap & (pn(24, 48) > .3)] = C3("66523a")
    g = mix(7, 49, v, 3) + (0, .55, -.25)[v] * M; q = gap & (g > .12); c[q] = C3("48501f"); c[q & (pn(40, 50, 1) > 0)] = C3("65692b"); q = (e < 5) & (g > .62) & (pn(30, 51) > -.2); c[q] = C3("65692b")
    if v == 1: z = (kind > .86) & (M > .3) & (e > 1); c[z] = ramp(.5 + .4 * pn(16, 52)[z], "66523a", "836b4b", "a0855e")                              # a stone is gone, earth shows
    for x, y, a, b in spots((60, 190, 30)[v], 53, v, k0=60):
        if e[y, x] < 3 and g[y, x] > -.1: put(c, x, y, "3d5c3a"); put(c, x, y - 1, "547546"); put(c, x - 1, y - 2, "6f8f54"); put(c, x + 1, y - 1, "6f8f54")
    return c


def ripple(v, seed, k=11, a=1.5): return np.sin(2 * np.pi * (Y * k / N + X * 2 / N) + 2.6 * mix(3, seed, v, 2) * a)


def sand(v):
    w = ripple(v, 61); t = .52 + .12 * M * mix(3, 62, v, 3) + .10 * mix(20, 63, v, 1) + (.11, .05, .20)[v] * M * w + .10 * (1 - M) * w; c = ramp(t, "bba075", "bba075", "d4bd92", "c7ba9d", "d4bd92", "ded3b7", "ded3b7")
    for x, y, q, b in spots(170, 64, v): put(c, x, y, "a0855e" if q < .6 else "f2ead2")
    if v == 1:                                                                                          # what the tide left: shells, weed, a twig
        for x, y, q, b in spots(26, 65, v, 10, k0=1):
            p = ("f2ead2", "ded3b7", "a0855e") if b < .7 else ("d99577", "ded3b7", "836b4b"); [put(c, x + i, y + j, h) for i, j, h in ((0, 0, p[0]), (1, 0, p[0]), (2, 0, p[1]), (0, 1, p[1]), (1, 1, p[0]), (2, 1, p[2]), (1, 2, p[2]), (0, 2, p[2]))]
        for x, y, q, b in spots(12, 66, v, 20, k0=1):
            for i in range(5 + int(q * 9)): yy = y + int(round(2.2 * np.sin(i * .7 + b * 6))); put(c, x + i, yy, "48501f" if i % 3 else "65692b"); put(c, x + i, yy + 1, "836b4b"); put(c, x + i, yy - 1, "48501f") if i % 4 == 1 else None
        [put(c, 74 + i, 40 + i // 3, "744d32" if i % 5 else "946a46") for i in range(13)]; [put(c, 74 + i, 41 + i // 3, "a0855e") for i in range(13)]
    if v == 2:                                                                                          # small crab holes with balls of sand
        for x, y, q, b in spots(14, 67, v, 18, k0=1): [put(c, x + i, y + j, "66523a") for i, j in ((0, 0), (1, 0))]; [put(c, x + int(np.round(4 * np.cos(z))), y + int(np.round(3 * np.sin(z))), "a0855e" if k % 2 else "bba075") for k, z in enumerate(np.linspace(q * 3, q * 3 + 4.2, 7))]
    return c


def wet(v):
    w = ripple(v, 71, 7, 1.2); s = mix(2, 72, v, 3, 7); t = .50 + .12 * s * (.4 + .6 * M) + .10 * mix(18, 73, v, 1, 30) + .06 * w; c = ramp(t, "6b6152", "836b4b", "8d816c", "8d816c", "8d816c", "a0855e", "ab9d84")
    q = (mix(3, 74, v, 3, 14) * M > .62); c[q] = C3("868b89"); q = (mix(3, 74, v, 3, 14) * M > .84); c[q] = C3("9babac")                                         # thin film of water still lying on it
    for x, y, a, b in spots(60, 75, v): put(c, x, y, "4a3b2a"); put(c, x, y - 1, "a0855e") if b < .5 else None
    if v == 1:
        for x, y, a, b in spots(16, 76, v, 18, k0=1):                                                            # weed and broken shells
            for i in range(4 + int(a * 8)): yy = y + int(round(1.8 * np.sin(i * .8 + b * 6))); put(c, x + i, yy, "2f3516" if i % 3 else "65692b"); put(c, x + i, yy + 1, "48501f") if i % 2 else None
        for x, y, a, b in spots(18, 77, v, 12, k0=1): put(c, x, y, "ded3b7"); put(c, x + 1, y, "c7ba9d"); put(c, x, y + 1, "4a3b2a")
        pebbles(c, 22, 78, v, ("8d816c", "666c70", "34373e"), .5, k0=1)
    return c


SET = [("grass", grass, 3), ("path", dirt, 2), ("slab", slab, 3), ("sand", sand, 3), ("wet_sand", wet, 2)]; NAME = lambda n, v: f"{n}_{'abc'[v]}"


def build():
    os.makedirs(OUT, exist_ok=True); T = {}
    for n, f, k in SET:
        for v in range(k): T[NAME(n, v)] = a = quant(f(v)).astype(np.uint8); a[D < 2] = T[NAME(n, 0)][D < 2]
    T["path_rut"] = a = quant(dirt(2)).astype(np.uint8); a[[0, 1, -2, -1]] = T["path_a"][[0, 1, -2, -1]]
    for n, a in T.items(): Image.fromarray(a).save(f"{OUT}/{n}.png", optimize=True)
    return T


def seams(T):
    """joins must look like the inside: mean colour step across a join / mean step inside, for every allowed pair"""
    ok = True
    for n, f, k in SET:
        V = [NAME(n, v) for v in range(k)]; d = lambda a, b: np.abs(a.astype(int) - b).sum(-1).mean(); H = [d(T[a][:, -1], T[b][:, 0]) for a in V for b in V] + [d(T[a][-1], T[b][0]) for a in V for b in V]; ins = max([d(T[a][:, i + 1], T[a][:, i]) for a in V for i in range(N - 1)] + [d(T[a][i + 1], T[a][i]) for a in V for i in range(N - 1)]); rim = max(np.abs(T[a].astype(int) - T[V[0]])[D < 1].max() for a in V); print(f"{n:9s} join / largest step inside {max(H) / ins:.2f}  border differs {rim}"); ok &= max(H) <= ins and rim == 0
    a = T["path_rut"]; print("path_rut  self x %.2f, over/under path_a %.2f" % (d(a[:, -1], a[:, 0]) / ins, d(a[-1], T["path_a"][0]) / ins)); return ok


if __name__ == "__main__":
    T = build(); seams(T); r = np.random.default_rng(1); S = []
    for n, f, k in SET: S.append(np.vstack([np.hstack([T[NAME(n, int(r.integers(k)))] for _ in range(4)]) for _ in range(2)]))
    S.append(np.vstack([np.hstack([T["path_rut"]] * 4), np.hstack([T["path_a"], T["path_b"]] * 2)])); Image.fromarray(np.vstack([np.hstack(S[:3]), np.hstack(S[3:])])).save(f"{OUT}/sheet.png")
