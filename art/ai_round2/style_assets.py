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


def src(n, seed=8101):
    if n.startswith("v2_") and seed == 8101: seed = 8201
    return Image.open(f"raw/st_{n}_s{seed}.png").convert("RGB")


def single(n, name, w=None, h=None, seed=8101, fix=None, keykw={}, **kw):
    im = src(n, seed)
    if fix: im = fix(im)
    return finish(shrink(key(im, **keykw), w, h), name, **kw)


def sheet(n, name, scale, minpx=1500, keykw={}, **kw):
    for f in glob.glob(f"{OUT}/{name}_[0-9]*.png"): os.remove(f)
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


def hero(seed=8301, h=62, head=1.52, neck=.205, body=.86):
    """Pei Zhao at 64 px incl. outline (11.9% of the screen height): head enlarged about the neck, body shortened, then one clean pass"""
    r = key(src("v2_hero", seed)); ys, xs = np.where(r[..., 3] > 100); r = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; H, W = r.shape[:2]
    n = round(H * neck); al = r[..., 3:] / 255; p = Image.fromarray(np.dstack([r[..., :3] * al, al * 255]).clip(0, 255).astype(np.uint8), "RGBA")
    hd = p.crop((0, 0, W, n)); bd = p.crop((0, n - 2, W, H)); hx = np.where(r[:n, :, 3] > 100)[1].mean()
    hd = hd.resize((round(W * head), round(n * head)), Image.LANCZOS); bd = bd.resize((W, round(bd.height * body)), Image.LANCZOS)
    pad = W // 2; c = Image.new("RGBA", (W + 2 * pad, hd.height + bd.height)); c.paste(bd, (pad, hd.height - 2)); c.alpha_composite(hd, (round(pad + hx - hx * head), 0))
    q = np.asarray(c).astype(float); a = q[..., 3:] / 255; q = np.dstack([np.where(a > .02, q[..., :3] / np.maximum(a, .02), 0), q[..., 3]])
    finish(shrink(q, h=h), "hero", sat=1.25, edge=.6, contrast=1.2, gain=1.12, thr=110); outline("hero")


HEAD = """
......kkkkk......
.....kLGGggk.....
.....kGGgggk.....
...kkkkgggkkkk...
..kLLLGGGGGgggk..
.kLLLGGGGGGggggk.
.kLGGGGGGGgggggk.
.kGGGGGGGggggggkk
.kkggggggggggkkgk
.kbbkkkkkkkkbbbkg
.kbhhhhhhhhssbbkg
.kbbbbhhhbbbsbbkk
.khhwkhhhwkhsSbk.
.khhwkhhhwkssSbk.
.khhhhhshhhssSk..
..khhhhshhhsSk...
..kkhhhhhhssSk...
...kkhrrhssSk....
....kkssssSk.....
.....kSSSSk......"""


def pei_zhao(seed=8301, cut=18, hx=17):
    """hand-placed head (dark futou, clear eyes) on the FLUX body: a 17 px wide face has to be drawn pixel by pixel"""
    hero(seed); a = np.asarray(Image.open(f"{OUT}/hero.png")).copy(); b = np.zeros((66, a.shape[1] + 4, 4), np.uint8); b[20:66, 2:-2] = a[cut:cut + 46]
    pal = dict(k="15151a", g="23242a", G="34373e", L="4a4f56", b="15151a", h="ded3b7", s="d99577", S="a0855e", w="f2ead2", r="bf674c"); pal["h"] = "f2ead2"; pal["w"] = "868b89"
    skin = {"h": (236, 196, 156), "s": (217, 149, 119), "S": (160, 104, 78)}
    for j, row in enumerate(HEAD.strip().split("\n")):
        for i, ch in enumerate(row):
            if ch == ".": continue
            c = skin.get(ch) or tuple(int(pal[ch][q:q + 2], 16) for q in (0, 2, 4)); b[2 + j, hx + 2 - 8 + i] = (*c, 255)
    ys = np.where(b[..., 3].any(1))[0]; b = b[ys.min():ys.max() + 1]; rgb = quant(b[..., :3].astype(float)); sk = np.zeros(b.shape[:2], bool)
    for c in skin.values(): sk |= (b[..., :3] == np.array(c, np.uint8)).all(2)
    b[..., :3] = np.where((b[..., 3:] > 0) & ~sk[..., None], rgb, b[..., :3]); Image.fromarray(b).save(f"{OUT}/hero.png"); print("hero", b.shape[:2])


def wood_edge(im):
    """the wood ends in ragged undergrowth, not in a straight cut"""
    a = np.asarray(im).copy(); h, w = a.shape[:2]; n = nd.gaussian_filter1d(np.random.default_rng(3).normal(0, 1, w), 9); m = nd.gaussian_filter1d(np.random.default_rng(4).normal(0, 1, w), 1.2)
    cut = h - 9 - n / n.std() * 5 - m / m.std() * 2.2; a[np.arange(h)[:, None] > cut] = 0; Image.fromarray(a).save(f"{OUT}/wood.png")


def outline(n):
    a = np.pad(np.asarray(Image.open(f"{OUT}/{n}.png")), ((1, 1), (1, 1), (0, 0))); m = a[..., 3] > 0; o = nd.binary_dilation(m) & ~m; a[o] = (21, 21, 26, 255); Image.fromarray(a).save(f"{OUT}/{n}.png")


def banyan_roots(w, h, seed=4):
    """extra aerial roots as their own layer (sways in the game): thin curtains from the boughs, a few that reached the ground and thickened"""
    r = np.random.default_rng(seed); t = np.asarray(Image.open(f"{OUT}/banyan.png")); al = t[..., 3] > 0; a = np.zeros((h, w, 4), np.uint8)
    C = [np.array([int(x[i:i + 2], 16) for i in (0, 2, 4)]) for x in ("3a2418", "553724", "744d32", "946a46", "b58c60")]
    under = [np.where(al[:int(h * .56), x])[0].max() if al[:int(h * .56), x].any() else -1 for x in range(w)]
    for c0 in r.uniform(.07, .93, 15):
        for _ in range(int(r.integers(4, 10))):
            x = int(np.clip(r.normal(c0 * w, 8), 3, w - 4)); y0 = under[x] - 5
            if y0 < h * .25 or abs(x - w / 2) < w * .07: continue
            L = int(r.gamma(5, 9)); k = r.integers(1, 5); xx = float(x)
            for y in range(y0, min(h - 26, y0 + L)):
                xx += r.normal(0, .13); a[y, int(np.clip(xx, 0, w - 1))] = (*C[int(k) if y % 7 else max(0, int(k) - 1)], 255)
    for fx, th, sd in ((.232, 4, 1), (.262, 2, 2), (.70, 3, 3), (.745, 6, 4), (.768, 2, 5)):               # pillar roots: crooked, uneven, splayed at the foot
        q0 = np.random.default_rng(sd); x = fx * w; y0 = under[int(x)] - 12; end = h - 6 - int(abs(fx - .5) * 30); n = end - y0
        wob = nd.gaussian_filter1d(q0.normal(0, 1, n + 80), 14)[40:40 + n]; wob = wob / wob.std() * 3.4; fat = 1 + .35 * nd.gaussian_filter1d(q0.normal(0, 3, n), 5)
        for y in range(y0, end):
            q = (y - y0) / n; b = th * (1.35 - 1.1 * np.sin(np.pi * min(1, q * 1.05)) * .45) * fat[y - y0] + max(0, q - .88) * th * 12; cx = x + wob[y - y0] + (w / 2 - x) * .05 * (1 - q)
            for i in range(int(round(-b / 2)), int(round(b / 2)) + 1):
                u = (i + b / 2) / max(b, 1); xi = int(cx + i)
                if 0 <= xi < w: a[y, xi] = (*C[int(np.clip(3.9 - u * 3.6 + .7 * np.sin(y * .23 + i * 1.7 + sd), 0, 4))], 255)
    Image.fromarray(a).save(f"{OUT}/banyan_roots.png")


PROPS = dict(go=64, wash=48, mend=52, hen=38, dog=38, scale=36, stool=38)      # widths in px; a person is 64 px tall


def build():
    single("v2_banyan", "banyan", w=372, h=306, keykw=dict(tol=50, ptp=60)); a = np.asarray(Image.open(f"{OUT}/banyan.png")).copy()
    c = a[..., :3].astype(int); yy = np.arange(len(a))[:, None]; on = a[..., 3] > 0
    m = on & (yy < 190) & (c[..., 2] > c[..., 1] - 6) & (c[..., 1] > c[..., 0] + 4); g = c[m] @ [.3, .4, .3]; a[m, :3] = quant((g[:, None] * [.62, 1.0, .66])[None])[0]
    m = on & (yy > 130) & (np.ptp(c, axis=2) < 34) & (c.mean(2) > 118); a[m] = 0
    n = nd.gaussian_filter1d(np.random.default_rng(8).normal(0, 1, 372), 5); xx = np.arange(372); lim = 292 - 34 * np.abs(xx / 186 - 1) ** 2.2 + n / n.std() * 3.2; a[yy > lim] = 0      # no flat sand disc under the roots
    Image.fromarray(a).save(f"{OUT}/banyan.png"); banyan_roots(372, 306)
    single("h_shop_d86", "shop", w=288, fix=plaque, keykw=dict(shadow=False, white=True), clean=False); chiwei("shop", 11, 17, 271)
    single("h_chen_d86", "chen", w=212, seed=8102, keykw=dict(shadow=True, white=True, tol=60, ptp=45, holes=False), clean=False, sat=.62, tint=(.98, .97, .90),
           fix=lambda im: im.crop((0, round(im.height * .085), im.width, round(im.height * .955))))
    single("well", "well", h=74); single("stall", "stall", w=106); single("altar", "altar", w=60)
    single("lantern", "lantern", h=28, keykw=dict(tol=70, ptp=70), fix=lambda im: im.crop((round(im.width * .33), round(im.height * .12), round(im.width * .69), round(im.height * .76))))
    sheet("rocks", "rocks", .12); sheet("jars", "jars", .072); sheet("jars", "bench", .115); [os.remove(f) for f in glob.glob(f"{OUT}/bench_*.png") if "_3" not in f]
    single("p_cat", "cat", h=19, keykw=dict(shadow=False, holes=False, tol=10), edge=.5)
    backdrop(); fg("fg_branch", "fg_branch", 620, 0, .47)
    late = [pei_zhao, lambda: wood_edge(single("v2_wood", "wood", w=1000, sat=.9, contrast=1.0, keykw=dict(tol=60, ptp=60), fix=lambda im: im.crop((0, round(im.height * .2), im.width, round(im.height * .80))))), lambda: sheet("v2_shrub", "plant", .12)]
    late += [lambda n=n, w=w: single("v2_" + n, n, w=w) for n, w in PROPS.items()]
    for f in late:
        try: f()
        except FileNotFoundError as e: print("not yet:", os.path.basename(e.filename))


if __name__ == "__main__":
    sw = Image.new("RGB", (6 * 40, len(RAMPS) * 26))
    for i, c in enumerate(PAL): sw.paste(tuple(int(v) for v in c), ((i % 6) * 40, i // 6 * 26, (i % 6 + 1) * 40, (i // 6 + 1) * 26))
    sw.save(f"{OUT}/palette.png")
    build()
