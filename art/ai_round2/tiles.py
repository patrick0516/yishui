# -*- coding: utf-8 -*-
"""Ground tiles from FLUX seamless textures (raw/t_<name>_s*.png):
- tiles/<name>.png : 4 (or more) seamless 32x32 variant cells in a row (128 wide); water gets 4 ripple frames per variant
  as extra rows (row = frame).
- tiles/<name>_edges.png : 4x4 bitmask set (128x128): cell i = this ground covering corners (TL 1, TR 2, BL 4, BR 8),
  cells aligned on the point where four tiles meet; irregular rounded rim, transparent elsewhere.
Code-assisted: the texture comes from FLUX; seams, variants, the rim shading and the corner masks are computed here.
"""
import os, sys, json, math, random
from PIL import Image, ImageFilter, ImageChops, ImageDraw

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from pixelize import snap, PAL, nearest
from actors import P

OUT = os.path.join(D, "out", "tiles")
T = 32


def load_texture(name, seed=None, scale=4):
    """FLUX 1024 texture -> 256 px working texture (4 src px per game px), lightly sharpened"""
    import glob
    files = sorted(glob.glob(os.path.join(D, "raw", f"t_{name}_s*.png")))
    f = [x for x in files if seed and str(seed) in x] or files
    im = Image.open(f[0]).convert("RGB")
    im = im.filter(ImageFilter.UnsharpMask(2, 60, 2)).resize((im.width // scale, im.height // scale), Image.BOX)
    return im


def make_seamless(tile, blend=8):
    """wrap-blend: cross-fade each edge with the opposite side so the tile repeats without seams"""
    w, h = tile.size
    src = tile.load()
    out = tile.copy(); o = out.load()
    for y in range(h):
        for x in range(w):
            c = src[x, y]
            # horizontal
            if x < blend:
                t = 0.5 - 0.5 * x / blend
                c = tuple(round(a * (1 - t) + b * t) for a, b in zip(c, src[w - blend + x, y]))
            elif x >= w - blend:
                t = 0.5 - 0.5 * (w - 1 - x) / blend
                c = tuple(round(a * (1 - t) + b * t) for a, b in zip(c, src[x - (w - blend), y]))
            o[x, y] = c
    src = out.copy().load()
    for y in range(h):
        for x in range(w):
            c = src[x, y]
            if y < blend:
                t = 0.5 - 0.5 * y / blend
                c = tuple(round(a * (1 - t) + b * t) for a, b in zip(c, src[x, h - blend + y]))
            elif y >= h - blend:
                t = 0.5 - 0.5 * (h - 1 - y) / blend
                c = tuple(round(a * (1 - t) + b * t) for a, b in zip(c, src[x, y - (h - blend)]))
            o[x, y] = c
    return out


def terrain_palette(tex, n=10):
    """a few tones for this ground: adaptive quantize of the texture, then snap each tone to the shared palette
    where close, else keep it (ground needs its own greens/sands)"""
    q = tex.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: n * 3]
    tones = [tuple(pal[i:i + 3]) for i in range(0, len(pal), 3)]
    out = []
    for t in tones:
        s = nearest(t)
        d = sum((a - b) ** 2 for a, b in zip(s, t))
        out.append(s if d < 300 else t)
    return sorted(set(out))


def variants(tex, n=4, rng=None):
    rng = rng or random.Random(1)
    w, h = tex.size; cells = []
    for i in range(n):
        x = rng.randrange(0, w - T); y = rng.randrange(0, h - T)
        cells.append(make_seamless(tex.crop((x, y, x + T, y + T)), blend=6))
    return cells


def quant(img, tones):
    img = img.convert("RGBA")
    return snap(img, tones)


def corner_mask(bits, rng, rough=3.0, r=11):
    """alpha mask of a 32x32 cell: this ground covers the corners in bits (TL1 TR2 BL4 BR8), rounded convex corners,
    irregular rim; cell aligned on the 4-tile meeting point, so each corner is a 16x16 quadrant"""
    S = 4; big = Image.new("L", (T * S, T * S), 0); d = ImageDraw.Draw(big)
    q = [(0, 0, 1), (1, 0, 2), (0, 1, 4), (1, 1, 8)]
    for qx, qy, b in q:
        if bits & b:
            d.rectangle([qx * 16 * S, qy * 16 * S, (qx + 1) * 16 * S - 1, (qy + 1) * 16 * S - 1], fill=255)
    # round the shape: blur + threshold = rounded convex corners and filled concave joins
    big = big.filter(ImageFilter.GaussianBlur(r * S / 3))
    # irregular rim from value noise
    noise = Image.new("L", (8, 8)); noise.putdata([rng.randrange(0, 255) for _ in range(64)])
    noise = noise.resize((T * S, T * S), Image.BICUBIC)
    big = Image.merge("L", [ImageChops.add(ImageChops.multiply(big, Image.new("L", big.size, 255)),
                                         noise.point(lambda v: int((v - 128) * rough / 10)), 1, 0)])
    if bits == 15: return Image.new("L", (T, T), 255)
    if bits == 0: return Image.new("L", (T, T), 0)
    m = big.resize((T, T), Image.BOX).point(lambda v: 255 if v > 128 else 0)
    return m


def edges_sheet(tile, tones, rim_dark=True, foam=None, seed=3):
    rng = random.Random(seed)
    sheet = Image.new("RGBA", (T * 4, T * 4), (0, 0, 0, 0))
    for i in range(16):
        m = corner_mask(i, rng)
        cell = tile.copy().convert("RGBA"); cell.putalpha(m)
        # rim: 1 px darker (or foam) inside the edge
        inner = m.filter(ImageFilter.MinFilter(3))
        rim = ImageChops.subtract(m, inner)
        px = cell.load(); rp = rim.load()
        for y in range(T):
            for x in range(T):
                if rp[x, y]:
                    r, g, b, a = px[x, y]
                    c = foam if foam else tuple(int(v * 0.72) for v in (r, g, b))
                    px[x, y] = tuple(c) + (255,)
        sheet.alpha_composite(cell, ((i % 4) * T, (i // 4) * T))
    return sheet


def ripple_frames(tile, n=4, amp=1):
    """water: 4 frames by shifting the seamless tile (wrap) plus a lighter ripple line that moves"""
    frames = []
    for f in range(n):
        off = ImageChops.offset(tile, f * 2, f)
        frames.append(off)
    return frames


SPEC = {
    # name: (seed, edges?, foam colour for the rim or None)
    "grass": (7501, True, None),
    "path": (7501, True, None),
    "sand": (7501, True, None),
    "water_shallow": (7501, True, (214, 226, 224)),
    "water_deep": (7501, False, None),
    "dock_stone": (7501, False, None),
    "rock": (7501, False, None),
    "hill": (7501, True, None),
    "earth_wall": (7501, False, None),
    "floor_wood": (7501, False, None),
    "wall_inner": (7501, False, None),
}


def build(name):
    seed, edges, foam = SPEC[name]
    tex = load_texture(name, seed)
    tones = terrain_palette(tex, 10)
    cells = variants(tex, 4, random.Random(hash(name) & 0xffff))
    cells = [quant(c, tones) for c in cells]
    os.makedirs(OUT, exist_ok=True)
    sheet = Image.new("RGBA", (T * len(cells), T), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        sheet.alpha_composite(c, (i * T, 0))
    sheet.save(os.path.join(OUT, f"{name}.png"))
    meta = {"tile": T, "variants": len(cells),
            "_source": f"FLUX.1 dev texture raw/t_{name}_s{seed}.png -> tiles.py (crop, wrap-blend seams, {len(tones)} tones snapped to the shared palette)"}
    if name.startswith("water"):      # ripple animation in a separate sheet: rows = frames, columns = the same variants
        fs = Image.new("RGBA", (T * len(cells), T * 4), (0, 0, 0, 0))
        for i, c in enumerate(cells):
            for f, fr in enumerate(ripple_frames(c)):
                fs.alpha_composite(fr, (i * T, f * T))
        fs.save(os.path.join(OUT, f"{name}_frames.png"))
        meta["frames_sheet"] = f"{name}_frames.png: 4 rows = 4 ripple frames (wrap-shifted, still seamless), columns = variants; not wired in the game yet"
    json.dump(meta, open(os.path.join(OUT, f"{name}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if edges:
        es = edges_sheet(cells[0].convert("RGB"), tones, foam=foam)
        es.save(os.path.join(OUT, f"{name}_edges.png"))
    return sheet


if __name__ == "__main__":
    for n in (sys.argv[1:] or list(SPEC)):
        build(n); print("ok", n)
