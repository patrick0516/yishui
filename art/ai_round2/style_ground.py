# -*- coding: utf-8 -*-
"""Style sample ground: 256x256 wrap-around macro tiles (8x8 cells of 32 px, so no visible repeat per cell), pixel-level painted.
grass / earth / slab + drying-net rack. Same palette as the rest."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from style_assets import RAMPS, OUT, quant
N = 256
P = lambda k: np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in RAMPS[k].split()], float)
ink, tile, wood, wall, earth, pine, moss, water, red, lamp = [P(k) for k in RAMPS]


def nz(s, seed):
    n = nd.gaussian_filter(np.random.default_rng(seed).normal(0, 1, (N, N)), s, mode="wrap"); return n / n.std()


def grass(seed=1):
    r = np.random.default_rng(seed); g = np.zeros((N, N, 3)); base = nz(18, seed + 1) + .5 * nz(6, seed + 2)
    ramp = np.array([pine[2], moss[1] * .5 + pine[3] * .5, pine[3], moss[2] * .6 + pine[3] * .4, moss[2] * .5 + pine[4] * .5, pine[5] * .5 + moss[3] * .5])
    g[:] = ramp[np.clip(np.round(1.5 + base * .35 + nz(.8, seed + 3) * .55), 0, 4).astype(int)]
    # blades: short strokes drawn from back (top) to front, light tip, dark root; clumps follow the noise
    for y in np.sort(r.integers(0, N, 15000)):
        x = r.integers(0, N); b = base[y, x]
        if r.random() > .62 + .3 * b: continue
        n = r.integers(2, 6) if b > .2 else r.integers(2, 4); lean = r.choice([-1, 0, 0, 1]); lv = 2.3 + b * .8 + r.normal(0, .55)
        for j in range(n):
            g[(y - j) % N, (x + (lean if j >= n - 1 else 0)) % N] = ramp[int(np.clip(lv - 1.1 + j * 1.35, 0, 5))]
        g[(y + 1) % N, x] = ramp[int(np.clip(lv - 2, 0, 1))]
    for _ in range(46):                                                    # clover / fallen leaves / tiny blossoms
        x, y = r.integers(0, N, 2); c = [moss[4], moss[4], lamp[2], wall[4]][r.integers(4)]; g[y, x] = c; g[y, (x + 1) % N] = c * .8
    return g


def earth_t(seed=4):
    r = np.random.default_rng(seed); b = nz(22, seed) + .6 * nz(7, seed + 1) + .35 * nz(1.2, seed + 2)
    ramp = np.array([earth[1], earth[2], earth[2] * .5 + earth[3] * .5, earth[3], earth[3] * .55 + earth[4] * .45, earth[4]])
    g = ramp[np.clip(np.round(2.5 + b * .62), 0, 5).astype(int)]
    for _ in range(420):                                                   # pebbles: light top-left, dark lower-right
        x, y = r.integers(0, N, 2); s = r.random(); c = [wall[1], wall[2], earth[4], tile[4]][r.integers(4)]
        g[y, x] = c * 1.06; g[(y + 1) % N, (x + 1) % N] = earth[0]
        if s > .5: g[y, (x + 1) % N] = c * .92; g[(y + 1) % N, x] = c * .8; g[(y + 1) % N, (x + 2) % N] = earth[0]; g[(y + 2) % N, (x + 1) % N] = earth[1]
    for _ in range(90):                                                    # straw, wheel scratches
        x, y = r.integers(0, N, 2); L = r.integers(3, 8); c = [lamp[2] * .5 + earth[4] * .5, earth[1]][r.integers(2)]
        for j in range(L): g[(y + j // 3) % N, (x + j) % N] = c
    return g


def slab(seed=7):
    """irregular flagstones laid in uneven courses; stone faces sampled from the FLUX slab picture"""
    r = np.random.default_rng(seed); im = Image.open("raw/st_tx_slab_s8101.png").convert("RGB")
    faces = [np.asarray(im.crop(b).resize((90, 90), Image.LANCZOS)).astype(float) for b in ((380, 60, 620, 270), (490, 370, 730, 610), (40, 380, 210, 600), (390, 740, 620, 960), (740, 760, 950, 960), (770, 380, 960, 600))]
    ids = np.zeros((N, N), int); k = 0; hs = np.array([16, 20, 17, 22, 16, 19, 18, 21, 17, 20, 18, 19, 17, 16]); hs[-1] = N - hs[:-1].sum(); y = 0
    wx, wy = nz(7, 70) * 1.6, nz(7, 71) * 1.6
    rects = []
    for h in hs:
        ws = []
        while sum(ws) < N - 34: ws.append(int(r.integers(17, 36)))
        ws[-1] += N - sum(ws); x = int(r.integers(0, 30))
        for w in ws: k += 1; rects.append((x, y, w, h)); ids[y:y + h, np.arange(x, x + w) % N] = k; x += w
        y += h
    yy, xx = np.mgrid[0:N, 0:N]; ids = ids[(yy + np.round(wy).astype(int)) % N, (xx + np.round(wx).astype(int)) % N]
    j = np.zeros((N, N), bool)
    for a, b in ((0, 1), (1, 0), (1, 1)): j |= ids != np.roll(np.roll(ids, a, 0), b, 1)
    g = np.zeros((N, N, 3)); wide = nd.binary_dilation(j, iterations=1) & (nz(4, 72) > .9)
    for i, (x, y, w, h) in enumerate(rects, 1):
        m = ids == i; f = faces[r.integers(6)]; f = f[:, ::-1] if r.random() < .5 else f; f = np.rot90(f, r.integers(4))
        l = f @ [.299, .587, .114]; t = (l - l.mean()) / l.std(); ox, oy = r.integers(0, 36, 2)
        t = t[(yy + oy) % 90, (xx + ox) % 90] * .5 + r.normal(0, .55)
        warm = r.random() < .45; ramp = np.array([tile[3], ink[4], ink[5] * .6 + tile[4] * .4, wall[2] * .5 + tile[5] * .5, wall[3] * .6 + tile[5] * .4]) if not warm else np.array([wall[0], wall[1], wall[1] * .5 + wall[2] * .5, wall[2], wall[3]])
        g[m] = ramp[np.clip(np.round(2 + t), 0, 4).astype(int)][m]
    e = lambda a, b: ids != np.roll(np.roll(ids, a, 0), b, 1)
    lit = (np.roll(j, 1, 0) | np.roll(j, 1, 1)) & ~j; g[lit] = np.minimum(g[lit] * 1.14 + 6, 232)               # sun-side bevel
    dark = (np.roll(j, -1, 0) | np.roll(j, -1, 1)) & ~j; g[dark] *= .80
    g[j] = pine[1] * .5 + earth[0] * .5
    mo = (nd.binary_dilation(j, iterations=1) & (nz(3, 73) > .55)) | wide; mv = nz(1, 74); g[mo] = np.where(mv[mo][:, None] > .2, moss[2], pine[3]); g[mo & (mv > 1.1)] = moss[3]
    return g


def net():
    """bamboo drying rack with a fishing net in catenary folds; the mesh is really see-through"""
    w, h, S = 98, 76, 1; im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); c = lambda v, a=255: (*[int(q) for q in v], a)
    for x in (10, 86):
        d.line((x, 6, x, 73), fill=c(wood[2]), width=3); d.line((x - 1, 6, x - 1, 73), fill=c(wood[5])); d.line((x + 1, 6, x + 1, 73), fill=c(wood[1]))
        for y in range(16, 72, 13): d.line((x - 1, y, x + 1, y), fill=c(wood[1]))
        d.line((x, 52, x - 7, 74), fill=c(wood[3])); d.line((x, 52, x + 8, 74), fill=c(wood[2]))
    d.line((3, 11, 94, 9), fill=c(wood[4]), width=2); d.line((3, 13, 94, 11), fill=c(wood[1]))
    a = np.asarray(im).copy()
    top = lambda x: 12 - (x - 3) * .02
    for x in range(12, 85):
        t = (x - 12) / 72; bot = 50 + 13 * np.sin(np.pi * ((t * 2.0) % 1)) + 3 * np.sin(t * 9)
        fold = np.sin(t * np.pi * 7.3 + .5) + .4 * np.sin(t * 31)
        for y in range(int(top(x)), int(bot) + 1):
            s = 1 + .35 * np.sin((y - 12) / 38 * np.pi) * np.sin(t * np.pi * 4); u = (x * s + y) % 6.5; v = (x * s - y) % 6.5
            dense = fold > 1.05
            if u < 1.5 or v < 1.3 or (dense and (x + y) % 2) or y >= int(bot) - 1:
                a[y, x] = c(wood[int(np.clip(2.4 + fold * 1.2 - (y - 12) / 60, 0, 4))])
        if x % 7 == 0: a[int(bot):int(bot) + 2, x:x + 2] = c(lamp[3])
    Image.fromarray(a).save(f"{OUT}/netrack_a.png")


def ribbon():
    """red prayer strip for the boughs"""
    a = np.zeros((15, 5, 4), np.uint8)
    for y in range(15):
        x = 1 + (y > 5) - (y > 11); a[y, x:x + 3] = [(*red[3].astype(int), 255), (*red[4 if y % 5 < 2 else 3].astype(int), 255), (*red[1].astype(int), 255)]
    a[14, 2] = 0; Image.fromarray(a).save(f"{OUT}/ribbon.png")


def reeds(seed=5):
    """foreground silver grass for the two lower corners (drawn sharp; the scene blurs and darkens it)"""
    r = np.random.default_rng(seed); w, h = 960, 150; im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    for _ in range(520):
        side = r.random() < .5; u = r.random() ** 1.7 * 250; x = u if side else w - u * .9; L = (1 - u / 300) * r.uniform(45, 128); lean = r.uniform(4, 34) * (1 if r.random() < .75 else -1)
        c = tuple(int(v) for v in [pine[3], pine[4], moss[2], moss[3]][r.integers(4)]) + (255,)
        p = [(x + lean * t ** 2, h - L * t) for t in np.linspace(0, 1, 9)]; d.line(p, fill=c, width=2)
        if r.random() < .16:
            for t in np.linspace(.82, 1.12, 9): q = 3.2 * np.sin((t - .8) / .34 * np.pi) + .6; cx, cy = x + lean * t ** 2, h - L * t; d.ellipse((cx - q, cy - 3, cx + q, cy + 3), fill=(*[int(v) for v in wall[3]], 255))
    im.save(f"{OUT}/fg_reed.png")


if __name__ == "__main__":
    for n, f in (("tx_grass", grass), ("tx_earth", earth_t), ("tx_slab", slab)): Image.fromarray(quant(f())).save(f"{OUT}/{n}.png")
    net(); reeds(); ribbon()
