# -*- coding: utf-8 -*-
"""FLUX jobs for scenes: buildings, props, background layers, tiles.  Uses gen.run (same logging)."""
import sys
import gen

OBJ = ("single isolated object for a 2D pixel art RPG, Tang dynasty inspired Chinese coastal fishing village, three-quarter overhead view "
       "from the front, soft daylight from the upper left, muted low saturation colors, clean dark outline, flat colors with simple cel shading, "
       "crisp game asset, plain white background, centered, whole object visible, nothing else in the image, ")
BLD = OBJ + "the front wall faces the viewer, the roof is seen from slightly above, a thin soft contact shadow on the ground at the base, "

SEEDS = [7101, 7102, 7103]

B = {
    "b_zheng": ((1024, 896), "small three-bay fisherman house, low grey clay tile roof weighted with a few stones, pale plastered walls with dark timber posts, "
                "one plain wooden double door in the middle of the front wall, two small lattice windows, a bamboo rack of dried fish in front, an old oar leaning under the window"),
    "b_shop": ((1040, 896), "small village shop house, grey tile roof, timber front with open wooden shutters, a cloth awning stall in front with salt jars, straw sandals and coils of rope, "
               "a faded blue cloth shop flag on a pole"),
    "b_shrine": ((1024, 1024), "small grey brick ancestral shrine with an upturned roof ridge and owl-tail ridge ends, dark red lacquered wooden double door, "
                 "two small stone lanterns beside the door, a stone step"),
    "b_chen": ((1152, 960), "lonely small old fisherman hut, patched thatch and tile roof, weathered wooden plank walls, one narrow wooden door, broken fishing nets piled by the door, "
               "a bamboo cane hanging on the wall, a small dog hole at the right corner of the wall"),
    "b_net_shed": ((1152, 896), "large open-front wooden net shed, thatch and tile roof on thick wooden posts, fishing nets, cork floats and baskets hanging from the beams, "
                   "a wide dark open front"),
    "b_zhou": ((1040, 896), "ordinary fisher family house, grey tile roof, plastered walls with timber posts, wooden double door, a bamboo laundry pole with small children's clothes beside the house"),
    "b_wang": ((1024, 1024), "tiny shabby old hut, sagging thatched roof, mud and wattle walls, a small low wooden door, a seashell wind chime hanging at the door"),
}

JOBS = {k: dict(w=wh[0], h=wh[1], seeds=SEEDS, prompt=BLD + d) for k, (wh, d) in B.items()}

# props: id -> (gen size, target width px, description).  target sizes follow the map footprint (32 px a cell).
PROPS = {
    "well": ((1024, 1024), 44, "old round bluestone well with rope grooves worn into the rim, a wooden bucket on a rope beside it"),
    "shop_stall": ((1024, 1024), 56, "small wooden market stall table with a faded blue cloth awning, salt jars, straw sandals and coils of rope on it"),
    "net_rack": ((1024, 1024), 64, "bamboo drying rack covered with a brown fishing net hanging down"),
    "fish_rack": ((1152, 896), 64, "small bamboo rack with rows of salted fish hanging"),
    "fish_rack_empty": ((1152, 896), 64, "small empty bamboo rack for drying fish, a few empty hooks"),
    "oar": ((896, 1152), 24, "one old wooden boat oar leaning upright, worn handle"),
    "clam_basket": ((1024, 1024), 30, "round woven bamboo basket full of clams"),
    "mending_rack": ((1024, 1024), 48, "wooden frame with a half-mended brown fishing net and a wooden net shuttle"),
    "buoys": ((1024, 1024), 40, "small pile of round cork fishing floats and glass floats tied with rope"),
    "mooring_stone": ((1024, 1024), 30, "short carved grey stone mooring post with a thick rope tied around it"),
    "sampan_leaky": ((1152, 768), 96, "small old wooden sampan rowboat on the sand, a broken plank and a hole in the hull, side view from above"),
    "sampan_fixed": ((1152, 768), 96, "small wooden sampan rowboat on the sand, freshly patched planks, side view from above"),
    "laundry": ((1152, 896), 64, "bamboo laundry pole on two forked sticks with small children's clothes hanging"),
    "shrine_lamp": ((896, 1152), 30, "small old carved grey stone lantern, square lamp chamber, mossy base"),
    "peddler_load": ((1152, 896), 64, "a carrying pole lying on the ground with two woven salt baskets at the ends, covered with cloth"),
    "tree": ((896, 1152), 64, "coastal pine tree with a slightly leaning trunk and dark green needle clusters"),
    "kitten_nest": ((1024, 768), 32, "three tiny calico kittens curled up in a nest of dry grass"),
    "shuttlecock": ((1024, 1024), 16, "a feather shuttlecock with a round copper coin base, chicken feathers"),
    "rusty_trident": ((896, 1152), 28, "rusty old fishing trident lying on the ground"),
    "drift_bottle": ((1024, 1024), 20, "a small old glass bottle with a rolled letter inside and a cork, lying on sand"),
    "knot_post": ((896, 1152), 24, "short wooden post with a frayed broken rope tied in a special knot"),
    "bed_zheng": ((1024, 1024), 64, "simple wooden bed with a woven straw mat and a folded indigo quilt, viewed from above at an angle"),
    "shrine_zheng": ((896, 1152), 32, "small wooden ancestral tablet shelf on the wall with one wooden tablet and a tiny oil lamp"),
    "stove_zheng": ((1152, 896), 64, "clay kitchen stove with an iron wok, firewood under it, a small chimney"),
    "water_jar": ((1024, 1024), 30, "big brown glazed clay water jar with a wooden lid and a gourd ladle"),
    "low_table": ((1152, 896), 64, "low square wooden table with two bowls and chopsticks"),
    "half_net": ((1024, 1024), 32, "a half-mended fishing net bundle with a wooden shuttle on top"),
    "clothes_chest": ((1024, 1024), 32, "small old wooden clothes chest with brass fittings"),
    "fish_knife": ((1024, 1024), 24, "a fish knife hanging on a wooden peg on the wall"),
    "chen_bed": ((1024, 1024), 64, "old bare wooden plank bed with a thin worn mat and a ragged blanket"),
    "chen_candlestick": ((896, 1152), 24, "old tarnished iron candlestick with a short half-burnt candle"),
    "chen_crutches": ((896, 1152), 30, "wooden rack holding two bamboo walking canes"),
    "chen_wine": ((1024, 1024), 28, "small brown clay wine jar sealed with cloth and string"),
    "salt_crates": ((1344, 768), 96, "stack of three wooden crates stamped with a red chinese character for salt"),
    "salt_basket": ((1024, 1024), 30, "woven bamboo basket filled with coarse white sea salt"),
    "broken_boat": ((1344, 768), 64, "broken old wooden boat lying on its side, missing planks"),
    "rain_barrel": ((1024, 1024), 30, "old wooden rain barrel with iron hoops, water inside"),
    "dead_fire": ((1024, 1024), 32, "burnt out campfire, black charcoal and ash in a ring of stones"),
    "fish_flip_fresh": ((768, 1344), 24, "a whole salted fish hanging head up, silvery white belly side, on a string"),
    "fish_flip_dried": ((768, 1344), 24, "a whole dried fish hanging head up, golden brown sun-dried side, on a string"),
}
for k, (wh, tw, d) in PROPS.items():
    JOBS["p_" + k] = dict(w=wh[0], h=wh[1], seeds=[7201], prompt=OBJ + d, target=tw)

# large set pieces from the art list (buildings/)
BIG = {
    "lamp_pole_empty": ((768, 1344), 64, "tall black lacquered wooden pole with five empty iron hooks at the top on a crossbar, standing on a stone base at the end of a stone pier"),
    "lamp_pole_lit": ((768, 1344), 64, "tall black lacquered wooden pole with five glowing round paper lanterns hanging from iron hooks at the top, on a stone base"),
    "lamp_pole_fallen": ((1344, 768), 192, "tall black lacquered wooden lantern pole knocked over and lying broken on the ground, iron hooks, torn paper lanterns"),
    "tide_lantern_lit": ((896, 1152), 32, "small round paper lantern with a bamboo frame hanging from a short handle, warm orange glow"),
    "tide_lantern_off": ((896, 1152), 32, "small round paper lantern with a bamboo frame hanging from a short handle, unlit, pale paper"),
    "banyan": ((1024, 1152), 128, "big old banyan tree with hanging aerial roots and a wide dark green canopy, a stone bench underneath"),
    "fishing_boat_a": ((1344, 640), 160, "small wooden Chinese fishing boat with an eye painted on the bow, furled mat sail, side view"),
    "fishing_boat_b": ((1344, 640), 160, "small wooden Chinese fishing boat with a painted eye on the bow, a woven bamboo cabin roof, side view"),
    "village_gate": ((1024, 1024), 128, "simple village gate of two wooden posts and one crossbeam with a blank wooden plaque"),
    "tide_rock": ((1024, 1024), 160, "tall dark coastal rock with carved stone steps up the side and a flat top"),
    "pirate_boat_a": ((1344, 640), 128, "small dark raider boat without lanterns, patched dark sail, side view"),
    "pirate_boat_b": ((1344, 640), 128, "small dark low raider rowing boat with oars and a torn patched sail, side view"),
    "smuggler_junk": ((1344, 704), 192, "larger smuggler junk ship with battened sails and a single green lantern at the stern, side view"),
    "islet": ((1152, 768), 96, "small rocky islet in the sea with a few shrubs"),
    "fallen_tree": ((1344, 896), 96, "fallen pine tree lying across a path"),
    "fence": ((768, 1344), 32, "short bamboo fence segment, vertical bamboo poles tied with rope"),
}
for k, (wh, tw, d) in BIG.items():
    JOBS["g_" + k] = dict(w=wh[0], h=wh[1], seeds=[7301], prompt=OBJ + d, target=tw)


# busts (立繪) for speaking characters: prefix + the story doc's English paragraph verbatim
BUST = ("half-body character portrait for a Chinese wuxia RPG, fictional dynasty inspired by Tang dynasty clothing, refined painterly illustration, "
        "soft side light from the left, muted cool colors with low saturation, calm composition, plain warm parchment background, single character, "
        "facing three-quarter to the right, ")
BUSTS = {
    "fisher_wife": "a sturdy sun-tanned fisherwoman in her mid-thirties, round face with fine lines at the eye corners, bright warm smile, dark hair in a low bun wrapped with a faded madder-red cloth and a bamboo hairpin, wearing a short indigo coarse cotton jacket and a long dark brown skirt, sleeves tied back with a thin cord, a washed-out white apron, strong forearms, holding a wooden net-mending shuttle, kind but tired eyes",
    "old_fisher": "a lean weathered old fisherman around sixty, slightly hunched, short grey stubble beard, deep wrinkles, an old scar cutting through his left eyebrow, sharp watchful eyes under heavy brows, grey cloth tied around his head, wearing a worn grey-brown short jacket and coarse hemp trousers, left calf wrapped in old cloth strips, leaning on a smooth bamboo pole like a cane, rough steady hands holding a fishing net, a stern guarded expression",
    "lookout": "a skinny sun-darkened boy about thirteen, big lively eyes, messy fringe, hair tied in two small buns on top of the head, wearing a faded ochre short tunic and shorts rolled up to the knees, barefoot, a red braided cord on his wrist, a small bamboo whistle hanging on a string around his neck, eager grin with a chipped front tooth, leaning forward excitedly",
    "stranger": "an unremarkable middle-aged man with a forgettable face and a thin moustache, wearing a wide bamboo conical hat and a short straw rain cape over a plain grey-blue tunic, carrying a shoulder pole with salt baskets, suspiciously clean pale hands with neat fingernails, a small round bronze mirror seal glinting at his collar, polite smile with cold narrow eyes",
    "xiaoqi": "a tall broad-shouldered man around thirty, square jaw, short neat beard, high brow ridge, direct serious eyes, wearing a black Tang round-collar official robe with a dark red candle-flame roundel emblem on the chest, black futou hat with stiff tails, black leather belt with a brass token plaque, a straight ring-pommel Tang sword at the waist, black leather boots, travel dust on the hem, upright military stance, stern but honest expression",
    "wu_san": "a fierce sea raider in his forties, dark tanned muscular body, a torn leather vest over a bare chest, red headband, two seashell earrings on the left ear, a tattoo of a spread-winged hawk on the right arm, holding a curved sabre, a bronze token tied at his waist, a cruel confident grin",
}
for k, d in BUSTS.items():
    JOBS["u_" + k] = dict(w=832, h=1216, seeds=[7401, 7402], prompt=BUST + d)

# ground textures (seamless): cut into 32x32 variant tiles by tiles.py
TILE = ("seamless tileable top-down texture for a 2D pixel art RPG, three-quarter overhead view, soft even daylight, muted low saturation colors, "
        "no objects, uniform detail across the whole image, flat painted game texture, ")
TILES = {
    "grass": "short coastal grass with sparse tiny wild flowers and a few dry patches, muted green",
    "path": "packed brown earth path with small pebbles and faint wheel ruts",
    "sand": "pale white sand beach with tiny shells and scattered seaweed",
    "dock_stone": "worn grey bluestone paving slabs with moss in the cracks",
    "water_shallow": "clear shallow sea water over sand, gentle ripples, grey-blue",
    "water_deep": "deep grey-blue sea water, soft wave pattern",
    "rock": "dark wet coastal rocks with barnacles",
    "hill": "grassy hill slope with exposed rock, overhead view",
    "earth_wall": "rammed earth wall surface with straw bits and cracks, warm grey brown",
    "floor_wood": "dark old wooden floorboards, worn planks running horizontally",
    "wall_inner": "interior plastered wall, pale dusty plaster with faint stains and a dark wooden skirting",
}
for k, d in TILES.items():
    JOBS["t_" + k] = dict(w=1024, h=1024, seeds=[7501], prompt=TILE + d)


# sea-view parallax layers (960x540 after downscale, horizontally looping)
BG = ("wide 2D game background layer, Tang dynasty inspired Chinese coastal landscape, side view, soft atmospheric perspective, muted cool colors, "
      "painterly with simple shapes, empty foreground, ")
LAYERS = {
    "sky_dawn": "only the sky above a calm sea horizon at dawn, pale peach and cool grey-blue gradient, thin soft clouds, nothing else",
    "sky_day": "only the sky above a calm sea horizon at noon, clear soft blue gradient with a few small white clouds, nothing else",
    "sky_dusk": "only the sky above the sea at sunset, warm orange and dusky violet gradient, long thin clouds lit from below, nothing else",
    "sky_night": "only the night sky above the sea, deep ink blue gradient with many small stars and a faint moon glow, nothing else",
    "sky_dawn2": "only the sky in thick morning sea fog, pale milky grey gradient, the sun a faint white disc, nothing else",
    "far": "distant grey-blue sea with two small rocky islands on the horizon, calm water, the sky above is plain pure white",
    "mist": "low drifting thin sea mist wisps, soft white fog bands on a pure black background",
    "mist_thick": "thick rolling morning sea fog bank, dense soft white fog on a pure black background",
    "near": "out-of-focus dark bamboo leaves and stems hanging from the top corners framing the view, plain pure white background in the middle",
}
for k, d in LAYERS.items():
    JOBS["l_" + k] = dict(w=1344, h=768, seeds=[7601, 7602], prompt=BG + d)

# second try for textures FLUX framed like a single tile (border / vignette): ask for an edge-to-edge close-up instead
TILE2 = ("top-down close-up ground texture filling the entire frame edge to edge, no border, no frame, no vignette, no centre focus, "
         "even overhead daylight, evenly distributed detail everywhere, hand painted game texture, muted natural colors, ")
TILES2 = {
    "grass": "short coastal grass blades with clumps of darker grass, tiny white and yellow wild flowers and small dry brown patches scattered evenly",
    "path": "packed brown earth with small pebbles, footprints and faint cracks scattered evenly",
    "sand": "pale beach sand with small ripples, tiny shells, pebbles and bits of dry seaweed scattered evenly",
    "water_shallow": "clear shallow sea water over sand, caustic light ripples and small wavelets everywhere, grey-blue green",
}
for k, d in TILES2.items():
    JOBS["t2_" + k] = dict(w=1024, h=1024, seeds=[7511], prompt=TILE2 + d)


if __name__ == "__main__":
    names = [n for n in JOBS if any(n.startswith(a) for a in sys.argv[1:])] if sys.argv[1:] else list(JOBS)
    for n in names:
        gen.run(n, JOBS[n])
