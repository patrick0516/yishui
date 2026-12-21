# -*- coding: utf-8 -*-
"""People, batch 6: writes Pei Zhao at his height (hero_prime, hero_night) and the prologue effects.
out/actors/hero_prime(.png/.json/_wide.png), hero_night(...) = same layout as the other fighters.
out/fx/prime/*.png + prime_fx.json = effect sheets: one row per direction (side, down, up), one column per body cell; the animation frames follow the body's play order."""
import json, os
import numpy as np
from PIL import Image
import people_fight as PF
import people_sheets as SH
import people_prime as PP
OUT = "out/fx/prime"; DIRS = ("side", "down", "up"); FPS = 12
NOTE = dict(wudeng="the body thins out and is gone on play positions 2-3 (an empty cell); the program may move him there, up to 2 m, and he cuts from where he lands",
            duanjiang="the gold wave is 斷浪 drawn in gold; the second contact is the river cut: a line straight down the screen, water thrown up either side",
            wandeng="the lamps are drawn in the effect; in a scene with real lamps the program may hide them on the frames where these go to smoke (body cells 3-5); show fx_wandeng_closeup before it, full screen width, on a dark band",
            yishui_yiqu="a dash: the streak runs 120 px (about 3 m) behind where he stands on body cell 2; move the actor forward that far on that cell, the streak stays where it is drawn",
            yishui_han="cold wind from behind, a frost-white cut, white specks falling")


def sheet(name, L, cols):
    h, w = L[0].shape[:2]; im = Image.new("RGBA", (w * cols, h * -(-len(L) // cols))); [im.paste(Image.fromarray(a), (i % cols * w, i // cols * h)) for i, a in enumerate(L)]; im.save(f"{OUT}/{name}.png")
    for i, a in enumerate(L):
        e = a[..., 3]; bad = [k for k, v in (("left", e[:, 0].any()), ("right", e[:, -1].any()), ("top", e[0].any()), ("bottom", e[-1].any()), ("alpha", not set(np.unique(e)) <= {0, 255})) if v]
        if bad and not name.endswith("closeup"): BAD.append((name, i, bad))
    return w, h


BAD = []


def actors():
    R = {}
    for n in ("hero_prime", "hero_night"):
        D = PF.draw
        base = [(f"{a}_{d}", fps, True, [D(n, d, a, f, False) for f in range(4)]) for a, fps in (("idle", 3), ("walk", 8)) for d in DIRS]
        wide = [(f"{a}_{d}", fps, False, [D(n, d, a, f) for f in range(k)]) for a, k, fps in PF.ACTS for d in DIRS]
        wide += [(f"battle_idle_{d}", 3, True, [D(n, d, "ready", f) for f in (0, 1)]) for d in DIRS]
        wide += [(f"skill_{k}_{d}", FPS, False, [D(n, d, "skill_" + k, f) for f in range(max(q) + 1)], q) for k, (q, _) in PP.PLAY.items() if PP.WHO[k] == n for d in DIRS]
        R[n] = SH.write(n, base, wide)
    return R


def effects():
    os.makedirs(OUT, exist_ok=True); J = {}
    for k, fn in PP.FXS.items():
        L = [a for d in DIRS for a in fn(d)]; n = len(L) // 3; w, h = sheet("fx_" + k, L, n); _, _, ox, oy = PP.CELL[PP.KIND.get(k, "std")]; seq, hits = PP.PLAY[k]
        J["fx_" + k] = dict(name=PP.NAME[k], image=f"fx_{k}.png", frame_width=w, frame_height=h, hframes=n, vframes=3, pivot=dict(x=ox + 24, y=oy + 79), attach="caster", actor=PP.WHO[k], body=f"skill_{k}",
                            contact_play_positions=hits, contact_seconds=[round(i / FPS, 3) for i in hits], note=NOTE.get(k, ""),
                            animations={d: dict(frames=[i + n * j for i in seq], fps=FPS, loop=False, depth="behind" if d == "up" else "front") for j, d in enumerate(DIRS)})
    L = PP.fx_seal(); sheet("fx_seal", L, 8)
    J["fx_seal"] = dict(name="封燈", image="fx_seal.png", frame_width=32, frame_height=48, hframes=8, vframes=1, pivot=dict(x=16, y=46), attach="caster", offset_from_feet=[0, -70],
                        note="a move being sealed: the lamp over his head gutters and goes out (frames 0-5), then the smoke (6-7); hold the last frame or let it fade", animations={"all": dict(frames=list(range(8)), fps=8, loop=False)})
    L = PP.fx_fear(); sheet("fx_fear", L, 4)
    J["fx_fear"] = dict(name="恐懼", image="fx_fear.png", frame_width=48, frame_height=48, hframes=4, vframes=1, pivot=dict(x=24, y=47), attach="target", offset_from_feet=[0, -24],
                        note="shiver lines and a sweat drop; the program also shakes the actor ±1 px each frame and backs him off a step", animations={"all": dict(frames=list(range(4)), fps=6, loop=True)})
    L = PP.closeup(); sheet("fx_wandeng_closeup", L, 6)
    J["fx_wandeng_closeup"] = dict(name="萬燈俱滅・特寫", image="fx_wandeng_closeup.png", frame_width=480, frame_height=180, hframes=6, vframes=1, pivot=dict(x=240, y=90), attach="screen",
                                   note="cut-in across the middle of the screen before the great move lands; scale to the screen width (whole-number scale), dark band, transparent above and below on the first and last frame",
                                   animations={"all": dict(frames=[0, 1, 1, 1, 2, 2, 3, 3, 4, 4, 5], fps=FPS, loop=False)})
    old = json.load(open("out/fx/fx.json", encoding="utf-8"))["effects"]
    for i, name in enumerate(("fx_jianzhu_blade", "fx_hengdao_blade", "fx_hengdao_spray")):           # the 白沙澳 broken moves: same shape, grey smoke, holes in it
        a = np.array(Image.open(f"out/fx/{name}.png").convert("RGBA")); g = PP.smoke(a, seed=i); Image.fromarray(g).save(f"{OUT}/{name}_smoke.png")
        J[name + "_smoke"] = {**old[name], "image": f"{name}_smoke.png", "note": f"{name} in grey smoke, for the moves he can no longer finish (封燈餘毒); file lives in out/fx/prime"}
    json.dump(dict(effects=J), open(f"{OUT}/prime_fx.json", "w", encoding="utf-8", newline="\n"), indent=1)
    return J


if __name__ == "__main__":
    R = actors()
    for n, r in R.items(): SH.check(n, *r); print(n, "frames", len(r[0]), len(r[1]), "anims", len(r[2]))
    SH.BAD[:] = [b for b in SH.BAD if not (b[2] == ["floating"] and all(any(m in a for m in ("wudeng", "wandeng", "yiqu")) for a in b[3]))]   # he has vanished or is fading out there, on purpose
    J = effects(); print("effects", len(J))
    print(*SH.BAD, *BAD, sep="\n"); print("bad frames", len(SH.BAD) + len(BAD))
