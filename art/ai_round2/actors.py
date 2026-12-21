# -*- coding: utf-8 -*-
"""Procedural layered pixel-art actor sheets (64x96 per frame) for the 白沙澳 opening.

Every character = the same skeleton (side view facing right / front 'down' / back 'up') + a costume spec
(body type, headwear, hair, garments, colours, props). Animations are driven by skeleton angles, so every
character gets the full set: idle/walk in 3 directions, battle_idle / attack / hit / down, plus specials.
Each part is drawn on its own layer and outlined, so overlaps get 1-px ink separation like hand-made pixel art.

Usage:  python actors.py [id ...]       (no id = all)    -> out/actors/<id>.png + .json + preview
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "out", "sprites", "actors")
W, H, GROUND = 64, 96, 95

# ---------------------------------------------------------------- global palette (<= 40 colours)
P = dict(
    ink=(22, 24, 30), ink_skin=(92, 54, 44),
    skin=(236, 194, 158), skin_sh=(200, 148, 116), skin_mid=(222, 172, 136), skin_dk_mid=(158, 104, 74), skin_dk=(176, 120, 86), skin_dk_sh=(136, 88, 62),
    hair=(26, 26, 32), grey_hair=(168, 166, 160), grey_sh=(118, 116, 114),
    frost=(232, 228, 212), frost_sh=(190, 186, 172),
    teal=(54, 98, 96), teal_sh=(36, 70, 72), teal_hi=(84, 128, 120), worn=(122, 148, 138),
    cap=(74, 76, 84), cap_sh=(50, 52, 60),
    black=(48, 50, 60), black_sh=(30, 32, 40), black_hi=(74, 76, 88),
    madder=(168, 64, 56), madder_sh=(118, 42, 42), pirate_red=(196, 52, 42), candle=(124, 32, 34),
    indigo=(54, 66, 104), indigo_sh=(38, 46, 76),
    brown=(96, 66, 46), brown_sh=(66, 44, 32),
    ochre=(184, 128, 62), ochre_sh=(134, 90, 44), apricot=(226, 180, 92),
    straw=(204, 172, 108), straw_sh=(150, 120, 70), gold=(198, 160, 80),
    greybrown=(118, 104, 86), greybrown_sh=(84, 74, 62), seablue=(98, 122, 138), seablue_sh=(66, 86, 102),
    iron=(150, 150, 146), iron_sh=(92, 92, 96), wood=(132, 92, 58), jade=(196, 222, 200), lamp=(236, 146, 54),
)


def _mix(c, t, f):
    return tuple(round(a + (b - a) * f) for a, b in zip(c, t))


def tone_hi(c):
    return _mix(c, (255, 246, 222), 0.24)


def tone_dk(c):
    return _mix(c, (18, 20, 34), 0.28)


_BASE = [v for k, v in P.items() if k not in ("ink", "ink_skin")]
PALETTE = sorted(set(P.values()) | {tone_hi(c) for c in _BASE} | {tone_dk(c) for c in _BASE} | {_mix(c, tone_dk(c), 0.55) for c in _BASE})


def C(k):
    return P[k] if isinstance(k, str) else k


# ---------------------------------------------------------------- tiny drawing helpers
class Layer:
    def __init__(self):
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, c):
        self.d.polygon([(round(x), round(y)) for x, y in pts], fill=C(c) + (255,))

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle([round(x0), round(y0), round(x1), round(y1)], fill=C(c) + (255,))

    def ell(self, x0, y0, x1, y1, c):
        self.d.ellipse([round(x0), round(y0), round(x1), round(y1)], fill=C(c) + (255,))

    def line(self, pts, c, w=1):
        self.d.line([(round(x), round(y)) for x, y in pts], fill=C(c) + (255,), width=w)

    def px(self, x, y, c):
        x, y = round(x), round(y)
        if 0 <= x < W and 0 <= y < H: self.im.putpixel((x, y), C(c) + (255,))


def bevel(im):
    """3-4 tones per material, light from the upper left:
    hi = 1-2 px band on the top/left rim, base, mid = 2-3 px band toward the right/bottom rim, dk = the right/bottom rim"""
    a = im.getchannel("A")
    px = im.load(); ap = a.load(); w, h = im.size
    src = im.copy(); sp = src.load()

    def empty(x, y):
        return x < 0 or y < 0 or x >= w or y >= h or not ap[x, y]
    for y in range(h):
        for x in range(w):
            if not ap[x, y]: continue
            c = sp[x, y][:3]
            if c in (P["ink"], P["ink_skin"]) or c in _NOBEVEL: continue
            if empty(x + 1, y) or empty(x, y + 1):
                px[x, y] = tone_dk(c) + (255,)
            elif empty(x - 1, y) or empty(x, y - 1) or empty(x - 2, y):
                px[x, y] = tone_hi(c) + (255,)
            elif empty(x + 3, y) or empty(x + 2, y) or empty(x, y + 2):
                px[x, y] = _mix(c, tone_dk(c), 0.55) + (255,)
    return im


_NOBEVEL = set()


def outlined(layer, col="ink", shade=True):
    """add a 1-px outline around everything on the layer (outside only)"""
    if shade: bevel(layer.im)
    a = layer.im.getchannel("A")
    grown = a.filter(ImageFilter.MaxFilter(3))
    ring = ImageChops.subtract(grown, a)
    out = Image.new("RGBA", (W, H), C(col) + (0,)); out.putalpha(ring.point(lambda v: 255 if v > 0 else 0))
    out.alpha_composite(layer.im)
    return out


def seg(p0, ang, length):
    """point at distance length from p0 in direction ang (degrees; 0 = straight down, + = toward facing/right)"""
    r = math.radians(ang)
    return (p0[0] + math.sin(r) * length, p0[1] + math.cos(r) * length)


def limb(L, p0, p1, w0, w1, c):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; n = math.hypot(dx, dy) or 1
    nx, ny = -dy / n, dx / n
    L.poly([(p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2), (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
            (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2), (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)], c)


# ---------------------------------------------------------------- body types
BODY = {
    "adult":  dict(top=8, head_h=22, head_w=18, torso_h=21, sh=20, waist=16, depth=12, arm=24),
    "tall":   dict(top=6, head_h=22, head_w=18, torso_h=22, sh=22, waist=17, depth=13, arm=25),
    "stocky": dict(top=8, head_h=22, head_w=19, torso_h=21, sh=24, waist=21, depth=15, arm=24),
    "lean":   dict(top=9, head_h=22, head_w=17, torso_h=20, sh=18, waist=14, depth=11, arm=23),
    "woman":  dict(top=11, head_h=21, head_w=18, torso_h=19, sh=17, waist=13, depth=11, arm=21),
    "teen":   dict(top=23, head_h=20, head_w=17, torso_h=15, sh=15, waist=12, depth=10, arm=17),
    "child":  dict(top=40, head_h=18, head_w=16, torso_h=11, sh=12, waist=11, depth=9, arm=13),
    "old_w":  dict(top=19, head_h=20, head_w=17, torso_h=17, sh=16, waist=14, depth=11, arm=19),
}


def metrics(spec):
    b = dict(BODY[spec["body"]])
    b["neck"] = 2 if spec["body"] not in ("child",) else 1
    b["sh_y"] = b["top"] + b["head_h"] + b["neck"]
    b["waist_y"] = b["sh_y"] + b["torso_h"]
    b["hip_y"] = b["waist_y"] + 2
    b["leg"] = GROUND - 2 - b["hip_y"]
    return b


# ================================================================ SIDE VIEW (facing right)
def side_frame(spec, pose):
    m = metrics(spec); cx = 32 + pose.get("dx", 0)
    hunch = spec.get("hunch", 0)
    la, fa = pose.get("near_leg", 0), pose.get("far_leg", 0)
    L = m["leg"]
    # keep the planted foot on the ground: body drops by L(1-cos a)
    drop = min(L * (1 - math.cos(math.radians(a))) for a in (la, fa)) if not pose.get("air") else -pose.get("air", 0)
    by = round(drop) + pose.get("bob", 0)
    lean = pose.get("lean", 0) + hunch
    hip = (cx, m["hip_y"] + by)
    sh = (cx + lean, m["sh_y"] + by + (1 if hunch else 0))
    layers = []

    def leg(ang, lift, far):
        Lr = Layer(); col = spec.get("trousers", "frost")
        foot = seg(hip, ang, L); foot = (foot[0], foot[1] - lift)
        knee = seg(hip, ang * 0.5, L * 0.5)
        if lift:
            knee = (knee[0] + 2, knee[1] - lift * 0.6)
        shade = lambda k: (k + "_sh") if (far and isinstance(k, str) and k + "_sh" in P) else k
        bare_leg = spec.get("legs") == "bare"
        lc = "skin_dk" if spec.get("dark_skin") else "skin"
        lc_far = lc + "_sh"
        limb(Lr, hip, knee, 6, 5, shade(col) if not bare_leg else (lc_far if far else lc))
        lower_col = (lc_far if far else lc) if (bare_leg or spec.get("shorts")) else shade(col)
        limb(Lr, knee, foot, 5, 4, lower_col)
        if spec.get("shorts"):
            limb(Lr, hip, (knee[0] + (foot[0] - knee[0]) * 0.15, knee[1] + (foot[1] - knee[1]) * 0.15), 6, 6, shade(col))
        if spec.get("calf_wrap") and not far:
            mid = ((knee[0] + foot[0]) / 2, (knee[1] + foot[1]) / 2); Lr.rect(mid[0] - 2, mid[1] - 3, mid[0] + 2, mid[1] + 2, "frost")
        if spec.get("leg_wrap"):
            lw = spec.get("leg_wrap_col", "black")
            Lr.rect(foot[0] - 2, foot[1] - 7, foot[0] + 2, foot[1] - 3, (lw + "_sh" if lw + "_sh" in P else lw) if far else lw)
        # foot
        shoe = spec.get("shoes", "straw")
        fx, fy = foot
        if shoe == "boots":
            Lr.poly([(fx - 3, fy - 7), (fx + 2, fy - 7), (fx + 2, fy - 2), (fx + 6, fy - 1), (fx + 6, fy + 1), (fx - 3, fy + 1)], "black_sh" if far else "black")
        else:
            Lr.poly([(fx - 3, fy - 2), (fx + 1, fy - 2), (fx + 5, fy - 1), (fx + 6, fy + 1), (fx - 3, fy + 1)], lc_far if far else lc)
            if shoe == "straw":
                Lr.line([(fx - 3, fy + 1), (fx + 6, fy + 1)], "straw_sh" if far else "straw")
                Lr.px(fx + 1, fy - 1, "straw"); Lr.px(fx - 1, fy - 2, "straw")
        return Lr

    def arm(ang, far, held=None, held_rel=0):
        Ar = Layer()
        s = (sh[0] + (-2 if far else 0), sh[1] + 2)
        alen = m["arm"]
        elbow_bend = pose.get("elbow", 0) if not far else pose.get("far_elbow", 0)
        el = seg(s, ang, alen * 0.5); hand = seg(el, ang + elbow_bend, alen * 0.5)
        col = spec.get("sleeve", spec.get("top", "teal"))
        if far and isinstance(col, str) and col + "_sh" in P: col = col + "_sh"
        bare = spec.get("bare_arms")
        sk = "skin_dk" if spec.get("dark_skin") else "skin"
        if bare:
            limb(Ar, s, el, 5, 4, sk + ("_sh" if far else "")); limb(Ar, el, hand, 4, 4, sk + ("_sh" if far else ""))
            if spec.get("tattoo") and not far:
                Ar.px(el[0], el[1] - 2, "seablue_sh"); Ar.px(el[0] + 1, el[1] - 3, "seablue_sh"); Ar.px(el[0] - 1, el[1] - 1, "seablue_sh")
            if spec.get("vest_shoulder"):
                limb(Ar, s, seg(s, ang, 4), 6, 6, spec["vest"] + ("_sh" if far else ""))
        else:
            limb(Ar, s, el, 6, 5, col); limb(Ar, el, hand, 5, 4, col)
            if spec.get("cuff_patch") and not far:
                cp = seg(el, ang + elbow_bend, alen * 0.36); Ar.rect(cp[0] - 1, cp[1] - 1, cp[0] + 1, cp[1] + 1, "worn")
        Ar.ell(hand[0] - 2, hand[1] - 2, hand[0] + 2, hand[1] + 2, sk + ("_sh" if far else ""))
        if spec.get("wrist_cord") and not far:
            w_ = seg(el, ang + elbow_bend, alen * 0.42); Ar.px(w_[0], w_[1], "pirate_red")
        return Ar, hand, ang + elbow_bend

    na, faa = pose.get("near_arm", 0), pose.get("far_arm", 0)
    # far arm + far-hand items
    far_layer, far_hand, far_dir = arm(faa, True)
    layers.append(outlined(far_layer))
    if pose.get("far_item"):
        layers.append(outlined(draw_item(pose["far_item"], far_hand, far_dir + pose.get("far_item_rel", 0), spec, far=True)))
    # back items (behind torso)
    back = Layer(); draw_back_items_side(back, spec, sh, hip, m, pose); layers.append(outlined(back))
    # legs
    nl, fl = pose.get("near_lift", 0), pose.get("far_lift", 0)
    layers.append(outlined(leg(fa, fl, True)))
    layers.append(outlined(leg(la, nl, False)))
    # lower garment
    feet = [seg(hip, a, L)[0] for a in (la, fa)]
    lg = Layer(); draw_lower_side(lg, spec, m, sh, hip, feet, pose); layers.append(outlined(lg))
    # torso
    tl = Layer(); draw_torso_side(tl, spec, m, sh, hip, pose); layers.append(outlined(tl))
    # near arm + held item
    held = pose.get("item", spec.get("hold"))
    near_layer, hand, hdir = arm(na, False)
    item_layer = None
    if held:
        item_layer = outlined(draw_item(held, hand, hdir + pose.get("item_rel", spec.get("hold_rel", 0)), spec))
    if held and pose.get("item_behind"):
        layers.append(item_layer)
    layers.append(outlined(near_layer))
    if held and not pose.get("item_behind"):
        layers.append(item_layer)
    # head
    hl = Layer(); draw_head_side(hl, spec, m, sh, pose); layers.append(outlined(hl))
    fr = Layer(); draw_front_items_side(fr, spec, m, sh, hip, pose); layers.append(outlined(fr))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for l in layers:
        img.alpha_composite(l)
    return img


def draw_back_items_side(L, spec, sh, hip, m, pose):
    if spec.get("back_sword"):
        top = (sh[0] - 6, sh[1] - 7); bot = (sh[0] - 9, hip[1] + 10)
        limb(L, top, bot, 3, 3, "greybrown")
        for t in (0.3, 0.55, 0.8):
            p = (top[0] + (bot[0] - top[0]) * t, top[1] + (bot[1] - top[1]) * t); L.px(p[0], p[1], "greybrown_sh")
        L.ell(top[0] - 2, top[1] - 4, top[0] + 2, top[1], "iron"); L.px(top[0], top[1] - 2, (0, 0, 0))
        L.im.putpixel((round(top[0]), round(top[1] - 2)), (0, 0, 0, 0))
    if spec.get("quiver"):
        top = (sh[0] - 5, sh[1] - 4); bot = (sh[0] - 8, sh[1] + 14)
        limb(L, top, bot, 4, 4, "brown")
        for i in range(3): L.px(top[0] - 1 + i, top[1] - 2, "frost")
    if spec.get("hat_on_back"):
        L.poly([(sh[0] - 13, sh[1] + 6), (sh[0] - 7, sh[1] - 2), (sh[0] - 4, sh[1] + 12)], "straw")
        L.line([(sh[0] - 12, sh[1] + 6), (sh[0] - 6, sh[1] + 1)], "straw_sh")
    if spec.get("baby"):
        L.ell(sh[0] - 11, sh[1] - 1, sh[0] - 3, sh[1] + 9, "ochre_sh")
        L.ell(sh[0] - 10, sh[1] - 6, sh[0] - 4, sh[1] + 0, "skin"); L.px(sh[0] - 9, sh[1] - 6, "hair"); L.px(sh[0] - 8, sh[1] - 6, "hair")
    if spec.get("cape"):
        c = spec["cape"]
        L.poly([(sh[0] - 7, sh[1] - 1), (sh[0] + 5, sh[1] - 1), (sh[0] + 7, sh[1] + 11), (sh[0] - 9, sh[1] + 13)], c)
        for x in range(round(sh[0] - 9), round(sh[0] + 7), 2): L.px(x, sh[1] + 12 + (x % 3 == 0), c + "_sh" if c + "_sh" in P else c)


def draw_lower_side(L, spec, m, sh, hip, feet, pose):
    kind = spec.get("lower", "robe")
    col = spec.get("lower_col", spec.get("top", "teal")); sh_c = col + "_sh" if col + "_sh" in P else col
    w = m["waist"] * 0.4
    if kind in ("robe", "skirt", "jacket_long"):
        hem = GROUND - (12 if kind == "robe" else 3 if kind == "skirt" else 24) + pose.get("hem_lift", 0)
        front = max(feet) + 4; back = min(feet) - 4
        front = max(front, hip[0] + w + 3); back = min(back, hip[0] - w - 3)
        sway = pose.get("sway", 0)
        pts = [(hip[0] - w - 1, hip[1] - 3), (hip[0] + w + 1, hip[1] - 3), (front + sway, hem), (back + sway, hem)]
        L.poly(pts, col)
        L.poly([(hip[0] - w - 1, hip[1] - 3), (hip[0] - w + 2, hip[1] - 3), (back + sway + 4, hem), (back + sway, hem)], sh_c)
        L.line([(hip[0] + 1, hip[1]), (hip[0] + sway // 2 + 1, hem - 2)], sh_c)
        if spec.get("slit") and kind == "robe":
            L.line([(back + sway + 1, hem - 8), (back + sway + 1, hem)], "frost")
        if spec.get("hem_trim"):
            L.line([(back + sway, hem), (front + sway, hem)], spec["hem_trim"])
        if spec.get("worn_hem"):
            for x in range(round(back + sway), round(front + sway), 3): L.px(x, hem, "worn")
        if spec.get("salt"):
            L.px(back + sway + 3, hem - 3, "worn"); L.px(front + sway - 4, hem - 2, "worn"); L.px(front + sway - 6, hem - 4, "worn")
        if spec.get("apron"):
            L.poly([(hip[0] + w - 2, hip[1] - 2), (hip[0] + w + 2, hip[1] - 2), (front + sway + 1, hem - 8), (front + sway - 4, hem - 8)], "frost")
    elif kind == "jacket":   # hip-length jacket over trousers
        L.poly([(hip[0] - w - 1, hip[1] - 3), (hip[0] + w + 1, hip[1] - 3), (hip[0] + w + 2, hip[1] + 5), (hip[0] - w - 2, hip[1] + 5)], col)
        L.line([(hip[0] - w - 2, hip[1] + 5), (hip[0] - w - 1, hip[1] - 3)], sh_c)
    elif kind == "trousers":
        L.rect(hip[0] - w, hip[1] - 3, hip[0] + w, hip[1] + 2, spec.get("trousers", "frost"))


def rope_band(L, x0, x1, y):
    """3-px twisted hemp rope (matches the bust's brown rope belt)"""
    for yy in range(3):
        for x in range(round(x0), round(x1) + 1):
            L.px(x, y + yy, "brown_sh" if (x + yy) % 3 == 0 else ("wood" if (x + yy) % 3 == 1 else "straw_sh"))


def draw_torso_side(L, spec, m, sh, hip, pose):
    col = spec.get("top", "teal"); sh_c = col + "_sh" if col + "_sh" in P else col
    d = m["depth"]; breath = pose.get("breath", 0)
    pts = [(sh[0] - d / 2, sh[1]), (sh[0] + d / 2 - 1, sh[1]), (sh[0] + d / 2 + 1, sh[1] + 4 - breath),
           (hip[0] + d / 2, hip[1] - 3), (hip[0] - d / 2, hip[1] - 3)]
    if spec.get("bare_chest"):
        sk = "skin_dk" if spec.get("dark_skin") else "skin"
        L.poly(pts, sk)
        vest = spec.get("vest")
        if vest:
            L.poly([(sh[0] - d / 2, sh[1]), (sh[0] + 1, sh[1]), (hip[0] + 1, hip[1] - 3), (hip[0] - d / 2, hip[1] - 3)], vest)
            L.line([(sh[0] + 1, sh[1] + 1), (hip[0] + 1, hip[1] - 4)], vest + "_sh" if vest + "_sh" in P else vest)
    else:
        L.poly(pts, col)
        L.poly([(sh[0] - d / 2, sh[1]), (sh[0] - d / 2 + 3, sh[1]), (hip[0] - d / 2 + 3, hip[1] - 3), (hip[0] - d / 2, hip[1] - 3)], sh_c)
    if spec.get("armor"):
        L.poly([(sh[0] - d / 2 + 1, sh[1] + 2), (sh[0] + d / 2, sh[1] + 3), (hip[0] + d / 2, hip[1] - 5), (hip[0] - d / 2 + 1, hip[1] - 5)], spec["armor"])
        for yy in range(round(sh[1] + 5), round(hip[1] - 5), 4): L.px(sh[0] + 1, yy, "iron")
    # collar
    collar = spec.get("collar", "round")
    if collar == "round":
        L.line([(sh[0] - 1, sh[1]), (sh[0] + d / 2 - 1, sh[1] + 1)], col + "_sh" if col + "_sh" in P else "ink")
        L.px(sh[0] + d / 2 - 2, sh[1], "frost")
    elif collar == "cross":
        L.line([(sh[0] + d / 2 - 1, sh[1]), (sh[0] + 1, sh[1] + 6)], "frost")
    if spec.get("emblem"):
        L.rect(sh[0] + d / 2 - 4, sh[1] + 5, sh[0] + d / 2 - 1, sh[1] + 8, "candle")
    # belt
    belt = spec.get("belt")
    by = hip[1] - 4
    if belt == "rope":
        rope_band(L, hip[0] - d / 2, hip[0] + d / 2, by - 1)
        kx = hip[0] + d / 2 - 2
        L.rect(kx - 1, by, kx + 1, by + 2, "wood"); L.px(kx, by + 3, "straw_sh"); L.px(kx, by + 4, "wood"); L.px(kx + 1, by + 5, "straw_sh")
    elif belt == "leather":
        L.line([(hip[0] - d / 2, by), (hip[0] + d / 2, by)], "black_sh", 2); L.px(hip[0] + d / 2 - 2, by + 2, "gold")
    elif belt == "sash":
        L.line([(hip[0] - d / 2, by), (hip[0] + d / 2, by)], spec.get("sash_col", "brown"), 2)
    if spec.get("jade"):
        L.px(hip[0] + 1, by + 2, "jade"); L.px(hip[0] + 1, by + 3, "jade")
    if spec.get("apron"):
        L.poly([(hip[0] + d / 2 - 3, by - 2), (hip[0] + d / 2 + 1, by - 2), (hip[0] + d / 2 + 2, hip[1] + 2), (hip[0] + d / 2 - 3, hip[1] + 2)], "frost")


def draw_head_side(L, spec, m, sh, pose):
    hw, hh = m["head_w"], m["head_h"]
    cx = sh[0] + 1 + pose.get("head_dx", 0); top = sh[1] - m["neck"] - hh + pose.get("head_dy", 0)
    sk = "skin_dk" if spec.get("dark_skin") else "skin"; sks = sk + "_sh"
    # neck
    L.rect(cx - 2, top + hh - 2, cx + 2, sh[1] + 1, sks)
    # skull + face
    L.ell(cx - hw / 2, top + 2, cx + hw / 2 - 1, top + hh - 1, sk)
    L.poly([(cx + 2, top + hh - 6), (cx + hw / 2, top + hh - 7), (cx + hw / 2 - 1, top + hh - 2), (cx + 1, top + hh)], sk)   # jaw
    ey = top + round(hh * 0.56)
    L.px(cx + hw / 2, ey + 2, sk)                                                    # nose tip
    L.px(cx + hw / 2 - 1, ey + 2, sks)
    L.px(cx + hw / 2 - 4, ey, "ink"); L.px(cx + hw / 2 - 5, ey, "ink")              # lid
    L.px(cx + hw / 2 - 4, ey + 1, "ink"); L.px(cx + hw / 2 - 5, ey + 1, "frost")      # pupil + white
    smid = "skin_dk_mid" if spec.get("dark_skin") else "skin_mid"
    for xx in range(round(cx + 1), round(cx + hw / 2 - 2)): L.px(xx, top + hh - 2, smid)   # under-jaw shade
    if spec.get("big_eyes"): L.px(cx + hw / 2 - 5, ey, "ink")
    L.line([(cx + hw / 2 - 5, ey - 2), (cx + hw / 2 - 2, ey - 2 - (1 if spec.get("stern") else 0))], "hair" if not spec.get("grey") else "grey_sh")
    L.px(cx + hw / 2 - 2, ey + 5, "ink_skin")                                       # mouth
    L.px(cx - 1, ey + 1, sks); L.px(cx - 1, ey + 2, sks)                             # ear
    if spec.get("earring"): L.px(cx - 1, ey + 4, "frost")
    if spec.get("scar"): L.px(cx + hw / 2 - 4, ey - 3, "frost")
    beard = spec.get("beard")
    if beard == "full_grey":
        L.poly([(cx + 1, ey + 5), (cx + hw / 2 - 1, ey + 6), (cx + hw / 2 - 2, ey + 9), (cx + 3, top + hh + 2), (cx, ey + 7)], "grey_sh")
        L.line([(cx + hw / 2 - 4, ey + 5), (cx + hw / 2 - 1, ey + 5)], "grey_sh")
    elif beard == "full":
        L.poly([(cx - 1, ey + 3), (cx + hw / 2 - 1, ey + 4), (cx + hw / 2 - 1, ey + 8), (cx + 3, top + hh + 1), (cx - 1, ey + 6)], "hair")
    elif beard == "short":
        L.poly([(cx + 2, ey + 6), (cx + hw / 2 - 1, ey + 6), (cx + hw / 2 - 2, top + hh), (cx + 3, top + hh)], "hair")
    elif beard == "grey":
        for x, y in ((cx + 3, ey + 6), (cx + 5, ey + 7), (cx + 7, ey + 6), (cx + 4, ey + 8), (cx + 6, ey + 8)): L.px(x, y, "grey_hair")
    elif beard == "moustache":
        L.line([(cx + hw / 2 - 4, ey + 4), (cx + hw / 2 - 1, ey + 4)], "hair")
    hair = "grey_hair" if spec.get("grey") else "hair"
    hs = "grey_sh" if spec.get("grey") else "hair"
    # hair at the back of the head
    L.poly([(cx - hw / 2, top + 4), (cx + 2, top + 1), (cx + 3, ey - 2), (cx, ey), (cx - 1, ey + 4), (cx - hw / 2 + 2, top + hh - 4), (cx - hw / 2 - 1, ey)], hair)
    L.poly([(cx - 2, top + 1), (cx + hw / 2 - 1, top + 3), (cx + hw / 2 - 1, ey - 4), (cx + 2, ey - 4)], hair)
    hw_ = spec.get("headwear")
    if hw_ in ("futou_soft", "futou_black", "futou_hard", "futou_crooked"):
        c = "cap" if hw_ == "futou_soft" else "black"
        L.poly([(cx - hw / 2 - 1, ey - 3), (cx - hw / 2, top + 3), (cx - 2, top), (cx + hw / 2 - 2, top + 1), (cx + hw / 2, top + 4), (cx + hw / 2, ey - 4)], c)
        kx = cx - 2 + (2 if hw_ == "futou_crooked" else 0)
        L.ell(kx - 4, top - 5, kx + 3, top + 2, c)
        L.line([(cx - hw / 2, ey - 4), (cx + hw / 2, ey - 5)], c + "_sh")
        if hw_ == "futou_hard":
            L.line([(cx - hw / 2 - 1, top + 6), (cx - hw / 2 - 8, top + 5)], "black", 2)
        else:
            sw = pose.get("ribbon", 0)
            L.line([(cx - hw / 2, top + 7), (cx - hw / 2 - 2 - sw, top + 14)], c + "_sh", 2)
    elif hw_ == "headscarf":
        L.poly([(cx - hw / 2 - 1, ey + 1), (cx - hw / 2, top + 3), (cx - 1, top), (cx + hw / 2 - 2, top + 1), (cx + hw / 2, top + 5), (cx + hw / 2 - 1, ey - 4), (cx, ey - 3)], "madder")
        L.ell(cx - hw / 2 - 4, ey - 2, cx - hw / 2 + 2, ey + 4, "hair")
        L.px(cx - hw / 2 - 4, ey - 1, "straw")
        L.line([(cx - hw / 2, top + 4), (cx + hw / 2 - 1, top + 2)], "madder_sh")
    elif hw_ == "grey_cloth":
        L.poly([(cx - hw / 2, ey - 3), (cx - hw / 2, top + 3), (cx - 1, top + 1), (cx + hw / 2 - 1, top + 3), (cx + hw / 2, ey - 4)], "frost_sh")
        L.line([(cx - hw / 2 - 1, ey - 3), (cx - hw / 2 - 3, ey + 1)], "frost_sh", 2)
    elif hw_ == "buns2":
        L.ell(cx - 6, top - 4, cx - 1, top + 2, hair); L.ell(cx + 1, top - 4, cx + 6, top + 2, hair)
        L.px(cx + hw / 2 - 1, ey - 4, hair); L.px(cx + hw / 2, ey - 5, hair)   # messy fringe
    elif hw_ == "red_band":
        L.line([(cx - hw / 2, ey - 4), (cx + hw / 2, ey - 5)], "pirate_red", 2)
        L.line([(cx - hw / 2, ey - 4), (cx - hw / 2 - 4, ey + 1 + pose.get("ribbon", 0))], "pirate_red", 2)
        L.px(cx + 1, top, hair); L.px(cx + 4, top, hair); L.px(cx - 3, top + 1, hair)
    elif hw_ == "conical":
        L.poly([(cx - hw / 2 - 7, ey), (cx + 2, top - 3), (cx + hw / 2 + 7, ey + 1)], "straw")
        L.line([(cx - hw / 2 - 7, ey), (cx + hw / 2 + 7, ey + 1)], "straw_sh")
        L.line([(cx - 3, top + 2), (cx + 6, ey - 2)], "straw_sh")
    elif hw_ == "high_bun":
        L.ell(cx - 5, top - 6, cx + 2, top + 2, hair); L.line([(cx - 7, top - 3), (cx + 4, top - 4)], "wood")
    elif hw_ == "low_bun":
        L.ell(cx - hw / 2 - 3, ey - 2, cx - hw / 2 + 3, ey + 4, hair)
        if spec.get("bun_cloth"): L.ell(cx - hw / 2 - 3, ey - 2, cx - hw / 2 + 2, ey + 2, spec["bun_cloth"])


def draw_front_items_side(L, spec, m, sh, hip, pose):
    if spec.get("mirror"):
        L.px(sh[0] + m["depth"] / 2 - 2, sh[1] + 3, "gold"); L.px(sh[0] + m["depth"] / 2 - 1, sh[1] + 3, "frost")
    if spec.get("whistle"):
        L.px(sh[0] + m["depth"] / 2 - 1, sh[1] + 4, "straw"); L.px(sh[0] + m["depth"] / 2 - 1, sh[1] + 5, "straw_sh")
    if spec.get("hip_sword"):
        a = (hip[0] + 4, hip[1] - 5); b = (hip[0] - 13, hip[1] + 8)
        limb(L, a, b, 3, 3, "black_sh"); L.line([a, (a[0] + 4, a[1] - 3)], "brown", 2); L.ell(a[0] + 4, a[1] - 6, a[0] + 7, a[1] - 3, "iron")
    if spec.get("token"):
        L.px(hip[0] + 3, hip[1] - 2, "gold"); L.px(hip[0] + 3, hip[1] - 1, "gold")
    if spec.get("keys"):
        L.px(hip[0] + 4, hip[1] - 1, "iron"); L.px(hip[0] + 5, hip[1], "iron"); L.rect(hip[0] - 2, hip[1] - 1, hip[0] + 1, hip[1] + 2, "brown")
    if pose.get("carry") == "clams":
        b0 = (sh[0] - 6, sh[1] - 9)
        L.poly([(b0[0] - 5, b0[1]), (b0[0] + 11, b0[1]), (b0[0] + 9, b0[1] + 9), (b0[0] - 3, b0[1] + 9)], "straw")
        for x in range(round(b0[0] - 3), round(b0[0] + 9), 2): L.px(x, b0[1] + 4, "straw_sh")
        for x in range(round(b0[0] - 3), round(b0[0] + 9), 3): L.px(x, b0[1] - 1, "frost")
    if spec.get("pole"):
        y = sh[1] + 1
        L.line([(sh[0] - 22, y + 1), (sh[0] + 22, y - 1)], "wood", 2)
        for bx in (sh[0] - 21, sh[0] + 19):
            L.line([(bx, y), (bx - 1, y + 20)], "straw_sh"); L.line([(bx + 3, y), (bx + 4, y + 20)], "straw_sh")
            L.poly([(bx - 4, y + 20), (bx + 7, y + 20), (bx + 6, y + 31), (bx - 3, y + 31)], "straw")
            L.line([(bx - 3, y + 21), (bx + 6, y + 21)], "frost", 2)
            L.line([(bx - 3, y + 26), (bx + 6, y + 26)], "straw_sh")


def draw_item(kind, hand, ang, spec, far=False):
    L = Layer(); hx, hy = hand
    if kind == "sabre":
        pts = [hand]
        for i in range(1, 17):
            pts.append(seg(hand, ang + i * 1.6, i * 1.25))
        L.line(pts, "iron", 2); L.line(pts[4:], "frost")
        g = seg(hand, ang, 1); L.line([(g[0] - 2, g[1]), (g[0] + 2, g[1])], "gold")
        L.line([hand, seg(hand, ang + 180, 4)], "brown", 2)
    elif kind in ("sword", "huandao"):
        tip = seg(hand, ang, 20); L.line([hand, tip], "iron", 2); L.line([seg(hand, ang, 3), tip], "frost")
        L.line([hand, seg(hand, ang + 180, 4)], "brown", 2)
        g = seg(hand, ang, 1); L.px(g[0] - 1, g[1], "iron_sh"); L.px(g[0] + 1, g[1], "iron_sh")
        if kind == "huandao":
            r = seg(hand, ang + 180, 6); L.ell(r[0] - 2, r[1] - 2, r[0] + 2, r[1] + 2, "iron"); L.px(r[0], r[1], (0, 0, 0))
            L.im.putpixel((round(r[0]), round(r[1])), (0, 0, 0, 0))
    elif kind == "wrapped_sword":   # cloth-wrapped scabbarded sword carried in the hand
        tip = seg(hand, ang, 18); L.line([hand, tip], "greybrown", 3)
        r = seg(hand, ang + 180, 5); L.ell(r[0] - 2, r[1] - 2, r[0] + 2, r[1] + 2, "iron")
    elif kind == "trident":
        a = seg(hand, ang + 180, 16); b = seg(hand, ang, 24)
        L.line([a, b], "wood", 2)
        for o in (-3, 0, 3):
            base = seg(b, ang + 90, o); L.line([base, seg(base, ang, 6)], "iron")
        L.line([seg(b, ang + 90, -3), seg(b, ang + 90, 3)], "iron")
    elif kind == "staff":
        a = seg(hand, ang + 180, 20); b = seg(hand, ang, 22); L.line([a, b], "wood", 2)
    elif kind == "cane":
        a = seg(hand, ang + 180, 8); b = (hx + 3, GROUND - 1); L.line([a, b], "straw", 2)
        for t in (0.3, 0.6): p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); L.px(p[0], p[1], "straw_sh")
    elif kind == "bow":
        top = seg(hand, ang - 90, 12); bot = seg(hand, ang + 90, 12); mid = seg(hand, ang, 5)
        L.line([top, mid, bot], "wood", 2)
        draw = spec.get("_draw", 0)
        sp = seg(hand, ang + 180, draw)
        L.line([top, sp, bot], "frost")
    elif kind == "arrow":
        L.line([hand, seg(hand, ang, 14)], "wood"); L.px(*seg(hand, ang, 15), "iron")
    elif kind == "shuttle":
        L.poly([seg(hand, ang, 0), seg(hand, ang + 25, 5), seg(hand, ang, 8), seg(hand, ang - 25, 5)], "wood")
    elif kind == "shuttlecock":
        p = seg(hand, ang, 2); L.ell(p[0] - 1, p[1] - 1, p[0] + 1, p[1] + 1, "gold"); L.line([p, (p[0], p[1] - 4)], "frost")
    elif kind == "lamp":
        p = seg(hand, ang, 3); L.ell(p[0] - 3, p[1] - 4, p[0] + 3, p[1] + 3, "lamp"); L.px(p[0], p[1] - 5, "wood")
        L.px(p[0] - 1, p[1] - 1, "apricot")
    elif kind == "abacus":
        L.rect(hx - 4, hy - 3, hx + 4, hy + 1, "brown"); [L.px(hx - 3 + i * 2, hy - 1, "frost") for i in range(4)]
    elif kind == "net":
        L.poly([(hx - 3, hy), (hx + 8, hy - 2), (hx + 10, hy + 8), (hx - 1, hy + 9)], "brown_sh")
        for i in range(0, 10, 3): L.px(hx + i, hy + 3, "straw_sh")
    elif kind == "cloth":
        L.rect(hx - 1, hy - 1, hx + 4, hy + 2, "frost")
    return L


# ================================================================ FRONT ('down') and BACK ('up') views
def front_frame(spec, pose, back=False):
    m = metrics(spec); cx = 32 + pose.get("dx", 0)
    by = pose.get("bob", 0)
    sh_y = m["sh_y"] + by; hip_y = m["hip_y"] + by
    hw = m["head_w"]; sw = m["sh"]; ww = m["waist"]
    layers = []
    sk = "skin_dk" if spec.get("dark_skin") else "skin"
    # back items seen from the front (behind everything)
    bl = Layer()
    if spec.get("back_sword") and not back:
        bl.line([(cx - sw / 2 - 1, sh_y - 7), (cx - sw / 2 + 3, sh_y + 1)], "greybrown", 3)
        bl.ell(cx - sw / 2 - 4, sh_y - 11, cx - sw / 2, sh_y - 7, "iron"); bl.im.putpixel((round(cx - sw / 2 - 2), round(sh_y - 9)), (0, 0, 0, 0))
    if spec.get("quiver") and not back:
        bl.line([(cx + sw / 2 - 1, sh_y - 5), (cx + sw / 2 - 3, sh_y + 2)], "brown", 3)
        bl.px(cx + sw / 2 - 1, sh_y - 7, "frost"); bl.px(cx + sw / 2, sh_y - 6, "frost")
    if spec.get("hat_on_back") and not back:
        bl.ell(cx - sw / 2 - 3, sh_y - 3, cx + sw / 2 + 3, sh_y + 10, "straw")
    if spec.get("baby") and not back:
        bl.ell(cx + 2, sh_y - 7, cx + 8, sh_y - 1, "skin"); bl.line([(cx + 3, sh_y - 7), (cx + 7, sh_y - 7)], "hair")
    if spec.get("pole") and not back:
        bl.line([(cx + sw / 2 - 2, sh_y - 1), (cx + sw / 2 - 2, sh_y - 14)], "wood", 2)
    layers.append(outlined(bl))
    # legs
    L_ = Layer(); leg_len = GROUND - 2 - hip_y
    for side, lift in ((-1, pose.get("l_lift", 0)), (1, pose.get("r_lift", 0))):
        x = cx + side * (ww / 4 + 1)
        fy = GROUND - 1 - lift
        tc = spec.get("trousers", "frost")
        if spec.get("legs") == "bare":
            L_.rect(x - 2, hip_y, x + 2, fy - 2, sk)
        elif spec.get("shorts"):
            L_.rect(x - 3, hip_y, x + 3, hip_y + leg_len * 0.45, tc); L_.rect(x - 2, hip_y + leg_len * 0.45, x + 2, fy - 2, sk)
        else:
            L_.rect(x - 3, hip_y, x + 3, fy - 3, tc); L_.line([(x + side * 3, hip_y + 2), (x + side * 3, fy - 3)], tc + "_sh" if tc + "_sh" in P else tc)
        if spec.get("calf_wrap") and side == (1 if back else -1):
            L_.rect(x - 2, fy - 12, x + 2, fy - 7, "frost")
        if spec.get("leg_wrap"):
            L_.rect(x - 3, fy - 8, x + 3, fy - 4, spec.get("leg_wrap_col", "black"))
        shoe = spec.get("shoes", "straw")
        if shoe == "boots":
            L_.rect(x - 3, fy - 7, x + 3, fy, "black")
        else:
            L_.rect(x - 2, fy - 2, x + 2, fy, sk)
            if shoe == "straw": L_.line([(x - 3, fy + 1), (x + 3, fy + 1)], "straw"); L_.px(x, fy - 2, "straw")
    layers.append(outlined(L_))
    # lower garment
    lg = Layer(); kind = spec.get("lower", "robe")
    col = spec.get("lower_col", spec.get("top", "teal")); shc = col + "_sh" if col + "_sh" in P else col
    if kind in ("robe", "skirt", "jacket_long"):
        hem = GROUND - (12 if kind == "robe" else 3 if kind == "skirt" else 24) + pose.get("hem_lift", 0)
        flare = 4 if kind == "robe" else 3
        sway = pose.get("sway", 0)
        hl = hem - round(pose.get("l_lift", 0) * 0.8); hr = hem - round(pose.get("r_lift", 0) * 0.8)
        lg.poly([(cx - ww / 2 - 1, hip_y - 3), (cx + ww / 2 + 1, hip_y - 3), (cx + ww / 2 + flare + sway, hr), (cx + sway, hem), (cx - ww / 2 - flare + sway, hl)], col)
        lg.poly([(cx + ww / 2 - 2, hip_y - 3), (cx + ww / 2 + 1, hip_y - 3), (cx + ww / 2 + flare + sway, hem), (cx + ww / 2 + flare - 4 + sway, hem)], shc)
        lg.line([(cx - 2, hip_y + 2), (cx - 3 + sway, hem - 2)], shc)
        if spec.get("slit") and kind == "robe":
            lg.line([(cx - ww / 2 - flare + 1 + sway, hem - 7), (cx - ww / 2 - flare + 1 + sway, hem)], "frost")
            lg.line([(cx + ww / 2 + flare - 1 + sway, hem - 7), (cx + ww / 2 + flare - 1 + sway, hem)], "frost")
        if spec.get("hem_trim"):
            lg.line([(cx - ww / 2 - flare + sway, hem), (cx + ww / 2 + flare + sway, hem)], spec["hem_trim"])
        if spec.get("worn_hem"):
            for x in range(round(cx - ww / 2 - flare), round(cx + ww / 2 + flare), 3): lg.px(x + sway, hem, "worn")
        if spec.get("salt"):
            lg.px(cx - 5 + sway, hem - 3, "worn"); lg.px(cx + 4 + sway, hem - 2, "worn"); lg.px(cx + 6 + sway, hem - 5, "worn")
        if spec.get("patch_hem") and not back:
            lg.rect(cx + 2 + sway, hem - 9, cx + 5 + sway, hem - 6, "worn")
        if spec.get("apron") and not back:
            lg.poly([(cx - ww / 2 + 1, hip_y - 3), (cx + ww / 2 - 1, hip_y - 3), (cx + ww / 2 + 1 + sway, hem - 9), (cx - ww / 2 - 1 + sway, hem - 9)], "frost")
            lg.line([(cx + ww / 2 + sway, hem - 10), (cx + ww / 2 - 1, hip_y)], "frost_sh")
    elif kind == "jacket":
        lg.poly([(cx - ww / 2 - 1, hip_y - 3), (cx + ww / 2 + 1, hip_y - 3), (cx + ww / 2 + 2, hip_y + 5), (cx - ww / 2 - 2, hip_y + 5)], col)
        lg.line([(cx + ww / 2 + 2, hip_y + 5), (cx + ww / 2 + 1, hip_y - 2)], shc)
    elif kind == "trousers":
        lg.rect(cx - ww / 2, hip_y - 3, cx + ww / 2, hip_y + 3, spec.get("trousers", "frost"))
    layers.append(outlined(lg))
    # torso
    t = Layer(); col = spec.get("top", "teal"); shc = col + "_sh" if col + "_sh" in P else col
    tor = [(cx - sw / 2 + 1, sh_y), (cx + sw / 2 - 1, sh_y), (cx + sw / 2, sh_y + 3), (cx + ww / 2, hip_y - 3), (cx - ww / 2, hip_y - 3), (cx - sw / 2, sh_y + 3)]
    if spec.get("bare_chest"):
        t.poly(tor, sk)
        if not back:
            t.line([(cx - 2, sh_y + 6), (cx - 1, sh_y + 7)], sk + "_sh"); t.line([(cx + 2, sh_y + 6), (cx + 1, sh_y + 7)], sk + "_sh")
        v = spec.get("vest")
        if v:
            vs = v + "_sh" if v + "_sh" in P else v
            if back:
                t.poly(tor, v)
            else:
                t.poly([(cx - sw / 2 + 1, sh_y), (cx - 3, sh_y), (cx - 2, hip_y - 3), (cx - ww / 2, hip_y - 3), (cx - sw / 2, sh_y + 3)], v)
                t.poly([(cx + 3, sh_y), (cx + sw / 2 - 1, sh_y), (cx + sw / 2, sh_y + 3), (cx + ww / 2, hip_y - 3), (cx + 2, hip_y - 3)], vs)
                t.px(cx - 4, sh_y + 9, sk); t.px(cx + 4, sh_y + 12, sk)        # torn holes
    else:
        t.poly(tor, col)
        t.poly([(cx + sw / 2 - 4, sh_y), (cx + sw / 2 - 1, sh_y), (cx + sw / 2, sh_y + 3), (cx + ww / 2, hip_y - 3), (cx + ww / 2 - 3, hip_y - 3)], shc)
        if not back:
            collar = spec.get("collar", "round")
            if collar == "round":
                t.ell(cx - 4, sh_y - 2, cx + 4, sh_y + 3, shc); t.ell(cx - 3, sh_y - 2, cx + 3, sh_y + 2, "frost"); t.ell(cx - 2, sh_y - 3, cx + 2, sh_y + 1, sk + "_sh")
                t.px(cx - 5, sh_y + 2, shc)
            elif collar == "cross":
                t.line([(cx - 4, sh_y), (cx + 2, sh_y + 7)], "frost"); t.line([(cx + 4, sh_y), (cx - 1, sh_y + 5)], shc)
                t.poly([(cx - 3, sh_y - 1), (cx + 3, sh_y - 1), (cx, sh_y + 3)], sk + "_sh")
            if spec.get("emblem"):
                t.rect(cx - 2, sh_y + 6, cx + 1, sh_y + 9, "candle"); t.px(cx - 1, sh_y + 5, "candle")
        else:
            t.line([(cx - 4, sh_y), (cx + 4, sh_y)], shc)
    if spec.get("armor"):
        t.poly([(cx - sw / 2 + 2, sh_y + 2), (cx + sw / 2 - 2, sh_y + 2), (cx + ww / 2 - 1, hip_y - 5), (cx - ww / 2 + 1, hip_y - 5)], spec["armor"])
        t.line([(cx, sh_y + 3), (cx, hip_y - 5)], spec["armor"] + "_sh" if spec["armor"] + "_sh" in P else "ink")
        for yy in range(round(sh_y + 5), round(hip_y - 5), 4): t.px(cx - 4, yy, "iron"); t.px(cx + 3, yy, "iron")
    belt = spec.get("belt"); byy = hip_y - 4
    if belt == "rope":
        rope_band(t, cx - ww / 2, cx + ww / 2, byy - 1)
        if not back:
            t.rect(cx + 1, byy - 1, cx + 3, byy + 2, "wood")                      # knot
            t.px(cx + 1, byy + 3, "straw_sh"); t.px(cx + 1, byy + 4, "wood"); t.px(cx + 1, byy + 5, "straw_sh")
            t.px(cx + 3, byy + 3, "wood"); t.px(cx + 3, byy + 4, "straw_sh")
    elif belt == "leather":
        t.line([(cx - ww / 2, byy), (cx + ww / 2, byy)], "black_sh", 2)
        if not back: t.px(cx, byy, "gold")
    elif belt == "sash":
        t.line([(cx - ww / 2, byy), (cx + ww / 2, byy)], spec.get("sash_col", "brown"), 2)
    if spec.get("jade") and not back:
        t.px(cx - ww / 2 + 2, byy + 2, "jade"); t.px(cx - ww / 2 + 2, byy + 3, "jade")
    if spec.get("whistle") and not back:
        t.line([(cx - 3, sh_y), (cx, sh_y + 5), (cx + 3, sh_y)], "straw_sh"); t.px(cx, sh_y + 6, "straw"); t.px(cx, sh_y + 7, "straw")
    if spec.get("token") and not back:
        t.rect(cx + 3, byy + 1, cx + 4, byy + 3, "gold")
    if spec.get("mirror") and not back:
        t.rect(cx + 1, sh_y + 3, cx + 2, sh_y + 4, "gold"); t.px(cx + 2, sh_y + 3, "frost")
    if spec.get("keys") and not back:
        t.px(cx - 4, byy + 2, "iron"); t.px(cx - 4, byy + 3, "iron"); t.rect(cx + 2, byy + 1, cx + 5, byy + 4, "brown")
    if spec.get("baby") and back:
        t.ell(cx - 6, sh_y + 1, cx + 6, sh_y + 14, "ochre_sh"); t.ell(cx - 3, sh_y - 4, cx + 3, sh_y + 2, "hair")
    if spec.get("cape"):
        c = spec["cape"]; cs = c + "_sh" if c + "_sh" in P else c
        t.poly([(cx - sw / 2 - 1, sh_y + 1), (cx + sw / 2 + 1, sh_y + 1), (cx + sw / 2 + 3, sh_y + 12), (cx - sw / 2 - 3, sh_y + 12)], c)
        for x in range(round(cx - sw / 2 - 3), round(cx + sw / 2 + 3), 2): t.px(x, sh_y + 12 + (x % 3 == 0), cs)
        if not back: t.poly([(cx - 3, sh_y + 1), (cx + 3, sh_y + 1), (cx, sh_y + 4)], sk + "_sh")
    layers.append(outlined(t))
    # arms
    a = Layer(); sleeve = spec.get("sleeve", col); ssh = sleeve + "_sh" if sleeve + "_sh" in P else sleeve
    alen = m["arm"]
    for side in (-1, 1):
        sw_ = pose.get("l_arm" if side < 0 else "r_arm", 0)
        ax = pose.get("l_ax" if side < 0 else "r_ax", 0) * side
        x = cx + side * (sw / 2 - 0.5)
        top = sh_y + 1; bot = top + alen - 3 + sw_
        if spec.get("bare_arms"):
            a.rect(x - 2, top, x + 2, bot, sk if side < 0 else sk + "_sh")
            if spec.get("vest_shoulder"): a.rect(x - 3, top - 1, x + 3, top + 3, spec["vest"])
            if spec.get("tattoo") and side == (1 if not back else -1):
                a.rect(x - 1, top + 5, x + 1, top + 8, "seablue_sh")
        else:
            a.poly([(x - 3, top), (x + 3, top), (x + 2 + side + ax, bot), (x - 2 + side + ax, bot)], sleeve if side < 0 else ssh)
            a.line([(x - side * 2, top + 3), (x - side * 2 + side + ax, bot - 1)], ssh if side < 0 else sleeve + "_sh" if sleeve + "_sh" in P else ssh)
            if spec.get("cuff_patch"): a.rect(x - 2 + ax, bot - 3, x + 2 + ax, bot - 1, "worn")
        a.ell(x - 2 + side + ax, bot - 1, x + 2 + side + ax, bot + 3, sk if side < 0 else sk + "_sh")
        if spec.get("wrist_cord") and side < 0: a.line([(x - 2, bot - 1), (x + 2, bot - 1)], "pirate_red")
    layers.append(outlined(a))
    # held item (front: in the right hand of the viewer)
    held = pose.get("item", spec.get("hold"))
    if held:
        hx = cx + (sw / 2 + 1); hy = sh_y + 2 + alen - 1 + pose.get("r_arm", 0)
        il = Layer()
        if held in ("trident", "staff"):
            il.line([(hx, hy - 30), (hx, hy + 16)], "wood", 2)
            if held == "trident":
                for o in (-3, 0, 3): il.line([(hx + o, hy - 36), (hx + o, hy - 31)], "iron")
                il.line([(hx - 3, hy - 31), (hx + 3, hy - 31)], "iron")
        elif held == "cane":
            il.line([(hx + 1, hy - 8), (hx + 2, GROUND)], "straw", 2)
        elif held in ("sabre", "sword", "huandao"):
            il.line([(hx, hy), (hx + 1, hy + 16)], "iron", 2); il.line([(hx - 2, hy), (hx + 2, hy)], "gold" if held == "sabre" else "iron_sh")
        elif held == "bow":
            il.line([(hx + 2, hy - 12), (hx + 4, hy), (hx + 2, hy + 12)], "wood", 2); il.line([(hx + 1, hy - 12), (hx + 1, hy + 12)], "frost")
        elif held == "shuttlecock":
            il.ell(hx - 1, hy - 1, hx + 1, hy + 1, "gold"); il.line([(hx, hy - 1), (hx, hy - 5)], "frost")
        elif held == "abacus":
            il.rect(hx - 3, hy - 2, hx + 4, hy + 2, "brown")
        if back:
            layers.insert(1, outlined(il))
        else:
            layers.append(outlined(il))
    # head
    hlay = Layer(); draw_head_front(hlay, spec, m, cx, sh_y, pose, back); layers.append(outlined(hlay))
    if spec.get("pole") and not back:
        pl = Layer(); y = sh_y + 2
        pl.line([(cx + sw / 2 - 2, y - 14), (cx + sw / 2 - 2, y + 4)], "wood", 2)
        bx = cx - 2
        pl.poly([(bx - 6, hip_y + 4), (bx + 8, hip_y + 4), (bx + 7, hip_y + 16), (bx - 5, hip_y + 16)], "straw")
        pl.line([(bx - 5, hip_y + 5), (bx + 7, hip_y + 5)], "frost", 2); pl.line([(bx - 4, hip_y + 10), (bx + 6, hip_y + 10)], "straw_sh")
        pl.line([(bx - 4, hip_y + 4), (cx + sw / 2 - 2, y + 4)], "straw_sh"); pl.line([(bx + 7, hip_y + 4), (cx + sw / 2 - 2, y + 4)], "straw_sh")
        layers.append(outlined(pl))
    if pose.get("carry") == "clams":
        cl = Layer(); y = m["top"] + by - 6
        cl.poly([(cx - 10, y), (cx + 10, y), (cx + 8, y + 9), (cx - 8, y + 9)], "straw")
        for x in range(cx - 8, cx + 9, 2): cl.px(x, y + 4, "straw_sh")
        for x in range(cx - 8, cx + 9, 3): cl.px(x, y - 1, "frost")
        layers.append(outlined(cl))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for l in layers:
        img.alpha_composite(l)
    return img


def draw_head_front(L, spec, m, cx, sh_y, pose, back):
    hw, hh = m["head_w"], m["head_h"]; top = sh_y - m["neck"] - hh
    sk = "skin_dk" if spec.get("dark_skin") else "skin"; sks = sk + "_sh"
    hair = "grey_hair" if spec.get("grey") else "hair"
    L.rect(cx - 2, top + hh - 2, cx + 2, sh_y, sks)
    L.ell(cx - hw / 2 - 1, top + hh * 0.45, cx - hw / 2 + 2, top + hh * 0.7, sks)     # ears
    L.ell(cx + hw / 2 - 2, top + hh * 0.45, cx + hw / 2 + 1, top + hh * 0.7, sks)
    L.ell(cx - hw / 2, top + 2, cx + hw / 2, top + hh, sk)
    L.poly([(cx - hw / 2 + 1, top + hh * 0.6), (cx + hw / 2 - 1, top + hh * 0.6), (cx + 3, top + hh), (cx - 3, top + hh)], sk)   # jaw
    ey = top + round(hh * 0.56)
    if back:
        L.ell(cx - hw / 2 - 1, top + 1, cx + hw / 2 + 1, top + hh - 1, hair)
        L.rect(cx - 2, top + hh - 3, cx + 2, sh_y, sks)
        L.line([(cx - 3, top + hh - 4), (cx + 3, top + hh - 4)], "hair")
    else:
        L.line([(cx + 2, ey - 1), (cx + hw / 2 - 2, ey - 1)], sks) if False else None
        # eyes
        for ex in (cx - 4, cx + 3):
            outer = ex if ex < cx else ex + 1; inner = ex + 1 if ex < cx else ex
            L.px(ex, ey, "ink"); L.px(ex + 1, ey, "ink")                              # upper lid
            L.px(inner, ey + 1, "ink"); L.px(outer, ey + 1, "frost")                   # pupil + eye white
            if spec.get("big_eyes"): L.px(inner, ey + 2, "ink")
        smid = "skin_dk_mid" if spec.get("dark_skin") else "skin_mid"
        for yy in range(ey + 2, ey + 6): L.px(cx + hw / 2 - 2, yy, smid)              # shaded cheek (light from the left)
        L.px(cx + 1, ey + 3, smid)                                                     # nose side
        st = 1 if spec.get("stern") else 0
        bc = "grey_sh" if spec.get("grey") else "hair"
        L.line([(cx - 5, ey - 2 - st), (cx - 2, ey - 2)], bc); L.line([(cx + 2, ey - 2), (cx + 5, ey - 2 - st)], bc)
        L.px(cx, ey + 3, sks)                                         # nose
        L.line([(cx - 1, ey + 6), (cx + 1, ey + 6)], "ink_skin")      # mouth
        L.px(cx, ey + 7, sks)                                          # lower lip shadow
        if spec.get("smile"): L.px(cx - 2, ey + 5, "ink_skin"); L.px(cx + 2, ey + 5, "ink_skin")
        if spec.get("blush"): L.px(cx - 5, ey + 3, "madder"); L.px(cx + 5, ey + 3, "madder")
        if spec.get("scar"): L.px(cx - 4, ey - 3, "frost"); L.px(cx - 4, ey - 2, "frost")
        if spec.get("pale_eyes"): L.px(cx - 4, ey + 2, sks); L.px(cx + 4, ey + 2, sks)
        beard = spec.get("beard")
        if beard == "full_grey":
            L.poly([(cx - hw / 2 + 2, ey + 6), (cx - 2, ey + 5), (cx + 2, ey + 5), (cx + hw / 2 - 2, ey + 6), (cx + 3, top + hh + 3), (cx - 3, top + hh + 3)], "grey_sh")
            L.line([(cx - 1, ey + 7), (cx + 1, ey + 7)], "ink_skin")
        elif beard == "full":
            L.poly([(cx - hw / 2 + 1, ey + 3), (cx - 2, ey + 5), (cx + 2, ey + 5), (cx + hw / 2 - 1, ey + 3), (cx + 4, top + hh + 2), (cx - 4, top + hh + 2)], "hair")
            L.line([(cx - 1, ey + 6), (cx + 1, ey + 6)], "ink_skin")
        elif beard == "short":
            L.poly([(cx - 4, ey + 7), (cx + 4, ey + 7), (cx + 2, top + hh + 1), (cx - 2, top + hh + 1)], "hair")
        elif beard == "grey":
            for x in (cx - 3, cx - 1, cx + 1, cx + 3): L.px(x, ey + 8, "grey_hair")
            L.px(cx - 2, ey + 9, "grey_hair"); L.px(cx + 2, ey + 9, "grey_hair")
        elif beard == "moustache":
            L.line([(cx - 3, ey + 5), (cx - 1, ey + 5)], "hair"); L.line([(cx + 1, ey + 5), (cx + 3, ey + 5)], "hair")
        if spec.get("earring"):
            L.px(cx - hw / 2, ey + 4, "frost"); L.px(cx - hw / 2, ey + 5, "frost")
        # hair framing the face
        L.poly([(cx - hw / 2, ey - 1), (cx - hw / 2, top + 4), (cx - 3, top + 1), (cx + 3, top + 1), (cx + hw / 2, top + 4), (cx + hw / 2, ey - 1),
                (cx + hw / 2 - 2, ey - 4), (cx - hw / 2 + 2, ey - 4)], hair)
        if spec.get("fringe"):
            L.px(cx - 2, ey - 3, hair); L.px(cx + 1, ey - 3, hair); L.px(cx + 3, ey - 4, hair)
        if spec.get("loose_strands"):
            L.line([(cx - hw / 2 + 1, ey - 3), (cx - hw / 2 + 1, ey + 3)], hair)
    hw_ = spec.get("headwear")
    if hw_ in ("futou_soft", "futou_black", "futou_hard", "futou_crooked"):
        c = "cap" if hw_ == "futou_soft" else "black"
        L.poly([(cx - hw / 2 - 1, ey - 3), (cx - hw / 2, top + 3), (cx - 4, top), (cx + 4, top), (cx + hw / 2, top + 3), (cx + hw / 2 + 1, ey - 3)], c)
        L.line([(cx - hw / 2, ey - 4), (cx + hw / 2, ey - 4)], c + "_sh")
        kx = cx + (2 if hw_ == "futou_crooked" else 0)
        L.ell(kx - 4, top - 6, kx + 4, top + 2, c); L.px(kx - 2, top - 4, "black_hi" if c == "black" else "frost_sh")
        if hw_ == "futou_hard":
            L.line([(cx - hw / 2 - 1, top + 4), (cx - hw / 2 - 9, top + 3)], "black", 2); L.line([(cx + hw / 2 + 1, top + 4), (cx + hw / 2 + 9, top + 3)], "black", 2)
        if back and hw_ != "futou_hard":
            L.line([(cx - 2, ey - 2), (cx - 3, ey + 7)], c + "_sh", 2); L.line([(cx + 2, ey - 2), (cx + 3, ey + 7)], c + "_sh", 2)
    elif hw_ == "headscarf":
        L.poly([(cx - hw / 2 - 1, ey - 1), (cx - hw / 2, top + 3), (cx - 4, top), (cx + 4, top), (cx + hw / 2, top + 3), (cx + hw / 2 + 1, ey - 1), (cx + hw / 2 - 2, ey - 4), (cx - hw / 2 + 2, ey - 4)], "madder")
        L.line([(cx - hw / 2 + 1, top + 4), (cx + hw / 2 - 1, top + 4)], "madder_sh")
        if back:
            L.ell(cx - 4, ey - 2, cx + 4, ey + 4, "hair"); L.ell(cx - 3, ey - 3, cx + 3, ey + 1, "madder"); L.px(cx + 4, ey - 1, "straw")
    elif hw_ == "grey_cloth":
        L.poly([(cx - hw / 2 - 1, ey - 3), (cx - hw / 2, top + 4), (cx - 3, top + 1), (cx + 3, top + 1), (cx + hw / 2, top + 4), (cx + hw / 2 + 1, ey - 3)], "frost_sh")
        L.line([(cx - hw / 2, ey - 4), (cx + hw / 2, ey - 4)], "greybrown_sh")
    elif hw_ == "buns2":
        L.ell(cx - 7, top - 3, cx - 2, top + 3, hair); L.ell(cx + 2, top - 3, cx + 7, top + 3, hair)
    elif hw_ == "red_band":
        L.line([(cx - hw / 2, ey - 4), (cx + hw / 2, ey - 4)], "pirate_red", 2)
        L.px(cx - 3, top, hair); L.px(cx + 2, top - 1, hair); L.px(cx + 5, top + 1, hair)
        if back: L.line([(cx, ey - 3), (cx - 2, ey + 4)], "pirate_red", 2)
    elif hw_ == "conical":
        L.poly([(cx - hw / 2 - 8, ey + 1), (cx, top - 3), (cx + hw / 2 + 8, ey + 1)], "straw")
        L.line([(cx - hw / 2 - 8, ey + 1), (cx + hw / 2 + 8, ey + 1)], "straw_sh"); L.line([(cx, top - 2), (cx, ey)], "straw_sh")
    elif hw_ == "high_bun":
        L.ell(cx - 4, top - 7, cx + 4, top + 2, hair); L.line([(cx - 7, top - 3), (cx + 7, top - 4)], "wood")
    elif hw_ == "low_bun" and back:
        L.ell(cx - 4, ey - 1, cx + 4, ey + 5, hair)
        if spec.get("bun_cloth"): L.ell(cx - 3, ey - 1, cx + 3, ey + 3, spec["bun_cloth"])


# ================================================================ animation sets
def walk_side(spec):
    fr = []
    limp = spec.get("limp")
    for i in range(4):
        la = [22, 0, -22, 0][i]; fa = [-22, 0, 22, 0][i]
        nl = [0, 0, 0, 3][i]; fl = [0, 3, 0, 0][i]
        if limp:  # left (far) leg drags: never lifts, shorter swing
            fa = [-10, -4, 10, 4][i]; fl = 0; la = [24, 6, -18, 0][i]
        p = dict(near_leg=la, far_leg=fa, near_lift=nl, far_lift=fl, near_arm=[-16, 0, 16, 0][i], far_arm=[16, 0, -16, 0][i],
                 sway=[1, 0, -1, 0][i], bob=[0, -1, 0, -1][i], ribbon=[1, 2, 1, 2][i])
        if limp: p["bob"] = [0, 0, 1, 0][i]; p["lean"] = [0, 1, 1, 0][i]
        p.update(spec.get("walk_pose", {}))
        fr.append(side_frame(spec, p))
    return fr


def idle_side(spec):
    base = dict(spec.get("idle_pose", {}))
    return [side_frame(spec, dict(base, breath=0)), side_frame(spec, dict(base, breath=1, ribbon=1)),
            side_frame(spec, dict(base, breath=1, bob=1, ribbon=2)), side_frame(spec, dict(base, breath=0, bob=1, ribbon=1))]


def walk_front(spec, back=False):
    out = []
    for i in range(4):
        p = dict(l_lift=[0, 0, 1, 5][i], r_lift=[1, 5, 0, 0][i], bob=[0, -1, 0, -1][i],
                 l_arm=[-1, -3, -6, -3][i], l_ax=[-2, 0, 3, 0][i], r_arm=[-6, -3, -1, -3][i], r_ax=[3, 0, -2, 0][i],
                 sway=[1, 0, -1, 0][i], dx=[-1, 0, 1, 0][i])
        p.update(spec.get("walk_front_pose", {}))
        out.append(front_frame(spec, p, back))
    return out


def idle_front(spec, back=False):
    base = dict(spec.get("idle_front_pose", {}))
    seq = [dict(), dict(l_arm=1, r_arm=1), dict(bob=1, l_arm=1, r_arm=1), dict(bob=1)]
    return [front_frame(spec, dict(base, **q), back) for q in seq]


ARM_KEYS = ("near_arm", "far_arm", "elbow", "far_elbow", "item_rel", "far_item_rel")


def fw(p):
    """pose tables below were written with negative = forward; the skeleton uses + = toward facing"""
    q = dict(p)
    for k in ARM_KEYS:
        if k in q: q[k] = -q[k]
    return q


def weapon_of(spec):
    return spec.get("weapon")


def battle_set(spec):
    _sf = side_frame
    side_frame_ = lambda sp, p: _sf(sp, fw(p))
    return _battle_set(spec, side_frame_)


def fit_frame(render, spec, pose, margin=1):
    """render, and if the frame touches the cell edge, slide the pose back (dx) until it keeps a margin"""
    img = render(spec, pose)
    for _ in range(12):
        bb = img.getbbox()
        if not bb: break
        if bb[2] > W - margin:
            pose = dict(pose, dx=pose.get("dx", 0) - (bb[2] - (W - margin)))
        elif bb[0] < margin:
            pose = dict(pose, dx=pose.get("dx", 0) + (margin - bb[0]))
        else:
            break
        img = render(spec, pose)
    return img


def _battle_set(spec, side_frame):
    w = weapon_of(spec)
    bow = w == "bow"
    stance = dict(near_leg=16, far_leg=-14, near_arm=-50 if not bow else -80, elbow=60 if not bow else 0, far_arm=20, item=w,
                  item_rel=spec.get("battle_rel", 40 if w in ("sabre", "sword", "huandao", "wrapped_sword") else 0), lean=1)
    if w in ("trident", "staff"):
        stance.update(near_arm=-60, elbow=10, item_rel=-50, far_arm=-50, far_elbow=20)
    if bow:
        stance.update(near_arm=-90, elbow=0, item_rel=0, far_arm=-80, far_elbow=0)
    if w is None:
        stance.update(near_arm=-60, elbow=-70, far_arm=-40, far_elbow=-60, item=None)
    idle = [side_frame(spec, dict(stance)), side_frame(spec, dict(stance, bob=1, breath=1))]
    # attack: wind-up, lunge, strike, recover
    if bow:
        att = [dict(stance), dict(stance, lean=-1), dict(stance, lean=-2), dict(stance, lean=0, near_arm=-80)]
        specs = [dict(spec, _draw=0), dict(spec, _draw=4), dict(spec, _draw=6), dict(spec, _draw=0)]
        attack = [fit_frame(side_frame, s, p) for s, p in zip(specs, att)]
    else:
        if w in ("trident", "staff"):
            seq = [dict(lean=-2, near_arm=-40, item_rel=-55, dx=-3), dict(lean=3, near_arm=-75, elbow=0, item_rel=-15, dx=-1, near_leg=26, far_leg=-22),
                   dict(lean=4, near_arm=-85, elbow=0, item_rel=-5, dx=0, near_leg=28, far_leg=-24), dict(lean=1, dx=-1)]
        elif w is None:
            seq = [dict(lean=-1, near_arm=-30, elbow=-90), dict(lean=3, near_arm=-90, elbow=0, dx=2, near_leg=24),
                   dict(lean=4, near_arm=-95, elbow=0, dx=3, near_leg=26), dict(lean=1)]
        else:
            seq = [dict(lean=-2, near_arm=150, elbow=20, item_rel=10, dx=-1),
                   dict(lean=2, near_arm=-150, elbow=0, item_rel=0, dx=2, near_leg=24, far_leg=-20),
                   dict(lean=4, near_arm=-60, elbow=10, item_rel=15, dx=0, near_leg=28, far_leg=-24),
                   dict(lean=2, near_arm=-40, elbow=30, item_rel=30, dx=2)]
        attack = [fit_frame(side_frame, spec, dict(stance, **s)) for s in seq]
    hit = [side_frame(spec, dict(stance, lean=-3, dx=-2, near_arm=-20, far_arm=30, head_dx=-1, bob=1)),
           side_frame(spec, dict(stance, lean=-2, dx=-1, near_arm=-30, far_arm=25, bob=0))]
    # down: kneel, fall, lying
    stagger = side_frame(spec, dict(stance, lean=-4, dx=-3, near_leg=-10, far_leg=-26, near_arm=-20, far_arm=40, head_dx=-1, head_dy=1))
    kneel = side_frame(spec, dict(stance, near_leg=60, far_leg=-10, air=-9, lean=3, near_arm=-10, elbow=0, far_arm=-10, head_dy=1, item_behind=True, item_rel=-60))
    slump = side_frame(spec, dict(near_leg=85, far_leg=75, lean=-3, head_dx=-1, head_dy=2, near_arm=-30, elbow=0, far_arm=-35, item=w, item_rel=-80, item_behind=True))
    down = [stagger, kneel, slump]
    wide = wide_down(spec, side_frame)
    return idle, attack, hit, down, wide


WW, WH, WGROUND, WHIP = 96, 64, 60, 48


def wide_down(spec, side_frame):
    """real lying-down fall in 96x64 cells, head to the right: rotate the body about the hips, rest on the ground"""
    m = metrics(spec)
    poses = [(-62, dict(near_leg=8, far_leg=-12, near_arm=-60, far_arm=-40, elbow=0, item=None, head_dy=1)),
             (-80, dict(near_leg=4, far_leg=-6, near_arm=-120, far_arm=-100, elbow=0, item=None)),
             (-90, dict(near_leg=2, far_leg=-3, near_arm=-160, far_arm=-150, elbow=0, item=None))]
    out = []
    for deg, p in poses:
        img = side_frame(spec, p)
        big = Image.new("RGBA", (W * 3, H * 3), (0, 0, 0, 0)); big.alpha_composite(img, (W, H))
        hip = (W + 32, H + m["hip_y"])
        r = big.rotate(deg, resample=Image.NEAREST, center=hip)
        bb = r.getbbox()
        frame = Image.new("RGBA", (WW, WH), (0, 0, 0, 0))
        if bb:
            ox = WHIP - hip[0]; oy = WGROUND - bb[3]
            shifted = Image.new("RGBA", (WW, WH), (0, 0, 0, 0))
            shifted.paste(r, (ox, oy), r)
            frame = shifted
        out.append(frame)
    if spec.get("weapon"):          # dropped weapon lying beside the body on the last frame
        im = outlined(draw_item(spec["weapon"], (20, 58), 92, spec))
        last = Image.new("RGBA", (WW, WH), (0, 0, 0, 0)); last.paste(im, (0, 0), im)
        last.alpha_composite(out[-1]); out[-1] = last
    return out


def rotate_about_feet(img, deg, lift):
    big = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); big.paste(img, (W // 2, H // 2))
    r = big.rotate(deg, resample=Image.NEAREST, center=(W // 2 + 32, H // 2 + GROUND))
    bb = r.getbbox()
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if not bb: return out
    crop = r.crop(bb)
    if crop.width > W: crop = crop.crop((crop.width - W, 0, crop.width, crop.height))
    x = (W - crop.width) // 2 if deg > -60 else W - crop.width
    out.paste(crop, (max(0, x), GROUND + 1 - crop.height - lift + (lift if deg <= -80 else 0)), crop)
    return out


# ---------------------------------------------------------------- specials (named per art list; all side view facing right)
def specials(spec):
    s = {}
    for name, frames in spec.get("specials", {}).items():
        s[name] = [side_frame(spec, fw(f)) for f in frames]
    return s


# ================================================================ sheet assembly
def build(cid, spec):
    anims = {}
    anims["idle_side"] = idle_side(spec)
    anims["idle_down"] = idle_front(spec)
    anims["idle_up"] = idle_front(spec, back=True)
    anims["walk_side"] = walk_side(spec)
    anims["walk_down"] = walk_front(spec)
    anims["walk_up"] = walk_front(spec, back=True)
    if spec.get("battle", True):
        bi, at, hi, dn, wide = battle_set(spec)
        anims["battle_idle"], anims["attack"], anims["hit"], anims["down_stand"] = bi, at, hi, dn
    anims.update(specials(spec))
    hcols = 8
    order = list(anims)
    cells = []; rows = []
    # pack animations row by row without splitting an animation over two rows
    col = 0; row = 0; index = {}
    for name in order:
        n = len(anims[name])
        if col + n > hcols: row += 1; col = 0
        index[name] = list(range(row * hcols + col, row * hcols + col + n)); col += n
    vrows = row + 1
    sheet = Image.new("RGBA", (W * hcols, H * vrows), (0, 0, 0, 0))
    for name in order:
        for fi, img in zip(index[name], anims[name]):
            sheet.alpha_composite(quantize(img), ((fi % hcols) * W, (fi // hcols) * H))
    fps = dict(idle_side=3, idle_down=3, idle_up=3, walk_side=8, walk_down=8, walk_up=8, battle_idle=3, attack=10, hit=8, down=6)
    meta_anims = {}
    for name in order:
        fr = index[name]
        meta_anims[name] = {"frames": fr, "fps": fps.get(name, spec.get("special_fps", {}).get(name, 6)),
                            "loop": name not in ("down_stand",) and not name.startswith("skill") and name not in spec.get("once", ())}
    # aliases the current game uses (side view only, flip for left)
    meta_anims["idle"] = dict(meta_anims["idle_side"]); meta_anims["walk"] = dict(meta_anims["walk_side"])
    if spec.get("battle", True):
        wsheet = Image.new("RGBA", (WW * len(wide), WH), (0, 0, 0, 0))
        for i, f in enumerate(wide):
            wsheet.alpha_composite(quantize(f), (i * WW, 0))
        os.makedirs(OUT, exist_ok=True); wsheet.save(os.path.join(OUT, f"{cid}_wide.png"))
        wd = {"image": f"{cid}_wide.png", "frame_width": WW, "frame_height": WH, "hframes": len(wide),
              "pivot": {"x": WHIP, "y": WGROUND}}
        meta_anims["down"] = dict(wd, frames=list(range(len(wide))), fps=8, loop=False)
        meta_anims["fall"] = dict(wd, frames=list(range(len(wide))), fps=8, loop=False)
    for alias, src in spec.get("aliases", {}).items():
        meta_anims[alias] = dict(meta_anims[src])
    meta = {"image": f"{cid}.png", "frame_width": W, "frame_height": H, "hframes": hcols, "vframes": vrows, "facing": "right",
            "pivot": {"x": 32, "y": 95, "note": "feet at the bottom centre of every cell"},
            "animations": meta_anims,
            "directions": "idle_/walk_ + side (drawn facing right; flip for left), down (towards camera), up (away). idle/walk = side aliases used by the current game.",
            "frame_index_formula": "index = row * hframes + column",
            "palette_colours": len({c[1][:3] for c in sheet.getcolors(1 << 20) if c[1][3]}),
            "_source": "art/ai_round2/actors.py (procedural layered pixel art, no AI model); costume per docs/design/07 section 3 and art_list.md"}
    os.makedirs(OUT, exist_ok=True)
    sheet.save(os.path.join(OUT, f"{cid}.png"))
    with open(os.path.join(OUT, f"{cid}.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    return sheet, index, anims


def quantize(img):
    """snap every opaque pixel to the global palette"""
    px = img.load(); out = img.copy(); o = out.load()
    pal = PALETTE + [P["ink"]]
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a < 128:
                o[x, y] = (0, 0, 0, 0); continue
            best = min(pal, key=lambda c: (c[0] - r) ** 2 + (c[1] - g) ** 2 + (c[2] - b) ** 2)
            o[x, y] = best + (255,)
    return out


def preview(cid, sheet, index, scale=3):
    from PIL import ImageFont
    rows = []
    font = None
    try: font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 14)
    except Exception: pass
    names = list(index)
    pw = 8 * W * scale + 140; ph = 0
    blocks = []
    for n in names:
        fr = index[n]; strip = Image.new("RGBA", (len(fr) * W, H), (0, 0, 0, 0))
        for i, fi in enumerate(fr):
            strip.paste(sheet.crop(((fi % 8) * W, (fi // 8) * H, (fi % 8 + 1) * W, (fi // 8 + 1) * H)), (i * W, 0))
        blocks.append((n, strip.resize((strip.width * scale, strip.height * scale), Image.NEAREST)))
    ph = sum(b.height + 6 for _, b in blocks) + 10
    im = Image.new("RGBA", (pw, ph), (70, 82, 84, 255)); d = ImageDraw.Draw(im); y = 5
    for n, b in blocks:
        d.text((6, y + 4), n, fill=(240, 232, 210), font=font); im.alpha_composite(b, (136, y)); y += b.height + 6
    os.makedirs(os.path.join(D, "out", "preview"), exist_ok=True)
    im.convert("RGB").save(os.path.join(D, "out", "preview", f"{cid}_preview.png"))


if __name__ == "__main__":
    from actor_specs import SPECS
    ids = sys.argv[1:] or list(SPECS)
    for cid in ids:
        sheet, index, anims = build(cid, SPECS[cid])
        preview(cid, sheet, index)
        print("ok", cid, sheet.size)
