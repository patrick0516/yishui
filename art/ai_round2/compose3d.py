# -*- coding: utf-8 -*-
"""Preview scene at the fixed 25 degree view: every model of the harbour batch with the pixel people. Ground and sea are flat placeholders."""
import os, sys, subprocess
import numpy as np
H = os.path.abspath(".").replace("\\", "/"); G, P = [], []
g = lambda n, x, z, yaw=0, y=0.: G.append(f"{H}/out/models/{n}/{n}.glb@{x}@{z}@{yaw}@1@{y}"); p = lambda n, x, z, y=0.: P.append(f"{H}/out/people/{n}.png@{x}@{z}@{y}")
T, SEA = .51, -.75; r = np.random.default_rng(11)
g("shrine", -9, -5.2, 0, T); g("stone_lamp", -11.0, -2.25, 0, T); g("stone_lamp", -7.0, -2.25, 0, T); g("stone_steps_a", -9, -1.15); g("stone_steps_b", -5.0, -3.2, 90)
g("net_shed", 1.0, -6.0); g("float_pile", 5.1, -5.6, 20); g("net_rack_a", -2.0, -2.3, 4); g("net_rack_b", .8, -1.9, -3); g("net_rack_c", 3.6, -2.5, 8)
g("zheng", -7.6, 3.6); g("fish_rack", -10.0, 6.3, -6); g("fish_rack", -5.0, 6.5, 14); g("fence_b", -3.0, 4.6, 0); g("fence_a", -1.1, 4.7, -2); g("fence_gap", .8, 4.6, 3); g("creel_a", -5.9, 6.3, 30)
g("fence_a", -12.9, .4, 0); g("fence_b", -11.0, .45, 2)
g("stone_pier", 12.6, -1.0); g("lamp_post_lit", 18.15, -1.4); g("creel_b", 11.2, -1.45, 20); g("rope_coil", 12.4, -.55, 0); g("lamp_oil", 17.1, -1.45, -10); g("wood_jetty", 10.0, 6.4); g("creel_c", 6.3, 7.6, 40)
g("fishing_boat_a", 12.8, 1.75, 6, SEA); g("fishing_boat_b", 12.6, -3.7, -4, SEA)
g("crate_b", 5.6, .7, -8); g("crate_a", 4.6, 3.4, 20); g("creel_b", 5.9, 2.0, 80); g("rope_coil", 6.5, -.1, 60); g("well", 1.6, 1.9, 0)
for x, z, k, y in ((-13.3, -2.2, "b", T), (-5.6, -7.6, "b", T), (-5.7, -1.95, "c", T), (-12.6, -2.0, "a", T), (-4.4, -1.2, "a", 0), (-6.4, -1.3, "b", 0), (-11.4, -1.2, "c", 0), (-12.6, 5.2, "b", 0), (-11.6, 6.4, "a", 0), (-3.6, 5.3, "a", 0), (-2.2, 5.4, "c", 0), (-.2, 5.5, "b", 0), (1.7, 5.4, "a", 0), (4.9, -3.9, "a", 0), (5.7, -7.3, "b", 0), (-3.3, -6.8, "a", 0), (-3.5, -4.6, "c", 0), (6.6, 4.3, "a", 0), (6.2, 8.8, "b", 0), (-8.6, 8.6, "c", 0), (-3.3, 8.6, "a", 0), (2.6, 8.4, "c", 0), (-13.5, 8.0, "a", 0), (.4, 9.2, "a", 0), (6.7, -3.4, "c", 0), (-4.3, 1.9, "a", 0), (-4.0, 3.6, "b", 0)): g("grass_" + k, x, z, int(r.integers(0, 360)), y)
p("hero", 2.9, .6); p("fisher_wife", -5.9, 7.2); p("old_fisher", 9.6, -.9); p("lookout", 9.2, 6.4)
LAND = ["-60@-60@7.4@60@0@8a7450", "-60@-60@60@-9.6@.002@5c6b3a", f"-60@-60@-5.45@-1.6@{T}@77743f", "5.2@-9.6@7.45@60@.004@a89468", "-60@7.9@5.2@60@.003@6f7040"]
def shot(out, size, cx, cy, cz, res="2560x1440"):
    e = {**os.environ, "GLB": ",".join(G), "PPL": ",".join(P), "LAND": ",".join(LAND), "GY": str(SEA), "GCOL": "2c5a62", "SIZE": str(size), "YAW": "25", "PITCH": "35", "CX": str(cx), "CY": str(cy), "CZ": str(cz), "RES": res}; subprocess.run(["bash", "view3d.sh", out], env=e)
K = 64 / 1.7                                                                                            # whole-number zoom keeps the pixels square
def village():
    global LAND; G.clear(); P.clear(); g("shop", -4.2, -3.4); g("banyan", 4.6, -3.2); g("well", 1.2, 2.4); g("shop_stall", -4.6, 1.7, 6); p("hero", -.9, 2.6); p("fisher_wife", -2.4, 2.2); p("old_fisher", 3.2, 1.6); LAND = ["-60@-60@60@60@0@8a7450"]; shot("out/models/preview_village.png", 1440 / K / 2 * .8, .6, 2.6, -1.0, "2048x1152")
if __name__ == "__main__":
    shot("out/models/preview_harbor.png", 1440 / K / 2, 2.6, 2.6, -.2)
    if len(sys.argv) > 1: shot("out/models/preview_harbor_close.png", 1080 / K / 3, *map(float, sys.argv[1:4]), res="1920x1080")
    village()
