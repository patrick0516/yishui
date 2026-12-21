"""remove the cream background halo left around dark hair in FLUX bust cutouts,
plus leftover background patches (pixels close to the cream bg colour reached from outside)"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

BG = np.array([240, 226, 196])

def defringe(path, iters=10):
    im = np.array(Image.open(path).convert("RGBA")).astype(int)
    a = im[..., 3] > 8
    rgb = im[..., :3]
    lum = rgb.mean(-1)
    dark = (lum < 90) & a
    near_dark = nd.binary_dilation(dark, iterations=10)
    halo = near_dark & (lum > 120) & a
    bgish = (np.abs(rgb - BG).sum(-1) < 40) & a
    for _ in range(iters):
        edge = nd.binary_dilation(~a) & (halo | bgish)
        if not edge.any(): break
        a &= ~edge
    # flood through bg-coloured pixels without limit (big leftover patches)
    while True:
        edge = nd.binary_dilation(~a) & bgish & a
        if not edge.any(): break
        a &= ~edge
    # drop small islands left behind
    lab, n = nd.label(a)
    if n > 1:
        sizes = nd.sum(a, lab, range(1, n + 1)); keep = sizes.argmax() + 1
        a = lab == keep
    im[..., 3] = np.where(a, im[..., 3], 0)
    Image.fromarray(im.astype(np.uint8)).save(path)

for p in sys.argv[1:]: defringe(p)
