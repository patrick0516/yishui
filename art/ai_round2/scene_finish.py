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
from pixelize import pixelize

OUT = os.path.join(D, "out", "scene")

# building id -> (raw file, game width, art-list name, eave fraction (roof = rows above it))
BUILDINGS = {
    "zheng": ("b_zheng_s7101", 256, "zheng_house", 0.40),
    "shop": ("b_shop_s7103", 224, "shop", 0.40),
    "shrine": ("b_shrine_s7102", 224, "shrine", 0.40),
    "chen": ("b_chen_s7101", 192, "chen_hut", 0.40),
    "net_shed": ("b_net_shed_s7101", 288, "net_shed", 0.40),
    "zhou": ("b_zhou_s7101", 224, "zhou_house", 0.40),
    "wang": ("b_wang_s7101", 160, "wang_hut", 0.45),
}

# map object id -> (raw file, target width)   (sizes: one map cell is 32 px)
PROPS = {}
PICK = {}   # filled from picks.json (chosen seed per raw job)


def load_picks():
    p = os.path.join(D, "picks.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def save(im, rel):
    path = os.path.join(OUT, rel); os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path); return path


def building(bid):
    raw, w, art, eave = BUILDINGS[bid]
    picks = load_picks()
    job = raw.rsplit("_s", 1)[0]
    if job in picks: raw = job + "_s" + str(picks[job])
    if bid in picks.get("_eave", {}): eave = picks["_eave"][bid]
    im = pixelize(os.path.join(D, "raw", raw + ".png"), w, rel=0.03)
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
    im = pixelize(f[0], width)
    return save(im, rel)


# game object id -> (raw job, width, seed override or None)
PROPMAP = {
    "well": ("p_well", 44), "shop_stall": ("p_shop_stall", 56), "net_rack_1": ("p_net_rack", 64), "net_rack_2": ("p_net_rack", 60, 7202),
    "net_rack_3": ("p_net_rack", 64), "fish_rack_zheng": ("p_fish_rack", 64), "oar_zheng": ("p_oar", 24), "clam_basket": ("p_clam_basket", 30),
    "mending_rack": ("p_mending_rack", 48), "buoys": ("p_buoys", 40), "mooring_stone": ("p_mooring_stone", 30),
    "leaky_sampan": ("p_sampan_leaky", 96), "leaky_sampan_fixed": ("p_sampan_fixed", 96), "lamp_post": ("g_lamp_pole_lit", 64),
    "laundry_zhou": ("p_laundry", 64), "shrine_lamp": ("p_shrine_lamp", 30), "peddler_load": ("p_peddler_load", 64),
    "tree": ("p_tree", 64), "kitten_nest": ("p_kitten_nest", 32), "shuttlecock": ("p_shuttlecock", 16), "rusty_trident": ("p_rusty_trident", 28),
    "drift_bottle": ("p_drift_bottle", 20), "knot_post": ("p_knot_post", 24),
    "bed_zheng": ("p_bed_zheng", 64), "shrine_zheng": ("p_shrine_zheng", 32), "stove_zheng": ("p_stove_zheng", 64), "water_jar": ("p_water_jar", 30),
    "low_table": ("p_low_table", 64), "half_net": ("p_half_net", 32), "clothes_chest": ("p_clothes_chest", 32), "fish_knife": ("p_fish_knife", 24),
    "chen_bed": ("p_chen_bed", 64), "chen_candlestick": ("p_chen_candlestick", 24), "chen_crutches": ("p_chen_crutches", 30), "chen_wine": ("p_chen_wine", 28),
    "salt_crates": ("p_salt_crates", 96), "salt_basket": ("p_salt_basket", 30), "broken_boat": ("p_broken_boat", 64),
    "rain_barrel": ("p_rain_barrel", 30), "dead_fire": ("p_dead_fire", 32), "fish_flip_fresh": ("p_fish_flip_fresh", 24), "fish_flip_dried": ("p_fish_flip_dried", 24),
}
# art-list set pieces -> buildings/<name>.png
SETMAP = {
    "lamp_pole_empty": ("g_lamp_pole_empty", 64), "lamp_pole_lit": ("g_lamp_pole_lit", 64), "lamp_pole_fallen": ("g_lamp_pole_fallen", 192),
    "tide_lantern_lit": ("g_tide_lantern_lit", 32), "tide_lantern_off": ("g_tide_lantern_off", 32), "banyan": ("g_banyan", 128),
    "fishing_boat_a": ("g_fishing_boat_a", 160), "fishing_boat_b": ("g_fishing_boat_b", 160), "village_gate": ("g_village_gate", 128),
    "tide_rock": ("g_tide_rock", 160), "pirate_boat_a": ("g_pirate_boat_a", 128), "pirate_boat_b": ("g_pirate_boat_b", 128),
    "smuggler_junk": ("g_smuggler_junk", 192), "islet": ("g_islet", 96), "fallen_tree": ("g_fallen_tree", 96),
    "well": ("p_well", 64), "net_rack_a": ("p_net_rack", 96), "net_rack_b": ("p_net_rack", 96, 7202),
    "fish_rack_full": ("p_fish_rack", 64), "fish_rack_empty": ("p_fish_rack_empty", 64),
    "sampan_leaky": ("p_sampan_leaky", 96), "sampan_fixed": ("p_sampan_fixed", 96),
    "fence_1": ("g_fence", 32, 7301), "fence_2": ("g_fence", 32, 7302),
}


def all_props():
    done = []
    for oid, v in PROPMAP.items():
        if prop(v[0], f"sprites/props/{oid}.png", v[1], v[2] if len(v) > 2 else None): done.append(oid)
    for name, v in SETMAP.items():
        if prop(v[0], f"buildings/{name}.png", v[1], v[2] if len(v) > 2 else None): done.append(name)
    return done


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["props"]:
        print(all_props())
    else:
        for b in (args or BUILDINGS):
            if b in BUILDINGS:
                building(b); print("ok", b)
