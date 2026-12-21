# -*- coding: utf-8 -*-
"""Style sample (banyan square, Baishaao): FLUX source art for every separate layer. Finished by style_assets.py,
lit and composed by style_scene.py. One light: low warm sun from the upper left.
python style_gen.py [prefixes]"""
import sys
import gen

ART = ("exquisitely detailed 2D game environment art for a classical Chinese wuxia RPG, elegant Tang dynasty mood, refined hand-painted detail, "
       "crisp clean edges, rich natural texture, muted elegant colors, warm low sunlight from the upper left, cool shadow on the right side, "
       "front view seen slightly from above, no black outline, no text, no people, ")
ISO = ART + "one single isolated object, whole object visible, on a plain flat pure white background, no cast shadow, no ground: "
TOP = ("seamless game ground texture seen from directly above, flat even lighting, no perspective, no shadows, no horizon, no objects, "
       "fine small-scale hand-painted detail, muted natural colors, edge to edge: ")
J = {
    # hero prop
    "banyan": (1216, 1088, ISO + "a magnificent very old banyan tree with a very wide spreading layered crown of dense small dark green leaves in many separate leaf clusters, "
               "sunlit golden green on the upper left, many thin hanging aerial roots, a thick twisted trunk of fused roots, broad surface roots spreading at the base"),
    # small nature
    "tufts": (1216, 832, ART + "a sprite sheet of twelve separate small wild grass tufts and small ferns, all different, neatly spaced in rows with wide gaps, on a plain flat pure white background"),
    "flowers": (1216, 832, ART + "a sprite sheet of twelve separate small clumps of delicate wildflowers with leaves, pale yellow, white and soft violet, all different, neatly spaced in rows with wide gaps, on a plain flat pure white background"),
    "rocks": (1216, 832, ART + "a sprite sheet of ten separate mossy weathered garden stones and small rock groups with grass at the base, different sizes, neatly spaced in rows with wide gaps, on a plain flat pure white background"),
    "bushes": (1216, 832, ART + "a sprite sheet of six separate lush low shrubs with small detailed leaves, different shapes, neatly spaced in rows with wide gaps, on a plain flat pure white background"),
    "bamboo": (832, 1216, ISO + "a graceful clump of slender green bamboo with fine drooping leaves"),
    "pine": (832, 1216, ISO + "an elegant old Chinese pine tree with layered horizontal needle clouds and a bent trunk"),
    # props
    "well": (1024, 1024, ISO + "an old round stone village well with mossy stones, a simple wooden frame with a rope and a wooden bucket"),
    "stall": (1152, 1024, ISO + "a small village market stall: a wooden counter with baskets of dried fish, gourds and blue-green celadon jars under a faded indigo cloth awning on bamboo poles"),
    "netrack": (1152, 1024, ISO + "a tall bamboo rack with one brown fishing net draped in graceful curved folds, see-through mesh, a few round floats"),
    "jars": (1216, 832, ART + "a sprite sheet of eight separate items: brown glazed clay jars, woven bamboo baskets, a wooden bucket, a stack of firewood, a wooden bench, neatly spaced in rows with wide gaps, on a plain flat pure white background"),
    "lantern": (832, 1024, ISO + "one round paper lantern with a thin bamboo frame and a short faded red tassel, glowing softly warm from inside, hanging from a short cord"),
    "altar": (1024, 832, ISO + "a tiny old stone earth-god shrine with a small grey tile roof, an incense bowl, two small offering cups, moss on the stone"),
    # ground
    "tx_grass": (1024, 1024, TOP + "short meadow grass with many tiny blades, small clover leaves and moss, olive green with soft yellow green variation"),
    "tx_earth": (1024, 1024, TOP + "packed warm ochre earth village path with tiny pebbles, fine cracks and small bits of straw"),
    "tx_slab": (1024, 1024, TOP + "old irregular worn bluestone and beige paving slabs, closely fitted, moss and small grass growing in the joints"),
    # backdrop and foreground
    "back": (1344, 768, "wide painterly background for a classical Chinese wuxia RPG, low rolling green hills of the eastern Chinese coast behind a forest edge of pines and broadleaf trees, "
             "layers of warm golden evening mist between the hills, a glimpse of calm sea far away, elegant, soft low sun from the upper left, muted colors, no buildings, no people, no text"),
    "fg_branch": (1344, 768, ART + "a few leafy banyan branches with small detailed leaves reaching in from the upper left corner only, everything else is plain flat pure white background"),
    "fg_reed": (1344, 768, ART + "a row of tall silver grass and reeds with feathery seed heads along the bottom edge only, everything else is plain flat pure white background"),
}
SEEDS = {"banyan": [8101, 8102, 8103], "back": [8101, 8102]}
JOBS = {f"st_{k}": dict(w=w, h=h, seeds=SEEDS.get(k, [8101]), prompt=p) for k, (w, h, p) in J.items()}

if __name__ == "__main__":
    a = sys.argv[1:]
    for n in [n for n in JOBS if not a or any(n.startswith("st_" + x) for x in a)]:
        gen.run(n, JOBS[n])
