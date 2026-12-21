# -*- coding: utf-8 -*-
"""Style sample: Pei Zhao (裴照, the hero) in the village-square proportions: about 4 heads tall, 56 px on a 960x540 screen (10%).
One standing pose for judging the scale; the animated sheets are not touched."""
import gen
from style_gen import ISO
ISOP = ISO.replace("no people, ", "")
HERO = (ISOP + "full body from head to feet, small game character sprite design, stylised proportions about four heads tall with a slightly large head, simple clear readable shapes, big clean areas of color, calm upright standing pose, "
        "a lean quiet young Tang dynasty man, dark grey cloth futou head wrap tied at the back, black hair at the temples, dark teal knee-length round-collar robe slit at the side, braided straw rope belt, off-white trousers, cloth shoes, "
        "a long straight saber in a plain wooden scabbard hanging at his left hip, one hand resting on it, seen from three-quarter front")
JOBS = {"st_v2_hero": dict(w=832, h=1216, seeds=[8301, 8302, 8303, 8304], prompt=HERO)}
if __name__ == "__main__":
    for n in JOBS: gen.run(n, JOBS[n])
