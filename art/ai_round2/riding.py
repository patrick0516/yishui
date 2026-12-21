# -*- coding: utf-8 -*-
"""Riding sprites for the three constables (art_list: 沈鐸 / 褚六 / 馬平 騎馬 4 方向 × 4).
Composites each character's own idle frame onto the horse sheet (horse_sprite.py), frame by frame:
- the saddle is found per frame from the red saddle-cloth pixels, so the rider bobs with the horse;
- upper body = character rows 0..WAIST, legs = rows WAIST..feet squeezed to LEG px and hung below the seat;
- side and back: rider over the horse; front: horse drawn over the rider so the head and neck cover the rider's middle.
-> out/sprites/actors/<id>_ride.png/.json (96x128 frames), preview out/preview/riding.png"""
import json
import numpy as np
from PIL import Image

A = "out/sprites/actors"
RIDERS = {"xiaoqi": "black", "zhu_liu": "brown", "ma_ping": "grey"}
CLOTH = np.array([150, 52, 44])
LEG = 20
FW, FH, OY = 96, 128, 32      # taller cell than the horse: the rider sticks out above; horse drawn 32 px down


def frames(path, fw, fh):
    im = Image.open(path).convert("RGBA")
    return [im.crop((c * fw, r * fh, (c + 1) * fw, (r + 1) * fh)) for r in range(im.height // fh) for c in range(im.width // fw)]


def seat(hf):
    a = np.array(hf).astype(int)
    m = (np.abs(a[..., :3] - CLOTH).sum(-1) < 40) & (a[..., 0] - a[..., 1] > 70) & (a[..., 3] > 0)
    ys, xs = np.where(m)
    return (xs.min() + xs.max()) // 2, ys.min()


def rider_parts(cf):
    a = np.array(cf)
    ys, xs = np.where(a[..., 3] > 0)
    top, feet = ys.min(), ys.max()
    waist = top + int((feet - top) * 0.55)
    up = cf.crop((0, top, 64, waist))
    legs = cf.crop((0, waist, 64, feet + 1)).resize((64, LEG), Image.NEAREST)
    return up, legs


def ride(cid, coat):
    cj = json.load(open(f"{A}/{cid}.json", encoding="utf-8"))
    cfr = frames(f"{A}/{cid}.png", 64, 96)
    hj = json.load(open(f"{A}/horse_{coat}.json", encoding="utf-8"))
    hfr = frames(f"{A}/horse_{coat}.png", FW, FW)
    out, anims = [], {}
    for view in ("side", "down", "up"):
        cf = cfr[cj["animations"][f"idle_{view}"]["frames"][0]]
        up, legs = rider_parts(cf)
        for kind, src in (("ride", f"walk_{view}"), ("ride_idle", f"idle_{view}")):
            idx = []
            for hi in hj["animations"][src]["frames"]:
                hf0 = hfr[hi]
                hf = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); hf.alpha_composite(hf0, (0, OY))
                sx, sy = seat(hf)
                if view == "side": sy -= 4          # seat sits on top of the cloth
                elif view == "down": sy -= 14      # 3/4 top-down: the seat reads higher than the head of the horse
                else: sy -= 3
                f = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
                rx = sx - 32 + (2 if view == "side" else 0)
                rider = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
                rider.alpha_composite(legs, (rx + (3 if view == "side" else 0), sy))
                rider.alpha_composite(up, (rx, sy - up.height + 2))
                if view == "down":
                    f.alpha_composite(rider); f.alpha_composite(hf)
                else:
                    f.alpha_composite(hf); f.alpha_composite(rider)
                idx.append(len(out)); out.append(f)
            anims[f"{kind}_{view}"] = {"frames": idx, "fps": hj["animations"][src]["fps"], "loop": True}
    anims["ride"] = dict(anims["ride_side"]); anims["ride_idle"] = dict(anims["ride_idle_side"])
    cols = 8; rows = (len(out) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * FW, rows * FH), (0, 0, 0, 0))
    for i, f in enumerate(out): sheet.alpha_composite(f, ((i % cols) * FW, (i // cols) * FH))
    sheet.save(f"{A}/{cid}_ride.png")
    json.dump({"image": f"{cid}_ride.png", "frame_width": FW, "frame_height": FH, "hframes": cols, "vframes": rows,
               "facing": "right", "pivot": {"x": hj["pivot"]["x"], "y": hj["pivot"]["y"] + OY, "note": "horse hooves; cell is 96x128 so the rider fits"}, "animations": anims,
               "frame_index_formula": "index = row * hframes + column",
               "_source": f"riding.py: {cid}.png idle frames on horse_{coat}.png"},
              open(f"{A}/{cid}_ride.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return [out[anims[k]["frames"][0]] for k in ("ride_side", "ride_down", "ride_up")] + [out[anims["ride_side"]["frames"][2]]]


if __name__ == "__main__":
    rows = [ride(c, k) for c, k in RIDERS.items()]
    pv = Image.new("RGBA", (4 * FW, len(rows) * FH), (200, 190, 160, 255))
    for r, row in enumerate(rows):
        for c, f in enumerate(row): pv.alpha_composite(f, (c * FW, r * FH))
    pv.resize((pv.width * 3, pv.height * 3), Image.NEAREST).save("out/preview/riding.png")
