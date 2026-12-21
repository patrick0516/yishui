# -*- coding: utf-8 -*-
"""Lays the ground textures on a grid of cells and writes one terrain glb, for previews only (the game's terrain mesh and sea are made by the program side).
Also shows how the textures are meant to meet: soft cell masks + noise pick the ground per pixel, no blending, so every pixel stays on the palette."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from style_assets import quant
import glbio
C = .85; PX = 32; KIND = ("grass", "path", "slab", "sand", "wet_sand"); COL = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)
load = lambda n: np.asarray(Image.open(f"out/ground/{n}.png").convert("RGB"))


def smooth(shape, s, seed): n = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), s, mode="wrap"); return n / n.std()


def cover(kind, H, W, seed=0, dx=0, dz=0, w=None, rut=None):
    """tiles of one ground over the whole picture, a random variant per 4 x 4 cells; w: how often each variant comes up; rut: mask of blocks that use path_rut"""
    v = [load(f"{kind}_{k}") for k in "abc"[:len(w)]]; r = np.random.default_rng(seed); o = np.zeros((H + 256, W + 256, 3), np.uint8)
    for j in range(0, H + 255, 128):
        for i in range(0, W + 255, 128): t = v[r.choice(len(v), p=np.array(w) / sum(w))]; t = load("path_rut") if rut and rut(i - dx % 128, j - dz % 128) else t; o[j:j + 128, i:i + 128] = t[:o.shape[0] - j, :o.shape[1] - i]
    return o[dz % 128:dz % 128 + H, dx % 128:dx % 128 + W]


def lay(K, water, out, x0, z0, high=None, path_dz=0, rut=None, beach=2.6, wetw=1.5, seed=3):
    """K: rows x cols of kind numbers, water: same shape bool, high: metres added per cell. (x0, z0) = world position of the first cell's corner"""
    h, w = K.shape; H, W = h * PX, w * PX; up = lambda a, s: nd.gaussian_filter(np.kron(a.astype(np.float32), np.ones((PX, PX), np.float32)), s); n1, n2 = smooth((H, W), 9, seed), smooth((H, W), 2.2, seed + 1)
    sea = up(water, 12) + .05 * n1 > .5; d = (nd.distance_transform_edt(~sea) - nd.distance_transform_edt(sea)) / PX * C                                                                    # metres inland from the water line
    S = np.stack([up(K == k, 9) + b * n1 + c * n2 for k, b, c in ((0, .07, .05), (1, 0, 0), (2, .0, .03), (3, 0, .02))]); G = S.argmax(0); G[(G == 3) & (d < wetw + .32 * n1 * .6 + .05 * n2)] = 4; G[sea] = 4
    T = [cover("grass", H, W, 1, w=(5, 3, .7)), cover("path", H, W, 2, dz=path_dz, w=(3, 1), rut=rut), cover("slab", H, W, 3, w=(4, 2, 3)), cover("sand", H, W, 4, w=(5, 1.3, 2)), cover("wet_sand", H, W, 5, w=(3, 1))]; I = np.choose(G[..., None], T)
    g = G == 0; r = np.random.default_rng(6); lip = nd.binary_dilation(g, iterations=1) & ~g; I[lip] = np.where((G[lip] >= 3)[:, None], COL("a0855e"), COL("66523a")); e = np.argwhere(g & ~np.roll(g, -1, 0)); e = e[r.random(len(e)) < .45]                                       # grass hangs over its edge
    for y, x in e:
        for k in range(1, 2 + int(r.integers(3))):
            if y + k < H: I[y + k, x] = COL("547546" if k < 2 else "3d5c3a")
    q = (G == 2); lip = q & ~nd.binary_erosion(q, iterations=2); I[lip & (n2 > -.3)] = COL("66523a")
    q = nd.binary_dilation(G == 4) & (G == 3); I[q & (n2 > -.6)] = COL("a0855e")
    y = np.interp(d, [-3, -.6, 0, beach * .55, beach], [-1.9, -1.25, -.75, -.22, 0]); 
    if high is not None: y = np.maximum(y, -.02) * 0 + np.where(d > beach, 0, y) + up(high, 7)
    st = PX // 4; ys = np.arange(0, H + 1, st); xs = np.arange(0, W + 1, st); gy, gx = np.meshgrid(ys, xs, indexing="ij"); Yv = y[np.minimum(gy, H - 1), np.minimum(gx, W - 1)]; V = np.stack([x0 + gx / PX * C, Yv, z0 + gy / PX * C], -1); N = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True)
    m, n = gy.shape; i = np.arange((m - 1) * n).reshape(m - 1, n)[:, :-1].ravel(); F = np.vstack([np.stack([i, i + n, i + n + 1], 1), np.stack([i, i + n + 1, i + 1], 1)]); glbio.write(out, [("ground", V.reshape(-1, 3), N.reshape(-1, 3), np.stack([gx / W, gy / H], -1).reshape(-1, 2), F, Image.fromarray(I), {})]); return y, G
