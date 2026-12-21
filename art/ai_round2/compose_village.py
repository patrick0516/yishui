# -*- coding: utf-8 -*-
"""Previews at the fixed 25 degree view. batch: the new houses, bamboo and trees with the people. map: every model at its cell on the real map.
Ground and sea are flat placeholder colours. usage: compose_village.py batch|close|map"""
import json, os, subprocess, sys, tempfile
import numpy as np
H = os.path.abspath(".").replace("\\", "/"); K = 64 / 1.7; SEA = -.75; G, P, L = [], [], []
def g(n, x, z, yaw=0, y=0., s=1.): G.append(f"{H}/out/models/{n}/{n}.glb@{x:.2f}@{z:.2f}@{yaw}@{s}@{y}")
def p(n, x, z, y=0.): P.append(f"{H}/out/people/{n}.png@{x:.2f}@{z:.2f}@{y}")
def land(x0, z0, x1, z1, y, c): L.append(f"{x0:.2f}@{z0:.2f}@{x1:.2f}@{z1:.2f}@{y}@{c}")


def shot(out, size, c, res):
    f = os.path.join(tempfile.gettempdir(), f"scene_{os.path.basename(out)}.json"); json.dump(dict(GLB=",".join(G), PPL=",".join(P), LAND=",".join(L)), open(f, "w"))
    subprocess.run(["bash", "view3d.sh", out], env={**os.environ, "SCENE_FILE": f, "SIZE": str(size), "YAW": "25", "PITCH": "35", "CX": str(c[0]), "CY": str(c[1]), "CZ": str(c[2]), "GY": str(SEA), "GCOL": "2c5a62", "RES": res})


def batch():
    """west to east: Wang's hut by the road, Zheng (lamp lit) and Zhou side by side, Chen on his bank, the pine on the shore"""
    r = np.random.default_rng(3); T = .51; EARTH, GRASS, HIGH, SAND = "8a7450", "667040", "747540", "a89468"
    land(-60, -60, 11.5, 60, 0, GRASS); land(-60, -1.1, 11.5, 2.6, .004, EARTH); land(-13.6, -4.4, -10.4, -1.0, .005, EARTH); land(-1.6, -60, 1.2, -1, .005, EARTH); land(2.4, -60, 11.45, -2.7, T, HIGH); land(9.0, -2.7, 11.5, 60, .008, SAND); land(-6.8, 2.6, 9, 9.2, .006, "7d7148")
    g("wang", -10.6, -4.6); g("zheng_lit", -4.7, -5.0); g("chen", 6.0, -5.7, 0, T); g("stone_steps_b", 5.2, -2.25); g("crutch_rack", 4.2, -2.1); g("zhou", .6, 6.2); g("laundry", 4.4, 6.3, 3); g("fish_rack", -8.4, -2.6, -8); g("net_rack_a", 8.6, 1.6, -6); g("creel_b", 7.4, 2.4, 40); g("fishing_boat_a", 14.4, 2.2, 4, SEA)
    g("tree_pine_windswept", 10.6, 6.2, 0); g("tree_tallow", -8.0, -8.6, 30); g("tree_chinaberry", -7.6, 4.8, 80); g("tree_pine", 10.0, -8.2, 20, T); g("tree_chinaberry", 1.8, -9.0, 10)
    g("bamboo_a", -14.2, -6.8, 0); g("bamboo_b", -11.0, -8.6, 0); g("bamboo_a", -13.4, -9.5, 140); g("bamboo_b", 5.4, -9.4, 0, T); g("bamboo_a", 2.9 + .5, -8.3, 60, T); g("bamboo_c", -3.2, 6.9, 20); g("bamboo_b", -5.6, 8.8, 8); g("bamboo_a", -8.4, 8.6, 220); g("bamboo_c", -14.6, -2.4, 190)
    g("bush_a", 9.8, -3.6, 0, T); g("bush_b", -7.9, -4.6, 90); g("bush_a", -13.0, 3.6, 40); g("bush_b", -3.0, 3.8, 10); g("bush_b", -2.1, -8.4, 80); g("fence_a", -13.3, 3.0); g("fence_b", -11.4, 3.05, 3); g("fence_gap", -1.4 - 1.2, 9.0, 0); g("fence_a", 2.9, 8.6, -4); g("fence_b", 6.2, 8.4, 5); g("crate_a", 6.6, 6.9, 20); g("bamboo_b", -12.0, 9.2, -10); g("bush_a", -10.2, 7.0, 10); g("bush_b", -8.4, 11.4, 0); g("bamboo_c", -4.6, 12.0, 50); g("grass_b", -6.6, 11.0, 0); g("bush_a", -1.0, 11.6, 0); g("grass_b", 2.4, 11.8, 0); g("bush_b", 5.0, 11.4, 20)
    for x, z, k, y in ((-8.8, -1.5, "a", 0), (-6.9, 3.2, "c", 0), (-10.4, 3.4, "b", 0), (3.0, -2.2, "c", 0), (6.7, -2.2, "b", 0), (7.9, -2.4, "a", 0), (3.0, -5.0, "a", T), (9.4, -5.8, "b", T), (-1.9, -3.0, "a", 0), (1.9, -3.9, "b", 0), (-5.4, 6.6, "a", 0), (-10.8, 5.6, "a", 0), (-2.2, 4.6, "a", 0), (8.4, 5.4, "b", 0), (9.8, 3.4, "a", 0), (10.2, 8.4, "c", 0), (4.4, 9.2, "a", 0), (.2, 9.6, "c", 0), (-14.8, 1.8, "b", 0), (-13.0, -3.6, "a", 0), (-7.9, -9.2, "b", 0), (-12.2, 7.6, "c", 0)): g("grass_" + k, x, z, int(r.integers(0, 360)), y)
    p("hero", 1.0, -.1); p("fisher_wife", -2.6, -2.0); p("old_fisher", 6.1, -3.35, T); p("lookout", 2.9, 7.7)


def village():
    """the whole harbour map at its real cells (rows and buildings of release/opening-v1); decoration follows the design notes"""
    C = .85; d = json.loads(subprocess.run(["git", "show", "origin/release/opening-v1:data/maps/harbor.json"], capture_output=True).stdout.decode("utf8")); R = d["rows"]; W, Hh = len(R[0]), len(R); X = lambda c: (c - 32) * C; Z = lambda c: (c - 17) * C; r = np.random.default_rng(8)
    col = {"^": ("5f6a3c", .51), '"': ("6b7440", 0), "v": ("5a4a30", .01), ".": ("8a7450", 0), "=": ("85806c", 0), ":": ("85806c", 0), ",": ("a89468", 0), "%": ("6b6152", .3)}; kind = lambda q, c, y: q if q in col else "~" if q == "~" else ("." if q in "EB" else ('"' if c < 41 else ","))
    for y, row in enumerate(R):
        k = [kind(q, c, y) for c, q in enumerate(row)]; k = ["~" if (c >= 49 and 18 <= y <= 19) or (c >= 55 and 27 <= y <= 28) or (c > 56 and q in ",") else q for c, q in enumerate(k)]; a = 0
        for c in range(1, W + 1):
            if c == W or k[c] != k[a]:
                if k[a] != "~": n = k[a] != "%"; land(X(a) if a else -60, Z(y) if y or not n else -60, X(c), Z(y + 1) if y < Hh - 1 or not n else 60, col[k[a]][1], col[k[a]][0])
                a = c
    f = lambda n, x, z, w, h, **kw: g(n, X(x + w / 2), Z(z + h / 2), **kw)
    f("shop", 12, 11, 9, 4); f("chen", 34, 11, 7, 4, y=.51); land(X(33), Z(8), X(41.6), Z(15.35), .51, "747540"); g("stone_steps_b", X(37.5), Z(15.35) + .45); f("net_shed", 42, 10, 8, 4); f("zheng", 20, 23, 7, 4); f("zhou", 32, 23, 5, 3); f("shrine", 9, 22, 7, 5); f("wang", 3, 14, 5, 4); f("shop_stall", 16, 15, 3, 1.6); f("banyan", 27, 13.4, 2, 1); f("well", 31, 18, 1, 1); f("stone_pier", 49, 18, 12, 2); f("wood_jetty", 55, 27, 6, 2); f("lamp_post", 61, 18, 1, 1); f("fishing_boat_a", 54, 23, 5, 1, y=SEA); f("fishing_boat_b", 55, 16, 5, 1, y=SEA)
    for n, x, y, a in (("laundry", 37.5, 26.3, 3), ("crutch_rack", 36.0, 15.4, 0), ("fish_rack", 22, 28, -6), ("net_rack_a", 43, 15.2, 4), ("net_rack_b", 45, 15.6, -5), ("net_rack_c", 47, 15.1, 0), ("float_pile", 50.3, 13, 30), ("creel_b", 53.6, 18.0, 10), ("rope_coil", 55, 18.8, 0), ("lamp_oil", 59.8, 18, 0), ("creel_c", 53.8, 28.2, 20), ("stone_lamp", 11.6, 27.8, 0), ("stone_lamp", 14.4, 27.8, 0), ("crate_b", 46.2, 20.2, 10), ("crate_a", 19.6, 15.6, 12), ("creel_a", 7, 20, 0), ("tree_pine_windswept", 50.6, 7.4, 0), ("tree_pine", 41, 7, 10), ("tree_pine", 52.4, 31.2, 60), ("tree_chinaberry", 19, 7, 0), ("tree_chinaberry", 10, 8, 60), ("tree_tallow", 31.6, 6, 40), ("tree_tallow", 2, 11, 0), ("tree_chinaberry", 1, 26, 90), ("tree_chinaberry", 38.8, 22.6, 20)): g(n, X(x + .5), Z(y + .5), a)
    for i, x in enumerate(np.arange(1, 40, 3.1)): g(("bush_a", "bush_b")[i % 2] if 7 < x < 17 or 19 < x < 26 else ("bamboo_b", "bamboo_a", "bamboo_b", "bamboo_c")[i % 4], X(x), Z(33.6 + .5 * np.sin(i * 2.1)), int(r.integers(-15, 15)))
    for i, (x, y) in enumerate(((3, 6), (6, 7.4), (0.6, 8.6), (23, 6.4), (25.4, 7.6), (36, 7.6), (38.2, 9.0), (9.4, 13), (10.4, 11.2), (39.6, 25), (7.6, 24), (18.2, 25.6))): g(("bamboo_a", "bamboo_b", "bamboo_c")[i % 3], X(x), Z(y), int(r.integers(0, 360)) if i % 3 != 1 else 0)
    for i, x in enumerate(range(41, 49, 2)): g(("fence_a", "fence_b")[i % 2] if i < 3 else "fence_gap", X(x + 1), Z(9.5))
    for i, (x, y, a) in enumerate(((9.5, 29.6, 0), (12, 29.7, 0), (17, 30.5, 0), (19.6, 30.6, 0), (27, 30.6, 0), (29.6, 30.5, 0), (18.6, 27, 90), (1.2, 18.4, 0))): g(("fence_a", "fence_b")[i % 2], X(x), Z(y), a)
    for i in range(150):                                                                                 # tufts and bushes on the green cells, thick along the edges
        x, y = int(r.integers(0, 48)), int(r.integers(4, 34))
        if R[y][x] != '"': continue
        edge = any(R[min(max(y + b, 0), Hh - 1)][min(max(x + a, 0), W - 1)] not in '"^T' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if edge or r.random() < .45: g(("grass_a", "grass_c", "grass_b", "bush_a", "grass_a", "bush_b")[int(r.integers(6 if not edge else 3))], X(x + r.random()), Z(y + r.random()), int(r.integers(0, 360)))
    for n, x, y in (("hero", 29.6, 22), ("fisher_wife", 27.6, 28), ("old_fisher", 50.6, 18.6), ("lookout", 56.4, 27.6)): p(n, X(x), Z(y + .5))


M = {"batch": (batch, "preview_houses", lambda: 1440 / K / 2, (-1.2, 2.3, -.6), "2560x1440"), "close": (batch, "preview_houses_close", lambda: 1080 / K / 3, (1.3, 1.6, 1.35), "1920x1080"), "map": (village, "preview_map", lambda: 1200 / K, (.2, 1.5, .3), "2400x1200")}
if __name__ == "__main__":
    f, n, s, c, res = M[sys.argv[1]]; f(); shot(f"out/models/{n}.png", s(), c, res)
