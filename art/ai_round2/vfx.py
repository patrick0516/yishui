# -*- coding: utf-8 -*-
"""Battle effects (28 horizontal sprite strips, played left->right at 12 fps) and 8 status icons (16x16).
Procedural pixel art (no AI model): ink-and-lamplight look, shared palette, drawn at 4x then box-downscaled and snapped.
Effects whose motion has a direction are drawn going right (the game mirrors them)."""
import os, sys, math, random, json
from PIL import Image, ImageDraw, ImageFilter, ImageChops

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from actors import P
from pixelize import snap, PAL

OUT = os.path.join(D, "out", "vfx")
S = 4  # supersample

WHITE = (250, 244, 226); GOLD = P["gold"]; LAMP = P["lamp"]; RED = P["pirate_red"]; CANDLE = P["candle"]
INK = P["ink"]; FROST = P["frost"]; SEA = P["seablue"]; SEA_D = P["seablue_sh"]; JADE = P["jade"]; TEAL = P["teal_hi"]
EMBER = (230, 104, 40); SMOKE = (70, 74, 84); SMOKE_L = (120, 124, 130); DUST = (176, 158, 120)
VFX_PAL = sorted(set(PAL) | {WHITE, EMBER, SMOKE, SMOKE_L, DUST, (255, 214, 120), (180, 220, 236), (120, 170, 196)})


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def ell(self, cx, cy, rx, ry, c, a=255):
        self.d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=tuple(c) + (a,))

    def poly(self, pts, c, a=255):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=tuple(c) + (a,))

    def line(self, pts, c, w=1, a=255):
        self.d.line([(x * S, y * S) for x, y in pts], fill=tuple(c) + (a,), width=max(1, round(w * S)))

    def over(self, other):
        self.im.alpha_composite(other.im)

    def done(self, ink_outline=False):
        small = self.im.resize((self.w, self.h), Image.BOX)
        a = small.getchannel("A").point(lambda v: 255 if v > 96 else 0)
        small.putalpha(a)
        small = snap(small, VFX_PAL)
        if ink_outline:
            ring = ImageChops.subtract(a.filter(ImageFilter.MaxFilter(3)), a)
            o = Image.new("RGBA", small.size, INK + (0,)); o.putalpha(ring.point(lambda v: 255 if v else 0))
            o.alpha_composite(small); small = o
        return small


def arc_slash(c, cx, cy, r, a0, a1, width, col_edge, col_core=WHITE, t=1.0, taper=True):
    """crescent slash: a thick arc from angle a0 to a1 (degrees, 0 = right, + = down), drawn up to fraction t"""
    n = 40; pts_o = []; pts_i = []
    a_end = a0 + (a1 - a0) * t
    for i in range(n + 1):
        f = i / n; a = math.radians(a0 + (a_end - a0) * f)
        wv = width * (math.sin(math.pi * f) if taper else 1)
        pts_o.append((cx + math.cos(a) * (r + wv / 2), cy + math.sin(a) * (r + wv / 2)))
        pts_i.append((cx + math.cos(a) * (r - wv / 2), cy + math.sin(a) * (r - wv / 2)))
    c.poly(pts_o + pts_i[::-1], col_edge)
    pts_o = []; pts_i = []
    for i in range(n + 1):
        f = i / n; a = math.radians(a0 + (a_end - a0) * f)
        wv = width * 0.4 * (math.sin(math.pi * f) if taper else 1)
        pts_o.append((cx + math.cos(a) * (r + wv / 2 - width * 0.1), cy + math.sin(a) * (r + wv / 2 - width * 0.1)))
        pts_i.append((cx + math.cos(a) * (r - wv / 2 - width * 0.1), cy + math.sin(a) * (r - wv / 2 - width * 0.1)))
    c.poly(pts_o + pts_i[::-1], col_core)


def flame(c, x, y, h, w, t=0.0, cols=(EMBER, LAMP, (255, 214, 120))):
    """tear-drop flame, base at (x, y), height h; t wobbles the tip"""
    for k, col in enumerate(cols):
        s = 1 - k * 0.3; hh = h * s; ww = w * s
        tip = (x + math.sin(t * 6.3) * ww * 0.35, y - hh)
        pts = [tip]
        for i in range(13):
            a = math.pi * i / 12
            pts.append((x + math.cos(a) * ww / 2, y - math.sin(a) * ww * 0.45 + ww * 0.1))
        pts.append(tip)
        c.poly(pts, col)


def puff(c, x, y, r, col=SMOKE, a=255):
    for dx, dy, k in ((0, 0, 1), (-r * 0.6, r * 0.2, 0.7), (r * 0.6, r * 0.25, 0.75), (0, -r * 0.4, 0.7)):
        c.ell(x + dx, y + dy, r * k, r * k, col, a)


def ring(c, x, y, r, w, col):
    c.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline=tuple(col) + (255,), width=max(1, round(w * S)))


def sparks(c, x, y, n, dist, col, rng, size=1.2, spread=360, a0=0):
    for i in range(n):
        a = math.radians(a0 + rng.uniform(-spread / 2, spread / 2)); d = dist * rng.uniform(0.6, 1.0)
        c.ell(x + math.cos(a) * d, y + math.sin(a) * d, size, size, col)


def streak(c, x0, y0, x1, y1, w, col, core=None):
    c.line([(x0, y0), (x1, y1)], col, w)
    if core: c.line([(x0 + (x1 - x0) * 0.2, y0 + (y1 - y0) * 0.2), (x1, y1)], core, max(1, w * 0.45))


# ------------------------------------------------------------------ effect definitions
def fx_tiaodeng(i, n, w, h):          # 挑燈: upward rising slash that throws lamp sparks
    c = Canvas(w, h); t = (i + 1) / n; rng = random.Random(i)
    arc_slash(c, 40, 60, 30, 120, -40, 9, LAMP, WHITE, t=min(1, t * 1.4))
    if i >= 2: sparks(c, 60, 30, 8 + i * 2, 10 + i * 6, (255, 214, 120), rng, 1.3, 120, -60)
    if i == n - 1: c = fade(c, 0.5)
    return c


def fx_jianzhu_cut(i, n, w, h):       # 剪燭: two blades crossing like scissors, snuffing a flame
    c = Canvas(w, h); t = (i + 1) / n
    if i < 3: flame(c, 48, 62, 22 * (1 - i * 0.25), 12, i / n)
    streak(c, 20, 20 + 0, 20 + 56 * min(1, t * 1.6), 20 + 56 * min(1, t * 1.6), 4, FROST, WHITE)
    streak(c, 76, 20, 76 - 56 * min(1, t * 1.6), 20 + 56 * min(1, t * 1.6), 4, FROST, WHITE)
    if i >= 3: puff(c, 48, 52 - i * 3, 6 + i, SMOKE_L)
    return c


def fx_weapon_break(i, n, w, h):
    c = Canvas(w, h); rng = random.Random(7)
    if i < 2: c.ell(24, 24, 6 + i * 6, 6 + i * 6, WHITE)
    for k in range(9):
        a = rng.uniform(0, 6.28); d = 4 + i * 4 * rng.uniform(0.7, 1.2)
        x = 24 + math.cos(a) * d; y = 24 + math.sin(a) * d + i * i * 0.4
        c.poly([(x, y), (x + 2.5, y + 1), (x + 1, y + 3)], P["iron"] if k % 2 else FROST)
    return c


def fx_yandeng(i, n, w, h):           # 掩燈: a dark veil of smoke closes around the body, the lamp dims
    c = Canvas(w, h); rng = random.Random(3)
    flame(c, 32, 40, 16 * (1 - i / n), 9, i * 0.2)
    for k in range(6):
        a = k / 6 * 6.28 + i * 0.4; r = 26 - i * 3
        puff(c, 32 + math.cos(a) * r * 0.6, 56 + math.sin(a) * r, 7, SMOKE, 230)
    return c


def fx_jinyu_aura(i, n, w, h):        # 燼餘 aura: embers rising around the body
    c = Canvas(w, h); rng = random.Random(11)
    for k in range(14):
        x = 12 + rng.random() * 40; y0 = 90 - rng.random() * 60
        y = (y0 - i * 6) % 90 + 4
        c.ell(x, y, 1.2, 1.6, EMBER if k % 3 else (255, 214, 120))
    for x in (14, 50):
        c.line([(x, 92), (x + math.sin(i) * 2, 40)], CANDLE, 1, 160)
    return c


def fx_jinyu_hit(i, n, w, h):
    c = Canvas(w, h); rng = random.Random(5)
    r = 8 + i * 7
    ring(c, 48, 48, r, max(1, 5 - i), EMBER)
    if i < 3: c.ell(48, 48, 10 - i * 3, 10 - i * 3, (255, 214, 120))
    sparks(c, 48, 48, 14, r + 6, LAMP, rng, 1.4)
    return c


def fx_zhumie_flame(i, n, w, h):      # 燭滅: a tall candle flame flares then is cut out
    c = Canvas(w, h)
    hh = [20, 34, 46, 54, 48, 24, 8, 0][i]
    if hh: flame(c, 32, 86, hh, 18 + hh * 0.2, i * 0.3, (CANDLE, EMBER, LAMP))
    if i >= 5: puff(c, 32, 70 - (i - 5) * 10, 8 + (i - 5) * 3, SMOKE_L)
    return c


def fx_zhumie_slash(i, n, w, h):
    c = Canvas(w, h); t = (i + 1) / n
    x1 = 8 + 128 * min(1, t * 1.5)
    c.poly([(8, 50), (x1, 44), (x1 + 6, 48), (x1, 52), (8, 54)], CANDLE)
    c.poly([(20, 49), (x1, 46), (x1 + 4, 48), (x1, 50), (20, 51)], WHITE)
    for k in range(int(6 * t)):
        flame(c, 20 + k * 20, 58, 10 - (i - k) * 0.8 if i >= k else 0, 8, k)
    if i >= 6: c = fade(c, 0.5)
    return c


def fx_fanlang(i, n, w, h):           # 翻浪: a curling wave splash
    c = Canvas(w, h); t = (i + 1) / n
    arc_slash(c, 36, 48, 22, 180, 180 + 300 * t, 10, SEA, (180, 220, 236), taper=False)
    rng = random.Random(i); sparks(c, 36, 30, 8, 26, FROST, rng, 1.6, 140, -90)
    return c


def fx_luandao(i, n, w, h):           # 亂刀: many short slashes
    c = Canvas(w, h); rng = random.Random(21)
    for k in range(i + 2):
        x = 10 + rng.random() * 120; y = 8 + rng.random() * 30; L = 14 + rng.random() * 14; a = rng.uniform(-0.8, 0.8)
        streak(c, x, y, x + math.cos(a) * L, y + math.sin(a) * L + 6, 3, FROST, WHITE)
    return c


def fx_chayu(i, n, w, h):             # 叉魚: three-prong thrust lines
    c = Canvas(w, h); t = (i + 1) / n
    for dy in (-6, 0, 6):
        streak(c, 6, 24 + dy, 6 + 84 * t, 24 + dy * 0.6, 2.5, FROST, WHITE)
    if i == n - 1: ring(c, 88, 24, 8, 2, WHITE)
    return c


def fx_tuocha(i, n, w, h):            # 拖叉: dragged trident throws up dust
    c = Canvas(w, h); rng = random.Random(4)
    x = 10 + i * 22
    c.line([(4, 40), (x, 40)], DUST, 3)
    for k in range(i + 2): puff(c, 8 + k * 20, 36 - rng.random() * 4, 5 + rng.random() * 3, DUST, 220)
    return c


def fx_arrow(i, n, w, h):
    c = Canvas(w, h)
    c.line([(2, 4), (27, 4)], P["wood"], 1.2); c.poly([(26, 1.5), (31, 4), (26, 6.5)], P["iron"])
    c.poly([(1, 1.5), (6, 4), (1, 6.5)], FROST)
    return c


def fx_fire_arrow(i, n, w, h):
    c = Canvas(w, h)
    c.line([(2, 7), (24, 7)], P["wood"], 1.2); c.poly([(23, 4.5), (28, 7), (23, 9.5)], P["iron"])
    for k in range(3):
        flame_h(c, 22 - k * 5, 7, 7 - k * 1.5 + (i % 2), 4, i * 0.5 + k)
    return c


def flame_h(c, x, y, L, w, t):
    """flame streaming backwards (to the left) from (x, y)"""
    for col, s in ((EMBER, 1), (LAMP, 0.65), ((255, 214, 120), 0.35)):
        c.poly([(x, y - w * s / 2), (x - L * s, y + math.sin(t * 3) * 1.2), (x, y + w * s / 2)], col)


def fx_fire_tile(i, n, w, h):
    c = Canvas(w, h); rng = random.Random(9)
    for k, (x, hh) in enumerate(((10, 14), (20, 22), (30, 17), (39, 12), (24, 10))):
        flame(c, x, 44, hh * (0.8 + 0.25 * math.sin(i + k * 1.7)), 9, i * 0.25 + k)
    c.ell(24, 45, 20, 3, CANDLE, 200)
    return c


def fx_fanjiang_dash(i, n, w, h):
    c = Canvas(w, h); rng = random.Random(i)
    for k in range(4):
        y = 8 + k * 5; L = 20 + 40 * (i + 1) / n * (0.6 + 0.4 * rng.random())
        streak(c, 60 - L, y, 60, y + 1, 2, SEA, (180, 220, 236))
    sparks(c, 56, 18, 6, 8, FROST, rng, 1.2, 120, 180)
    return c


def fx_fanjiang_hit(i, n, w, h):
    c = Canvas(w, h); rng = random.Random(i + 3)
    r = 6 + i * 6
    c.ell(48, 52, r * 1.4, r * 0.4, SEA_D)
    for k in range(10):
        a = math.radians(200 + k * 14); d = r * 1.2
        c.ell(48 + math.cos(a) * d, 50 + math.sin(a) * d * 1.3, 2.2, 3, SEA if k % 2 else (180, 220, 236))
    if i < 4: c.poly([(40, 52), (48, 52 - 10 - i * 8), (56, 52)], (180, 220, 236))
    return c


def fx_xunye(i, n, w, h):             # 巡夜: lantern light sweeps around in a circle
    c = Canvas(w, h); a = i / n * 6.28
    ring(c, 48, 48, 36, 2, (255, 214, 120))
    for k in range(4):
        b = a - k * 0.25
        c.ell(48 + math.cos(b) * 36, 48 + math.sin(b) * 36, 5 - k, 5 - k, LAMP if k else (255, 214, 120))
    return c


def fx_jiebu(i, n, w, h):             # 截步: stomp, dust ring
    c = Canvas(w, h)
    c.d.ellipse([(24 - 6 - i * 4) * S, (36 - 2 - i) * S, (24 + 6 + i * 4) * S, (36 + 2 + i) * S], outline=DUST + (255,), width=3 * S)
    if i < 2: c.line([(24, 20), (24, 34)], WHITE, 2)
    return c


def fx_zhaodan(i, n, w, h):           # 照膽: a beam of mirror light
    c = Canvas(w, h); t = (i + 1) / n
    x1 = 8 + 132 * min(1, t * 1.4)
    c.poly([(8, 20), (x1, 10), (x1, 38), (8, 28)], (255, 214, 120), 255)
    c.poly([(8, 23), (x1, 19), (x1, 29), (8, 25)], WHITE)
    c.ell(8, 24, 6, 6, GOLD)
    if i == n - 1: c = fade(c, 0.6)
    return c


def fx_dianzhang(i, n, w, h):         # 點掌: palm strike shockwave
    c = Canvas(w, h)
    for k in range(3):
        r = 6 + i * 6 - k * 5
        if r > 2: c.d.arc([(30 + i * 8 - r) * S, (24 - r) * S, (30 + i * 8 + r) * S, (24 + r) * S], -70, 70, fill=JADE + (255,), width=3 * S)
    c.ell(22 + i * 8, 24, 4, 4, WHITE)
    return c


def fx_hengsao(i, n, w, h):           # 橫掃: big circular sweep
    c = Canvas(w, h); t = (i + 1) / n
    arc_slash(c, 72, 72, 54, -120, -120 + 330 * t, 14, FROST, WHITE)
    if i >= 3: arc_slash(c, 72, 72, 54, -120 + 330 * (t - 0.5), -120 + 330 * t, 6, DUST, DUST)
    return c


def fx_hit(i, n, w, h):
    c = Canvas(w, h); rng = random.Random(1)
    r = [4, 9, 12, 13][i]
    for k in range(8):
        a = k / 8 * 6.28 + 0.3
        streak(c, 16 + math.cos(a) * r * 0.3, 16 + math.sin(a) * r * 0.3, 16 + math.cos(a) * r, 16 + math.sin(a) * r, 2 - i * 0.4 if i < 3 else 1, WHITE)
    if i < 2: c.ell(16, 16, 4 - i, 4 - i, WHITE)
    return c


def fx_crit(i, n, w, h):
    c = Canvas(w, h)
    r = [8, 18, 26, 30, 30][i]
    pts = []
    for k in range(16):
        a = k / 16 * 6.28; rr = r if k % 2 == 0 else r * 0.45
        pts.append((32 + math.cos(a) * rr, 32 + math.sin(a) * rr))
    c.poly(pts, GOLD if i < 4 else LAMP)
    c.poly([(32 + (x - 32) * 0.55, 32 + (y - 32) * 0.55) for x, y in pts], WHITE)
    if i == 4: c = fade(c, 0.5)
    return c


def fx_block(i, n, w, h):
    c = Canvas(w, h)
    c.d.arc([(6 + i) * S, 6 * S, (44 + i) * S, 42 * S], -60, 60, fill=(180, 220, 236, 255), width=(4 - i // 2) * S)
    if i < 2: sparks(c, 40, 24, 6, 8, WHITE, random.Random(2), 1.3, 120, 0)
    return c


def fx_knockback(i, n, w, h):
    c = Canvas(w, h)
    for k in range(4):
        y = 12 + k * 8; L = 10 + i * 6
        c.line([(40 - L, y), (40 - i * 2, y)], FROST, 1.5)
    puff(c, 10 + i * 3, 40, 4 + i, DUST, 200)
    return c


def fx_heal(i, n, w, h):
    c = Canvas(w, h); rng = random.Random(8)
    for k in range(12):
        x = 12 + rng.random() * 40; y = (90 - rng.random() * 50 - i * 8) % 92 + 2
        c.ell(x, y, 1.6, 1.6, JADE if k % 2 else (255, 214, 120))
    c.ell(32, 90, 20, 4, TEAL, 160)
    return c


def fx_retreat(i, n, w, h):
    c = Canvas(w, h)
    for k, (x, y) in enumerate(((22, 44), (40, 42), (32, 34))):
        puff(c, x, y - i * 2, 6 + i * 2 - k, SMOKE_L if (i + k) % 2 else SMOKE, 230)
    return c


def fade(c, keep):
    """thin the effect out for a last frame: keep a checker of pixels"""
    a = c.im.getchannel("A"); px = a.load()
    for y in range(c.im.height):
        for x in range(c.im.width):
            if px[x, y] and ((x // S + y // S) % 2 == 0): px[x, y] = 0
    c.im.putalpha(a); return c


FX = {
    "vfx_tiaodeng": (96, 96, 5, fx_tiaodeng), "vfx_jianzhu_cut": (96, 96, 5, fx_jianzhu_cut),
    "vfx_weapon_break": (48, 48, 6, fx_weapon_break), "vfx_yandeng": (64, 96, 5, fx_yandeng),
    "vfx_jinyu_aura": (64, 96, 6, fx_jinyu_aura), "vfx_jinyu_hit": (96, 96, 6, fx_jinyu_hit),
    "vfx_zhumie_flame": (64, 96, 8, fx_zhumie_flame), "vfx_zhumie_slash": (144, 96, 8, fx_zhumie_slash),
    "vfx_fanlang": (72, 72, 4, fx_fanlang), "vfx_luandao": (144, 48, 6, fx_luandao), "vfx_chayu": (96, 48, 4, fx_chayu),
    "vfx_tuocha": (96, 48, 4, fx_tuocha), "vfx_arrow": (32, 8, 1, fx_arrow), "vfx_fire_arrow": (32, 12, 4, fx_fire_arrow),
    "vfx_fire_tile": (48, 48, 6, fx_fire_tile), "vfx_fanjiang_dash": (64, 32, 5, fx_fanjiang_dash),
    "vfx_fanjiang_hit": (96, 64, 6, fx_fanjiang_hit), "vfx_xunye": (96, 96, 5, fx_xunye), "vfx_jiebu": (48, 48, 5, fx_jiebu),
    "vfx_zhaodan": (144, 48, 5, fx_zhaodan), "vfx_dianzhang": (96, 48, 4, fx_dianzhang), "vfx_hengsao": (144, 144, 6, fx_hengsao),
    "vfx_hit": (32, 32, 4, fx_hit), "vfx_crit": (64, 64, 5, fx_crit), "vfx_block": (48, 48, 4, fx_block),
    "vfx_knockback": (48, 48, 4, fx_knockback), "vfx_heal": (64, 96, 6, fx_heal), "vfx_retreat": (64, 64, 6, fx_retreat),
}


# ------------------------------------------------------------------ status icons 16x16
def icon(draw_fn):
    c = Canvas(16, 16); draw_fn(c); return c.done(ink_outline=True)


ICONS = {
    "bleed": lambda c: (c.poly([(8, 2), (12.5, 9), (12, 12), (8, 14.2), (4, 12), (3.5, 9)], RED), c.ell(6.5, 10, 1.2, 1.5, (240, 150, 140))),
    "burn": lambda c: flame(c, 8, 14, 12, 10, 0.1),
    "exposed": lambda c: (c.poly([(2.5, 2.5), (13.5, 2.5), (13.5, 8), (8, 14), (2.5, 8)], P["iron"]),
                          c.line([(8.5, 2.5), (6.5, 7), (9, 9), (7, 14)], INK, 1.3)),
    "slow": lambda c: (ring(c, 5.5, 10, 3.5, 1.4, P["iron"]), ring(c, 11, 10, 3.5, 1.4, P["iron"]), c.line([(5, 3), (11, 3)], P["iron_sh"], 1.4)),
    "broken_weapon": lambda c: (c.line([(2.5, 13.5), (7, 9)], FROST, 2.2), c.line([(9, 7), (13.5, 2.5)], FROST, 2.2),
                                c.line([(2, 14), (4, 12)], P["wood"], 2.4)),
    "stun": lambda c: [c.poly(star(x, y, r), GOLD) for x, y, r in ((5, 5, 3.6), (11.5, 7, 3), (7, 12, 2.6))],
    "guard": lambda c: (c.poly([(3, 2.5), (13, 2.5), (13, 8), (8, 14), (3, 8)], TEAL), c.poly([(5, 4.5), (11, 4.5), (11, 8), (8, 11.5), (5, 8)], (180, 220, 236))),
    "yandeng": lambda c: (c.ell(8, 9, 4.5, 5, (210, 196, 160)), c.poly([(3.5, 9), (12.5, 9), (12.5, 14), (3.5, 14)], SMOKE),
                          c.line([(8, 2), (8, 4)], P["wood"], 1.2), flame(c, 8, 9, 3.5, 3, 0)),
}


def star(x, y, r):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    return pts


def build():
    os.makedirs(os.path.join(OUT, "vfx"), exist_ok=True); os.makedirs(os.path.join(OUT, "icons", "status"), exist_ok=True)
    for name, (w, h, n, fn) in FX.items():
        strip = Image.new("RGBA", (w * n, h), (0, 0, 0, 0))
        for i in range(n):
            strip.alpha_composite(fn(i, n, w, h).done(), (i * w, 0))
        strip.save(os.path.join(OUT, "vfx", name + ".png"))
    for name, fn in ICONS.items():
        icon(fn).save(os.path.join(OUT, "icons", "status", name + ".png"))


def preview():
    rows = []
    for name, (w, h, n, fn) in FX.items():
        rows.append(Image.open(os.path.join(OUT, "vfx", name + ".png")))
    W_ = max(r.width for r in rows); H_ = sum(r.height + 4 for r in rows)
    o = Image.new("RGBA", (W_, H_), (60, 66, 70, 255)); y = 0
    for r in rows: o.alpha_composite(r, (0, y)); y += r.height + 4
    ic = Image.new("RGBA", (16 * 8 + 14, 16), (60, 66, 70, 255))
    for k, name in enumerate(ICONS): ic.alpha_composite(Image.open(os.path.join(OUT, "icons", "status", name + ".png")), (k * 18, 0))
    o.save(os.path.join(D, "out", "preview", "vfx_preview.png"))
    ic.resize((ic.width * 6, 96), Image.NEAREST).save(os.path.join(D, "out", "preview", "status_preview.png"))


if __name__ == "__main__":
    build(); preview(); print("ok")
