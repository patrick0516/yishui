# -*- coding: utf-8 -*-
"""Style sample v2 (banyan square): new banyan with aerial roots, natural coastal wood, one-off props that tell who lives where.
Every prop is generated once and placed once."""
import sys
import gen
from style_gen import ART, ISO
P = ISO + "humble poor Tang dynasty fishing village object, worn by use, "
J = {
    "v2_banyan": (1216, 1088, [8201, 8202, 8203], ISO + "an ancient banyan tree (ficus microcarpa) of a southern Chinese fishing village, broad low spreading irregular crown wider than tall with gaps of sky, "
                  "dense curtains of long thin brown hanging aerial roots dropping from every bough, several aerial roots have reached the ground and grown into extra slender pillar trunks, massive fluted trunk of many fused roots, wide surface roots"),
    "v2_wood": (1536, 640, [8201, 8202], ART + "the dense edge of a natural wild coastal forest in southern China, tall camphor, elm and beefwood trees of very different heights and shapes growing close together, uneven natural treetops, undergrowth and shrubs hiding the trunks, "
                "a continuous band across the whole width, slightly hazy, not bonsai, not pine, above the treetops plain flat pure white background"),
    "v2_go": (832, 832, [8201], P + "a low flat boulder used as a table with a go board scratched into it and a few black and white stones, two small mismatched stone seats beside it"),
    "v2_wash": (832, 832, [8201], P + "a wooden wash tub with wet cloth hanging over its edge, a wooden laundry paddle and a small puddle"),
    "v2_line": (1024, 832, [8201], P + "a clothes line between two crooked wooden poles with three patched faded garments, one indigo jacket, one beige robe, one small child's shirt, moving in the wind"),
    "v2_fish": (1024, 832, [8201], P + "a low slanted bamboo drying frame with rows of split silver fish laid out in the sun"),
    "v2_boat": (1216, 832, [8201], P + "a small old wooden sampan turned upside down on two logs for repair, one plank missing, a caulking mallet and a pot of tar beside it"),
    "v2_mend": (832, 832, [8201], P + "a low wooden stool with a half mended brown fishing net heaped over it and trailing on the ground, a bamboo netting needle and cork floats"),
    "v2_plot": (1024, 832, [8201], P + "a tiny vegetable patch with rows of leafy cabbages and spring onions inside a low crooked woven bamboo fence"),
    "v2_hen": (832, 832, [8201], ISO + "one brown village hen pecking with three small yellow chicks beside her"),
    "v2_dog": (832, 832, [8201], ISO + "one thin yellow village dog lying asleep, curled up"),
    "v2_oars": (832, 1024, [8201], P + "two long worn wooden oars and a bamboo fish trap leaning together"),
    "v2_banner": (832, 1024, [8201], P + "a crooked bamboo pole with a plain faded indigo cloth shop banner without any writing"),
    "v2_scale": (832, 832, [8201], P + "a wooden steelyard balance scale resting on a big woven basket of clams"),
    "v2_swing": (832, 1024, [8201], P + "a simple children's rope swing with a worn wooden seat, two long ropes hanging straight down"),
    "v2_cart": (1024, 832, [8201], P + "a wooden single-wheel barrow loaded with bundles of dry straw"),
    "v2_shrub": (1216, 832, [8201], ART + "a sprite sheet of six completely different plants of a southern Chinese seaside village: a clump of taro leaves, a flowering hibiscus shrub, a banana plant, a tall fern, a climbing gourd vine on sticks, a clump of wild ginger, neatly spaced in rows with wide gaps, on a plain flat pure white background"),
    "v2_stool": (832, 832, [8201], P + "a small clay charcoal stove with a steaming kettle, a bamboo fan and two rough tea bowls on a tree stump"),
}
JOBS = {f"st_{k}": dict(w=w, h=h, seeds=s, prompt=p) for k, (w, h, s, p) in J.items()}
if __name__ == "__main__":
    a = sys.argv[1:]
    for n in JOBS:
        if not a or any(n.startswith("st_" + x) for x in a): gen.run(n, JOBS[n])
