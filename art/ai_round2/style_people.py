# -*- coding: utf-8 -*-
"""Style sample figures (standing poses only; not a replacement for the animated sheets)."""
import gen
from style_gen import ISO
P = "full body from head to feet, small-scale game character sprite art, slender elegant natural proportions, relaxed graceful standing pose, clear readable silhouette, soft folds in the cloth, "
ISOP = ISO.replace("no people, ", "")
J = {
    "p_hero": (832, 1216, [8101, 8102], ISOP + P + "a young Tang dynasty wandering swordsman seen from three-quarter front, long dark teal round-collar robe with a braided rope belt, sleeves and hem moving lightly in the sea wind, dark grey cloth head wrap, a slim long blade wrapped in cloth slung on the back"),
    "p_old": (832, 1216, [8101], ISOP + P + "an old Tang dynasty fisherman with a grey beard, wide woven bamboo hat, faded brown short hemp jacket, rolled trousers, straw sandals, holding a coil of rope, seen from three-quarter front"),
    "p_cat": (1024, 832, [8101], ISO + "one small calico cat, white with orange and black patches, sitting calmly, tail curled around the feet, seen from the side"),
}
JOBS = {f"st_{k}": dict(w=w, h=h, seeds=s, prompt=p) for k, (w, h, s, p) in J.items()}
if __name__ == "__main__":
    for n in JOBS: gen.run(n, JOBS[n])
