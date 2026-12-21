# -*- coding: utf-8 -*-
"""Shore rocks and the tide-watching rock: overlapping fractured blocks (convex hulls of chamfered, jittered boxes).
Reefs: y = 0 is the water line, they go on below it. Tide rock: y = 0 is the walk level, sea at -0.75, front +z = south, sea to the east and north."""
import sys
from scipy.spatial import ConvexHull
from PIL import Image, ImageDraw, ImageFont
from house_kit import *
DARK = ("15151a", "34373e", "4a4843", "6b6152", "8d816c", "ab9d84"); PALE = ("23242a", "4a4843", "6b6152", "8d816c", "ab9d84", "c7ba9d")


def crag(W, u, v, rng, up=0., edge=None, wl=0., hi=.42, c=DARK, tone=0., text=None, dry=0.):
    """fractured shore rock. wl: water line, hi: how far the wet band climbs, up: upward part of the normal, edge: outline of this face"""
    y = W[..., 1] - wl; st = nz(np.dstack([W[..., 0] * .5, W[..., 1] * 4.2 + .55 * W[..., 0] + .2 * W[..., 2], W[..., 2] * .5]), 1, 21, 2); t = .44 + tone + .14 * up + .20 * nz(W, 1.5, 22, 3) + .10 * nz(W, 7, 23, 2) + (.12 * st if up < .75 else 0)
    if edge is not None:                                                                                 # broken edges catch the light
        d = np.full(u.shape, 9.)
        for a, b in zip(edge, np.roll(edge, -1, 0)): s = np.clip(((W - a) @ (b - a)) / max((b - a) @ (b - a), 1e-9), 0, 1); d = np.minimum(d, np.linalg.norm(W - a - s[..., None] * (b - a), axis=2))
        t = t + .20 * (d < .035 + .025 * nz(W, 5, 24)) * (.4 + .6 * (up > -.2))
    cr = np.zeros(u.shape, bool)                                                                       # straight joints of the rock, broken off here and there
    for i, (n, s) in enumerate((((.80, .15, .58), 1.15), ((-.45, .28, .85), 1.6), ((.12, .97, -.2), 1.25))): e = (W @ A(*n) + .09 * nz(W, 1.6, 50 + i, 3)) / s + .3 * i; cr |= (np.abs(e % 1 - .5) * s < .017) & (nz(W, .8, 26 + i * 7) > .02)
    t = t - .34 * cr
    lim = hi * (1 + .45 * nz(W * [1, .3, 1], 1.6, 27, 3)) - dry; w = y < lim; o = ramp(t, *c); o[w] = ramp(t[w] - .17, "15151a", "23242a", "34373e", "4a4843", "666c70"); q = (y >= lim) & (y < lim + .055) & (nz(W, 6, 28) > -.2); o[q] = ramp(t[q] + .22, *c)       # wet part, salt line over it
    g = nz(W, 2.6, 29, 3) + .5 * np.clip(1 - np.abs(y - lim * .35) / (hi * .75), -1, 1) + .18 * (up > .5); a = (y < lim * .93) & (g > .42); o[a] = ramp(.5 + .5 * nz(W, 10, 30)[a], "1d3023", "2f3516", "48501f", "65692b"); a &= g > .78; o[a] = ramp(.5 + .5 * nz(W, 12, 31)[a], "48501f", "65692b", "85873c")
    p = np.floor(W / .058); k = rnd(p[..., 0] * 12.9 + p[..., 1] * 78.2 + p[..., 2] * 37.7); b = (y < lim * 1.05) & (y > lim * .30) & (nz(W, 2.1, 33, 2) > .22) & (k > .62) & (g < .7); o[b] = C3("c7ba9d"); b &= k > .86; o[b] = C3("8d816c")                   # barnacles
    if up > .55: z = (nz(W, 2.4, 34, 3) > .58) & ~w; o[z] = ramp(.5 + .5 * nz(W, 9, 35)[z], "6b6152", "85873c", "a0855e"); z = (nz(W, 3.1, 36, 2) > .80) & ~w; o[z] = C3("ded3b7")                                                               # lichen, a little gull lime
    return text(o, W, t) if text else o


def hull(m, P, mat=crag, cut=None, yaw=0, at=(0, 0, 0), front=None, **kw):
    """convex block of points P: nearly flat neighbours merge into one face; cut: nothing below this height; front: extra options for the biggest +z face"""
    P = np.asarray(P, float) @ rot("y", yaw).T + at; H = ConvexHull(P); n = H.equations[:, :3]; g = np.arange(len(n))
    for _ in range(6):
        for i in range(len(n)):
            for j in H.neighbors[i]:
                if n[i] @ n[j] > .988 and g[i] != g[j] and min(n[a] @ n[b] for a in np.where(g == g[i])[0] for b in np.where(g == g[j])[0]) > .975: g[g == g[j]] = g[i]
    F = []
    for k in set(g):
        V = P[np.unique(H.simplices[g == k])]; N = n[g == k].mean(0); N /= np.linalg.norm(N); c = V.mean(0)
        if N[1] < -.6 or (cut is not None and V[:, 1].max() < cut): continue
        e = np.cross([0, 1, 0] if abs(N[1]) < .9 else [1, 0, 0], N); e /= np.linalg.norm(e); f = np.cross(N, e); V = V[np.argsort(np.arctan2((V - c) @ f, (V - c) @ e))]; F.append((N, c, V, np.linalg.norm(np.cross(V - c, np.roll(V, -1, 0) - c), axis=1).sum()))
    fr = max((q for q in F if q[0][2] > .8), key=lambda q: q[3], default=None)
    m.H = getattr(m, "H", []) + [H.equations]; m.W = getattr(m, "W", [])
    for q in F: N, c, V, _ = q; m.W.append((len(m.H) - 1, c, V, cut, mat, dict(up=float(N[1]), edge=V, nrm=N, **({"flat": 1} if N[1] > .5 else {}), **kw, **(front if front and q is fr else {}))))


def finish(m, n, width=512):
    """keep only the faces that can be seen: not buried in the other blocks, not below the cut"""
    k = 0
    for own, c, V, cut, mat, kw in m.W:
        S = np.vstack([c + (V * (1 - f) + np.roll(V, -1, 0) * f - c) * q for q in (.12, .4, .7, .93, .995) for f in (0, .25, .5, .75)] + [c[None]]); hid = S[:, 1] < (cut if cut is not None else -99)
        for i, E in enumerate(m.H):
            if i != own: hid |= (S @ E[:, :3].T + E[:, 3] < -.004).all(1)
        if not hid.all(): m.disc(c, V, mat, **kw); k += 1
    os.makedirs(f"out/models/{n}", exist_ok=True); return m.bake(f"out/models/{n}/{n}.glb", width=width)


def block(m, x, z, w, d, y0, y1, seed, taper=.18, ch=.22, j=.10, yaw=0, flat=False, lean=(0, 0), **kw):
    """fractured box: every corner cut to three points; flat: level top"""
    r = np.random.default_rng(seed); P = []; h = y1 - y0
    for sx in (-1, 1):
        for sz in (-1, 1):
            for t in (0, 1):
                k = 1 - taper * t; q = A(sx * w / 2 * k + lean[0] * t, y1 if t else y0, sz * d / 2 * k + lean[1] * t); c = ch * r.uniform(.4, 1.5, 3) * np.minimum([w, h, d], 2.2); jj = A(*r.uniform(-1, 1, 3)) * j * np.minimum([w, h, d], 1.6); jj[1] *= 0 if flat or not t else 1; q = q + jj
                P += [q - (sx * c[0], 0, 0), q - (0, 0, sz * c[2]), q - (0, c[1] if t else 0, 0)]
    hull(m, P, yaw=yaw, at=(x, 0, z), **kw)


def surf(m, d, y, o=(0, 0)):
    """how far out the rock surface is from the axis o in direction d at height y, with its normal"""
    best = (0, None)
    for E in m.H:
        a = E[:, :3] @ d; b = -(E[:, :3] @ A(o[0], y, o[1]) + E[:, 3]); hi_ = np.where(a > 1e-6, b / np.where(a > 1e-6, a, 1), np.inf); lo = np.where(a < -1e-6, b / np.where(a < -1e-6, a, 1), -np.inf); i = hi_.argmin()
        if hi_[i] > max(lo.max(), 0) and not ((np.abs(a) <= 1e-6) & (b < 0)).any() and hi_[i] > best[0]: best = (hi_[i], E[i, :3])
    return best


def weed(W, u, v, rng, k=0):
    """bladderwrack hanging from the rock"""
    h, w = u.shape; r = np.random.default_rng(60 + k); a = np.zeros((h, w), bool); t = np.zeros((h, w)); y, x = np.mgrid[0:h, 0:w]
    for i in range(max(4, w // 2)): L = h * r.uniform(.45, 1); px = w * r.uniform(.12, .88) + 1.4 * np.sin(y * .5 + i * 2) * y / h; z = (y < L) & (np.abs(x - px) < 1.1 - .3 * y / L); a |= z; t[z] = .35 + .4 * (y / h)[z] + r.uniform(-.2, .25)
    return np.dstack([ramp(t, "2f3516", "2f3516", "48501f", "65692b", "85873c"), a * 255.])


def weeds(m, n, wl, seed, o=(0, 0), top=.22, size=(.42, .38), arc=(-1.2, 2.4)):
    r = np.random.default_rng(seed)
    for i in range(n):
        an = arc[0] + (arc[1] - arc[0]) * (i + r.uniform(.2, .8)) / n; d = A(np.sin(an), 0, np.cos(an)); y = wl + top * r.uniform(.5, 1.3); q, N = surf(m, d, y, o); w, h = size[0] * r.uniform(.7, 1.3), size[1] * r.uniform(.7, 1.2)
        if N is None or abs(N[1]) > .8: continue
        p = A(o[0], y, o[1]) + d * q; q2, _ = surf(m, d, y - h * .7, o); s = np.cross([0, 1, 0], N); s /= np.linalg.norm(s); b = A(o[0], y - h, o[1]) + d * (max(q2, q) + .05); k = int(r.integers(4)); p = p + N * .03; m.quad(b - s * w / 2, b + s * w / 2, p + s * w / 2, p - s * w / 2, weed, k=k, group="leaf", N=N * .6 + A(0, .6, 0))


def reef(v):
    n = f"reef_{v}"; m = Model(n, 5); k = dict(cut=-.45)
    if v == "a":                                                                                         # broken stack, the big one
        block(m, -.18, -.18, 1.25, 1.05, -.6, 1.46, 3, .34, yaw=14, lean=(-.08, 0), **k); block(m, .52, .12, .85, .95, -.6, .92, 8, .3, yaw=-18, **k); block(m, -.62, .46, .75, .62, -.6, .52, 12, .3, yaw=30, **k); block(m, .22, .74, .62, .42, -.6, .30, 5, .3, yaw=8, **k); block(m, .10, -.75, .9, .5, -.6, .62, 21, .3, yaw=-6, **k); weeds(m, 9, 0, 1)
    elif v == "b":                                                                                       # long low shelf with a tide pool
        block(m, -.25, 0, 2.3, 1.25, -.6, .44, 4, .10, .16, flat=True, yaw=5, **k); block(m, .98, .12, 1.0, .95, -.6, .30, 9, .2, yaw=-15, **k); block(m, -1.12, -.34, .85, .7, -.6, .86, 14, .32, yaw=22, **k); block(m, .30, -.52, .7, .45, -.6, .66, 6, .3, yaw=-10, **k); block(m, -.5, .74, .7, .3, -.6, .2, 17, .25, **k)
        r = np.random.default_rng(4); an = np.linspace(0, 2 * np.pi, 10)[:-1]; R = 1 + .16 * r.uniform(-1, 1, 9); ring = lambda q, y: [A(-.12 + q * .50 * e * np.sin(a), y, .16 + q * .29 * e * np.cos(a)) for a, e in zip(an, R)]; m.disc((-.12, .449, .16), ring(1.18, .449), plain, c="34373e", k=.3, flat=1); m.disc((-.12, .455, .16), ring(1, .455), water, flat=1)
        [pebble(m, (-.12 + .56 * np.sin(a), .42, .16 + .34 * np.cos(a)), .07, .8, r, -.15) for a in (.3, 1.5, 2.0, 3.6, 4.4)]; [m.quad(*[A(x, .463, z) + q for q in (A(-.05, 0, .05), A(.05, 0, .05), A(.05, 0, -.05), A(-.05, 0, -.05))], star, group="leaf", N=A(0, 1, 0)) for x, z in ((-.30, .22), (.12, .10))]; weeds(m, 10, 0, 2, top=.16)
    elif v == "c":                                                                                       # split by a cleft
        block(m, -.40, 0, .78, 1.05, -.6, 1.04, 7, .24, yaw=10, lean=(-.10, 0), **k); block(m, .44, -.06, .66, .9, -.6, .80, 11, .26, yaw=16, lean=(.12, 0), **k); block(m, .0, .30, .4, .5, -.6, .12, 2, .1, **k); block(m, -.62, .56, .48, .36, -.6, .30, 19, .3, yaw=30, **k); weeds(m, 7, 0, 3)
    elif v == "d":                                                                                       # low boulders, mostly awash
        for x, z, w, d, h, s, a in ((-.45, .1, .72, .58, .34, 1, 20), (.32, -.18, .6, .62, .46, 5, -25), (.12, .46, .46, .36, .20, 9, 10), (.80, .30, .40, .34, .16, 13, 40), (-.98, -.22, .34, .32, .15, 15, 0)): block(m, x, z, w, d, -.7, h, s, .36, .28, yaw=a, hi=.24, **k)
        weeds(m, 4, 0, 4, (-.45, .1), .10, (.32, .24)); weeds(m, 4, 0, 6, (.32, -.18), .12, (.32, .26))
    else:                                                                                                # lone tall stack out in the surf
        block(m, 0, 0, 1.45, 1.25, -.8, 1.15, 23, .22, yaw=12, hi=.55, **k); block(m, -.10, -.08, .98, .86, .6, 2.42, 31, .46, .26, yaw=-14, lean=(-.16, 0), hi=.55, **k); block(m, .62, .42, .8, .62, -.8, .55, 37, .3, yaw=24, hi=.55, **k); block(m, -.74, .30, .6, .7, -.8, .72, 41, .34, yaw=-20, hi=.55, **k); weeds(m, 9, 0, 5, top=.30, size=(.46, .46))
    return finish(m, n)


def star(W, u, v, rng, c="a5643c"):
    x, y = u / u.max() * 2 - 1, v / v.max() * 2 - 1; r, a = np.hypot(x, y), np.arctan2(y, x); return np.dstack([ramp(.75 - .3 * r + .2 * nz(W, 20, 1), "744d32", c, "d99577"), (r < .42 + .5 * np.abs(np.cos(a * 2.5)) ** 3) * 255.])


def carve(x0, y1, s, chars="望潮"):
    """two big characters cut into the south face, a little red paint left in them"""
    px = int(round(s * PPM)); F = ImageFont.truetype("C:/Windows/Fonts/kaiu.ttf", px); im = Image.new("L", (px + 4, (px + 3) * 2)); d = ImageDraw.Draw(im); [d.text((2, i * (px + 3) - 1), ch, 255, font=F) for i, ch in enumerate(chars)]; B = np.array(im) > 96
    def f(o, W, t):
        g = lambda dx, dy: (lambda i, j: B[np.clip(j, 0, B.shape[0] - 1), np.clip(i, 0, B.shape[1] - 1)] & (i >= 0) & (j >= 0) & (i < B.shape[1]) & (j < B.shape[0]))(np.floor((W[..., 0] - x0) * PPM).astype(int) + dx, np.floor((y1 - W[..., 1]) * PPM / .985).astype(int) + dy)
        q = g(0, 0); lip = g(0, -1) & ~q; o[lip] = C3("ab9d84"); o[q] = C3("23242a"); r = q & (nz(W, 3.2, 41, 3) > -.05); o[r] = C3("561e19"); r &= nz(W, 5, 42, 2) > .2; o[r] = C3("7c2e25"); return o
    return f


def tide_rock():
    """8 x 8 cells. Top platform x -1.7..1.7, z -2.55..-.85 at y 4.30; steps x -1.7..-.85 from z 2.55 up to the platform"""
    n = "tide_rock"; m = Model(n, 9); T = 4.30; S = -.75; k = dict(cut=-1.2, wl=S, hi=.75, c=PALE); B = -1.35; r = np.random.default_rng(3)
    block(m, .05, -1.70, 3.75, 2.0, B, T, 2, .03, .05, .04, flat=True, **k)                                  # platform
    block(m, -1.75, -2.95, 1.9, 1.0, B, 6.05, 5, .42, .20, yaw=6, lean=(.12, .05), **k); block(m, -.35, -3.02, 1.6, .8, B, 5.35, 8, .34, .2, yaw=-5, **k); block(m, .95, -3.05, 1.5, .8, B, 4.80, 11, .3, .2, yaw=4, **k)        # crest behind it, north and west: hides nobody
    block(m, -2.60, -1.55, 1.6, 2.3, B, 4.75, 14, .26, .2, yaw=-4, **k); block(m, -2.62, .05, 1.35, 1.5, B, 2.9, 17, .24, .2, yaw=5, **k)                                                                                            # west shoulder
    block(m, 2.55, -1.75, 1.6, 2.5, B, 3.55, 20, .24, .2, yaw=5, **k); block(m, 2.75, .1, 1.35, 1.7, B, 2.7, 23, .28, .2, yaw=-6, **k)                                                                                                # east, falling to the sea
    block(m, .10, -.25, 1.95, 1.5, B, 3.45, 26, .10, .14, yaw=0, **k)
    x0, x1, z0, z1, y1 = .02, 2.75, .3, 3.12, 3.02; P = [(x0, B, z0), (x1 + .2, B, z0), (x0, y1 + .3, z0), (x1, y1 + .1, z0), (x0 + .02, B, z1 + .12), (x1 + .1, B, z1 + .12), (x0 + .05, y1 - .75, z1 - .02), (x0 + .55, y1 - .12, z1 - .06), (x1 - .55, y1 - .02, z1 - .06), (x1 - .02, y1 - .62, z1 - .02), (x0 + .4, y1 + .12, z1 - .65), (x1 - .4, y1 + .12, z1 - .7), (x1 + .28, .3, z1 - .5)]
    hull(m, P, front=dict(text=carve(.86, 2.66, 1.02), tone=.07), **k)                                      # smooth south face with the name
    block(m, 2.95, 2.05, 1.0, 1.7, B, 1.75, 29, .3, .22, yaw=10, **k); block(m, 2.2, 3.35, 1.3, .55, B, .52, 33, .3, .2, yaw=-6, **k); block(m, .55, 3.38, .9, .42, B, .34, 35, .3, .2, yaw=8, **k)
    block(m, -.42, 1.25, .95, 1.1, B, 1.75, 38, .12, .15, **k); block(m, -.38, 2.35, .9, 1.15, B, .72, 44, .2, .2, yaw=4, **k)                                                                                                        # low beside the steps, so the steps stay in view
    hull(m, [(-2.02, B, -.8), (-.8, B, -.8), (-2.02, B, 2.7), (-.8, B, 2.7), (-1.98, T - .28, -.9), (-.8, T - .28, -.9), (-1.92, .0, 2.62), (-.8, .0, 2.62)], **k)                                                                # body under the steps
    N = 14; dz = 3.4 / N; g = np.linspace(-1.72, -.84, 5)
    for i in range(N):                                                                                    # cut steps, hollowed in the middle, rounded lip
        y = T * (i + 1) / N; a = 2.55 - dz * i; b = a - dz - .03; w = .035 * np.sin(np.pi * (np.arange(5) + .0) / 4) * (1 + .3 * np.sin(i * 1.7)); y0 = T * i / N - .06; j = r.uniform(-.05, .06)
        m.sheet([[A(x, y - e * .6, b) for x, e in zip(g, w)], [A(x, y - e - .012, a - .05) for x, e in zip(g, w)], [A(x, y - e - .05, a + .004 + .01 * np.sin(x * 9 + i)) for x, e in zip(g, w)], [A(x, y0, a + .012) for x in g]], tread, j=j); m.quad((-1.72, y0, b), (-1.72, y0, a), (-1.72, y - .03, a), (-1.72, y, b), crag, wl=S, hi=.75, c=PALE)
    for z, h, s in ((2.45, .55, 1), (1.55, 1.75, 4), (.75, 2.75, 6), (-.1, 3.75, 9)): block(m, -1.98, z, .38, .85, h - 1.2, h + .12, s + 50, .3, .22, yaw=6 * (-1) ** s, wl=S, hi=.75, c=PALE)       # rough curb on the west side
    m.beam((-1.62, T - .02, -.98), (-1.62, T + .92, -1.02), .085, .085, wood, c=LOG); m.tube([(-1.62, T + .72, -1.02), (-1.72, 3.2, .3), (-1.80, 1.95, 1.35), (-1.80, .98, 2.2)], .018, rope, n=5); m.beam((-1.80, .1, 2.25), (-1.80, 1.08, 2.2), .08, .08, wood, c=LOG)                 # hand rope
    for a in np.linspace(0, 6.28, 9)[:-1]: pebble(m, (.85 + .30 * np.sin(a), T - .02, -1.95 + .26 * np.cos(a)), .10, .9, r, -.12)                                                                                                    # ring of an old beacon fire
    m.disc((.85, T + .012, -1.95), [A(.85 + .26 * np.sin(a), T + .012, -1.95 + .22 * np.cos(a)) for a in np.linspace(0, 6.28, 9)[:-1]], heap, c=("15151a", "15151a", "34373e", "8d816c"), flat=1); [m.beam(p, q, .05, .045, plain, c="23242a", k=.4) for p, q in (((.70, T + .04, -2.02), (1.0, T + .06, -1.90)), ((.78, T + .06, -1.80), (.92, T + .09, -2.08)))]
    block(m, -.75, -2.42, .42, .22, T - .1, T + .72, 61, .2, .2, wl=S, tone=.1, c=PALE, text=notch(T))                                                                                                                           # stone with the tally of ships
    weeds(m, 16, S, 7, (0, 0), .55, (.62, .60), (.2, 3.3)); tuft(m, -2.3, .5, .34, y=2.86); tuft(m, .3, .1, .30, y=3.36); tuft(m, -2.9, 2.0 - .9, .3, y=.0); tuft(m, -.15, 3.05, .32); tuft(m, 1.35, 3.7, .30); tuft(m, -2.2, -2.2, .3, y=4.72); return finish(m, n, 1024)


def tread(W, u, v, rng, j=0.): t = .60 + j + .16 * nz(W, 3, 1, 3) + .09 * nz(W, 12, 2) - .20 * (v > v.max() * .55) + .16 * (np.abs(v - v.max() * .44) < .03); o = ramp(t, *PALE); m = nz(W, 2.6, 5, 3) + .3 * (np.abs(W[..., 0] + 1.28) > .34) > .50; o[m] = ramp(.5 + .5 * nz(W, 9, 4), "2f3516", "48501f", "65692b")[m]; return o


def notch(T):
    def f(o, W, t): y = W[..., 1] - T; q = (np.abs(W[..., 0] + .75) < .10) & (y > .12) & (y < .60) & ((y / .085) % 1 < .34); o[q] = C3("23242a"); return o
    return f


ALL = {**{f"reef_{v}": (lambda v=v: reef(v)) for v in "abcde"}, "tide_rock": tide_rock}
if __name__ == "__main__": [ALL[k]() for k in (sys.argv[1:] or ALL)]
