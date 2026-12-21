# -*- coding: utf-8 -*-
"""Style sample: FLUX sources -> game assets (out/style/*.png). Rules (docs/art/風格樣板.md):
1 art pixel = 1 px at 960x540; hard alpha for props; the fixed 60-colour palette PAL; self-coloured edge (darker tone of the
same hue) on scenery, black ink outline only on people; light from the upper left baked softly into the art."""
import os, glob, json
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd


def rgb2lab(c):
    """sRGB 0..1 -> CIE Lab (D65)"""
    c = np.asarray(c, float); c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / np.array([.95047, 1, 1.08883])
    f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


OUT = "out/style"; os.makedirs(OUT, exist_ok=True)
# ten ramps of six, dark -> light. Shadows lean cool/olive, lights lean warm
RAMPS = {
    "墨 ink":        "15151a 23242a 34373e 4a4f56 666c70 868b89",
    "黛瓦 tile":      "1c2530 2b3845 3e4f5d 566a76 748992 9babac",
    "赭木 timber":    "23160f 3a2418 553724 744d32 946a46 b58c60",
    "素壁 plaster":   "6b6152 8d816c ab9d84 c7ba9d ded3b7 f2ead2",
    "土黃 earth":     "4a3b2a 66523a 836b4b a0855e bba075",
    "松綠 pine":      "121e17 1d3023 2b4530 3d5c3a 547546 6f8f54",
    "秋香 moss":      "2f3516 48501f 65692b 85873c a8a552 cbc573",
    "石青 water":     "14303a 1f4853 2f656d 478488 6fa5a2 a3c8bd",
    "茜紅 madder":    "35120f 561e19 7c2e25 a04534 bf674c d99577",
    "燈金 lamp":      "6e3d12 98591c c27d2c e0a348 f2c974 fdebb0",
}
RAMPS["土黃 earth"] = "4a3b2a 66523a 836b4b a0855e bba075 d4bd92"
PAL = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for r in RAMPS.values() for h in r.split()], np.uint8)
PLAB = rgb2lab(PAL[None] / 255.)[0]


def quant(rgb, dither=0.0):
    """nearest palette colour in Lab; optional 2x2 ordered dither (strength in L units) for big soft surfaces"""
    lab = rgb2lab(np.clip(rgb, 0, 255) / 255.)
    if dither:
        b = np.array([[-.5, .25], [.5, -.25]]); h, w = lab.shape[:2]
        lab[..., 0] += dither * np.tile(b, (h // 2 + 1, w // 2 + 1))[:h, :w]
    w = np.array([1.0, 1.25, 1.25])
    f = (lab * w).reshape(-1, 3); idx = np.empty(len(f), int)
    for i in range(0, len(f), 40000): idx[i:i + 40000] = ((f[i:i + 40000, None] - PLAB[None] * w) ** 2).sum(2).argmin(1)
    return PAL[idx].reshape(rgb.shape)


def key(im, holes=True, tol=20, shadow=True, ptp=26, white=False):
    """white background -> alpha; also background seen through leaves / lattice; colours un-mixed from the white"""
    a = np.asarray(im.convert("RGB")).astype(float)
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)]), 0)
    if white: bg = np.array([253., 253, 253])
    d = np.abs(a - bg).max(2); near = (d < tol) & (np.ptp(a, axis=2) < ptp)
    if shadow:                                                    # pale grey-blue floor shadow painted by the model
        l = a.mean(2); low = np.arange(a.shape[0])[:, None] > a.shape[0] * .1
        near |= low & (l > 150) & (np.ptp(a, axis=2) < 34) & (a[..., 2] >= a[..., 0] - 12) & (nd.gaussian_gradient_magnitude(l, 1.2) < 12)
    lab, _ = nd.label(near)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    back = np.isin(lab, list(edge))
    if holes: back |= near & (d < max(12, tol * .8))
    al = np.clip(d / 60, 0, 1); zone = nd.binary_dilation(back, iterations=3)
    al = np.where(back, 0, np.where(zone, al, 1))
    c = np.where(al[..., None] > .05, (a - (1 - al[..., None]) * bg) / np.maximum(al[..., None], .05), 0)
    return np.dstack([np.clip(c, 0, 255), al * 255])


def shrink(rgba, w=None, h=None):
    ys, xs = np.where(rgba[..., 3] > 100); r = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    H, W = r.shape[:2]
    if w is None: w = max(1, round(W * h / H))
    if h is None: h = max(1, round(H * w / W))
    al = r[..., 3:] / 255.
    p = np.dstack([r[..., :3] * al, al * 255])
    p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize((w, h), Image.BOX if W > w * 1.5 else Image.LANCZOS)) for i in range(4)])
    al = np.clip(p[..., 3:] / 255., 1e-3, 1)
    return np.dstack([np.clip(p[..., :3] / al, 0, 255), p[..., 3]])


def finish(p, name, thr=120, edge=.62, sat=1.12, gain=1.0, contrast=1.12, dither=0, clean=True, tint=None):
    rgb, al = p[..., :3].copy(), p[..., 3] > thr
    if clean:                                                                                      # white fringe left by the keying
        core = nd.binary_erosion(al, iterations=3)
        if core.sum() > 200:
            ix = nd.distance_transform_edt(~core, return_distances=False, return_indices=True); inn = nd.gaussian_filter(rgb, (1, 1, 0))[tuple(ix)]
            L = lambda c: c @ [.299, .587, .114]
            bad = al & ~core & ((L(rgb) > L(inn) + 14) & ((np.ptp(rgb, axis=2) < 60) | (rgb[..., 2] > rgb[..., 0])))
            rgb[bad] = inn[bad] * .8 + rgb[bad] * .1
    bl = nd.gaussian_filter(rgb, (1.1, 1.1, 0)); rgb = rgb + .55 * (rgb - bl)                       # crisp after the downscale
    g = rgb @ [.299, .587, .114]; rgb = g[..., None] + (rgb - g[..., None]) * sat
    rgb = ((rgb - 112) * contrast + 112) * gain
    if tint: rgb = rgb * np.array(tint)
    # self-coloured outline: right and lower edges darker, sun side only a little
    pad = np.pad(al, 1); rd = ~pad[1:-1, 2:] | ~pad[2:, 1:-1]; lu = ~pad[1:-1, :-2] | ~pad[:-2, 1:-1]
    k = np.ones(al.shape); k[al & lu] = .5 + edge * .55; k[al & rd] = edge
    rgb = quant(rgb * k[..., None], dither)
    out = np.dstack([np.where(al[..., None], rgb, 0), al * 255]).astype(np.uint8)
    im = Image.fromarray(out); im.save(f"{OUT}/{name}.png"); return im


def src(n, seed=8101): return Image.open(f"raw/st_{n}_s{seed}.png").convert("RGB")


def single(n, name, w=None, h=None, seed=8101, fix=None, keykw={}, **kw):
    im = src(n, seed)
    if fix: im = fix(im)
    return finish(shrink(key(im, **keykw), w, h), name, **kw)


def sheet(n, name, scale, minpx=1500, keykw={}, **kw):
    r = key(src(n), **keykw); m = nd.binary_dilation(r[..., 3] > 100, iterations=7); lab, k = nd.label(m); i = 0
    for s in nd.find_objects(lab):
        sub = r[s]
        if (sub[..., 3] > 100).sum() < minpx: continue
        h = max(5, round(sub.shape[0] * scale)); finish(shrink(sub, h=h), f"{name}_{i}", **kw); i += 1
    return i


def plaque(im):
    """shop: the model wrote nonsense on the name board -> plain plaster copied from beside it"""
    k = im.width / 376; x0, y0, x1, y1 = [round(v * k) for v in (170, 88, 206, 107)]; dx = round(38 * k)
    im = im.copy(); im.paste(im.crop((x0 - dx, y0, x1 - dx, y1)), (x0, y0)); return im


CHI = """
....kkkk....
..kkmllmk...
.kmllhhlmk..
.kmlk.khlmk.
.kmk...klmk.
..k...kmlmk.
.....kmlhmk.
....kmlhlmk.
...kmlhlmmk.
.kkmlhllmmk.
kmmlllmmmmk.
kmmmmmmmkkk.
kkkkkkkkkkk."""


def chiwei(name, ridge, left, right):
    """replace the ornate ridge ends by a plain Tang owl-tail (hand drawn), tips curling inwards; ridge = y of the ridge top"""
    im = Image.open(f"{OUT}/{name}.png"); a = np.asarray(im).copy(); a[:ridge] = 0; top = 12
    a = np.pad(a, ((max(0, top - ridge), 0), (0, 0), (0, 0))); ridge = max(ridge, top)
    col = {"k": 0, "m": 2, "l": 3, "h": 4}; rows = CHI.strip().split("\n"); r = [[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in RAMPS["黛瓦 tile"].split()]
    for x0, flip in ((left, True), (right - 12, False)):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row[::-1] if flip else row):
                if ch != ".": a[ridge - 11 + j, x0 + i] = (*r[col[ch]], 255)
    Image.fromarray(a).save(f"{OUT}/{name}.png")


def backdrop(seed=8102, h=150, y=.50):
    """far layer: hazy, less saturated, not outlined"""
    im = src("back", seed); im = im.resize((960, round(im.height * 960 / im.width)), Image.LANCZOS)
    t = round(im.height * y); b = np.asarray(im.crop((0, t, 960, t + h))).astype(float) * [1.08, 1.0, .84]
    Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(f"{OUT}/back.png")


def fg(n, name, w=960, top=0, bot=1):
    """foreground occluder: everything clearly darker or greener than the pale background"""
    im = src(n); im = im.crop((0, round(im.height * top), im.width, round(im.height * bot))); a = np.asarray(im).astype(float)
    d = np.maximum(238 - a @ [.299, .587, .114], (a[..., 1] - a[..., 2]) * 1.5); al = np.clip((d - 26) / 45, 0, 1)
    p = shrink_keep(np.dstack([a, al * 255]), w)
    Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).save(f"{OUT}/{name}.png")


def shrink_keep(r, w):
    h = round(r.shape[0] * w / r.shape[1]); al = r[..., 3:] / 255.; p = np.dstack([r[..., :3] * al, al * 255])
    p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize((w, h), Image.BOX)) for i in range(4)])
    return np.dstack([p[..., :3] / np.clip(p[..., 3:] / 255, 1e-3, 1), p[..., 3]])


def build():
    single("banyan", "banyan", w=344, keykw=dict(tol=50, ptp=60))
    a = np.asarray(Image.open(f"{OUT}/banyan.png")).copy(); l = a[..., :3].mean(2); yy = np.arange(len(a))[:, None]
    m = (a[..., 3] > 0) & (yy > 130) & (yy < 235) & (l > 120) & (np.ptp(a[..., :3], axis=2) < 70); a[m, :3] = (148, 106, 70); a[m & (yy < 172)] = 0      # aerial roots; haze between the boughs
    c = a[..., :3].astype(int); m = (a[..., 3] > 0) & (yy < 175) & (c[..., 2] > c[..., 1] - 6) & (c[..., 1] > c[..., 0] + 4)       # blue rim light -> leaf green
    g = c[m] @ [.3, .4, .3]; a[m, :3] = quant((g[:, None] * [.62, 1.0, .66])[None])[0]
    m = (a[..., 3] > 0) & (yy > 262) & (l > 130) & (np.ptp(a[..., :3], axis=2) < 40); a[m] = 0
    Image.fromarray(a).save(f"{OUT}/banyan.png")
    single("h_shop_d86", "shop", w=320, fix=plaque, keykw=dict(shadow=False, white=True), clean=False); chiwei("shop", 12, 19, 300)
    single("h_chen_d86", "chen", w=236, seed=8102, keykw=dict(shadow=True, white=True, tol=60, ptp=45, holes=False), clean=False, sat=.62, tint=(.98, .97, .90),
           fix=lambda im: im.crop((0, round(im.height * .085), im.width, round(im.height * .955))))
    single("well", "well", h=84); single("pine", "pine", h=150)
    single("banyan", "tree_b", h=128, seed=8102, keykw=dict(tol=50, ptp=60), sat=.9); single("banyan", "tree_c", h=112, seed=8103, keykw=dict(tol=50, ptp=60), sat=.9)
    sheet("tufts", "tufts", .085, minpx=300); sheet("flowers", "flowers", .085, minpx=300)
    sheet("rocks", "rocks", .13); sheet("bushes", "bushes", .13)
    for n, h, s in (("p_hero", 74, 8101), ("p_old", 72, 8101)): single(n, n[2:], h=h, seed=s, sat=1.2, edge=.45)
    for n in ("hero", "old"):                                    # people only: 1 px ink outline outside the figure
        a = np.pad(np.asarray(Image.open(f"{OUT}/{n}.png")), ((1, 1), (1, 1), (0, 0))); m = a[..., 3] > 0; o = nd.binary_dilation(m) & ~m; a[o] = (21, 21, 26, 255); Image.fromarray(a).save(f"{OUT}/{n}.png")
    single("p_cat", "cat", h=22, keykw=dict(shadow=False, holes=False, tol=10), edge=.5)
    for f in (lambda: single("stall", "stall", w=118), lambda: sheet("jars", "jars", .09),
              lambda: single("lantern", "lantern", h=34, keykw=dict(tol=70, ptp=70), fix=lambda im: im.crop((round(im.width*.33), round(im.height*.12), round(im.width*.69), round(im.height*.76)))), lambda: single("altar", "altar", w=66),
              backdrop, lambda: fg("fg_branch", "fg_branch", 620, 0, .47)):
        try: f()
        except FileNotFoundError as e: print("not yet:", e.filename)


if __name__ == "__main__":
    sw = Image.new("RGB", (6 * 40, len(RAMPS) * 26))
    for i, c in enumerate(PAL): sw.paste(tuple(int(v) for v in c), ((i % 6) * 40, i // 6 * 26, (i % 6 + 1) * 40, (i // 6 + 1) * 26))
    sw.save(f"{OUT}/palette.png")
    build()
