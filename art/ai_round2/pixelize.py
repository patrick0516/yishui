# -*- coding: utf-8 -*-
"""FLUX render -> game pixel asset: white-key cutout, crop, box downscale to target width, hard alpha, snap to the
shared scene palette, 1-px ink outline on the silhouette.

python pixelize.py <src.png> <dst.png> <target_w> [--keep-ground] [--no-outline] [--h H]
"""
import sys, os
from collections import deque
from PIL import Image, ImageFilter, ImageChops

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from actors import PALETTE as ACTOR_PAL, P

# scene tones added to the character palette (grey tile, timber, plaster, thatch, stone, moss, sea).  64 colours total.
SCENE_EXTRA = [
    (52, 58, 62), (72, 80, 84), (98, 106, 108), (128, 134, 132), (160, 164, 158), (196, 196, 186),   # tile / stone greys
    (58, 40, 32), (84, 58, 42), (112, 80, 56), (150, 112, 76),                                        # timber
    (214, 204, 180), (236, 228, 208), (178, 164, 136),                                                # plaster / sand
    (170, 138, 84), (122, 98, 60),                                                                    # thatch
    (88, 104, 70), (116, 130, 86),                                                                    # moss / grass
    (140, 42, 38), (176, 120, 96),                                                                    # red lacquer, clay
]
PAL = sorted(set(ACTOR_PAL) | set(SCENE_EXTRA))


def nearest(c, pal=PAL):
    r, g, b = c
    return min(pal, key=lambda p: 2 * (p[0] - r) ** 2 + 4 * (p[1] - g) ** 2 + 3 * (p[2] - b) ** 2)


def white_key(im, tol=26):
    """flood-fill near-white from the borders -> transparent"""
    im = im.convert("RGB"); w, h = im.size; px = im.load()
    a = Image.new("L", (w, h), 255); ap = a.load()
    seen = bytearray(w * h); q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        if x < 0 or y < 0 or x >= w or y >= h or seen[y * w + x]: continue
        seen[y * w + x] = 1
        r, g, b = px[x, y]
        if min(r, g, b) > 255 - tol - 10 and max(r, g, b) - min(r, g, b) < tol:
            ap[x, y] = 0
            q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    a = a.filter(ImageFilter.MinFilter(3))
    out = im.convert("RGBA"); out.putalpha(a)
    return out


def strip_ground(im, band=0.33):
    """remove the sand / dirt / grass pad FLUX paints under objects: flood from the transparent outside through
    ground-coloured pixels, bottom band only, so walls, stones and steps stay"""
    w, h = im.size; px = im.load()
    bb = im.getchannel("A").getbbox()
    y0 = int(bb[3] - (bb[3] - bb[1]) * band) if bb else int(h * (1 - band))

    def ground(c):
        r, g, b, a = c
        if not a: return True
        lum = (r + g + b) / 3; sat = max(r, g, b) - min(r, g, b)
        sandy = r >= g >= b - 6 and 10 < r - b < 120 and lum > 105
        grassy = g >= r and g > b and sat > 14 and lum > 60
        shadow = (b - r >= 6 and sat < 40 and lum > 120) or (b >= r - 2 and sat < 26 and 95 < lum < 205)   # cast shadow
        return sandy or grassy or shadow
    seen = bytearray(w * h); q = deque()
    for y in range(y0, h):
        for x in range(w):
            if px[x, y][3] == 0: q.append((x, y))
    while q:
        x, y = q.popleft()
        if x < 0 or x >= w or y < y0 or y >= h or seen[y * w + x]: continue
        seen[y * w + x] = 1
        if not ground(px[x, y]): continue
        px[x, y] = (0, 0, 0, 0)
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    return im


def contact_shadow(im, rows=2, alpha=90):
    """thin dark shadow under the lowest opaque pixels of every column"""
    w, h = im.size; a = im.getchannel("A").load()
    out = Image.new("RGBA", (w, h + rows), (0, 0, 0, 0)); out.alpha_composite(im)
    op = out.load()
    for x in range(w):
        ys = [y for y in range(h) if a[x, y] > 0]
        if ys:
            for k in range(1, rows + 1):
                yy = ys[-1] + k
                if yy < h + rows and op[x, yy][3] == 0: op[x, yy] = P["ink"] + (alpha // k,)
    return out


def drop_specks(a, min_px=8, rel=0.0):
    """remove tiny detached alpha islands left by the cutout (and, with rel, islands smaller than rel x the main body)"""
    w, h = a.size; ap = a.load(); seen = bytearray(w * h); comps = []
    for y in range(h):
        for x in range(w):
            if ap[x, y] and not seen[y * w + x]:
                comp = []; q = deque([(x, y)]); seen[y * w + x] = 1
                while q:
                    cx, cy = q.popleft(); comp.append((cx, cy))
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if 0 <= nx < w and 0 <= ny < h and ap[nx, ny] and not seen[ny * w + nx]:
                            seen[ny * w + nx] = 1; q.append((nx, ny))
                comps.append(comp)
    big = max((len(c) for c in comps), default=0)
    for comp in comps:
        if len(comp) < max(min_px, rel * big):
            for cx, cy in comp: ap[cx, cy] = 0
    return a


def snap(im, pal=PAL):
    cache = {}; px = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 128:
                if a and (r, g, b) == P["ink"]: continue          # keep soft contact shadow
                px[x, y] = (0, 0, 0, 0); continue
            k = (r >> 2, g >> 2, b >> 2)
            if k not in cache: cache[k] = nearest((r, g, b), pal)
            px[x, y] = cache[k] + (255,)
    return im


def outline(im, col=P["ink"]):
    a = im.getchannel("A")
    ring = ImageChops.subtract(a.filter(ImageFilter.MaxFilter(3)), a)
    o = Image.new("RGBA", im.size, col + (0,)); o.putalpha(ring.point(lambda v: 255 if v else 0))
    o.alpha_composite(im); return o


def simplify(im, colors):
    """fewer, larger colour areas (like the hand-placed character sprites): adaptive palette + mode filter"""
    a = im.getchannel("A")
    rgb = im.convert("RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    rgb = rgb.filter(ImageFilter.ModeFilter(3))
    rgb.putalpha(a); return rgb


def inner_rim(im, k=0.62):
    """darken the outermost opaque pixel ring so the silhouette reads as a dark outline (as on the characters)"""
    a = im.getchannel("A"); inner = a.point(lambda v: 255 if v > 0 else 0).filter(ImageFilter.MinFilter(3))
    ring = ImageChops.subtract(a.point(lambda v: 255 if v > 0 else 0), inner).load()
    px = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            if ring[x, y]:
                r, g, b, al = px[x, y]; px[x, y] = (int(r * k), int(g * k), int(b * k), al)
    return im


def pixelize(src, target_w, target_h=None, do_outline=True, crop=True, pad=1, sharpen=True, ground=True, rel=0.0,
             colors=0, shadow_rows=2, rim=False, strip=True):
    im = white_key(Image.open(src)) if isinstance(src, str) else src
    if ground and strip: im = strip_ground(im)
    if crop:
        bb = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
        im = im.crop(bb)
    tw = target_w - 2 * pad
    th = target_h - 2 * pad if target_h else round(im.height * tw / im.width)
    rgb = im.convert("RGB")
    if sharpen: rgb = rgb.filter(ImageFilter.UnsharpMask(2, 80, 2))
    small = rgb.resize((tw, th), Image.BOX)
    a = drop_specks(im.getchannel("A").resize((tw, th), Image.BOX).point(lambda v: 255 if v > 110 else 0), rel=rel)
    small.putalpha(a)
    if colors: small = simplify(small, colors)
    small = snap(small)
    if rim: small = inner_rim(small)
    out = Image.new("RGBA", (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0)); out.alpha_composite(small, (pad, pad))
    out = outline(out) if do_outline else out
    return contact_shadow(out, shadow_rows, 110 if shadow_rows > 2 else 90) if ground else out


if __name__ == "__main__":
    a = sys.argv[1:]
    h = int(a[a.index("--h") + 1]) if "--h" in a else None
    out = pixelize(a[0], int(a[2]), h, "--no-outline" not in a, ground="--keep-ground" not in a)
    os.makedirs(os.path.dirname(a[1]) or ".", exist_ok=True)
    out.save(a[1]); print(a[1], out.size)
