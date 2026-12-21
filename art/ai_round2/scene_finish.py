# -*- coding: utf-8 -*-
"""Pick + pixelize FLUX renders into game assets (out/scene/...), and write roof/wall split layers for buildings.

Game paths (PR #23): sprites/buildings/<building id>.png  width = cells x 32, bottom aligned
                     sprites/props/<object id>.png        original size, bottom centred
Art-list paths:      buildings/<name>_roof.png / _wall.png and the set pieces (lamp poles, boats, ...)
"""
import os, sys, json
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from pixelize import pixelize, white_key, strip_ground

OUT = os.path.join(D, "out", "scene")

# building id -> (raw file, game width, art-list name, eave fraction (roof = rows above it))
BUILDINGS = {
    "zheng": ("b2_zheng_s7111", 256, "zheng_house", 0.40),
    "shop": ("b2_shop_s7111", 224, "shop", 0.40),
    "shrine": ("b2_shrine_s7111", 224, "shrine", 0.40),
    "chen": ("b2_chen_s7111", 192, "chen_hut", 0.40),
    "net_shed": ("b2_net_shed_s7111", 288, "net_shed", 0.40),
    "zhou": ("b2_zhou_s7111", 224, "zhou_house", 0.40),
    "wang": ("b2_wang_s7111", 160, "wang_hut", 0.45),
}

# map object id -> (raw file, target width)   (sizes: one map cell is 32 px)
PROPS = {}
PICK = {}   # filled from picks.json (chosen seed per raw job)


def load_picks():
    p = os.path.join(D, "picks.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def save(im, rel):
    path = os.path.join(OUT, rel); os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path); return path


BASE_K = {"shrine": 1.45}
STRETCH = {"shop": 2.2, "chen": 2.0, "net_shed": 2.2, "zhou": 1.4}   # per house, so every doorway ends up >= 1.3x a person
COLORS = int(os.environ.get("BCOLORS", "0"))
WALL_STRETCH = 1.6   # the game fits a house to its footprint width; characters are 96 px tall, so the walls are drawn
                     # 1.6x taller than FLUX made them to give a door at least 1.3x a person's height


def find_eave(im):
    """row (in a cropped cut-out) where the roof's overhang ends: last row from the top that is clearly wider than the walls"""
    a = im.getchannel("A").point(lambda v: 255 if v > 100 else 0); w, h = im.size; px = a.load()
    def width(y):
        xs = [x for x in range(0, w, 2) if px[x, y]]
        return (xs[-1] - xs[0]) if xs else 0
    walls = sorted(width(y) for y in range(int(h * 0.62), int(h * 0.86)))
    wall_w = walls[len(walls) // 2] if walls else w
    eave = int(h * 0.4)
    for y in range(int(h * 0.15), int(h * 0.75)):
        if width(y) > wall_w * 1.08: eave = y
    return eave


def cut_base(im, k=1.1):
    """remove the paving / grass patch FLUX puts under the house: from 55% down, the first row clearly wider than the
    walls is where the ground starts; everything from there down goes"""
    a = im.getchannel("A").point(lambda v: 255 if v > 100 else 0); w, h = im.size; px = a.load()
    def width(y):
        xs = [x for x in range(0, w, 2) if px[x, y]]
        return (xs[-1] - xs[0]) if xs else 0
    walls = sorted(width(y) for y in range(int(h * 0.5), int(h * 0.7)))
    wall_w = walls[len(walls) // 2] if walls else w
    for y in range(int(h * 0.55), h):
        if width(y) > wall_w * k:
            im = im.copy(); im.paste((0, 0, 0, 0), (0, y, w, h)); break
    return im


def stretched(path, k=WALL_STRETCH, base_k=1.1):
    im = white_key(Image.open(path))
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    im = cut_base(im, base_k)
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    e = find_eave(im)
    roof = im.crop((0, 0, im.width, e)); wall = im.crop((0, e, im.width, im.height))
    wall = wall.resize((im.width, round(wall.height * k)), Image.LANCZOS)
    out = Image.new("RGBA", (im.width, roof.height + wall.height), (0, 0, 0, 0))
    out.alpha_composite(wall, (0, roof.height)); out.alpha_composite(roof, (0, 0))
    return out, roof.height / out.height


def building(bid):
    raw, w, art, eave = BUILDINGS[bid]
    picks = load_picks()
    job = raw.rsplit("_s", 1)[0]
    if job in picks: raw = job + "_s" + str(picks[job])
    if bid in picks.get("_eave", {}): eave = picks["_eave"][bid]
    src, eave_auto = stretched(os.path.join(D, "raw", raw + ".png"), STRETCH.get(bid, WALL_STRETCH), BASE_K.get(bid, 1.1))
    if bid not in picks.get("_eave", {}): eave = eave_auto
    im = pixelize(src, w, rel=0.03, colors=COLORS, shadow_rows=4, rim=True, strip=False)
    for box in picks.get("_erase", {}).get(bid, []):          # manual clean-up of leftover cast shadow
        im.paste((0, 0, 0, 0), tuple(box))
    bb = im.getchannel("A").getbbox()                          # the game bottom-aligns: no empty rows under the base
    if bb: im = im.crop((0, 0, im.width, bb[3]))
    save(im, f"sprites/buildings/{bid}.png")
    # roof / wall split for the "roof turns see-through when the hero walks behind" effect
    cut = round(im.height * eave)
    roof = im.copy(); roof.paste((0, 0, 0, 0), (0, cut, im.width, im.height))
    wall = im.copy(); wall.paste((0, 0, 0, 0), (0, 0, im.width, cut))
    save(roof, f"buildings/{art}_roof.png"); save(wall, f"buildings/{art}_wall.png")
    return im


def prop(job, rel, width, seed=None):
    picks = load_picks()
    seed = seed or picks.get(job)
    import glob
    files = sorted(glob.glob(os.path.join(D, "raw", f"{job}_s*.png")))
    f = [x for x in files if seed and f"_s{seed}" in x] or files
    if not f: print("missing", job); return None
    if width < 0:                       # negative = fit this height (tall thin things: lamp poles, hanging fish)
        cut = strip_ground(white_key(Image.open(f[0])))
        bb = cut.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
        width = max(8, round(-width * (bb[2] - bb[0]) / (bb[3] - bb[1])) + 2)
    im = pixelize(f[0], width, rim=True)
    return save(im, rel)


# game object id -> (raw job, width, seed override or None)
PROPMAP = {
    "well": ("p_well", 44), "shop_stall": ("p_shop_stall", 56), "net_rack_1": ("p2_net_rack", 64, 7211), "net_rack_2": ("p2_net_rack", 60, 7211),
    "net_rack_3": ("p2_net_rack", 64, 7211), "fish_rack_zheng": ("p_fish_rack", 64), "oar_zheng": ("p_oar", 24), "clam_basket": ("p_clam_basket", 30),
    "mending_rack": ("p_mending_rack", 48), "buoys": ("p_buoys", 40), "mooring_stone": ("p_mooring_stone", 30),
    "leaky_sampan": ("p_sampan_leaky", 96), "leaky_sampan_fixed": ("p_sampan_fixed", 96), "lamp_post": ("g_lamp_pole_lit", -150),
    "laundry_zhou": ("p_laundry", 64), "shrine_lamp": ("p_shrine_lamp", 30), "peddler_load": ("p_peddler_load", 64),
    "tree": ("p_tree", 64), "kitten_nest": ("p_kitten_nest", 32), "shuttlecock": ("p_shuttlecock", 16), "rusty_trident": ("p_rusty_trident", 28),
    "drift_bottle": ("p_drift_bottle", 20), "knot_post": ("p_knot_post", 24),
    "bed_zheng": ("p_bed_zheng", 64), "shrine_zheng": ("p_shrine_zheng", 32), "stove_zheng": ("p_stove_zheng", 64), "water_jar": ("p_water_jar", 30),
    "low_table": ("p_low_table", 64), "half_net": ("p_half_net", 32), "clothes_chest": ("p_clothes_chest", 32), "fish_knife": ("p_fish_knife", 24),
    "chen_bed": ("p_chen_bed", 64), "chen_candlestick": ("p_chen_candlestick", 24), "chen_crutches": ("p_chen_crutches", 30), "chen_wine": ("p_chen_wine", 28),
    "salt_crates": ("p_salt_crates", 96), "salt_basket": ("p_salt_basket", 30), "broken_boat": ("p_broken_boat", 64),
    "rain_barrel": ("p_rain_barrel", 30), "dead_fire": ("p_dead_fire", 32), "fish_flip_fresh": ("p_fish_flip_fresh", -60), "fish_flip_dried": ("p_fish_flip_dried", -60),
}
# battle-board obstacles (battle_board_painter.gd still draws them in code; a hook could read these)
PROPMAP.update({"battle_net_rack": ("p2_net_rack", 32, 7211), "battle_basket_pile": ("p2_basket_pile", 32),
                "battle_tether_post": ("p2_tether_post", 22), "battle_fallen_post": ("p2_fallen_post", 32),
                "battle_lamp_post": ("g_lamp_pole_lit", -96)})
# art-list set pieces -> buildings/<name>.png
SETMAP = {
    "lamp_pole_empty": ("g_lamp_pole_empty", -150), "lamp_pole_lit": ("g_lamp_pole_lit", -150), "lamp_pole_fallen": ("g_lamp_pole_fallen", 192),
    "tide_lantern_lit": ("g_tide_lantern_lit", -40), "tide_lantern_off": ("g_tide_lantern_off", -40), "banyan": ("g_banyan", 128),
    "fishing_boat_a": ("g_fishing_boat_a", 160), "fishing_boat_b": ("g_fishing_boat_b", 160), "village_gate": ("g_village_gate", 128),
    "tide_rock": ("g_tide_rock", 160), "pirate_boat_a": ("g_pirate_boat_a", 128), "pirate_boat_b": ("g_pirate_boat_b", 128),
    "smuggler_junk": ("g_smuggler_junk", 192), "islet": ("g_islet", 96), "fallen_tree": ("g_fallen_tree", 96),
    "well": ("p_well", 64), "net_rack_a": ("p2_net_rack", 96, 7211), "net_rack_b": ("p2_net_rack", 80, 7211),
    "fish_rack_full": ("p_fish_rack", 64), "fish_rack_empty": ("p_fish_rack_empty", 64),
    "sampan_leaky": ("p_sampan_leaky", 96), "sampan_fixed": ("p_sampan_fixed", 96),
    "fence_1": ("g_fence", -60, 7301), "fence_2": ("g2_fence", -60, 7302), "fence_3": ("g2_fence", -60, 7303),
    "fence_4": ("g2_fence_gap", -60, 7304),
}
# review retries: whole sail, wooden plaque instead of white cloth, rack with nothing on it
SETMAP.update({"pirate_boat_b": ("g2_pirate_boat_b", 128), "village_gate": ("g2_village_gate", 128),
               "fish_rack_empty": ("p3_fish_rack_empty", 64)})


NETS = {"battle_net_rack", "net_rack_1", "net_rack_2", "net_rack_3", "net_rack_a", "net_rack_b"}


def meshify(path):
    """FLUX paints the hanging net as cloth: turn the pale cloth area into a see-through diamond mesh (brown-green twine,
    holes transparent), keep the poles; the lowest mesh row gets a few cork floats"""
    im = Image.open(path).convert("RGBA"); px = im.load(); w, h = im.size
    twine, twine_dk, cork = (112, 104, 70), (74, 70, 48), (196, 150, 92)
    cloth = [[False] * h for _ in range(w)]
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            lum = 0.3 * r + 0.59 * g + 0.11 * b
            if a and lum > 105 and max(r, g, b) - min(r, g, b) < 70: cloth[x][y] = True
    low = {}
    for x in range(w):
        for y in range(h):
            if cloth[x][y]:
                if (x + y) % 6 == 0 or (x - y) % 6 == 0:
                    px[x, y] = (twine if (x + y) % 12 else twine_dk) + (255,)
                else:
                    px[x, y] = (0, 0, 0, 0)
                low[x] = y
    for x in sorted(low)[2::7]:
        y = low[x]
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            if 0 <= x + dx < w and 0 <= y + dy < h: px[x + dx, y + dy] = cork + (255,)
        if y + 2 < h: px[x, y + 2] = twine_dk + (255,); px[min(w - 1, x + 1), y + 2] = twine_dk + (255,)
    im.save(path)


CANVAS = {"fish_flip_fresh": (32, 64), "fish_flip_dried": (32, 64),   # art list asks for an exact frame size
          "fence_1": (32, 64), "fence_2": (32, 64), "fence_3": (32, 64), "fence_4": (32, 64)}


HOLES = {"fence_1", "fence_2", "fence_3", "fence_4", "fish_rack_empty"}   # open frames: white key cannot reach the enclosed background


def unhole(path):
    """near-white, unsaturated pixels inside closed frames are leftover background: make them transparent, then drop specks"""
    import numpy as np
    from scipy import ndimage as nd
    a = np.array(Image.open(path).convert("RGBA")).astype(int)
    rgb = a[..., :3]; lum = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
    a[..., 3][(lum > 200) & (sat < 30)] = 0
    lab, n = nd.label(a[..., 3] > 0)
    if n:
        sizes = nd.sum(a[..., 3] > 0, lab, range(1, n + 1))
        for i, sz in enumerate(sizes, 1):
            if sz < 6: a[..., 3][lab == i] = 0
    Image.fromarray(a.astype("uint8")).save(path)


def on_canvas(path, W, H, bottom=False):
    im = Image.open(path).convert("RGBA")
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    c.alpha_composite(im, ((W - im.width) // 2, H - im.height if bottom else (H - im.height) // 2)); c.save(path)


def all_props():
    done = []
    for oid, v in PROPMAP.items():
        path = prop(v[0], f"sprites/props/{oid}.png", v[1], v[2] if len(v) > 2 else None)
        if path and oid in CANVAS:
            im = Image.open(path).convert("RGBA"); W, H = CANVAS[oid]
            c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.alpha_composite(im, ((W - im.width) // 2, (H - im.height) // 2)); c.save(path)
        if path and oid in NETS: meshify(path)
        if path: done.append(oid)
    for name, v in SETMAP.items():
        path = prop(v[0], f"buildings/{name}.png", v[1], v[2] if len(v) > 2 else None)
        if path and name in CANVAS:
            W, H = CANVAS[name]
            if Image.open(path).width > W:          # fitting the height came out too wide: fit the width instead
                path = prop(v[0], f"buildings/{name}.png", W, v[2] if len(v) > 2 else None)
            on_canvas(path, W, H, bottom=True)
        if path and name in HOLES: unhole(path)
        if path and name in NETS: meshify(path)
        if path: done.append(name)
    return done


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["props"]:
        print(all_props())
    else:
        for b in (args or BUILDINGS):
            if b in BUILDINGS:
                building(b); print("ok", b)
