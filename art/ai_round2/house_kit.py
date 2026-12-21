# -*- coding: utf-8 -*-
"""Parts shared by the Tang fishing-village models: roofs (gabled, or hipped with gables), walls, brackets, nets, signs."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from kit3d import *
from kit3d import noise as nz
from model_shop import stone, cloth, glaze, dark, leaf, rings, tube_tile, WOOD2
from model_props import rock, wicker, fish, water, LOG, BAM
A = lambda *v: np.array(v, float)
OLD = ("23160f", "3a2418", "553724", "744d32"); GREY = ("3a3833", "6b6152", "8d816c", "ab9d84"); LACQ = ("15151a", "1d1512", "2b2622", "4a4843"); OCHRE = ("3a2418", "553724", "744d32", "a5643c")
rnd = lambda q: (lambda j: j - np.floor(j))(np.sin(q) * 43758.5)
def save(m, n, f=None): os.makedirs(f"out/models/{n}", exist_ok=True); return m.bake(f"out/models/{n}/{f or n}.glb")


def move(m, i0, R=None, t=(0, 0, 0)):
    """turn and shift every surface added since index i0"""
    R = np.eye(3) if R is None else np.asarray(R); t = np.asarray(t, float)
    for q in m.S[i0:]:
        if q["P"] is None: q["fan"] = tuple(np.asarray(p) @ R.T + t for p in q["fan"])
        else: q["P"] = q["P"] @ R.T + t
        if q["N"] is not None: q["N"] = np.asarray(q["N"]) @ R.T


def rot(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])


# ---------------------------------------------------------------------- materials
def mossy(c, W, v, k=0., ridge=9., eave=-9.):
    m = nz(W, 1.7, 9, 3) + .30 * (ridge - .22 - W[..., 1] < .12) + .25 * (W[..., 1] < eave + .3) + k > .52; c[m] = c[m] * .35 + ramp(.5 + .5 * nz(W, 9, 4), "2f3b22", "44522a", "5c6b32")[m] * .65; return c


def pan(W, u, v, rng, ax=0, pitch=.29, ridge=9., eave=-9., old=0.):
    """concave tiles in rows; columns follow the world axis ax so they line up with the cover tiles"""
    a = W[..., ax] / pitch; p = .155; f = (v / p + .22 * np.cos(a * 2 * np.pi)) % 1; j = rnd(np.floor(v / p) * 12.9 + np.floor(a) * 78.2)
    c = ramp(.50 - .44 * (f < .2) - .12 * f + (.16 + old) * (j - .5) + .10 * nz(W, 3, 1), "15151a", "23323e", "3e4f5d", "566a76", "748992"); q = (j > .93 - old * .3) & (f > .2); c[q] = c[q] * .55 + C3("8d816c") * .45; return mossy(c, W, v, 0, ridge, eave)


def cover(W, u, v, rng, ridge=9., eave=-9.):
    f = v / .33 % 1; t = u / u.max(); c = ramp(.40 + .34 * np.exp(-((t - .42) / .2) ** 2) - .5 * (f < .10) + .12 * (f > .9) + .1 * nz(W, 5, 2), "23323e", "3e4f5d", "566a76", "748992", "a9b7b4"); return mossy(c, W, v, -.12, ridge, eave)


def plaster(W, u, v, rng, PL=.1, E=3., wear=0., draw=None):
    y = W[..., 1] - PL; s = nz(W * [7, .55, 7], 1, 6); hi, lo = np.clip((W[..., 1] - E + 1.1) / 1.1, 0, 1), np.clip((1.5 - y) / 1.0, 0, 1); c = C3("e4d6b8") * (1 + .05 * nz(W, 1.3, 1) + .03 * nz(W, 7, 2) - .16 * np.clip(s - .12, 0, 1) * hi - .16 * lo * (1 + .6 * nz(W, 3, 3)))[..., None]
    c *= (1 - .26 * np.clip((W[..., 1] - (E - .28)) / .2, 0, 1) * (W[..., 1] < E + .02))[..., None]; q = nz(W, 1.7, 8, 3) + lo * .4 + wear; er = q > .80; rim = (q > .73) & ~er; c[rim] *= .85; c[er] = ramp(.5 + .4 * nz(W, 8, 5) - .3 * (np.abs(W[..., 1] % .17 - .085) < .014), "66523a", "836b4b", "a0855e", "b58c60")[er]
    cr = (np.abs(nz(W, 1.5, 12, 3)) < .012) & (nz(W, .8, 13) > .1) & ~er; c[cr] *= .7
    return draw(c, W) if draw else c


def brick(W, u, v, rng, PL=.4):
    """grey-blue bricks, lime joints, damp foot"""
    h, w = .106, .27; r = np.floor((W[..., 1] - PL) / h); q = u / w + .5 * (r % 2); j = rnd(np.floor(q) * 12.9 + r * 78.2); e = (np.minimum(q % 1, 1 - q % 1) * w < .014) | ((W[..., 1] - PL) % h < .028); c = ramp(.56 + .42 * (j - .5) + .20 * nz(W, 2.2, 1) - .14 * np.clip((PL + .7 - W[..., 1]) / .7, 0, 1), "4a4843", "6b6152", "868b89", "868b89", "a9b7b4"); w_ = (j > .86) & ~e; c[w_] = c[w_] * .5 + C3("8d816c") * .5; c[e] = c[e] * .45 + C3("ab9d84") * .42; m = nz(W, 2.1, 3, 3) + .5 * np.clip((PL + .5 - W[..., 1]) / .5, 0, 1) > .62; c[m] = c[m] * .4 + C3("44522a") * .6; return c


def rubble(W, u, v, rng, sz=.27, c=("3a3833", "6b6152", "8d816c", "ab9d84", "c7ba9d"), mo=.45):
    """field stones of all sizes laid in mud"""
    a, b = u / sz, v / (sz * .72); i, k = np.floor(a), np.floor(b); d1 = np.full(u.shape, 9.); d2 = d1.copy(); g = np.zeros(u.shape)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            p, q = i + dx, k + dy; X, Y = p + .15 + .7 * rnd(p * 12.9 + q * 78.2), q + .15 + .7 * rnd(p * 39.3 + q * 11.1); d = np.hypot(a - X, b - Y); n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); g = np.where(n, rnd(p * 7.7 + q * 3.3), g); d1 = np.where(n, d, d1)
    e = d2 - d1; r = ramp(.50 + .42 * (g - .5) + .22 * nz(W, 7, 1) + .12 * np.clip(.5 - b % 1, -.5, .5) - .42 * (e < .11), *c); m = nz(W, 2.2, 5, 3) + .3 * (e < .2) > mo; r[m] = ramp(.5 + .5 * nz(W, 9, 4), "2f3b22", "44522a", "5c6b32")[m]; return r


def slab(W, u, v, rng, L=.9, w=.42, c=("4a4843", "6b6152", "8d816c", "ab9d84", "c7ba9d"), wet=None):
    """big dressed slabs seen from above; wet(W) -> 0..1 darkens"""
    r = np.floor(v / w); l = L * (1 + .25 * np.sin(r * 2.4)); q = u / l + .37 * r; j = rnd(np.floor(q) * 12.9 + r * 78.2); e = np.minimum(np.minimum(q % 1, 1 - q % 1) * l, np.minimum(v % w, w - v % w)); t = .56 + .26 * (j - .5) + .22 * nz(W, 5, 1, 3) - .36 * (e < .018) + .1 * ((e > .02) & (e < .05)); k = wet(W) if wet else 0; o = ramp(t - .30 * k, *c); m = (nz(W, 2.4, 3, 3) > .36) & (e < .05); o[m] = C3("5c6b32"); return o


def planks(W, u, v, rng, w=.17, along=0, tone=0., c=("3a2418", "553724", "744d32", "946a46"), nails=True, gap=True):
    """boards side by side, each its own tone; along=0: boards run down the patch"""
    a, b = (u, v) if along == 0 else (v, u); i = np.floor(a / w); j = rnd(i * 12.9 + 4); f = a % w; q = nz(np.dstack([a * 16, b * 1.2 + j * 9, a * 0]), 1, 3) * .6 + nz(np.dstack([a * 30, b * 3, a * 0]), 1, 5) * .3; o = ramp(.52 + tone + .36 * (j - .5) + .36 * q, *c)
    if gap: o[f < .027] = C3("1d1512")
    return o


def thatch(W, u, v, rng, k=0):
    t = nz(np.dstack([u * 24, v * 1.6, u * 0]), 1, 3 + k) * .5 + .5 - .28 * ((v / .32) % 1 < .16) + .15 * nz(W, 2, 4); e = v.max() - v < .05 + .13 * rnd(np.floor(u / .05) * 7.7 + k); s = np.minimum(u, u.max() - u) < .04 + .09 * rnd(np.floor(v / .06) * 3.1 + k); return np.dstack([ramp(t, "3a2418", "66523a", "836b4b", "a0855e", "ab9d84"), (~(e | s)) * 255.])


def net(W, u, v, rng, c=("66523a", "946a46", "b58c60", "d4bd92"), n=5, fold=.3, hem=1, seed=0):
    """fishing net: knotted diamonds, denser where it folds"""
    h, w = u.shape; y, x = np.mgrid[0:h, 0:w]; f = nz(np.dstack([u * 3.2 + .3 * np.sin(v * 3), v * .5, u * 0 + seed]), 1, 11); a = ((x + y) % n == 0) | ((x - y) % n == 0); d = f > fold; a |= d & (((x + y) % 3 == 0) | ((x - y) % 3 == 0)); a |= f > fold + .28
    if hem: a[:2] = 1; a[-2:] = 1
    return np.dstack([ramp(.55 + .5 * nz(W, 4, 2) - .3 * d, *c), a * 255.])


def heap(W, u, v, rng, c=("3a2418", "66523a", "946a46", "b58c60")):
    h, w = u.shape; y, x = np.mgrid[0:h, 0:w]; q = nz(W * [3, 6, 3], 1, 2, 3); return ramp(.45 + .5 * q + .2 * (((x + y) % 4 == 0) | ((x - y) % 4 == 0)) - .3 * (np.abs(q) < .05), *c)


def blades(W, u, v, rng, k=0, n=16, plume=0, c=("233a26", "35552e", "4f7238", "7f9a48", "97a848")):
    """tuft of long arching grass, pixel by pixel"""
    h, w = u.shape; r = np.random.default_rng(90 + k); a = np.zeros((h, w), bool); t = np.zeros((h, w)); col = np.zeros((h, w, 3)); y, x = np.mgrid[0:h, 0:w]
    for i in range(n):
        x0 = w * r.uniform(.30, .70); L = h * r.uniform(.5, .97); b = r.uniform(-1, 1) * w * .46; q = (h - 1 - y) / L; ok = (q >= 0) & (q <= 1); px = x0 + b * np.clip(q, 0, 1) ** 2; wd = 1.25 * (1 - .55 * q); z = ok & (np.abs(x - px) < wd); a |= z; t[z] = .25 + .55 * q[z] + r.uniform(-.12, .14)
    col = ramp(t, *c)
    for i in range(plume):
        x0 = w * (.38 + .24 * i / max(plume - 1, 1)); b = r.uniform(-.5, .5) * w * .5; L = h * r.uniform(.86, .98); q = (h - 1 - y) / L; px = x0 + b * np.clip(q, 0, 1) ** 2; z = (q >= 0) & (q <= 1) & (np.abs(x - px) < .7); p = (q > .68) & (q <= 1) & (np.abs(x - px) < 2.6 * np.sin(np.pi * np.clip((q - .66) / .36, 0, 1)) + .3) & ((x + y * 2) % 3 > 0); a |= z | p; col[z] = C3("946a46"); col[p] = ramp(q[p] * 2 - 1.1, "ab9d84", "ded3b7", "f2ead2")
    return np.dstack([col, a * 255.])


def sign(rows, px=16, fg="c7a56c", bg=("1d1512", "2b1f18", "3a2418"), step=None, rim="744d32"):
    """board with characters (embedded pixel font), rows of text; one char per line makes it vertical"""
    F = ImageFont.truetype("C:/Windows/Fonts/mingliu.ttc", px); st = step or px + 1
    def mat(W, u, v, rng):
        h, w = u.shape; c = ramp(.5 + .4 * nz(np.dstack([u * 2, v * 20, u * 0]), 1, 3), *bg); im = Image.new("1", (w, h)); d = ImageDraw.Draw(im); d.fontmode = "1"; y = (h - st * len(rows) + 1) // 2
        for i, s in enumerate(rows):
            for k, ch in enumerate(s): d.text(((w - st * len(s) + 1) // 2 + k * st, y + i * st), ch, 1, font=F)
        if rim: c[:2] = c[-2:] = C3(rim); c[:, :2] = c[:, -2:] = C3(rim)
        c[np.array(im)] = C3(fg); return c
    return mat


# ---------------------------------------------------------------------- roof
class Roof:
    """tiled roof; gx=None: gabled. gx: hipped lower part with gables standing at x=+-gx"""
    def __init__(s, RX, EZ, EY, RY, gx=None, sag=.12, up=.10, pitch=.29, old=0.):
        s.RX, s.EZ, s.EY, s.RY, s.gx, s.sag, s.up, s.pitch, s.old = RX, EZ, EY, RY, gx, sag, up, pitch, old; s.tg = 1 - (RX - gx) / EZ if gx else 0; s.kw = dict(ridge=RY, eave=EY)
    def y(s, t): return s.RY + (s.EY - s.RY) * t - s.sag * np.sin(np.pi * t)
    def w(s, t): return s.RX if s.gx is None else s.gx + max(t - s.tg, 0) * s.EZ
    def front(s, x, t, sd, l=0.): return A(x, s.y(t) + s.up * abs(x / s.w(t)) ** 3 * t * t, sd * s.EZ * t) + A(0, .85, .5 * sd) * l
    def side(s, z, t, sd, l=0.): return A(sd * s.w(t), s.y(t) + s.up * abs(z / (s.EZ * t)) ** 3 * t * t, z) + A(.5 * sd, .85, 0) * l
    def build(s, m, ribs=4, wood_c=WOOD2):
        r_ = .082; H = s.gx is not None
        for sd in (1, -1):
            for face, f, t0, wd in (("front", s.front, 0., s.w), *((("side", s.side, s.tg, lambda t: s.EZ * t),) if H else ())):
                fr = face == "front"; ax = 0 if fr else 2; g = np.linspace(-1, 1, 11) * (1 if (sd > 0) == fr else -1); ts = np.unique(np.r_[np.linspace(t0, 1, 6), s.tg if H and fr else t0])
                m.sheet([[f(q * wd(t), t, sd) for q in g] for t in ts], pan, smooth=True, ax=ax, pitch=s.pitch, old=s.old, **s.kw)
                m.sheet([[f(q * wd(1), 1, sd) for q in g], [f(q * wd(1), 1, sd) - A(0, .10, 0) for q in g]], wood, tone=-.2, smooth=True); m.sheet([[f(q * wd(t), t, sd) - A(0, .1, 0) for q in g[::-1]] for t in (t0, 1)], planks, tone=-.25, dens=.5, smooth=True, c=wood_c)
                n = int(wd(1) / s.pitch); L = wd(1)
                for i in range(-n, n + 1):
                    x = i * s.pitch; ti = max(t0, (s.tg + (abs(x) - s.gx) / s.EZ) if H and fr and abs(x) > s.gx else 0, abs(x) / s.EZ if not fr else 0) + (.045 if H and (not fr or abs(x) > s.gx) else .015)
                    if ti > .96 or abs(x) > L - .05: continue
                    an = np.linspace(np.pi, 0, 5) if (sd > 0) == fr else np.linspace(0, np.pi, 5); m.sheet([[f(x + r_ * np.cos(a), t, sd, .005 + r_ * 1.05 * np.sin(a)) for a in an] for t in np.linspace(ti, 1.012, max(2, int(round((ribs + 1) * (1 - ti) + .6))))], cover, smooth=True, **s.kw)
                    c = f(x, 1.014, sd, .03); al = np.linspace(0, 2 * np.pi, 7)[:-1]; m.disc(c, [c + (A(.088 * np.cos(a) * sd, .088 * np.sin(a), 0) if fr else A(0, .088 * np.sin(a), -.088 * np.cos(a) * sd)) for a in al], plain, c="566a76", k=.2)
            if H:                                                                                                          # hip ridges with a small upturned end
                for sx in (1, -1):
                    P = [s.front(sx * s.w(t), t, sd, .12) for t in np.linspace(s.tg - .02, 1.0, 6)]; P[-1] = P[-1] + A(sx * .05, .07, sd * .05)
                    for a, b in zip(P, P[1:]): m.beam(a, b, .23, .24, tileline)
    def ridge(s, m, x1, tails=True, h=1.0, tail=1.0, bow=.05):
        RY = s.RY; xs = np.linspace(-x1, x1, 7); yy = lambda x: RY + bow * (abs(x) / x1) ** 3
        for a, b in zip(xs, xs[1:]):
            for lo, hi, w, c in ((-.08, .10, .13, "3e4f5d"), (.10, .17, .17, "65798a"), (.17, .27, .10, "566a76"))[:3 if h > .8 else 2]:
                P = lambda x, y, z: A(x, yy(x) + y * h, z)
                m.quad(P(a, lo, w), P(b, lo, w), P(b, hi, w), P(a, hi, w), tileline, c=c); m.quad(P(b, lo, -w), P(a, lo, -w), P(a, hi, -w), P(b, hi, -w), tileline, c=c); m.quad(P(a, hi, w), P(b, hi, w), P(b, hi, -w), P(a, hi, -w), tileline, c=c)
                if a == xs[0]: m.quad(P(a, lo, -w), P(a, lo, w), P(a, hi, w), P(a, hi, -w), plain, c=c)
                if b == xs[-1]: m.quad(P(b, lo, w), P(b, lo, -w), P(b, hi, -w), P(b, hi, w), plain, c=c)
        for k in (-1, 1):
            if tails: q = A([.02, .10], [-.06, .36], [-.04, .60], [.10, .76], [.27, .76], [.34, .64]) * tail; m.tube([(k * (x1 - a), RY + b, 0) for a, b in q], np.array([.17, .155, .125, .09, .06, .03]) * tail, plain, n=6, squash=.75, c="4a5a66", k=.2); [m.box(*np.minimum((k * (x1 - .16 * tail + .06), RY + y, -.09), (k * (x1 - .16 * tail - .06), RY + y, -.09)), *np.maximum((k * (x1 - .16 * tail + .06), RY + y + .04, .09), (k * (x1 - .16 * tail - .06), RY + y + .04, .09)), plain, c="748992") for y in (.34 * tail, .46 * tail)]
            else: m.tube([(k * (x1 - .1), RY + .08, 0), (k * (x1 + .06), RY + .15, 0), (k * (x1 + .20), RY + .30, 0)], [.13, .10, .05], plain, n=6, c="566a76", k=.2)
    def barge(s, m, w=.22, c=WOOD2, x=None):
        for k in (-1, 1):
            for sd in (1, -1):
                P = [s.front(k * (x or s.RX - .03), t, sd) - A(0, .10, 0) for t in np.linspace(0, 1 if s.gx is None else s.tg + .02, 5)]
                for a, b in zip(P, P[1:]): m.beam(a, b, .06, w, wood, tone=-.08, c=c)
    def hangfish(s, m, x, c=None):
        for k in (-1, 1): fx = k * (x + .015); y = s.RY; f = [(fx, y - .16, .13), (fx, y - .16, -.13), (fx, y - .42, -.11), (fx, y - .60, 0), (fx, y - .42, .11)]; m.disc((fx, y - .36, 0), f if k > 0 else f[::-1], wood, tone=.05)
    def gable(s, m, X, Z, y0, mat, sides=(-1, 1), **kw):
        """end wall up to the underside of the tiles"""
        for k in sides: zs = np.linspace(-Z, Z, 7); ring = [(k * X, y0, -Z), *[(k * X, s.y(abs(z) / s.EZ) - .07, z) for z in zs], (k * X, y0, Z)]; m.disc((k * X, (y0 + s.y(.5)) / 2, 0), ring if k > 0 else ring[::-1], mat, **kw)


def tileline(W, u, v, rng, c="3e4f5d", along=1): o = C3(c) * (1 + .16 * nz(W, 5, 2) - .30 * (u % .21 < .028))[..., None]; m = nz(W, 1.9, 9, 3) > .36; o[m] = ramp(.5 + .5 * nz(W, 9, 4), "2f3b22", "44522a", "5c6b32")[m]; return o


# ---------------------------------------------------------------------- timber
def column(m, x, z, y0, y1, r=.12, c=OCHRE, base=True, n=8, tone=0.):
    if base: m.lathe((x, y0, z), [(r * 1.75, 0), (r * 1.85, .05), (r * 1.35, .12)], stone, n=n, w=3, h=3)
    H = y1 - y0; m.tube([(x, y0 + .1, z), (x, y0 + H * .55, z), (x, y1, z)], [r, r * .97, r * .84], wood, n=n, cap=False, along=0, c=c, tone=tone)


def bracket(m, x, z, y, d=(0, 1), c=OCHRE, s=1.0, out=.42):
    """Tang one-step bracket set: big block, arm along the wall, arm reaching out, small blocks. d = outward (x, z)"""
    o = A(d[0], 0, d[1]); a = A(d[1], 0, -d[0]) if d[0] == 0 else A(0, 0, 1); p = A(x, y, z); B = lambda q, w, h, t=0.: m.box(*(p + q - A(w, 0, w)), *(p + q + A(w, h, w)), wood, "FBLRD", tone=t, c=c)
    B(A(0, 0, 0), .115 * s, .13 * s, .1); m.beam(p - a * .38 * s + (0, .19 * s, 0), p + a * .38 * s + (0, .19 * s, 0), .10 * s, .12 * s, wood, tone=.02, c=c); m.beam(p + (0, .20 * s, 0), p + o * out + (0, .20 * s, 0), .10 * s, .13 * s, wood, tone=.06, c=c)
    for q in (-a * .33 * s, a * .33 * s, a * 0, o * (out - .06)): B(q + (0, .25 * s, 0), .07 * s, .09 * s, .14)


def lattice(m, cx, y0, y1, w, z, n=8, c=OCHRE, tone=.1, back="1d1512", plane="F"):
    """Tang upright-bar window on a front wall (+z)"""
    m.quad((cx - w, y0, z + .012), (cx + w, y0, z + .012), (cx + w, y1, z + .012), (cx - w, y1, z + .012), dark, c=back)
    for y in (y0, y1): m.box(cx - w - .12, y - .05, z, cx + w + .12, y + .05, z + .09, wood, "FLRTD", tone=tone, c=c)
    for x in (cx - w, cx + w): m.box(x - .05, y0, z, x + .05, y1, z + .08, wood, "FLR", along=0, tone=tone, c=c)
    for x in np.linspace(cx - w, cx + w, n + 1)[1:-1]: m.box(x - .023, y0, z + .012, x + .023, y1, z + .05, wood, "FLR", along=0, tone=tone, c=c)


def pebble(m, p, r, sq=.7, rng=None, j=0.):
    k = rng.uniform(0, 6) if rng is not None else 0; m.lathe(p, [(r * .55, 0), (r * 1.0, r * .45 * sq), (r * .86, r * 1.0 * sq), (r * .42, r * 1.38 * sq), (.002, r * 1.45 * sq)], rock, n=6, j=j)


def tuft(m, x, z, s, kind="fern", y=0., yaw=(.3, 1.4, 2.4), mat=None, h=1., **kw):
    for a in yaw: d = A(np.cos(a), 0, np.sin(a)) * s / 2; b = A(x, y - .01, z); m.quad(b - d, b + d, b + d + (0, s * h, 0), b - d + (0, s * h, 0), mat or leaf, group="leaf", N=A(0, .8, .6), **(kw if mat else dict(kind=kind)))


def coil(m, x, z, r, n=4, y=0., c="c7a56c", w=.032):
    for i in range(n): a = np.linspace(0, 2 * np.pi, 11); q = r * (1 - .05 * (i % 2)); m.tube([(x + q * np.cos(t), y + w + i * w * 1.7, z + q * np.sin(t)) for t in a], w, rope, n=5, cap=False, c=c)


def rope(W, u, v, rng, c="c7a56c", **_): return C3(c) * (1 - .20 * ((v + u * .6) % .09 < .03) + .1 * nz(W, 8, 1))[..., None]


def creel(m, x, y, z, r, h, tilt=None, yaw=0, lid=False, c=0):
    """fishing creel: round belly, narrow neck, flared lip"""
    i0 = len(m.S); m.lathe((0, 0, 0), [(r * .74, 0), (r, h * .30), (r * .97, h * .52), (r * .56, h * .80), (r * .66, h)], wicker, n=9); m.lathe((0, 0, 0), [(r * .66, h - .005), (r * .72, h + .02), (r * .60, h + .03)], plain, n=9, c="946a46"); m.tube([(-r * .97, h * .5, 0), (0, h * .5, r * .99), (r * .97, h * .5, 0)], .014, rope, n=4, cap=False)
    m.disc((0, h * .93, 0), [A(r * .6 * np.sin(a), h * .93, r * .6 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 10)[:-1]], wicker if lid else dark)
    if tilt: m.disc((0, .004, 0), [A(r * .74 * np.sin(a), .004, -r * .74 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 10)[:-1]], wicker)
    R = rot("y", yaw); R = R @ rot("z", tilt) if tilt else R; move(m, i0, R, (x, y, z))


def floats(m, pts, r=.075, cols=("7c2e25", "a5643c", "744d32")):
    m.tube(pts, .012, rope, n=4, cap=False); P = np.asarray(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(L[-1] / (r * 2.5)))
    for i in range(n): d = L[-1] * (i + .5) / n; p = [np.interp(d, L, P[:, k]) for k in range(3)]; m.lathe((p[0], p[1] - r, p[2]), [(.02, 0), (r * .85, r * .45), (r, r), (r * .8, r * 1.6), (.02, r * 2)], glaze, n=6, c=("3a2418", cols[i % len(cols)], cols[i % len(cols)], "c7a56c"))
