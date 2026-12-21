# -*- coding: utf-8 -*-
"""Battle / menu UI skin (procedural pixel art; text uses the game's own OFL font, Fusion Pixel 12px).
Matches the existing frame_ink / frame_paper look: ink body, thin dull-gold line, vermilion corner marks.
Paths follow art_list.md sections 'PR #20-#27' (assets/ui/...)."""
import os, sys, json, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from actors import P
from pixelize import snap, PAL

OUT = os.path.join(D, "out", "ui_skin")
FONT = os.path.join(os.environ.get("YISHUI_GAME", r"C:\Users\User\AppData\Local\Temp\claude\314c2993201bdce8\6b8f5fc4-26dd-5a81-95bd-0b6d3e3cd418\scratchpad\gtest"),
                    "assets", "fonts", "fusion-pixel-12px-proportional-tc.ttf")

INK = (22, 24, 30); INK2 = (36, 38, 46); INK3 = (52, 54, 64)
GOLD = (176, 142, 74); GOLD_L = (214, 182, 108); GOLD_D = (120, 94, 50)
VERM = (168, 52, 44); VERM_D = (112, 34, 32); PAPER = (236, 228, 208); PAPER_D = (204, 194, 170)
TEAL = (54, 98, 96); TEAL_L = (96, 150, 140); FROSTB = (180, 220, 236); RED = P["pirate_red"]


def new(w, h, c=(0, 0, 0, 0)):
    return Image.new("RGBA", (w, h), c)


def save(im, rel):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p); return p


def text_img(s, color, outline=INK, scale=1, stroke=1):
    f = ImageFont.truetype(FONT, 12)
    bb = f.getbbox(s)
    w, h = bb[2] - bb[0] + 2 * stroke + 2, 14 + 2 * stroke
    im = new(w, h); d = ImageDraw.Draw(im)
    d.text((stroke + 1 - bb[0], stroke), s, font=f, fill=color + (255,))
    a = im.getchannel("A").point(lambda v: 255 if v > 100 else 0); im.putalpha(a)
    if scale > 1: im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    if outline:
        a = im.getchannel("A"); r = stroke * (1 if scale == 1 else max(1, scale // 2))
        grown = a
        for _ in range(r): grown = grown.filter(ImageFilter.MaxFilter(3))
        o = new(*im.size, outline + (0,)); o.putalpha(ImageChops.subtract(grown, a).point(lambda v: 255 if v else 0))
        o.alpha_composite(im); im = o
    return im.crop(im.getbbox()) if im.getbbox() else im


def frame9(w, h, border, body=INK + (235,), line=GOLD, corner=VERM, inset=3, corner_size=4, scroll=False):
    im = new(w, h); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=body)
    d.rectangle([0, 0, w - 1, h - 1], outline=INK + (255,))
    d.rectangle([inset, inset, w - 1 - inset, h - 1 - inset], outline=line + (255,))
    d.line([(inset + 1, inset + 1), (w - 2 - inset, inset + 1)], fill=GOLD_D + (255,))
    if corner:
        for x, y in ((inset - 1, inset - 1), (w - inset - corner_size + 1, inset - 1), (inset - 1, h - inset - corner_size + 1), (w - inset - corner_size + 1, h - inset - corner_size + 1)):
            d.rectangle([x, y, x + corner_size - 1, y + corner_size - 1], fill=corner + (255,))
            d.point((x + 1, y + 1), fill=GOLD_L + (255,))
    if scroll:            # small Tang scroll (唐草) curl in each corner square
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            cx = inset + 8 if sx > 0 else w - 1 - inset - 8
            cy = inset + 8 if sy > 0 else h - 1 - inset - 8
            for k in range(10):
                a = k * 0.62; r = 6 - k * 0.5
                d.point((round(cx - sx * math.cos(a) * r), round(cy - sy * math.sin(a) * r)), fill=GOLD + (255,))
            d.line([(cx + sx * 1, cy - sy * 6), (cx + sx * 9, cy - sy * 6)], fill=GOLD_D + (255,))
            d.line([(cx - sx * 6, cy + sy * 1), (cx - sx * 6, cy + sy * 9)], fill=GOLD_D + (255,))
    return im


def brush_text(s, color, outline=INK, scale=6, seed=1):
    """pixel-font glyphs grown into rounded brush-like strokes: scale up, blur, threshold, ragged edge, ink rim"""
    rng = random.Random(seed)
    f = ImageFont.truetype(FONT, 12); bb = f.getbbox(s)
    m = Image.new("L", (bb[2] - bb[0] + 4, 16), 0); ImageDraw.Draw(m).text((2 - bb[0], 1), s, font=f, fill=255)
    m = m.point(lambda v: 255 if v > 100 else 0)
    big = m.resize((m.width * scale * 2, m.height * scale * 2), Image.NEAREST).filter(ImageFilter.GaussianBlur(scale * 0.75))
    noise = Image.effect_noise(big.size, 40).filter(ImageFilter.GaussianBlur(scale * 0.3))
    big = ImageChops.add(big, noise, 1.0, -128)
    big = big.point(lambda v: 255 if v > 118 else 0).resize((m.width * scale, m.height * scale), Image.BOX).point(lambda v: 255 if v > 127 else 0)
    im = new(*big.size, color + (0,)); im.putalpha(big)
    grown = big.filter(ImageFilter.MaxFilter(5))
    o = new(*big.size, outline + (0,)); o.putalpha(ImageChops.subtract(grown, big).point(lambda v: 255 if v else 0))
    o.alpha_composite(im)
    # dry-brush streaks: a few lighter pixels inside strokes
    px = o.load(); ap = big.load()
    for _ in range(big.width * big.height // 60):
        x = rng.randrange(big.width); y = rng.randrange(big.height)
        if ap[x, y]: px[x, y] = tuple(min(255, v + 34) for v in color) + (255,)
    return o.crop(o.getbbox())


def ink_splash(w, h, seed, density=1.0, color=(30, 28, 34), alpha=235, band=True):
    """dry-brush ink band with ragged edges and spatter"""
    rng = random.Random(seed); S = 4
    big = Image.new("L", (w * S, h * S), 0); d = ImageDraw.Draw(big)
    if band:
        y0, y1 = h * 0.22, h * 0.8
        for k in range(int(260 * density)):
            x = rng.uniform(w * 0.03, w * 0.97); y = rng.uniform(y0, y1)
            r = rng.uniform(2, 7) * (1.0 - abs(x - w / 2) / w)
            d.ellipse([(x - r * 3) * S, (y - r) * S, (x + r * 3) * S, (y + r) * S], fill=255)
        for k in range(40):
            x = rng.uniform(0, w); y = rng.uniform(y0, y1)
            d.line([(x * S, y * S), ((x + rng.uniform(10, 40)) * S, (y + rng.uniform(-2, 2)) * S)], fill=0, width=S)
    for k in range(int(30 * density)):
        x = rng.uniform(0, w); y = rng.uniform(0, h); r = rng.uniform(0.4, 1.8)
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255)
    a = big.resize((w, h), Image.BOX).point(lambda v: alpha if v > 110 else 0)
    im = new(w, h, color + (0,)); im.putalpha(a)
    return im


def splash_round(size, seed, color=(30, 28, 34)):
    rng = random.Random(seed); S = 4
    big = Image.new("L", (size * S, size * S), 0); d = ImageDraw.Draw(big); c = size / 2
    for k in range(70):
        a = rng.uniform(0, 6.28); r = rng.uniform(0, size * 0.32)
        x = c + math.cos(a) * r; y = c + math.sin(a) * r; rr = rng.uniform(6, 18)
        d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=255)
    for k in range(40):
        a = rng.uniform(0, 6.28); r = rng.uniform(size * 0.36, size * 0.48); rr = rng.uniform(0.6, 3)
        x = c + math.cos(a) * r; y = c + math.sin(a) * r
        d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=255)
    a = big.resize((size, size), Image.BOX).point(lambda v: 230 if v > 110 else 0)
    im = new(size, size, color + (0,)); im.putalpha(a); return im


def center(base, top, dy=0):
    base.alpha_composite(top, ((base.width - top.width) // 2, (base.height - top.height) // 2 + dy)); return base


# ---------------------------------------------------------------- pieces
def build_frames():
    save(frame9(96, 96, 24, scroll=True), "ui/panel_menu.png")
    b = new(24, 24); d = ImageDraw.Draw(b)
    d.rounded_rectangle([0, 0, 23, 23], radius=5, fill=PAPER + (255,), outline=INK + (255,))
    d.line([(3, 21), (20, 21)], fill=PAPER_D + (255,))
    save(b, "ui/bark_bubble.png")
    save(frame9(48, 48, 12, corner_size=4), "ui/battle_panel.png")
    t = frame9(48, 44, 12, corner=None)
    d = ImageDraw.Draw(t)
    for x in range(14, 34, 4): d.line([(x, 38), (x, 40)], fill=GOLD_D + (255,))
    save(t, "ui/battle_timeline.png")
    card = frame9(48, 48, 12, body=INK2 + (240,), corner=VERM, corner_size=3)
    save(card, "ui/skill_card.png")


def face_frame(col, col_l, boss=False):
    im = new(36, 36); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 35, 35], outline=INK + (255,))
    d.rectangle([1, 1, 34, 34], outline=col + (255,))
    d.rectangle([2, 2, 33, 33], outline=col_l + (255,) if not boss else GOLD_L + (255,))
    for x, y in ((0, 0), (31, 0), (0, 31), (31, 31)):
        d.rectangle([x, y, x + 4, y + 4], fill=col + (255,)); d.point((x + 2, y + 2), fill=GOLD_L + (255,))
    if boss:
        d.polygon([(14, 0), (18, -1 + 0), (21, 0), (18, 3)], fill=GOLD_L + (255,))
    return im


def build_faces():
    save(face_frame(TEAL, TEAL_L), "ui/battle_face_player.png")
    save(face_frame(VERM, (210, 96, 80)), "ui/battle_face_enemy.png")
    save(face_frame(GOLD_D, GOLD, boss=True), "ui/battle_face_boss.png")
    actors = os.path.join(D, "out", "sprites", "actors")
    for cid in ["hero", "old_fisher", "pirate_blade", "pirate_fork", "pirate_bow", "wu_san", "xiaoqi", "zhu_liu", "ma_ping"]:
        meta = json.load(open(os.path.join(actors, cid + ".json"), encoding="utf-8"))
        sheet = Image.open(os.path.join(actors, cid + ".png"))
        fi = meta["animations"]["idle_down"]["frames"][0]; hf = meta["hframes"]
        cell = sheet.crop(((fi % hf) * 64, (fi // hf) * 96, (fi % hf + 1) * 64, (fi // hf + 1) * 96))
        bb = cell.getbbox(); top = bb[1]
        face = cell.crop((16, max(0, top - 2), 48, max(0, top - 2) + 32))
        bg = new(32, 32, INK3 + (255,)); bg.alpha_composite(face)
        save(bg, f"ui/faces/{cid}.png")


def build_digits():
    order = "0123456789+-暴擋閃失"
    rows = [(PAPER, INK), (GOLD_L, INK), (FROSTB, INK)]
    for name, (cw, ch), scale in (("digits", (12, 16), 1), ("digits_crit", (16, 20), 1)):
        sheet = new(cw * len(order), ch * 3)
        for r, (col, ol) in enumerate(rows):
            for i, g in enumerate(order):
                im = text_img(g, col, ol, scale=scale, stroke=1 if name == "digits" else 2)
                if im.width > cw or im.height > ch:
                    im = im.resize((min(cw, im.width), min(ch, im.height)), Image.NEAREST)
                sheet.alpha_composite(im, (i * cw + (cw - im.width) // 2, r * ch + (ch - im.height) // 2))
        save(sheet, f"ui/{name}.png")


def build_titles():
    def title(text, w, h, scale, seed, col=GOLD_L):
        base = ink_splash(w, h, seed)
        t = brush_text(text, col, INK, scale=scale, seed=seed)
        return center(base, t)
    save(title("白沙澳夜襲", 480, 96, 5, 3), "ui/battle_title_harbor_raid.png")
    save(title("刀指燭司", 480, 96, 5, 4, col=(226, 120, 100)), "ui/battle_title_xiaoqi_fight.png")
    v = splash_round(192, 5); save(center(v, brush_text("勝", GOLD_L, INK, scale=10, seed=5)), "ui/battle_victory.png")
    v = splash_round(192, 6, color=(60, 20, 24)); save(center(v, brush_text("敗", PAPER_D, INK, scale=10, seed=6)), "ui/battle_defeat.png")
    logo = new(480, 160)
    t = brush_text("燈下歸", GOLD_L, INK, scale=10, seed=7)
    save(center(logo, t), "ui/title_logo.png")


def build_battle_marks():
    B = "ui/battle/"
    # cursor: 4 frames 48x48, ink corner brackets breathing
    cur = new(192, 48)
    for f in range(4):
        c = new(48, 48); d = ImageDraw.Draw(c); o = [2, 1, 0, 1][f]; L = 10
        for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            x = o if sx == 0 else 47 - o; y = o if sy == 0 else 47 - o
            dx = 1 if sx == 0 else -1; dy = 1 if sy == 0 else -1
            for k in range(3):
                d.line([(x + dx * k, y + dy * k), (x + dx * (L - k), y + dy * k)], fill=(INK if k == 0 else GOLD_L) + (255,))
                d.line([(x + dx * k, y + dy * k), (x + dx * k, y + dy * (L - k))], fill=(INK if k == 0 else GOLD_L) + (255,))
        cur.alpha_composite(c, (f * 48, 0))
    save(cur, B + "cursor.png")
    # path pieces (drawn: start goes right; straight left-right; turn joins left and bottom; head from left pointing right)
    def path(kind):
        im = new(48, 48); d = ImageDraw.Draw(im); col = GOLD_L + (230,); ol = INK + (230,)
        def seg(pts, w):
            d.line(pts, fill=ol, width=w + 2); d.line(pts, fill=col, width=w)
        if kind == "start": seg([(24, 24), (48, 24)], 6); d.ellipse([16, 16, 32, 32], fill=ol); d.ellipse([18, 18, 30, 30], fill=col)
        if kind == "straight": seg([(0, 24), (48, 24)], 6)
        if kind == "turn": seg([(0, 24), (24, 24)], 6); seg([(24, 24), (24, 48)], 6); d.rectangle([21, 21, 27, 27], fill=col)
        if kind == "head":
            seg([(0, 24), (26, 24)], 6); d.polygon([(22, 11), (42, 24), (22, 37)], fill=ol); d.polygon([(24, 14), (39, 24), (24, 34)], fill=col)
        return im
    for k in ("start", "straight", "turn", "head"): save(path(k), B + f"path_{k}.png")
    def overlay(col, alpha, hatch=False, edge=None):
        im = new(48, 48); d = ImageDraw.Draw(im)
        d.rectangle([1, 1, 46, 46], fill=col + (alpha,))
        if hatch:
            for k in range(-48, 48, 6): d.line([(k, 48), (k + 48, 0)], fill=col + (min(255, alpha + 60),), width=2)
        d.rectangle([1, 1, 46, 46], outline=(edge or col) + (min(255, alpha + 90),))
        return im
    save(overlay(TEAL_L, 70), B + "overlay_move.png")
    save(overlay(VERM, 55), B + "overlay_attack.png")
    save(overlay(GOLD_L, 95), B + "overlay_area.png")
    save(overlay(VERM, 45, hatch=True), B + "overlay_threat.png")
    save(overlay((210, 110, 100), 40), B + "overlay_threat_move.png")
    a = new(24, 24); d = ImageDraw.Draw(a)
    d.polygon([(4, 6), (20, 12), (4, 18), (8, 12)], fill=INK + (255,)); d.polygon([(6, 8), (17, 12), (6, 16), (9, 12)], fill=GOLD_L + (255,))
    save(a, B + "facing_arrow.png")
    def foot(col, col2):
        im = new(48, 24); d = ImageDraw.Draw(im)
        d.ellipse([3, 5, 44, 20], outline=INK + (200,), width=3); d.ellipse([4, 6, 43, 19], outline=col + (230,), width=2)
        d.ellipse([10, 9, 37, 16], outline=col2 + (120,), width=1)
        return im
    save(foot(TEAL_L, TEAL), B + "foot_player.png"); save(foot((210, 96, 80), VERM), B + "foot_enemy.png")
    save(foot(GOLD_L, GOLD), B + "foot_active.png")
    def bar(w, h, col, hi):
        im = new(w, h); d = ImageDraw.Draw(im); d.rectangle([0, 0, w - 1, h - 1], fill=col + (255,))
        d.line([(0, 0), (w - 1, 0)], fill=hi + (255,)); return im
    back = new(40, 4); ImageDraw.Draw(back).rectangle([0, 0, 39, 3], fill=INK + (230,)); save(back, B + "bar_back.png")
    save(bar(40, 4, (120, 168, 110), (176, 210, 150)), B + "bar_hp_player.png")
    save(bar(40, 4, VERM, (214, 110, 90)), B + "bar_hp_enemy.png")
    save(bar(40, 2, (84, 120, 176), (140, 176, 220)), B + "bar_mp.png")
    q0 = new(120, 12); d = ImageDraw.Draw(q0); d.rectangle([0, 0, 119, 11], fill=INK + (235,), outline=GOLD_D + (255,))
    for x in range(12, 120, 12): d.line([(x, 2), (x, 9)], fill=INK3 + (255,))
    save(q0, B + "qi_empty.png")
    q1 = q0.copy(); d = ImageDraw.Draw(q1)
    for x in range(1, 119):
        t = x / 119; c = tuple(round(a + (b - a) * t) for a, b in zip(VERM_D, P["lamp"]))
        d.line([(x, 2), (x, 9)], fill=c + (255,))
    d.line([(1, 2), (118, 2)], fill=(255, 214, 120, 255))
    for x in range(12, 120, 12): d.line([(x, 2), (x, 9)], fill=VERM_D + (255,))
    save(q1, B + "qi_full.png")
    from vfx import flame, Canvas
    cs = new(96, 24)
    for f in range(6):
        c = Canvas(16, 24); flame(c, 8, 22, 15 + [0, 2, 1, 3, 1, 2][f], 9, f * 0.4)
        cs.alpha_composite(c.done(), (f * 16, 0))
    save(cs, B + "qi_candle.png")
    for state, col in (("", GOLD_L), ("_off", PAPER_D)):
        b = frame9(96, 28, 6, body=INK + (240,), line=col if state == "" else INK3, corner=VERM if state == "" else None, inset=2, corner_size=3)
        t = text_img("敵人範圍", col, INK); b.alpha_composite(t, (8, (28 - t.height) // 2))
        k = text_img("Tab", PAPER_D if state == "" else INK3, INK); b.alpha_composite(k, (96 - k.width - 7, (28 - k.height) // 2 + 1))
        save(b, B + f"threat_button{state}.png")


def build_icons():
    """20 skill icons (32x32) + 4 action icons (24x24): ink disk with a coloured rim by weapon, symbolic motif"""
    from vfx import Canvas, flame, arc_slash, ring, streak, puff, star, flame_h
    rimcol = {"blade": FROSTB, "pole": (176, 140, 90), "bow": (150, 190, 120), "fist": GOLD_L}
    skills = {
        "tiaodeng": "blade", "jianzhu": "blade", "jinyu": "blade", "yandeng": "blade", "zhumie": "blade", "fanjiang": "blade",
        "dianzhang": "pole", "hengsao": "pole", "chenggao": "pole", "saotang": "pole", "xunye": "blade", "jiebu": "blade",
        "zhaodan": "blade", "fanlang": "blade", "luandao": "blade", "chayu": "pole", "tuocha": "pole", "fangjian": "bow",
        "huojian": "bow", "unarmed": "fist"}
    W_ = (250, 244, 226); LAMP = P["lamp"]; EMB = (230, 104, 40); SEA = P["seablue"]

    def motif(k, c):
        if k == "tiaodeng": arc_slash(c, 13, 20, 10, 120, -40, 4, LAMP); flame(c, 21, 12, 7, 5)
        if k == "jianzhu": streak(c, 7, 7, 25, 25, 2.2, W_); streak(c, 25, 7, 7, 25, 2.2, W_); flame(c, 16, 20, 5, 4)
        if k == "jinyu": [c.ell(9 + (i * 7) % 15, 24 - i * 3, 1.4, 1.4, EMB) for i in range(6)]; flame(c, 16, 26, 10, 7, cols=(P["candle"], EMB, LAMP))
        if k == "yandeng": flame(c, 16, 22, 8, 6); puff(c, 12, 14, 6, (90, 94, 104)); puff(c, 21, 16, 5, (70, 74, 84))
        if k == "zhumie": c.poly([(13, 26), (19, 26), (19, 14), (13, 14)], (236, 228, 208)); flame(c, 16, 14, 6, 4); streak(c, 6, 12, 27, 9, 2, W_)
        if k == "fanjiang": arc_slash(c, 16, 18, 9, 200, 470, 4, SEA, FROSTB, taper=False); streak(c, 6, 24, 26, 24, 2, W_)
        if k == "dianzhang": streak(c, 6, 26, 20, 12, 2.4, (150, 110, 70)); ring(c, 22, 10, 5, 1.4, P["jade"])
        if k == "hengsao": arc_slash(c, 16, 16, 10, -150, 150, 4, (176, 140, 90), W_)
        if k == "chenggao": streak(c, 10, 27, 22, 5, 2.4, (150, 110, 70)); c.poly([(22, 4), (26, 10), (18, 9)], W_)
        if k == "saotang": arc_slash(c, 16, 14, 12, 20, 160, 4, (176, 140, 90), W_); c.line([(6, 26), (26, 26)], (176, 158, 120), 1.5)
        if k == "xunye": ring(c, 16, 16, 10, 1.6, (255, 214, 120)); c.ell(24, 10, 3, 3, LAMP)
        if k == "jiebu": c.ell(12, 20, 3.5, 6, (176, 158, 120)); c.ell(20, 12, 3.5, 6, (176, 158, 120)); streak(c, 6, 27, 26, 27, 1.4, W_)
        if k == "zhaodan": c.ell(9, 16, 5, 5, (198, 160, 80)); c.poly([(12, 13), (28, 9), (28, 23), (12, 19)], (255, 214, 120))
        if k == "fanlang": arc_slash(c, 16, 18, 9, 180, 450, 5, SEA, FROSTB, taper=False)
        if k == "luandao": [streak(c, 6 + i * 4, 8 + (i % 2) * 8, 14 + i * 4, 16 + (i % 2) * 8, 1.6, W_) for i in range(4)]
        if k == "chayu":
            streak(c, 6, 26, 22, 10, 1.6, (150, 110, 70))
            for o in (-3, 0, 3): streak(c, 22 + o * 0.7, 10 + o * 0.7, 27 + o * 0.7, 5 + o * 0.7, 1.2, P["iron"])
        if k == "tuocha": streak(c, 5, 22, 26, 16, 1.6, (150, 110, 70)); puff(c, 9, 25, 4, (176, 158, 120))
        if k == "fangjian": streak(c, 6, 24, 26, 8, 1.4, (150, 110, 70)); c.poly([(26, 5), (28, 10), (23, 9)], P["iron"])
        if k == "huojian": streak(c, 6, 24, 24, 10, 1.4, (150, 110, 70)); c.poly([(24, 7), (27, 11), (22, 11)], P["iron"]); flame(c, 10, 24, 7, 5)
        if k == "unarmed": c.ell(16, 17, 7, 6, (236, 194, 158)); [c.line([(11 + i * 3, 13), (11 + i * 3, 18)], (176, 120, 86), 1) for i in range(4)]

    for k, wpn in skills.items():
        c = Canvas(32, 32); c.ell(16, 16, 15, 15, INK); c.ell(16, 16, 13.4, 13.4, INK2)
        ring(c, 16, 16, 14.2, 1.2, rimcol[wpn]); motif(k, c)
        save(c.done(), f"icons/skills/{k}.png")
    acts = {
        "item": lambda c: (c.poly([(7, 9), (17, 9), (19, 21), (5, 21)], (150, 112, 76)), c.line([(9, 9), (12, 5), (15, 9)], (214, 182, 108), 1.4)),
        "guard": lambda c: (c.poly([(5, 4), (19, 4), (19, 12), (12, 21), (5, 12)], TEAL), c.poly([(8, 7), (16, 7), (16, 12), (12, 17), (8, 12)], FROSTB)),
        "meditate": lambda c: (ring(c, 12, 12, 8, 1.4, P["jade"]), c.ell(12, 9, 2.4, 2.4, (236, 194, 158)), c.poly([(7, 18), (17, 18), (12, 12)], TEAL)),
        "wait": lambda c: (c.poly([(7, 4), (17, 4), (12, 12)], (214, 182, 108)), c.poly([(7, 20), (17, 20), (12, 12)], (214, 182, 108)), c.line([(6, 4), (18, 4)], INK3, 1.4), c.line([(6, 20), (18, 20)], INK3, 1.4)),
    }
    for k, fn in acts.items():
        c = Canvas(24, 24); fn(c); save(c.done(ink_outline=True), f"icons/actions/{k}.png")


def preview():
    import glob
    files = sorted(glob.glob(os.path.join(OUT, "**", "*.png"), recursive=True))
    ims = [Image.open(f) for f in files]
    W_ = 980; x = y = 0; rowh = 0; pos = []
    for im in ims:
        if x + im.width > W_: x = 0; y += rowh + 6; rowh = 0
        pos.append((x, y)); x += im.width + 6; rowh = max(rowh, im.height)
    o = Image.new("RGBA", (W_, y + rowh + 6), (84, 96, 96, 255))
    for im, p in zip(ims, pos): o.alpha_composite(im.convert("RGBA"), p)
    o.save(os.path.join(D, "out", "preview", "ui_preview.png"))


if __name__ == "__main__":
    build_frames(); build_faces(); build_digits(); build_titles(); build_battle_marks(); build_icons(); preview(); print("ok")
