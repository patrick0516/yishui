# -*- coding: utf-8 -*-
"""Effect layers of Pei Zhao's two moves, without the figure, hard-edged pixels (alpha 0 or 255), no outline.
out/fx/fx_*_blade, fx_hengdao_spray: 160x112 cells, pivot (80, 103) = the same foot point as the figure, same pixel size, one cell for each cell of the move, so both play with the same frame list.
out/fx/fx_*_spark: square cells centred on the point that is struck, started by the game at contact and placed on the one who is struck (offset_from_feet: from the attacker, side view, target one step away). The timing is in out/fx/fx.json."""
import json, os
import numpy as np
from PIL import Image
from people_px import H2
W, H, OX, OY = 160, 112, 56, 24; OUT = "out/fx"; DIRS = ("side", "down", "up")
FROST = ("f7f8f2", "d3e2e2", "9dbabd", "5f858b"); WAVE = ("f7f8f2", "cfe0dc", "8fb3b0", "5a8588", "36595f"); FIRE = ("fff6dc", "ffd98a", "e0a348", "b8562f", "6e2a20"); SMOKE = ("b9bdb8", "868b89")
# the order the cells are played in at 12 per second: cells are held to make the wind-up and the blow readable; contact = position in this list
PLAY = dict(jianzhu=([0, 1, 1, 1, 2, 3, 3, 4, 5, 5], 4), hengdao=([0, 1, 1, 2, 2, 2, 3, 4, 4, 5, 6, 6, 7], 7)); FPS = 12


def new(w=W, h=H): return np.zeros((h, w, 4), np.uint8)


def px(c, x, y, col, s=1, o=(OX, OY)):
    for i in range(s):
        for j in range(s):
            u, v = round(x) + o[0] + i, round(y) + o[1] + j
            if 0 <= u < c.shape[1] and 0 <= v < c.shape[0]: c[v, u] = (*H2(col), 255)


def up(c, cy):
    """seen from behind: left and right change, near becomes far (above the hand line instead of below it)"""
    r = new(); ys, xs = np.where(c[..., 3] > 0)
    for y, x in zip(ys, xs):
        u, v = (48 - (x - OX)) + OX, 2 * (cy + OY) - y
        if 0 <= u < W and 0 <= v < H: r[v, u] = c[y, x]
    return r


def glint(c, x, y, r):
    for k in range(-r, r + 1): px(c, x + k, y, FROST[0 if abs(k) < 2 else 1 if abs(k) < r else 2]); px(c, x, y + k, FROST[0 if abs(k) < 2 else 1 if abs(k) < r else 2])


# ---------------------------------------------------------------- Trimming the Wick: one thin level line, gone at once
def line(c, x0, x1, y, bow, life):
    """x0 -> x1 = the way of the cut; life 0 whole, 1 breaking up, 2 a few bits"""
    n = abs(x1 - x0); s = 1 if x1 > x0 else -1; rng = np.random.default_rng(3)
    for i in range(n + 1):
        t = i / n; yy = y + bow * (1 - (2 * t - 1) ** 2); x = x0 + s * i
        if life == 0:
            px(c, x, yy, FROST[0] if .12 < t < .97 else FROST[2] if t < .06 else FROST[1])
            if .3 < t < .9: px(c, x, yy + 1, FROST[1] if .5 < t < .84 else FROST[2])
        elif life == 1 and t > .3 and (i // 5) % 3 != 1: px(c, x, yy, FROST[1] if t > .7 else FROST[2])
        elif life == 2 and t > .5 and i % 11 < 2: px(c, x, yy + rng.integers(-1, 2), FROST[2])


def jianzhu(d):
    L = [new() for _ in range(6)]
    if d == "side": glint(L[1], 32, 54, 4); [line(L[f], 14, 98, 49, 2, f - 2) for f in (2, 3, 4)]
    else:
        g = (29, 55); [line(L[f], 40, -44, 52, 2, f - 2) for f in (2, 3, 4)]
        if d == "up": L = [up(a, 54) for a in L]; g = (12, 52)
        glint(L[1], *g, 4)
    return L


# ---------------------------------------------------------------- Breaking the Wave: a broad level sweep, white crest outside, sea-green inside, torn like foam
def crest(c, a0, a1, th, cx, cy, rx, ry, torn):
    """a0 -> a1 in degrees, 180 = behind / his right, 270 = towards the camera, 360 = in front / his left"""
    rng = np.random.default_rng(7); N = 900; gap = rng.random(60)
    for i in range(N):
        t = i / (N - 1); a = np.radians(a0 + (a1 - a0) * t); w = th * t ** .8 * min(1, (1 - t) / .1 + .15); foam = 1.6 * max(0, np.sin(t * 34)) * t
        for r in np.arange(-foam, w, .4):
            q = r / max(w, .1); g = gap[int(t * 59)]
            if torn and (g < torn or q > 1 - torn): continue
            if q > .55 and int(t * 40) % 4 == 0: continue                                              # streaks of water on the inner side
            k = 0 if r < max(1.1, w * .2) else 1 if q < .42 else 2 if q < .7 else 3 if q < .88 else 4
            f = 1 - r / rx; px(c, cx + np.cos(a) * rx * f, cy - np.sin(a) * (ry - r * .8), WAVE[k + (1 if torn > .3 and k < 4 else 0)])


GEO = dict(side=(26, 52, 58, 15), down=(24, 52, 56, 20))


def hengdao(d):
    L = [new() for _ in range(8)]; q = GEO["side" if d == "side" else "down"]
    crest(L[3], 178, 294, 13, *q, 0); crest(L[4], 205, 366, 17, *q, 0); curl(L[4], q, 366); crest(L[5], 262, 388, 9, *q, .3); crest(L[6], 330, 400, 4, *q, .5)
    if d == "up": L = [up(a, q[1]) for a in L]
    glint(L[2], *dict(side=(-18, 61), down=(-16, 63), up=(65, 64))[d], 3); return L


def curl(c, q, a1):
    """the lip of the wave: the head of the sweep rolls over inwards"""
    cx, cy, rx, ry = q; a = np.radians(a1 - 5); x, y = cx + np.cos(a) * rx, cy - np.sin(a) * ry
    for i in range(60):
        u = i / 59; b = np.radians(-60 + 285 * u); r = 7.5 * (1 - .45 * u); x1, y1 = x - 7 + np.cos(b) * r, y - 3 - np.sin(b) * r * .8
        px(c, x1, y1, WAVE[0 if u < .75 else 1], 2 if u < .7 else 1)
        if u < .6: px(c, x - 7 + np.cos(b) * (r - 2.2), y - 3 - np.sin(b) * (r - 2.2) * .8, WAVE[2])


def spray(d):
    """drops torn off the crest: they leave along the sweep, rise and fall"""
    L = [new() for _ in range(8)]; cx, cy, rx, ry = GEO["side" if d == "side" else "down"]; rng = np.random.default_rng(11)
    for i in range(54):
        a = np.radians(rng.uniform(235, 376)); born = 3 if a < np.radians(285) else 4; x, y = cx + np.cos(a) * rx, cy - np.sin(a) * ry; sp = rng.uniform(3, 9); vx, vy = -np.sin(a) * sp + np.cos(a) * 2.5, -rng.uniform(1.5, 5.5); big = rng.random()
        for f in range(born, 8):
            t = f - born; u, v = x + vx * t * .8, y + vy * t + 1.5 * t * t
            if t > 3 or v > 79: break
            s = 2 if big > .4 and t < 3 else 1; px(L[f], u, v, WAVE[min(3, (big < .4) + t)], s)
            if t == 1 and big > .3: px(L[f], u - np.sign(vx), v + 1, WAVE[3])
    if d == "up":
        R = [new() for _ in L]
        for a, r in zip(L, R):
            for y, x in zip(*np.where(a[..., 3] > 0)):
                u = 48 - (x - OX) + OX; v = y - 2 * round(ry * .55)
                if 0 <= u < W and 0 <= v < H: r[v, u] = a[y, x]
        return R
    return L


# ---------------------------------------------------------------- where the blade meets steel
def spark(n, count, flat, seed, cold):
    """n = cell size; flat < 1: the burst is wider than high; cold = share of frost-white sparks"""
    rng = np.random.default_rng(seed); o = (n // 2, n // 2); L = [new(n, n) for _ in range(6)]; R = n / 2 - 2
    P = [((i + rng.uniform(-.35, .35)) / count * 2 * np.pi, rng.uniform(.45, 1.), rng.random() < cold, rng.random()) for i in range(count)]
    for k in range(-(n // 5), n // 5 + 1): px(L[0], k, 0, FIRE[0 if abs(k) < n // 8 else 1], 1, o); px(L[0], 0, round(k * .7), FIRE[0 if abs(k) < n // 8 else 1], 1, o)
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) < 4: px(L[0], i, j, FIRE[0], 1, o)
            if abs(i) + abs(j) < 2: px(L[1], i, j, FIRE[0], 1, o)
    for a, v, w, z in P:
        for f, (r0, r1, tone) in enumerate(((.12, .34, 0), (.22, .66, 0), (.5, .86, 1), (.8, .93, 2), (.93, .97, 3))):
            if f == 4 and z < .5 or f == 3 and z < .25: continue
            for r in np.arange(r0, r1, .03):
                x, y = np.cos(a) * r * v * R, np.sin(a) * r * v * R * flat + (max(0, f - 1) ** 2) * n / 70; k = min(4, tone + (r < (r0 + r1) / 2)); px(L[f], x, y, FROST[min(3, k)] if w else FIRE[k], 1, o)
    if n == 48:                                                                                      # the cut wick: one ember drops, a thread of smoke stays
        for f in (2, 3, 4, 5): px(L[f], 1, (f - 1) ** 2, FIRE[f - 1], 2 if f < 5 else 1, o)
        for f in (3, 4, 5):
            for k in range(6 + 4 * (f - 3)):
                if (k + f) % 4 or f < 5: px(L[f], round(1.6 * np.sin(k * .7 + f)), -k - 2 * (f - 3), SMOKE[k % 5 > 2 or f == 5], 1, o)
    else:
        for i in range(9): px(L[5], rng.integers(-22, 23), rng.integers(4, 16), WAVE[2 + i % 2], 1, o)
    return L


def sheet(name, L, cols):
    h, w = L[0].shape[:2]; im = Image.new("RGBA", (w * cols, h * -(-len(L) // cols))); [im.paste(Image.fromarray(a), (i % cols * w, i // cols * h)) for i, a in enumerate(L)]; im.save(f"{OUT}/{name}.png")
    for i, a in enumerate(L):
        e = a[..., 3]; bad = [k for k, v in (("left", e[:, 0].any()), ("right", e[:, -1].any()), ("top", e[0].any()), ("bottom", e[-1].any())) if v]
        if bad: print("bad", name, i, bad)


LAY = {"fx_jianzhu_blade": ("jianzhu", jianzhu, 6), "fx_hengdao_blade": ("hengdao", hengdao, 8), "fx_hengdao_spray": ("hengdao", spray, 8)}
SPK = {"fx_jianzhu_spark": ("jianzhu", (48, 13, .7, 5, .25), dict(side=[74, 50])), "fx_hengdao_spark": ("hengdao", (64, 26, .55, 9, .6), dict(side=[78, 50]))}


def main():
    os.makedirs(OUT, exist_ok=True); J = {}
    for name, (sk, fn, k) in LAY.items():
        sheet(name, [a for d in DIRS for a in fn(d)], k); seq, hit = PLAY[sk]
        J[name] = dict(image=name + ".png", frame_width=W, frame_height=H, hframes=k, vframes=3, pivot=dict(x=80, y=103), attach="caster", body="skill_" + sk, animations={d: dict(frames=[i + k * j for i in seq], fps=FPS, loop=False, depth="behind" if d == "up" else "front") for j, d in enumerate(DIRS)})
    for name, (sk, arg, at) in SPK.items():
        sheet(name, spark(*arg), 6); n = arg[0]
        J[name] = dict(image=name + ".png", frame_width=n, frame_height=n, hframes=6, vframes=1, pivot=dict(x=n // 2, y=n // 2), attach="target", body="skill_" + sk, start_seconds=round(PLAY[sk][1] / FPS, 3),
                       offset_from_feet={d: [x - 24, y - 79] for d, (x, y) in at.items()}, animations={"all": dict(frames=list(range(6)), fps=15, loop=False)})
    json.dump(dict(effects=J), open(f"{OUT}/fx.json", "w", encoding="utf-8", newline="\n"), indent=1)


if __name__ == "__main__": main()
