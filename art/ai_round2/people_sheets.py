# -*- coding: utf-8 -*-
"""People, batch 3: writes the sheets. out/actors/<id>.png + .json = 48x80 cells (idle, walk; Pei Zhao also carry and kneel, his batch-2 frames 0-23 are kept as they are);
out/actors/<id>_wide.png = 96x80 cells, pivot (48, 79), for poses that reach outside 48 columns (attack, hit, down, battle_idle). out/people/<id>*.png = single figures for previews."""
import json, os
import numpy as np
from PIL import Image
import people_anim as A2
import people_fight as PF
import people_folk as FK
W, H, OUT = 48, 80, "out/actors"; DIRS = ("side", "down", "up"); img = Image.fromarray


def atlas(L, w): im = Image.new("RGBA", (w * 8, H * -(-len(L) // 8))); [im.paste(img(a), (i % 8 * w, i // 8 * H)) for i, a in enumerate(L)]; return im


def write(n, base, wide):
    """base / wide: [(animation name, fps, loop, [frames])]"""
    an = {}; L = []; M = []
    for nm, fps, loop, fr in base: an[nm] = dict(frames=list(range(len(L), len(L) + len(fr))), fps=fps, loop=loop); L += fr
    for nm, fps, loop, fr in wide:
        an[nm] = dict(image=f"{n}_wide.png", frame_width=96, frame_height=H, hframes=8, pivot=dict(x=48, y=79), frames=list(range(len(M), len(M) + len(fr))), fps=fps, loop=loop); M += fr
    for k in [k for k in an if k.endswith("_side")]: an[k[:-5]] = an[k]                               # side = the name without a direction, as the game uses now
    if "down" in an: an["fall"] = an["down"]
    atlas(L, W).save(f"{OUT}/{n}.png")
    if M: atlas(M, 96).save(f"{OUT}/{n}_wide.png")
    json.dump(dict(image=f"{n}.png", frame_width=W, frame_height=H, hframes=8, vframes=-(-len(L) // 8), facing="right", pivot=dict(x=24, y=79), animations=an), open(f"{OUT}/{n}.json", "w", encoding="utf-8", newline="\n"), indent=1)
    return L, M, an


def fighter(n, acts=True):
    D = PF.draw; hero = n == "hero"
    base = [(f"{a}_{d}", fps, True, [A2.hero(d, a == "walk", f) if hero else D(n, d, a, f, False) for f in range(4)]) for a, fps in (("idle", 3), ("walk", 8)) for d in DIRS]
    if hero: base += [(f"carry_idle_{d}", 3, True, [D(n, d, "carry_idle", f, False) for f in (0, 1)]) for d in DIRS] + [(f"carry_walk_{d}", 6, True, [D(n, d, "carry_walk", f, False) for f in range(4)]) for d in DIRS] + [(f"kneel_{d}", 2, True, [D(n, d, "kneel", f, False) for f in (0, 1)]) for d in ("side", "down")]
    wide = [(f"{a}_{d}", fps, False, [D(n, d, a, f) for f in range(k)]) for a, k, fps in PF.ACTS for d in DIRS]
    if n in ("hero", "xiaoqi"): wide += [(f"battle_idle_{d}", 3, True, [D(n, d, "ready", f) for f in (0, 1)]) for d in DIRS]
    return write(n, base, wide)


def villager(n):
    base = [(f"{a}_{d}", 3 if a == "idle" else 6 if n == "old_wang" else 8, True, [FK.person(n, d, a == "walk", f) for f in range(4)]) for a in ("idle", "walk") for d in DIRS]
    if n == "stranger": base.append(("squat_side", 2, True, [FK.squat(0), FK.squat(1)]))
    return write(n, base, [])


FIGHT = ("hero", "pirate_blade", "pirate_fork", "xiaoqi")
OLD = ("fisher_wife", "old_fisher", "lookout")


BAD = []


def check(n, L, M, an):
    for tag, F, w in ((n, L, 48), (n + "_wide", M, 96)):
        for i, a in enumerate(F):
            q = a[..., 3]; bad = [t for t, v in (("floating", not q[79].any()), ("left", q[:, 0].any()), ("right", q[:, -1].any()), ("top", q[0].any()), ("alpha", not set(np.unique(q)) <= {0, 255})) if v]
            if bad: BAD.append((tag, i, bad, [k for k, v in an.items() if i in v["frames"] and ("image" in v) == (w == 96)]))


if __name__ == "__main__":
    R = {n: fighter(n) for n in FIGHT}; R |= {n: villager(n) for n in FK.FOLK}; col = {}
    for n, (L, M, an) in R.items():
        pick = L[4]; img(pick).save(f"out/people/{n}.png") if n != "hero" else None
        q = np.concatenate([x.reshape(-1, 4) for x in L + M]); col[n] = len(np.unique(q[q[:, 3] > 0], axis=0)); print(n, "frames", len(L), len(M), "height", 80 - np.where(pick[..., 3].any(1))[0][0], "colours", col[n])
    for n, r in R.items(): check(n, *r)
    print(*BAD, sep="\n"); print("bad frames", len(BAD))
    bg = (120, 116, 78, 255)
    # line-up: every person, front / side / back
    N = ["hero", *OLD, *FK.FOLK, *FIGHT[1:]]; S = {n: Image.open(f"{OUT}/{n}.png").convert("RGBA") for n in N}; cell = lambda s, i: s.crop((i % 8 * W, i // 8 * H, i % 8 * W + W, i // 8 * H + H))
    c = Image.new("RGBA", (W * 21, H * 2 + 4), bg)
    for k, n in enumerate(N):
        for j, i in enumerate((4, 0, 8)): c.alpha_composite(cell(S[n], i), ((k % 7 * 3 + j) * W, k // 7 * (H + 4)))
    c.resize((c.width * 3, c.height * 3), 0).convert("RGB").save("out/people/batch3_stand.png")
    # action overview of the four who fight: one row per direction
    c = Image.new("RGBA", (96 * 9, H * 12), bg)
    for k, n in enumerate(FIGHT):
        for j, a in enumerate(R[n][1][:27]):
            act, off = (0, j) if j < 12 else (1, j - 12) if j < 18 else (2, j - 18); m = (4, 2, 3)[act]; c.alpha_composite(img(a), (((0, 4, 6)[act] + off % m) * 96, (k * 3 + off // m) * H))
    c.resize((c.width * 2, c.height * 2), 0).convert("RGB").save("out/people/batch3_fight.png")
    # walking and Pei Zhao's extra poses
    V = [*FK.FOLK, *FIGHT[1:]]; c = Image.new("RGBA", (W * 24, H * 7), bg)
    for k, n in enumerate(V):
        for j in range(12): c.alpha_composite(cell(S[n], 12 + j), ((k % 2 * 12 + j) * W, k // 2 * H))
    x = 12 * W
    for a in R["stranger"][0][24:]: c.alpha_composite(img(a), (x, 4 * H)); x += W
    for j, a in enumerate(R["hero"][0][24:46]): c.alpha_composite(img(a), (j % 24 * W, 5 * H))
    for j, a in enumerate(R["hero"][1][27:33]): c.alpha_composite(img(a), (j * 96, 6 * H))
    c.resize((c.width * 2, c.height * 2), 0).convert("RGB").save("out/people/batch3_walk.png")
