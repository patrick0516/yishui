# -*- coding: utf-8 -*-
"""Style sample: composes the 960x540 view of the banyan square (Baishaao) from the separate assets in out/style and
simulates every light/atmosphere effect that the game code has to do in Godot. Each effect is one function = one Godot node.
python style_scene.py [dusk|dawn]  ->  out/style/scene_<tod>.png"""
import sys, json, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd

W, H = 960, 540; CX, CY = 208, 128                         # view origin in world px (cell 6.5,4)
A = "out/style/"; T = 32
rng = np.random.default_rng(11)
MAP = json.load(open(os.environ.get("MAP", "../../data/maps/harbor.json"), encoding="utf-8"))["rows"]
Y, X = np.mgrid[0:H, 0:W].astype(float)

TOD = {
    # key light colour, ambient multiplied in shadow, fog colour, grade (shadow tint, highlight tint), fog amount
    "dusk": dict(sun=(1.22, 1.08, .86), amb=(.32, .40, .46), fog=(226, 214, 172), lo=(18, 28, 30), hi=(250, 242, 214), fogk=.62, exp=1.10, sat=.95, rays=.42),
    "dawn": dict(sun=(1.10, 1.03, .92), amb=(.46, .56, .66), fog=(214, 218, 208), lo=(18, 28, 34), hi=(247, 244, 228), fogk=.85, exp=1.08, sat=.82, rays=.30),
}


def load(n):
    return np.asarray(Image.open(A + n + ".png").convert("RGBA")).astype(float)


def noise(s, seed=0, shape=(H, W)):
    n = nd.gaussian_filter(np.random.default_rng(seed).normal(0, 1, shape), s, mode="wrap"); return n / n.std()


def tile(n):
    t = np.asarray(Image.open(A + n + ".png").convert("RGB")).astype(float); s = t.shape[0]
    return t[(Y.astype(int) + CY) % s, (X.astype(int) + CX) % s]


def cells(ch):
    """map cells of the given kinds -> soft 0..1 mask in view px"""
    m = np.zeros((H + 128, W + 128))
    for r, row in enumerate(MAP):
        for c, k in enumerate(row):
            if k in ch:
                x, y = c * T - CX + 64, r * T - CY + 64
                if -T < x < W + 128 and -T < y < H + 128: m[max(0, y):max(0, y + T), max(0, x):max(0, x + T)] = 1
    return nd.gaussian_filter(m, 9)[64:64 + H, 64:64 + W]


def ground():
    g, e, s = tile("tx_grass"), tile("tx_earth"), tile("tx_slab")
    path = cells(".!") + .11 * noise(7, 1) + .05 * noise(2, 2)
    p = path > .47
    # stone slabs: whole along the main road and the plaza below the tree, broken up towards the edges
    d = path + .16 * noise(16, 3)
    slab = ((d > .80) & (Y > 330)) | ((path + .20 * noise(11, 6) > 1.02) & (Y <= 340))
    gold = np.clip(.35 + .5 * noise(34, 4) + .25 * noise(6, 5), 0, 1)[..., None]; g = g * (1 - gold) + g * np.array([1.42, 1.16, .92]) * gold
    e = e * np.array([.93, .97, 1.02])
    out = np.where(p[..., None], e, g)
    out = np.where(slab[..., None], s, out)
    # edges: worn darker lip where grass overhangs the path, thin light rim on the slabs
    lip = p & ~nd.binary_erosion(p, iterations=2); out[lip] *= .72
    sl = slab & ~nd.binary_erosion(slab, iterations=1); out[sl & nd.binary_dilation(~slab & (np.roll(slab, -1, 0)), iterations=1)] *= 1.1
    under = nd.binary_dilation(slab, iterations=1) & ~slab; out[under] *= .7
    return np.clip(out, 0, 255), p, slab


class S:
    """a sprite: name, centre x, base y, options"""
    def __init__(s, n, x, y, sh=1.0, flip=False, lift=0, ky=None, person=False, glow=None, base=None):
        s.n, s.x, s.y, s.sh, s.lift, s.ky, s.person, s.glow = n, x, y, sh, lift, ky, person, glow
        s.im = load(n);
        if flip: s.im = s.im[:, ::-1]
        s.h, s.w = s.im.shape[:2]; s.base = base if base is not None else y      # base = sort line


KX, KY = .78, .22
POOLS = [(546, 440, 74, 26, .9), (250, 470, 70, 22, .7), (712, 466, 50, 18, .6)]


def cast(sp):
    """silhouette sheared on the ground, falling to the lower right"""
    al = Image.fromarray(sp.im[..., 3].astype(np.uint8)); x0, by = sp.x - sp.w / 2, sp.y - 3
    ky = sp.ky or KY; kx = KX
    # out (X,Y): h=(Y-by)/ky, src y = H-h, src x = X-x0-kx*h
    m = (1, -kx / ky, -x0 + kx * by / ky, 0, -1 / ky, sp.h + by / ky)
    return np.asarray(al.transform((W, H), Image.AFFINE, m, Image.BILINEAR)).astype(float) / 255 * sp.sh


def paste(can, im, x0, y0, al=1.0):
    h, w = im.shape[:2]; x0, y0 = int(round(x0)), int(round(y0))
    a, b, c, d = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if a >= c or b >= d: return None
    s = im[b - y0:d - y0, a - x0:c - x0]; k = s[..., 3:4] / 255 * al
    can[b:d, a:c] = can[b:d, a:c] * (1 - k) + s[..., :3] * k; return (a, b, c, d), k[..., 0]


def layout():
    L = []
    add = lambda *a, **k: L.append(S(*a, **k)) if os.path.exists(A + a[0] + ".png") else print("missing", a[0])
    add("shop", 150, 384); add("chen", 912, 292)
    add("banyan", 464, 392, base=384)
    exec(open("style_layout.py", encoding="utf-8").read(), dict(add=add, rng=np.random.default_rng(5), np=np))
    return sorted(L, key=lambda s: s.base)


def compose(tod):
    t = TOD[tod]; sun, amb = np.array(t["sun"]), np.array(t["amb"])
    g, path, slab = ground(); L = layout()
    # ---- small growth scattered on the ground (tufts, flowers), denser along path edges and walls
    edge = nd.gaussian_filter((path ^ nd.binary_erosion(path, iterations=5)).astype(float), 6)
    dens = np.clip(-.02 + 1.7 * edge + .16 * noise(28, 8), 0, .8); dens[path] *= .05; dens[:118] = 0
    pts = []; r2 = np.random.default_rng(21)
    names = [n[:-4] for n in sorted(os.listdir(A)) if n.startswith(("tufts_", "flowers_"))]
    for _ in range(5200):
        x, y = r2.integers(0, W), r2.integers(118, H)
        if r2.random() < dens[y, x] and all((x - a) ** 2 + (y - b) ** 2 * 2.6 > 110 for a, b, _ in pts[-400:]):
            fl = noise_f[y, x] > .75
            c = [n for n in names if n.startswith("flowers_" if fl and r2.random() < .7 else "tufts_")]
            if c: pts.append((x, y, c[r2.integers(len(c))]))
    small = [S(n, x, y + 2, sh=.6, flip=bool(r2.random() < .5)) for x, y, n in pts]
    # ---- shadow map on the ground
    sh = np.zeros((H, W))
    for s in L: sh = np.maximum(sh, cast(s))
    for s in small:
        x0, y0 = int(s.x - 2), int(s.y - 4); a = sh[max(0, y0):y0 + 4, max(0, x0):x0 + s.w]; np.maximum(a, .55, out=a)
    # leaf gobo: broken light inside big shadows, drifting soft leaf shade elsewhere (moves with the wind in the game)
    n1 = noise(3.2, 31) + .7 * noise(8, 32); holes = np.clip((n1 - 1.05) * 2.2, 0, 1)
    sh = nd.gaussian_filter(sh, 1.0) * (1 - .8 * holes)
    cloud = np.clip(.5 + .55 * noise(70, 33), 0, 1)
    lf = nd.gaussian_filter(np.random.default_rng(34).normal(0, 1, (H, W)), (3.5, 8)); shade = np.clip(lf / lf.std() * .8 + 1.3 * noise(40, 35) - .5, 0, 1) * .42
    sh = np.clip(np.maximum(sh, shade), 0, 1)
    for px, py, rx, ry, k in POOLS: sh *= 1 - k * np.exp(-(((X - px) / rx) ** 2 + ((Y - py) / ry) ** 2) ** 1.5)[...]
    contact = np.zeros((H, W))
    for s in L + small:
        if s.lift: continue
        hw = s.w * (.44 if s.w < 150 or s.n in ("shop", "chen") else .16); ry = max(2.5, min(9, hw * .16))
        contact = np.maximum(contact, np.clip(1.25 - ((X - s.x) / max(hw, 3)) ** 2 - ((Y - s.y + 1) / ry) ** 2, 0, 1) * .7)
    contact = nd.gaussian_filter(contact, 1.6)
    light = sun * (1 - sh[..., None]) + amb * sh[..., None]
    can = g * light * (1 - .55 * contact[..., None])
    # ---- backdrop
    if os.path.exists(A + "back.png"):
        b = np.asarray(Image.open(A + "back.png").convert("RGB")).astype(float); bh = b.shape[0]
        k = np.clip((bh - Y[:bh, :, None]) / 40, 0, 1); can[:bh] = can[:bh] * (1 - k) + b[:, :W] * k
    # ---- sprites, y-sorted
    emis = np.zeros((H, W, 3)); depth = np.zeros((H, W)); depth[:] = Y
    for s in sorted(L + small, key=lambda s: s.base):
        x0, y0 = s.x - s.w / 2, s.y - s.h - s.lift
        im = s.im.copy(); al = im[..., 3] > 0; hy = np.arange(s.h)[:, None] / s.h
        px, py = int(np.clip(s.x, 4, W - 5)), int(np.clip(s.y, 4, H - 5))
        k = float(nd.uniform_filter(sh, 5)[py, px]) if s.w >= 30 else float(sh[py, px])
        if s.n in ("shop", "chen", "banyan"): k = 0
        # objects are painted with their own light; only the scene light colour, shade and ground bounce are added
        lt = sun * (1 - .8 * k) + amb * .8 * k
        im[..., :3] *= lt
        im[..., :3] *= (1 - .30 * np.clip((hy - .72) / .28, 0, 1))[..., None] if s.w > 30 else 1 - .28 * hy[..., None]
        # warm rim on the sun side (upper left)
        if s.w > 14:
            pad = np.pad(al, 2); rim = al & (~pad[1:-3, 2:-2] | ~pad[2:-2, 1:-3]); w_ = .45 if s.person else .3; im[rim, :3] = im[rim, :3] * (1 - w_) + np.array([255, 230, 172]) * w_ * (1 - .6 * k)
        if s.person: im[..., :3] *= 1.22
        # shadows of the other things on facades (tree on the wall is painted in the art already)
        r = paste(can, im, x0, y0)
        if r:
            (a, b, c, d), m = r; dd = depth[b:d, a:c]; dd[m > .5] = s.base
        if s.glow:
            gx, gy, gr, gs = s.glow; q = np.exp(-(((X - x0 - gx) / gr) ** 2 + ((Y - y0 - gy) / (gr * .85)) ** 2)); emis += q[..., None] * np.array([255, 170, 80]) * gs
    return can, emis, depth, sh


noise_f = noise(24, 9)


def grade(c, t):
    """colour grade: olive-teal shadows, cream lights, S curve, saturation (LUT in the game)"""
    x = np.clip(c / 255, 0, 1.6); l = (x @ [.299, .587, .114])[..., None]
    x = l + (x - l) * t["sat"]
    x = x * .92 * t["exp"]; x = np.where(x > .62, .62 + (1 - np.exp(-(x - .62) / .34)) * .34, x)         # soft shoulder
    x = x * x * (3 - 2 * x) * .62 + x * .38
    lo, hi = np.array(t["lo"]) / 255, np.array(t["hi"]) / 255
    return (lo * .35 + x * (hi - lo * .35)) * 255


def post(can, emis, depth, tod, seed=3):
    t = TOD[tod]; fog = np.array(t["fog"], float)
    can = can + can * (emis / 255) * 1.1 + emis * .10
    # height/distance fog: thick at the far edge, wisps lying low between things
    f = np.clip(1 - (depth - 40) / 300, 0, 1) ** 1.7 * t["fogk"]
    wisp = np.clip(noise(1, 41)[:1] * 0 + .5 + .5 * nd.gaussian_filter(np.random.default_rng(42).normal(0, 1, (H, W)), (9, 60)) / .013, 0, 1)
    wisp = wisp * np.clip(1 - np.abs(depth - 190) / 130, 0, 1) * .16
    f = np.clip(f + wisp, 0, .85)[..., None]; can = can * (1 - f) + fog * f
    # sun pool: the middle is lit, corners fall off (vignette + warm centre)
    r = ((X - 500) / 620) ** 2 + ((Y - 270) / 380) ** 2
    can = can * (1.14 - .56 * np.clip(r, 0, 1.25)[..., None])
    # light shafts from the upper left
    ang = (X + 260) * np.cos(.95) - (Y + 420) * np.sin(.95); q = nd.gaussian_filter1d(np.random.default_rng(6).normal(0, 1, 2400), 13); q /= q.std()
    ray = np.clip(q[np.clip(ang + 1000, 0, 2399).astype(int)] - .35, 0, 1.4) * np.clip(1 - np.hypot(X + 40, Y + 40) / 760, 0, 1)
    ray = nd.gaussian_filter(ray, 3); can = 255 - (255 - np.clip(can, 0, 255)) * (1 - (ray * t["rays"])[..., None] * fog / 255)
    c = grade(can, t)
    # bloom
    br = np.clip(c - 165, 0, 255); c = 255 - (255 - c) * (1 - np.clip(nd.gaussian_filter(br, (9, 9, 0)) * .42 + nd.gaussian_filter(br, (26, 26, 0)) * .38, 0, 255) / 255)
    # tilt shift: only far edge and bottom edge go soft, the middle stays pixel-crisp
    bl = nd.gaussian_filter(c, (1.9, 1.9, 0)); k = np.clip((112 - Y) / 70, 0, 1) + np.clip((Y - 492) / 60, 0, 1) * .8
    c = c * (1 - k[..., None]) + bl * k[..., None]
    # foreground occluders, dark and out of focus
    for n, x, y, s, a in (("fg_branch", -70, -34, 2.4, .95), ("fg_reed", 0, None, 2.2, .93)):
        if not os.path.exists(A + n + ".png"): continue
        f = load(n); f = np.dstack([f[..., :3] * f[..., 3:] / 255, f[..., 3]]); f = nd.gaussian_filter(f, (s, s, 0))[:H]
        yy = H - f.shape[0] if y is None else y; al = f[..., 3:] / 255
        col = f[..., :3] * np.array([.42, .42, .36]) * .9 + al * np.array([14, 17, 13]); cut = (slice(max(0, -yy), None), slice(max(0, -x), None)); al, col = al[cut], col[cut]; yy, x = max(0, yy), max(0, x); z = c[yy:yy + al.shape[0], x:x + al.shape[1]]
        z[:] = z * (1 - al * a) + col[:z.shape[0], :z.shape[1]] * a
    # drifting motes and leaves
    r3 = np.random.default_rng(seed); add = np.zeros((H, W))
    for _ in range(70):
        x, y = r3.integers(20, W - 20), r3.integers(90, H - 60); add[y, x] += r3.uniform(.35, 1)
    glow = add * 150 + nd.gaussian_filter(add, 1.6) * 900; c = c + glow[..., None] * np.array([1, .88, .58]) * .8
    leaf = np.array([[0, 1, 1], [1, 1, 0]], bool)
    for _ in range(16):
        x, y = r3.integers(330, 860), r3.integers(170, 500); m = leaf[:, ::r3.choice([-1, 1])]; c[y:y + 2, x:x + 3][m] = [(214, 190, 96), (150, 160, 74), (196, 140, 66)][r3.integers(3)]
    return np.clip(c, 0, 255)


def stats(c):
    l = (c @ [.299, .587, .114]) / 255; mx, mn = c.max(2), c.min(2); s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    q = lambda p: tuple(c[(l < np.quantile(l, p)) if p < .5 else (l > np.quantile(l, p))].mean(0).round().astype(int))
    cor = np.mean([l[:90, :160].mean(), l[:90, -160:].mean(), l[-90:, :160].mean(), l[-90:, -160:].mean()])
    print("p5/50/95 %.2f %.2f %.2f | sat %.2f | shadow %s high %s | centre/corner %.2f" % (*np.quantile(l, [.05, .5, .95]), s.mean(), q(.1), q(.9), l[200:340, 320:640].mean() / cor))


if __name__ == "__main__":
    for tod in sys.argv[1:] or ["dusk"]:
        can, em, dep, sh = compose(tod); Image.fromarray(np.clip(can, 0, 255).astype(np.uint8)).save(f"{A}raw_{tod}.png")
        c = post(can, em, dep, tod); stats(c); Image.fromarray(c.astype(np.uint8)).save(f"{A}scene_{tod}.png")
