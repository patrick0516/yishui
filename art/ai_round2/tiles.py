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


# FLUX sometimes painted the texture as one framed tile (darker border, corner bushes, vignette): use only the inside
CROP = {"floor_wood": (0.12, 0.12, 0.88, 0.88), "wall_inner": (0.2, 0.2, 0.8, 0.8), "dock_stone": (0.14, 0.14, 0.86, 0.86), "grass": (0.22, 0.22, 0.78, 0.78), "path": (0.32, 0.08, 0.68, 0.92),
        "sand": (0.26, 0.26, 0.74, 0.74), "water_shallow": (0.24, 0.24, 0.76, 0.76)}


def load_texture(name, seed=None, scale=4):
    """FLUX 1024 texture -> 256 px working texture (4 src px per game px), lightly sharpened.
    Prefers the edge-to-edge retry raw/t2_<name>_s*.png when it exists (no crop needed)."""
    import glob
    if name == "deck": name = "floor_wood"
    retry = sorted(glob.glob(os.path.join(D, "raw", f"t2_{name}_s*.png"))) if name in USE_T2 else []
    files = retry or sorted(glob.glob(os.path.join(D, "raw", f"t_{name}_s*.png")))
    f = [x for x in files if seed and str(seed) in x] or files
    im = Image.open(f[0]).convert("RGB")
    load_texture.used = os.path.basename(f[0])
    if not retry and name in CROP:
        c = CROP[name]; im = im.crop(tuple(round(v * im.width) for v in c))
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


def stretch(tex, k=2.2):
    """amplify local detail: the 4:1 downscale averages FLUX's fine detail away, so push every pixel away from a
    blurred copy (unsharp at tile scale) and widen the overall range a little"""
    blur = tex.filter(ImageFilter.GaussianBlur(6))
    a = tex.load(); b = blur.load(); out = tex.copy(); o = out.load()
    for y in range(tex.height):
        for x in range(tex.width):
            o[x, y] = tuple(max(0, min(255, round(bv + (av - bv) * k))) for av, bv in zip(a[x, y], b[x, y]))
    return out


def ramp_palette(tex, extra=3):
    """6-step ramp around the ground's median colour (darker = cooler, lighter = warmer) + a few accent tones from
    the texture itself; a flat FLUX texture still gets enough steps for mottling and details"""
    q = tex.quantize(colors=1, method=Image.Quantize.MEDIANCUT).getpalette()[:3]
    m = tuple(q)
    def mix(c, t, k): return tuple(round(a + (b - a) * k) for a, b in zip(c, t))
    tones = [mix(m, (34, 44, 66), k) for k in (0.42, 0.28, 0.14)] + [m] + [mix(m, (255, 248, 226), k) for k in (0.16, 0.32)]
    acc = [t for t in terrain_palette(tex, 8) if min(sum((a - b) ** 2 for a, b in zip(t, r)) for r in tones) > 500]
    return tones + acc[:extra]


def mottle(tex, amp=16, seed=0):
    """two octaves of smooth value noise added to the texture (light/dark patches a few pixels wide)"""
    rng = random.Random(seed); w, h = tex.size
    def octave(cell):
        g = Image.new("L", (w // cell + 2, h // cell + 2))
        g.putdata([rng.randrange(256) for _ in range(g.width * g.height)])
        return g.resize((g.width * cell, g.height * cell), Image.BICUBIC).crop((0, 0, w, h))
    n1, n2 = octave(8).load(), octave(3).load()
    out = tex.copy(); o = out.load(); a = tex.load()
    for y in range(h):
        for x in range(w):
            d = ((n1[x, y] - 128) * 0.65 + (n2[x, y] - 128) * 0.35) / 128 * amp
            o[x, y] = tuple(max(0, min(255, round(v + d))) for v in a[x, y])
    return out


def normalize_cells(cells):
    """same average brightness for every variant, so a field never shows darker blocks"""
    import statistics
    def mean(c): return statistics.fmean(_lum(p) for p in c.getdata())
    target = statistics.fmean(mean(c) for c in cells); out = []
    for c in cells:
        d = target - mean(c)
        out.append(c.point(lambda v: max(0, min(255, round(v + d)))))
    return out


def slabs(tex, tones, rng, n=4, courses=False):
    """dock / paving stone: a real slab layout (two courses per cell, staggered joints) filled with FLUX stone texture"""
    ts = sorted(tones, key=_lum); dark, mid_dk, light = ts[0], ts[1], ts[-1]
    cells = []
    for i in range(n):
        x0, y0 = rng.randrange(0, tex.width - T), rng.randrange(0, tex.height - T)
        surf = tex.crop((x0, y0, x0 + T, y0 + T)).filter(ImageFilter.GaussianBlur(2.5))   # drop FLUX's own joints
        surf = normalize_cells([surf, tex.resize((T, T), Image.BOX)])[0]           # same brightness in every variant
        if courses:   # FLUX's rammed-earth image has patches bigger than a tile: use its colour, noise for the grain
            surf = Image.new("RGB", (T, T), ts[3])
        surf = mottle(surf, 26 if courses else 12, rng.randrange(1 << 30))
        c = quant(surf.convert("RGB"), ts[2:5]); px = c.load()              # surface: three middle tones only
        joints = ({0: (0, 16), 16: (8, 24)} if i % 2 == 0 else {0: (4, 20), 16: (12, 28)}) if not courses else {0: (), 16: ()}
        for row, xs in joints.items():
            for x in range(T):
                px[x, row] = dark + (255,); px[x, (row + 1) % T] = light + (255,)
            for jx in xs:
                for y in range(row + 1, row + 16):
                    px[jx, y] = dark + (255,); px[(jx + 1) % T, y] = light + (255,)
        for _ in range(rng.randint(0, 2)):          # a chip or crack
            x, y = rng.randrange(T), rng.randrange(T)
            for k in range(rng.randint(2, 4)): px[(x + k) % T, y % T] = mid_dk + (255,); y += rng.choice((0, 1))
        cells.append(c)
    return cells


def planks(tex, tones, rng, n=4):
    """floor boards: 4 boards of 8 px per cell, butt joints at random places, grain streaks; colour from the FLUX wood"""
    ts = sorted(tones, key=_lum); cells = []
    for i in range(n):
        c = Image.new("RGBA", (T, T)); px = c.load()
        for b in range(4):
            base = rng.choice((3, 3, 2, 4))
            for y in range(8):
                for x in range(T):
                    px[x, b * 8 + y] = ts[base] + (255,)
            for _ in range(rng.randint(2, 4)):              # grain streak
                x0, y0, ln = rng.randrange(T), b * 8 + rng.randint(2, 6), rng.randint(6, 16)
                d = rng.choice((-1, 1))
                for k in range(ln): px[(x0 + k) % T, y0] = ts[max(0, min(len(ts) - 1, base + d))] + (255,)
            for x in range(T): px[x, b * 8] = ts[0] + (255,); px[x, b * 8 + 1] = ts[min(len(ts) - 1, base + 1)] + (255,)
            if rng.random() < 0.7:                          # butt joint
                jx = rng.randrange(T)
                for y in range(1, 8): px[jx, b * 8 + y] = ts[0] + (255,)
            if rng.random() < 0.5:                          # nail heads
                nx = rng.randrange(T); px[nx, b * 8 + 3] = ts[1] + (255,); px[nx, b * 8 + 5] = ts[1] + (255,)
        cells.append(c)
    return cells


def _lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


DETAIL = {   # (count range, kind) of hand-placed pixel details per 32x32 cell
    "grass": [((9, 14), "tuft"), ((0, 2), "flower"), ((0, 2), "dry")],
    "hill": [((6, 10), "tuft"), ((1, 3), "pebble")],
    "path": [((4, 8), "pebble"), ((1, 3), "crack"), ((0, 2), "rut")],
    "sand": [((3, 6), "pebble"), ((1, 3), "shell"), ((2, 4), "ripple")],
    "water_shallow": [((3, 6), "glint"), ((2, 4), "ripple")],
    "water_deep": [((2, 4), "glint"), ((2, 4), "ripple")],
    "rock": [((2, 4), "crack"), ((2, 5), "pebble")],
    "dock_stone": [((1, 3), "pebble")],
    "earth_wall": [((3, 6), "straw"), ((1, 2), "crack")],
    "wall_inner": [((0, 2), "crack"), ((1, 3), "pebble")],
}


def add_detail(cell, name, tones, rng):
    """pixel-level texture so a field of tiles never reads as a flat fill; drawn with wrap-around so seams stay clean"""
    if name not in DETAIL: return cell
    ts = sorted(tones, key=_lum)
    im = cell.copy(); px = im.load()
    def shade(c, d):                        # d steps darker (<0) / lighter (>0) within this ground's tones
        i = min(range(len(ts)), key=lambda j: sum((a - b) ** 2 for a, b in zip(ts[j], c[:3])))
        return ts[max(0, min(len(ts) - 1, i + d))] + (255,)
    def put(x, y, d, base=None):
        x %= T; y %= T; c = px[x, y] if base is None else base; px[x, y] = shade(c, d)
    for (lo, hi), kind in DETAIL[name]:
        for _ in range(rng.randint(lo, hi)):
            x, y = rng.randrange(T), rng.randrange(T)
            if kind == "tuft":              # little V of blades: dark roots, a light tip
                put(x, y, -2); put(x - 1, y - 1, -1); put(x + 1, y - 1, -1); put(x, y - 2, +1)
                if rng.random() < .5: put(x + 2, y - 2, +1)
            elif kind == "flower":
                c = rng.choice([(236, 232, 214), (232, 200, 96), (214, 150, 150)])
                px[x % T, y % T] = c + (255,); put(x, y + 1, -2)
            elif kind == "dry":
                for dx in range(rng.randint(2, 4)): put(x + dx, y, +2); put(x + dx, y + 1, +1)
            elif kind == "pebble":
                put(x, y, +2); put(x + 1, y, +1); put(x, y + 1, -2); put(x + 1, y + 1, -2)
            elif kind == "shell":
                px[x % T, y % T] = (238, 228, 214, 255); px[(x + 1) % T, y % T] = (214, 196, 182, 255); put(x, y + 1, -2)
            elif kind == "crack":
                for i in range(rng.randint(3, 6)):
                    put(x, y, -3); x += 1; y += rng.choice((-1, 0, 0, 1))
            elif kind == "rut":
                for i in range(rng.randint(6, 12)): put(x + i, y, -1)
            elif kind == "ripple":
                n = rng.randint(3, 6)
                for i in range(n): put(x + i, y, -1); put(x + i, y - 1, +1 if 0 < i < n - 1 else 0)
            elif kind == "glint":
                put(x, y, +3); put(x + 1, y, +2); put(x - 1, y, +1)
            elif kind == "straw":
                for i in range(3): put(x + i, y + (i == 2), +2)
    return im


def quant(img, tones):
    img = img.convert("RGBA")
    return snap(img, tones)


def corner_mask(bits, rng, rough=1.25, r=11):
    """alpha mask of a 32x32 cell: this ground covers the corners in bits (TL1 TR2 BL4 BR8), rounded convex corners,
    irregular rim; cell aligned on the 4-tile meeting point, so each corner is a 16x16 quadrant"""
    S = 4; big = Image.new("L", (T * S, T * S), 0); d = ImageDraw.Draw(big)
    q = [(0, 0, 1), (1, 0, 2), (0, 1, 4), (1, 1, 8)]
    for qx, qy, b in q:
        if bits & b:
            d.rectangle([qx * 16 * S, qy * 16 * S, (qx + 1) * 16 * S - 1, (qy + 1) * 16 * S - 1], fill=255)
    # round the shape: blur + threshold = rounded convex corners and filled concave joins
    big = big.filter(ImageFilter.GaussianBlur(r * S / 3))
    # irregular rim: two octaves of value noise (wobble a few px + small bumps), faded to zero at the cell border so
    # neighbouring edge cells always meet at the same point and the rim never steps at a grid line
    import numpy as np
    def octave(n, amp):
        g = Image.new("L", (n, n)); g.putdata([rng.randrange(0, 255) for _ in range(n * n)])
        return (np.asarray(g.resize((T * S, T * S), Image.BICUBIC), dtype=float) - 128) * amp
    noise = octave(5, rough) + octave(12, rough * 0.45)
    u = np.linspace(0, 1, T * S); w1 = np.sin(np.pi * u) ** 0.6
    noise *= w1[None, :] * w1[:, None]
    big = Image.fromarray(np.clip(np.asarray(big, dtype=float) + noise, 0, 255).astype(np.uint8), "L")
    if bits == 15: return Image.new("L", (T, T), 255)
    if bits == 0: return Image.new("L", (T, T), 0)
    m = big.resize((T, T), Image.BOX).point(lambda v: 255 if v > 128 else 0)
    from pixelize import drop_specks                       # no lone specks of either ground
    m = drop_specks(m, 8)
    return ImageChops.invert(drop_specks(ImageChops.invert(m), 8))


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


# FLUX's centre crops of sand / shallow water are almost white: move the median to a readable game colour first
TARGET = {"deck": (150, 118, 84), "floor_wood": (124, 88, 62), "wall_inner": (226, 212, 184), "sand": (222, 200, 156), "water_shallow": (122, 178, 178)}
USE_T2 = set()   # the t2_ retries (grass, path) came out photographic and too coarse; kept the t_ originals
STRETCH = {"path": 1.6, "hill": 1.25, "rock": 0.9, "earth_wall": 1.4, "floor_wood": 1.3, "wall_inner": 1.6}
MOTTLE = {"wall_inner": 10, "rock": 8, "grass": 18, "sand": 18, "water_shallow": 16, "water_deep": 12, "path": 14}
SOFTEN = {"rock": 0.8, "hill": 0.6}
SCALE = {"rock": 8, "hill": 7}   # FLUX's rocks are big: shrink more so a stone fits inside a tile
SLABS = {"dock_stone", "earth_wall"}
COURSES = {"earth_wall"}   # rammed earth: horizontal layers, no vertical joints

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
    "deck": (7501, False, None),          # boat deck boards: floor_wood's FLUX wood, lighter weathered colour
}


def build(name):
    seed, edges, foam = SPEC[name]
    rng = random.Random(sum(map(ord, name)))
    tex0 = load_texture(name, seed, SCALE.get(name, 4))
    if name in SOFTEN: tex0 = tex0.filter(ImageFilter.GaussianBlur(SOFTEN[name]))   # FLUX detail too big for 32 px
    if name in TARGET:
        m = tex0.quantize(colors=1, method=Image.Quantize.MEDIANCUT).getpalette()[:3]
        tex0 = Image.merge("RGB", [ch.point(lambda v, d=t - mm: max(0, min(255, v + d))) for ch, t, mm in zip(tex0.split(), TARGET[name], m)])
    load_texture_cached = tex0
    tex = mottle(stretch(load_texture_cached, STRETCH.get(name, 2.2)), MOTTLE.get(name, 14), rng.randrange(1 << 30))
    tones = ramp_palette(tex)
    if name in ("floor_wood", "deck"):
        cells = planks(tex, tones, rng)
    elif name in SLABS:
        cells = slabs(tex, tones, rng, courses=name in COURSES)
    else:
        cells = normalize_cells(variants(tex, 4, rng))
        cells = [quant(c, tones) for c in cells]
    cells = [add_detail(c, name, tones, rng) for c in cells]
    os.makedirs(OUT, exist_ok=True)
    sheet = Image.new("RGBA", (T * len(cells), T), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        sheet.alpha_composite(c, (i * T, 0))
    sheet.save(os.path.join(OUT, f"{name}.png"))
    meta = {"tile": T, "variants": len(cells),
            "_source": f"FLUX.1 dev texture raw/{load_texture.used} -> tiles.py (crop, wrap-blend seams, {len(tones)} tones snapped to the shared palette)"}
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
