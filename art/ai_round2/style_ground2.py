# -*- coding: utf-8 -*-
"""Ground of the banyan square, painted for this one place (960x540, no repeating tiles): trodden earth, individually laid stones,
grass drawn blade by blade. -> out/style/ground_banyan.png"""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from style_assets import OUT, quant
from style_ground import ink, tile, wood, wall, earth, pine, moss, lamp
W, H = 960, 540; Y, X = np.mgrid[0:H, 0:W].astype(float)

# where people walk: (points, half width). Main walk: shore side -> tree -> shop; footpaths to Chen's door, the wood, the east
WALKS = [([(392, 560), (404, 500), (452, 448), (560, 432), (640, 440)], 40), ([(452, 446), (330, 418), (170, 400), (-20, 408)], 30),
         ([(620, 436), (712, 400), (790, 340), (838, 306)], 20), ([(690, 408), (704, 330), (668, 250), (690, 180), (664, 118)], 17), ([(640, 440), (780, 462), (980, 448)], 26)]
STONES = [([(396, 560), (408, 500), (450, 452), (540, 440), (640, 446)], 34), ([(450, 440), (330, 424), (150, 400)], 19), ([(640, 446), (720, 452)], 24)]


def nz(s, seed):
    n = nd.gaussian_filter(np.random.default_rng(seed).normal(0, 1, (H, W)), s); return n / n.std()


def dist(lines):
    """signed distance to the nearest walk edge (negative = on the walk)"""
    d = np.full((H, W), 1e9)
    for pts, hw in lines:
        p = np.array(pts, float); t = np.linspace(0, len(p) - 1, 160)
        c = np.stack([nd.gaussian_filter1d(np.interp(t, range(len(p)), p[:, i]), 9, mode="nearest") for i in (0, 1)], 1)
        for x, y in c: d = np.minimum(d, np.hypot(X - x, (Y - y) * 1.25) - hw)
    return d


def paint(seed=9):
    r = np.random.default_rng(seed)
    d = dist(WALKS); d = np.minimum(d, (np.hypot((X - 520) / 2.1, Y - 426) - 72))                        # open yard under the tree
    d = np.minimum(d, np.hypot((X - 838) / 2.2, Y - 318) - 40); d = np.minimum(d, np.hypot((X - 130) / 3.4, Y - 398) - 42)   # door yards
    d = d + 7 * nz(14, 1) + 3.4 * nz(4, 2)
    # earth
    b = .7 * nz(34, 3) + .3 * nz(9, 4) + .45 * nz(1.0, 5) + np.clip(-d / 40, 0, 1) * .9
    er = np.array([earth[1] * .5 + earth[2] * .5, earth[2], earth[2], earth[2] * .5 + earth[3] * .5, earth[3], earth[3], earth[4]])
    g = er[np.clip(np.round(2.3 + b * .62), 0, 6).astype(int)]
    for _ in range(1500):
        x, y = r.integers(1, W - 3), r.integers(1, H - 3); c = [wall[1], earth[4], tile[4], wall[2]][r.integers(4)]
        g[y, x] = c; g[y + 1, x + 1] = earth[0]
        if r.random() < .3: g[y, x + 1] = c * .9; g[y + 1, x + 2] = earth[0]
    # grass: denser and longer away from the feet; ragged tongues into the earth
    gb = nz(30, 6) + .5 * nz(9, 7); gr = np.array([pine[1], pine[2], pine[2] * .5 + pine[3] * .5, pine[3], moss[2] * .5 + pine[3] * .5, moss[2] * .4 + pine[4] * .6, moss[3] * .6 + pine[5] * .4, moss[4] * .7 + pine[5] * .3])
    cover = np.clip((d + 6 + 5 * nz(2, 18)) / 30, 0, 1); base = cover > .62 + .16 * nz(1.2, 19)
    worn = (cover > .15 + .22 * nz(1.3, 20)) & ~base; g[worn] = g[worn] * .45 + (moss[1] * .5 + earth[2] * .5) * .55
    g[base] = gr[np.clip(np.round(2.7 + gb * .55 + nz(.9, 8) * .4), 1, 5).astype(int)][base]
    ys = np.sort(r.integers(4, H, 76000)); xs = r.integers(1, W - 2, 76000)
    for x, y in zip(xs, ys):
        k = cover[y, x]
        if r.random() > k * .95 + .012: continue
        n = int(r.integers(2, 4) + 2.2 * np.clip(d[y, x] / 40, 0, 1) * r.random() + (gb[y, x] > .8) * r.integers(0, 3)); lean = r.choice([-1, 0, 0, 1]); lv = 3.5 + gb[y, x] * .75 + r.normal(0, .5)
        for j in range(n):
            if y - j >= 0: g[y - j, min(W - 1, max(0, x + (lean if j == n - 1 else 0)))] = gr[int(np.clip(lv - 1.6 + j * 1.25, 0, 7))]
    # stones, each one whole: jittered seeds, walked-on ones pale and smooth, the outer ones sunk and mossy
    ds = dist(STONES) + 3 * nz(10, 11); pts = []
    for _ in range(16000):
        x, y = r.uniform(0, W), r.uniform(300, H + 10); yi, xi = min(H - 1, int(y)), int(min(W - 1, x)); s = r.uniform(24, 37) if r.random() < .55 else r.uniform(12, 20)
        if ds[yi, xi] > 5 or r.random() < np.clip((ds[yi, xi] + 12) / 17, 0, .93): continue
        if all(np.hypot(x - a, (y - c) * 1.45) > (s + q) * .47 for a, c, q in pts): pts.append((x, y, s))
    wx, wy = nz(6, 12) * 1.8, nz(6, 13) * 1.4; best = np.full((H, W), 1e9); sec = best.copy(); ids = np.zeros((H, W), int)
    for i, (x, y, s) in enumerate(pts):
        th = r.uniform(-.35, .35); u, v = X - x + wx, (Y - y + wy) * 1.45; u, v = u * np.cos(th) + v * np.sin(th), v * np.cos(th) - u * np.sin(th)
        q = (np.abs(u) ** 4 + np.abs(v) ** 4) ** .25 / (s * .5); m = q < best; sec = np.where(m, best, np.minimum(sec, q)); ids[m] = i; best = np.minimum(best, q)
    st = (best < 1.02) & (sec - best > .09); st = nd.binary_opening(st, iterations=1)
    grain = nz(1.0, 14) * .5 + nz(3, 15) * .5
    tone = np.array([(r.normal(0, .5), r.random()) for _ in pts]); sr = np.array([ink[4], tile[4] * .6 + wall[1] * .4, tile[4] * .3 + wall[1] * .7, wall[1] * .4 + wall[2] * .4 + tile[5] * .2, wall[2] * .8 + tile[5] * .2, wall[3] * .8 + tile[5] * .2])
    walked = np.clip(-ds / 20, 0, 1); lv = 1.9 + tone[ids, 0] * .7 + grain * .75 + walked * 1.3
    out = nd.binary_dilation(st) & ~st; g[out] = g[out] * .35 + earth[0] * .65
    g[st] = sr[np.clip(np.round(lv), 0, 5).astype(int)][st]
    up = st & ~np.roll(st, 1, 0); lo = st & ~np.roll(st, -1, 0); g[up] = np.minimum(g[up] * 1.12 + 5, 225); g[lo] *= .74
    mo = st & (best > .72) & (nz(2.2, 16) > .5 + walked); g[mo] = np.where(grain[mo][:, None] > 0, moss[2], pine[3])
    for _ in range(900):                                                                                   # blades growing out of the joints
        x, y = r.integers(2, W - 2), r.integers(330, H - 1)
        if out[y, x] and r.random() < .8 - .6 * walked[y, x]:
            for j in range(r.integers(2, 5)): g[y - j, x] = gr[min(7, 2 + j * 2)]
    # what happened here: wet ground at the well, straw, fallen leaves under the tree
    wet = np.clip(1.15 - np.hypot((X - 650) / 44, (Y - 458) / 15) + .18 * nz(4, 17), 0, 1); g *= (1 - .38 * np.clip(wet * 2.2, 0, 1))[..., None]
    for _ in range(240):
        x, y = int(np.clip(r.normal(490, 120), 2, W - 3)), int(np.clip(r.normal(412, 34), 340, H - 2)); c = [lamp[2], moss[4], moss[3], wood[4]][r.integers(4)]
        g[y, x:x + 2] = c
    im = quant(np.clip(g, 0, 255)); Image.fromarray(im).save(f"{OUT}/ground_banyan.png"); np.save(f"{OUT}/ground_banyan_d.npy", d.astype(np.float32)); return im


if __name__ == "__main__": paint()
