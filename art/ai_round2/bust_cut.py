# -*- coding: utf-8 -*-
"""Cut the opening bust out of its parchment background -> 512x768 transparent PNG (+128x128 portrait crop)."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
from collections import deque
D = os.path.dirname(os.path.abspath(__file__))


def bg_mask(im, tol=34, step=None):
    a = np.asarray(im.convert("RGB")).astype(int); H, W, _ = a.shape
    # parchment: warm light colours; distance to the nearest of a few sampled tones
    tones = np.array([(234, 220, 186), (240, 229, 192), (222, 204, 166), (206, 184, 146)])
    dist = np.min(np.linalg.norm(a[:, :, None, :] - tones[None, None], axis=3), axis=2)
    cand = dist < tol
    m = np.zeros((H, W), bool); q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if cand[y, x]: m[y, x] = True; q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if cand[y, x] and not m[y, x]: m[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W and cand[ny, nx] and not m[ny, nx]:
                # step: the flood may only cross small colour changes, so a pale cheek touching the parchment
                # (close in colour, but an edge all the same) stops it
                if step is not None and abs(a[ny, nx] - a[y, x]).sum() > step:
                    continue
                m[ny, nx] = True; q.append((ny, nx))
    return m


def main(src, out_bust, out_face, face_box):
    im = Image.open(os.path.join(D, src)).convert("RGB")
    bg = bg_mask(im)
    alpha = Image.fromarray(((~bg) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba = im.copy(); rgba.putalpha(alpha)
    W, H = im.size; cw = int(H * 2 / 3); x0 = max(0, (W - cw) // 2)
    bust = rgba.crop((x0, 0, x0 + cw, H)).resize((512, 768), Image.LANCZOS)
    os.makedirs(os.path.dirname(out_bust), exist_ok=True); bust.save(out_bust)
    os.makedirs(os.path.dirname(out_face), exist_ok=True)
    face = im.crop(face_box).resize((128, 128), Image.LANCZOS); face.save(out_face)
    print("ok", bust.size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], tuple(int(v) for v in sys.argv[4].split(",")))
