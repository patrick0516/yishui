#!/usr/bin/env python3
"""從圖的明暗和外形自動推一張法線貼圖（<名字>_n.png），給 2D 光照用（CHANGELOG 0.33.0）。

美術還沒交手畫的法線貼圖之前先頂著：高度 = 外形往內的距離（邊緣低、中間鼓起來）＋ 明暗（亮的地方當成凸出來），
再用 Sobel 算斜率。顏色照 Godot 的慣例：R 往右、G 往上、B 朝向畫面外。美術之後交 <名字>_n.png 就直接蓋掉。
用法：python3 tools/art/make_normals.py 圖1.png 圖2.png ...
"""
import sys

import numpy as np
from PIL import Image


def box_blur(a, r):
    if r <= 0:
        return a
    k = 2 * r + 1
    p = np.pad(a, r, mode="edge")
    c = p.cumsum(0)
    c = np.vstack([np.zeros((1, c.shape[1])), c])
    a = (c[k:] - c[:-k]) / k
    c = a.cumsum(1)
    c = np.hstack([np.zeros((c.shape[0], 1)), c])
    return (c[:, k:] - c[:, :-k]) / k


def inner_distance(mask, steps=8):
    dist = np.zeros(mask.shape, float)
    cur = mask.copy()
    for i in range(steps):
        dist += cur
        p = np.pad(cur, 1)
        cur = cur & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return dist / steps


def normals(path, strength=2.2):
    img = np.asarray(Image.open(path).convert("RGBA")).astype(float) / 255.0
    alpha = img[..., 3]
    mask = alpha > 0.5
    lum = img[..., :3] @ np.array([0.299, 0.587, 0.114])
    height = inner_distance(mask) * 0.6 + box_blur(lum, 1) * 0.4 * mask
    height = box_blur(height, 1)
    p = np.pad(height, 1, mode="edge")
    gx = (p[:-2, 2:] + 2 * p[1:-1, 2:] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[1:-1, :-2] + p[2:, :-2])
    gy = (p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[:-2, 1:-1] + p[:-2, 2:])
    nx, ny, nz = -gx * strength, gy * strength, np.ones_like(gx)
    n = np.sqrt(nx * nx + ny * ny + nz * nz)
    out = np.stack([nx / n * 0.5 + 0.5, ny / n * 0.5 + 0.5, nz / n * 0.5 + 0.5, alpha], -1)
    out[~mask] = [0.5, 0.5, 1.0, 0.0]
    target = path[:-4] + "_n.png"
    Image.fromarray((out * 255).round().astype(np.uint8), "RGBA").save(target)
    return target


if __name__ == "__main__":
    for p in sys.argv[1:]:
        if p.endswith("_n.png"):
            continue
        print("法線：", normals(p))
