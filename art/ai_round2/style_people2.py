# -*- coding: utf-8 -*-
"""People batch 1, body sources (heads are drawn by hand in people_px.py): A-Lan, old Chen, Xiaoliu. Look: docs/design/07 section 3."""
import sys
import gen
from style_gen import ISO
BASE = (ISO.replace("no people, ", "") + "full body from head to feet, small game character sprite design, stylised proportions about four heads tall with a slightly large head, simple clear readable shapes, big clean areas of color, "
        "poor Tang dynasty Chinese fishing village clothes, seen from the front turned slightly to the left, ")
J = {
    "v3_alan": BASE + "a sturdy sun-tanned fisherwoman of thirty-four, dark hair in a low bun wrapped with a faded madder red cloth, short indigo coarse cotton cross-collar jacket, sleeves tied up above the forearms with a thin cord, "
               "long dark brown skirt down to the ankles, a plain washed-out white apron tied at the waist, strong bare forearms, one hand wiping on the apron, cloth shoes",
    "v3_chen": BASE + "a lean weathered old fisherman of sixty with a hunched back, short grey stubble beard, grey cloth tied around the head, worn grey-brown short cross-collar jacket with patches, loose coarse hemp trousers, left calf wrapped in old cloth strips, "
               "straw sandals, both hands leaning on a tall smooth bamboo pole held upright in front of him like a cane",
    "v3_liu": BASE + "a skinny sun-darkened thirteen year old boy with two small round hair buns on top of the head, faded ochre yellow short tunic with a torn shoulder, rope belt, short trousers rolled up to the knees, bare thin legs, barefoot, "
              "a small bamboo whistle on a string around the neck, a red cord on the wrist, weight on one foot, lively",
}
JOBS = {f"st_{k}": dict(w=832, h=1216, seeds=[8401, 8402, 8403], prompt=p) for k, p in J.items()}
if __name__ == "__main__":
    for n in JOBS: gen.run(n, JOBS[n])
