# -*- coding: utf-8 -*-
"""Round 3, after the code side's in-game review of batch 1 (art_list.md "第三輪第 1 批放進遊戲後"):
- b2_  : houses redone in Tang style (flat ridge, owl-tail ends, gentle straight eaves; thatch or plain tiles), drawn large
         in the frame with a tall door (about half the building height) so a 96 px tall person fits the doorway
- u2_  : bust retries (old_fisher short stubble, stranger hat down to the nose bridge)
- p2_  : net racks with visible mesh and floats
- n_   : busts for the NPCs that only need portraits (cropped to portraits/<id>.png)
- i_   : 20 inventory icons (icons/items/<id>.png, 32x32)
- c_   : 31 story CGs (cg/<name>.png, 960x540)
Uses gen.run (skips existing files, logs every image)."""
import sys
import gen
from scene_gen import OBJ, BUST

BLD2 = ("single isolated building for a 2D pixel art RPG, front elevation seen from slightly above, the building fills the whole image width, "
        "Tang dynasty Chinese architecture: a straight horizontal roof ridge with small owl-tail chiwei ornaments at both ends, "
        "a gently sloping roof with straight level eaves and no upturned corners, thick round timber columns, "
        "the entrance doorway is tall and wide, its height about half of the whole building height, "
        "simple flat colors with cel shading, clean dark outline, muted low saturation colors, soft daylight from the upper left, "
        "plain white background, nothing around the building, no props, no people, ")
B2 = {
    "zheng": ((1024, 1088), "a modest three-bay fisherman's house, plain dark grey semicircular tile roof, white plastered walls between dark timber columns, "
              "a tall plain wooden double door in the middle bay, two small square lattice windows"),
    "shop": ((960, 1088), "a small village shop house, plain grey tile roof, timber front with tall open wooden shutters showing a counter inside, "
             "a short cloth awning over the counter"),
    "shrine": ((960, 1088), "a small ancestral shrine of grey brick on a low stone platform with three steps, dark grey tile roof with owl-tail ridge ends, "
               "a tall dark red lacquered double door, two small stone lanterns at the door"),
    "chen": ((896, 1024), "a lonely old fisherman's hut, thick patched grey thatch roof with a straight ridge, weathered dark wooden plank walls, "
             "one tall narrow wooden door, a small dog hole low at the right corner of the wall"),
    "net_shed": ((1152, 1024), "a large open-front fishing net shed, thick thatch roof on heavy timber posts, a wide tall dark open front, "
                 "fishing nets and cork floats hanging from the beams inside"),
    "zhou": ((960, 1088), "an ordinary fisher family house, plain grey tile roof, plastered walls with timber columns, a tall wooden double door"),
    "wang": ((832, 1088), "a tiny shabby old hut, sagging grey thatch roof with a straight ridge, mud and wattle walls, a narrow tall wooden door, "
             "a seashell wind chime at the door"),
}
JOBS = {}
for k, (wh, d) in B2.items():
    JOBS["b2_" + k] = dict(w=wh[0], h=wh[1], seeds=[7111, 7112], prompt=BLD2 + d)

JOBS["u2_old_fisher"] = dict(w=832, h=1216, seeds=[7411, 7412], prompt=BUST + (
    "a lean weathered old fisherman around sixty, slightly hunched, clean-shaven chin with only very short grey-white stubble, no long beard, "
    "deep wrinkles, an old scar cutting through his left eyebrow, sharp watchful eyes under heavy brows, grey cloth tied around his head, "
    "wearing a worn grey-brown short jacket and coarse hemp trousers, leaning on a smooth bamboo pole like a cane, a stern guarded expression"))
JOBS["u2_stranger"] = dict(w=832, h=1216, seeds=[7411, 7412], prompt=BUST + (
    "an unremarkable middle-aged man, a wide bamboo conical hat pulled low so its brim hides his eyes and comes down to the bridge of his nose, "
    "only his thin moustache, mouth and chin visible, a short straw rain cape over a plain grey-blue tunic, suspiciously clean pale hands, "
    "a small round bronze mirror glinting at his collar, a faint polite smile"))

JOBS["u3_stranger"] = dict(w=832, h=1216, seeds=[7431, 7432], prompt=BUST + (
    "a mysterious man whose eyes cannot be seen: a very wide bamboo conical hat tilted forward and pulled down low over his face, "
    "the hat brim covers his eyes and the top of his nose, his upper face in deep shadow, only a thin moustache, a closed mouth and a narrow chin visible below the brim, "
    "a short straw rain cape over a plain grey-blue tunic, pale clean hands, a small round bronze mirror glinting at his collar"))

JOBS["u4_stranger"] = dict(w=832, h=1216, seeds=[7441, 7442], prompt=BUST + (
    "a middle-aged man with his head bowed down, looking at the ground, so the wide brim of his bamboo conical hat hides his eyes and nose, "
    "only his thin moustache and chin visible under the brim, a short straw rain cape over a plain grey-blue tunic, pale clean hands folded, "
    "a small round bronze mirror glinting at his collar, secretive mood"))

JOBS["p2_net_rack"] = dict(w=1024, h=1024, seeds=[7211, 7212], target=64, prompt=OBJ + (
    "a simple bamboo frame with a brown-green fishing net draped over the top bar, the net hangs in sagging curves and its diamond mesh holes are clearly visible, "
    "a few round cork floats tied along the edge of the net"))

# battle-board obstacles (battle_board_painter draws them in code; delivered as sprites/props/battle_<tile>.png for a hook)
for k, d in {"basket_pile": "a small pile of three woven bamboo fish baskets stacked together",
             "tether_post": "a short thick wooden mooring post with a coil of rope around it",
             "fallen_post": "a fallen wooden lantern pole lying on the ground horizontally, broken paper lantern beside it"}.items():
    JOBS["p2_" + k] = dict(w=1024, h=1024, seeds=[7211], target=32, prompt=OBJ + d)

NPC = {
    "zhu_liu": "a young hot-tempered constable about twenty, plain black round-collar uniform with no emblem, black futou hat slightly crooked, holding a long wooden staff, impatient expression",
    "ma_ping": "a quiet steady constable around forty, plain black round-collar uniform, full short grey-black beard that leaves the cheeks visible, a straight Tang sword held low, calm unreadable face",
    "he_siniang": "a slender shrewd shopkeeper woman in her mid-thirties, madder-red narrow-sleeve short jacket with a long dark grey skirt, hair in a high bun with a wooden hairpin, keys and an abacus pouch at the waist, sharp smile",
    "a_you": "a little girl about eight, two hair buns, apricot yellow short tunic, holding a feather shuttlecock, curious face",
    "old_wang": "a small old woman around seventy, grey-white jacket and skirt, a patched straw raincoat on the shoulders, a string of seashells on the wrist, cloudy eyes, gentle toothless smile",
    "zhou_sao": "a brisk fisherwoman around thirty with a baby tied on her back, ochre jacket and skirt, sleeves rolled up, loud cheerful face",
}
for k, d in NPC.items():
    JOBS["n_" + k] = dict(w=832, h=1216, seeds=[7421], prompt=BUST + d)

ICON = ("single inventory item icon for a Chinese wuxia pixel art RPG, Tang dynasty inspired, one object only, seen at a slight angle, "
        "bold simple shape that reads at small size, clean dark outline, flat colors with simple cel shading, muted colors, "
        "plain white background, centered, ")
ITEMS = {
    "broken_rope": "a short piece of frayed hemp rope tied in a special knot, snapped at one end",
    "dried_fish": "one whole dried salted fish, golden brown, tied with a straw string through the gills",
    "zhao_token": "a small rectangular bronze token with one ancient seal-script character engraved in the middle, a red cord through a hole at the top",
    "family_jade": "a round white jade pendant carved with a candle flame holding a ring, one corner chipped, a faded silk cord",
    "shen_tag": "a bronze waist plaque of a constable with a candle-flame emblem, hanging from a black leather strap",
    "bamboo_whistle": "a small bamboo whistle on a thin string",
    "jinchuang_yao": "a small brown ceramic medicine bottle with a red paper label and a cork stopper",
    "tung_oil": "a small earthenware jar of tung oil sealed with oiled paper and string",
    "hemp_cord": "a neat coil of hemp cord",
    "lamp_oil": "a small clay oil pot with a spout for filling lanterns",
    "new_sandals": "a pair of new woven straw sandals",
    "faded_charm": "a small faded embroidered silk sachet charm with a tassel",
    "rusty_trident": "a short rusty three-pronged fishing trident head on a broken pole",
    "drift_letter": "a rolled paper letter tied with string next to a small corked glass bottle",
    "drawing_haisheng": "a child's simple ink drawing of a young man on a sheet of rough paper",
    "song_baisha": "a folded sheet of paper with lines of handwritten Chinese characters, a fishing song",
    "pirate_saber": "a curved single-edged sea raider sabre with a wrapped grip",
    "fishing_fork": "a long fishing fork spear with two barbed prongs",
    "pirate_bow": "a short recurved horn bow with a frayed string",
    "old_ring_blade": "an old straight Tang ring-pommel sword in a worn dark scabbard",
}
for k, d in ITEMS.items():
    JOBS["i_" + k] = dict(w=1024, h=1024, seeds=[7701], target=32, prompt=ICON + d)

CGP = ("cinematic story illustration for a Chinese wuxia RPG, fictional Tang-dynasty inspired fishing village, painterly, soft light, muted colors, "
       "strong simple composition with the main subject in the upper center, the bottom quarter of the image is simple and dark, no text, ")
HERO = "a pale young man in a faded dark ink-green robe with coarse hemp patches on the sleeves"
CG = {
    "prologue_1_lanterns": "lantern festival street at night seen from a child's eye level, crowds of legs, endless red and gold lanterns, warm",
    "prologue_2_shoulders": "a child riding on a man's shoulders seen from behind, only the man's black futou hat and shoulders visible, lantern festival, warm",
    "prologue_3_fire": "lanterns catching fire one by one, a man in the crowd turning back, his face lost in blinding light, red and orange",
    "prologue_4_hand": "close-up of a man's hand with a jade thumb ring resting on a child's shoulder, firelight",
    "prologue_lanterns_burn": "lanterns above a festival crowd catching fire one after another, the crowd in panic, colors turning from warm to red",
    "prologue_water_reflect": "burning lantern lights dissolving into reflections on dark water, cold blue",
    "act1_wake": HERO + " waking on a bamboo bed in a dim fisherman's hut, morning light through a window crack",
    "act1_patch": "close-up of a folded faded dark ink-green robe sleeve with coarse hemp stitches, on a wooden bed, morning light",
    "cat_closeup_1": "close-up of a small calico cat rubbing against a man's leg, bright yellow eyes, the tip of its right ear missing",
    "cat_closeup_2": "close-up of a calico cat staring up, its eyes dark brown and strangely human, dim light",
    "act3_mirror": "low cat's-eye view of a man in a wide conical hat tucking a folded note into his collar, a small round bronze mirror glinting",
    "act3_blade": "dark view from under a bed, an oilcloth bundle with the ring pommel of a sword sticking out",
    "act3_roof_boats": "view from a thatched roof eave over the sea at dusk, two dark boats hidden behind a small rocky islet",
    "act3_interrogation": "dark interrogation room lit by a single oil lamp, chains and a wooden chair, red and black tint",
    "act4_hang_lamp": "trembling hands lifting a paper lantern onto a pole at dusk, the sea behind",
    "act4_lamp_sea": "a paper lantern floating and burning on the dark night sea, a fallen wooden lantern pole by a stone pier",
    "act4_birds": "distant sea at dusk, a flock of seabirds suddenly scattering into the sky",
    "act4_boat_hits_lamp": "at night a dark raider boat crashing into a wooden lantern pole on a stone pier, the lantern falling",
    "act5_bandage": "a woman bandaging a young man's arm by a small clay stove fire in a very dark hut, only the stove light",
    "act5_token": "close-up of a small bronze token engraved with one ancient seal-script character, on rough wood, lamplight",
    "act5_underwater": "underwater view looking up to the bright surface, blue light rays and bubbles, no people",
    "act6_riders": "three riders in black round-collar uniforms emerging from thick white morning fog on a beach road",
    "end_jade": "close-up of a white jade pendant carved with a candle flame holding a ring, one corner chipped, in an open palm",
    "end_truth_fleet": "a fishing fleet returning to harbor in the morning, a woman waving on a stone pier",
    "end_hide_boat": "a small rowboat leaving the harbor at night, a single lantern on the pier growing smaller behind",
    "end_fight_caves": "a row of sea caves in an island cliff at dawn, one faint lamp glowing inside a cave",
    "end_lamp_lookback": HERO + " standing under a tall tide lantern at the end of a stone pier, looking back over his shoulder, dusk",
    "end_hide_rope": "an old fisherman in a small boat at night examining a snapped knotted hemp rope by lantern light",
    "end_fight_pack": "before dawn in a dark fisherman's house, a boy secretly packing a cloth bundle",
    "end_fight_knife": "in a dark fisherman's house a woman taking a fish knife down from the wall and pressing it into a boy's hands",
    "end_fight_lamp": "before dawn a woman lighting a tide lantern on a raised wooden pole on a pier, far away one small green light leaving the shore",
}
for k, d in CG.items():
    JOBS["c_" + k] = dict(w=1344, h=768, seeds=[7801], prompt=CGP + d)

# retries after review: fence variants (fence_2..4, one with a gap), empty fish rack with nothing on it,
# raider boat with a whole sail, gate without the white cloth plaque, zhu_liu in a Tang round-collar uniform
JOBS["g2_fence"] = dict(w=768, h=1344, seeds=[7302, 7303], target=32, prompt=OBJ + "short bamboo fence segment, vertical bamboo poles of uneven height tied with rope to two horizontal rails")
JOBS["g2_fence_gap"] = dict(w=768, h=1344, seeds=[7304], target=32, prompt=OBJ + "short bamboo fence segment with a small gap where two poles are missing, the rest tied with rope to two horizontal rails")
JOBS["p3_fish_rack_empty"] = dict(w=1152, h=896, seeds=[7221, 7222], target=64, prompt=OBJ + (
    "a bare empty wooden drying rack: two upright posts and two horizontal bamboo poles, a few empty iron hooks, nothing hanging on it, no fish"))
JOBS["g2_pirate_boat_b"] = dict(w=1344, h=640, seeds=[7311, 7312], target=128, prompt=OBJ + (
    "small dark low raider rowing boat with oars and one whole square brown sail with a few patches, the sail complete with straight edges, side view"))
JOBS["g2_village_gate"] = dict(w=1024, h=1024, seeds=[7311, 7312], target=128, prompt=OBJ + (
    "simple village gate of two dark wooden posts and one wooden crossbeam, a small dark brown wooden plank plaque nailed under the beam, no cloth"))
JOBS["n2_zhu_liu"] = dict(w=832, h=1216, seeds=[7422, 7423], prompt=BUST + (
    "a young hot-tempered constable about twenty, wearing a plain black Tang dynasty round-collar robe: the collar is a small round ring hugging the neck, "
    "no buttons, no frog fasteners, a black leather belt, black futou silk cap with two stiff tails slightly crooked, holding a long wooden staff, impatient expression"))

# second sea-view foreground frame (art list: backgrounds/fg_net.png), same treatment as the bamboo one in layers.py
from scene_gen import BG
JOBS["l_near_net"] = dict(w=1344, h=768, seeds=[7611, 7612], prompt=BG + (
    "out-of-focus dark brown fishing net with knotted mesh and a few cork floats hanging down from the top edge and the left side, "
    "framing the view, plain pure white background in the middle and at the bottom"))

# P2 dream silhouettes (no faces) and the cat's portrait
SIL = ("dreamlike silhouette illustration, dark figure against glowing warm lantern light, soft blurred bokeh of red and gold lanterns, "
       "no face visible, painterly, muted, the bottom quarter of the image is simple and dark, no text, ")
for k, d in {
    "silhouette_shoulders": "seen from behind, the shoulders and back of the head of a young man wearing a black Tang futou cap, dark silhouette only",
    "silhouette_father": "the dark silhouette of a tall man in a Tang robe and futou cap turning to look back over his shoulder, his face lost in blinding light",
    "silhouette_hand": "a dark silhouette of a man's hand wearing a pale jade thumb ring, the ring the only lit detail",
}.items():
    JOBS["c_" + k] = dict(w=1344, h=768, seeds=[7811], prompt=SIL + d)
JOBS["n_cat"] = dict(w=1024, h=1024, seeds=[7421], prompt=(
    "portrait of a small calico cat for a Chinese wuxia RPG, refined painterly illustration, head and shoulders, three-quarter view to the right, "
    "bright yellow eyes, the tip of its right ear missing, black tail tip, white chest, plain warm parchment background, single animal"))

if __name__ == "__main__":
    names = [n for n in JOBS if any(n.startswith(a) for a in sys.argv[1:])] if sys.argv[1:] else list(JOBS)
    for n in names:
        gen.run(n, JOBS[n])
