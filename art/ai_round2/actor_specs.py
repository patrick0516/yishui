# -*- coding: utf-8 -*-
"""Costume specs for actors.py.  Appearance follows docs/design/07 section 3 + art_list.md pixel keys.
Silhouette rule: every character differs in at least two of  body/height, headwear outline, garment length, held prop."""


def cyc(n, f):
    return [f(i) for i in range(n)]


WALK_LEGS = [(22, -22, 0, 0, -16, 16), (0, 0, 0, 3, 0, 0), (-22, 22, 0, 0, 16, -16), (0, 0, 3, 0, 0, 0)]


def walk_with(extra):
    out = []
    for i, (la, fa, nl, fl, na, faa) in enumerate(WALK_LEGS):
        p = dict(near_leg=la, far_leg=fa, near_lift=nl, far_lift=fl, near_arm=na, far_arm=faa, sway=[1, 0, -1, 0][i], bob=[0, -1, 0, -1][i], ribbon=[1, 2, 1, 2][i])
        p.update(extra(i) if callable(extra) else extra)
        out.append(p)
    return out


def run_cycle(extra=None):
    out = []
    for i in range(4):
        p = dict(near_leg=[38, 5, -34, 5][i], far_leg=[-34, 5, 38, 5][i], near_lift=[0, 6, 0, 0][i], far_lift=[0, 0, 0, 6][i],
                 near_arm=[-40, 0, 40, 0][i], far_arm=[40, 0, -40, 0][i], elbow=-50, far_elbow=-50, lean=3, bob=[0, -2, 0, -2][i], sway=[2, 0, -2, 0][i], ribbon=3)
        if extra: p.update(extra)
        out.append(p)
    return out


SIT = dict(near_leg=80, far_leg=70, near_arm=40, elbow=-60, far_arm=30, far_elbow=-50, lean=1, hem_lift=0)
KNEEL = dict(near_leg=60, far_leg=-10, air=-9, lean=3, near_arm=30, elbow=-20, far_arm=20)
CARRY = dict(near_arm=-170, elbow=10, far_arm=-170, far_elbow=10, carry="clams")
LAMP = [dict(near_arm=-160, elbow=0, far_arm=-150, far_elbow=0, item="lamp", head_dy=-1, lean=-1),
        dict(near_arm=-165, elbow=0, far_arm=-155, far_elbow=0, item="lamp", head_dy=-1, lean=-1, bob=-1)]

HERO = dict(
    body="adult", top="teal", sleeve="teal", lower="robe", trousers="frost", shoes="straw", headwear="futou_soft",
    collar="round", belt="rope", jade=True, back_sword=True, cuff_patch=True, worn_hem=True, salt=True, slit=True,
    patch_hem=True, stern=True, loose_strands=True, weapon="huandao", battle_rel=40,
    specials={
        "carry_walk": walk_with(lambda i: dict(CARRY, near_arm=-170, far_arm=-170)),
        "carry_idle": [dict(CARRY), dict(CARRY, bob=1)],
        "blade_idle": [dict(near_arm=-30, elbow=40, item="huandao", item_rel=50), dict(near_arm=-30, elbow=40, item="huandao", item_rel=50, bob=1)],
        "skill_jianzhu": [dict(near_arm=160, elbow=10, item="huandao", lean=-2, dx=-2, near_leg=10, far_leg=-10),
                          dict(near_arm=-170, elbow=0, item="huandao", lean=0, dx=0, near_leg=20, far_leg=-18, item_rel=0),
                          dict(near_arm=-110, elbow=0, item="huandao", lean=3, dx=4, near_leg=30, far_leg=-26, item_rel=0),
                          dict(near_arm=-70, elbow=0, item="huandao", lean=4, dx=6, near_leg=32, far_leg=-28, item_rel=-10),
                          dict(near_arm=-40, elbow=10, item="huandao", lean=4, dx=6, near_leg=32, far_leg=-28, item_rel=-20, air=2),
                          dict(near_arm=-30, elbow=40, item="huandao", lean=1, dx=2, item_rel=50)],
        "skill_hengdao": [dict(near_arm=-20, elbow=-80, item="huandao", item_rel=-90, lean=-1, dx=-1),
                          dict(near_arm=-90, elbow=0, item="huandao", item_rel=0, lean=2, dx=2, near_leg=26, far_leg=-22),
                          dict(near_arm=-100, elbow=0, item="huandao", item_rel=10, lean=4, dx=5, near_leg=30, far_leg=-26),
                          dict(near_arm=-40, elbow=30, item="huandao", item_rel=40, lean=1, dx=2)],
        "hang_lamp": LAMP,
        "catch_shuttle": [dict(near_arm=-120, elbow=-20, item="shuttle", lean=-1), dict(near_arm=-60, elbow=-40, item="shuttle")],
        "kneel": [dict(KNEEL, item=None), dict(KNEEL, item=None, near_arm=-10, elbow=-90, head_dy=1)],
    },
    aliases={"draw_blade": "blade_idle", "block": "battle_idle", "support": "carry_idle", "sit": "kneel"},
    special_fps={"skill_jianzhu": 10, "skill_hengdao": 10, "carry_walk": 8}, once=("skill_jianzhu", "skill_hengdao"),
)

SPECS = {
    "hero": HERO,
    "fisher_wife": dict(
        body="woman", top="indigo", lower="skirt", lower_col="brown", trousers="brown", shoes="bare", headwear="headscarf",
        collar="cross", belt="sash", sash_col="indigo_sh", apron=True, smile=True, weapon=None,
        specials={"hang_lamp": LAMP,
                  "grabbed": [dict(near_arm=-150, elbow=0, far_arm=-140, lean=-3, dx=-2, head_dx=-1, bob=-1), dict(near_arm=-140, elbow=10, far_arm=-130, lean=-4, dx=-3, head_dx=-1)],
                  "bandage_sit": [dict(SIT, item="cloth"), dict(SIT, near_arm=60, elbow=-90, item="cloth")]},
        aliases={"busy": "bandage_sit", "sit": "bandage_sit", "support": "idle_side"},
        battle=True),
    "old_fisher": dict(
        body="old_w", hunch=3, top="greybrown", lower="jacket", trousers="greybrown", shoes="straw", headwear=None, grey=True,
        beard="grey", scar=True, hat_on_back=True, calf_wrap=True, collar="cross", belt="rope", hold="cane", hold_rel=0, limp=True,
        idle_pose=dict(near_arm=25, elbow=-10), walk_pose=dict(), weapon="staff",
        specials={"throw_shuttle": [dict(near_arm=170, elbow=20, item="shuttle", lean=-2), dict(near_arm=-100, elbow=0, item="shuttle", lean=3, dx=2)],
                  "throw_blade": [dict(near_arm=170, elbow=20, item="sword", lean=-2), dict(near_arm=-100, elbow=0, item=None, lean=3, dx=2)],
                  "mend_sit": [dict(SIT, item="net", hunch=0), dict(SIT, item="net", near_arm=50, elbow=-80)]},
        aliases={"limp": "walk_side", "busy": "mend_sit", "sit": "mend_sit"}),
    "lookout": dict(
        body="teen", top="ochre", lower="jacket", trousers="ochre", shorts=True, shoes="bare", headwear="buns2", whistle=True,
        wrist_cord=True, big_eyes=True, fringe=True, collar="cross", belt="sash", sash_col="brown", weapon="staff",
        specials={"blow_whistle": [dict(near_arm=-30, elbow=-140, lean=-1), dict(near_arm=-30, elbow=-140, lean=-2, bob=-1, head_dy=-1)],
                  "run_side": run_cycle()},
        aliases={"run": "run_side"}, special_fps={"run_side": 12}),
    "stranger": dict(
        body="tall", top="seablue", lower="robe", lower_col="seablue", trousers="seablue", shoes="straw", headwear="conical",
        cape="straw", collar="cross", belt="sash", sash_col="black", leg_wrap=True, beard="short", weapon="staff",
        hold="staff", hold_rel=0, mirror=True),
    "peddler": dict(
        body="adult", top="brown", lower="jacket", trousers="greybrown", shoes="straw", headwear="conical", leg_wrap=True,
        collar="cross", belt="sash", sash_col="ochre", pole=True, beard="moustache", smile=True, weapon=None,
        idle_pose=dict(near_arm=25, elbow=150, far_arm=-20, far_elbow=-150), walk_pose=dict(near_arm=25, elbow=150, far_arm=-20, far_elbow=-150)),
    "xiaoqi": dict(
        body="tall", top="black", lower="robe", trousers="black", shoes="boots", headwear="futou_hard", collar="round",
        emblem=True, belt="sash", sash_col="candle", hem_trim="candle", token=True, hip_sword=True, stern=True, weapon="huandao", slit=True),
    "zhu_liu": dict(
        body="lean", top="seablue_sh", sleeve="seablue_sh", lower="jacket", lower_col="seablue_sh", trousers="black", shoes="boots",
        headwear="futou_crooked", collar="round", belt="sash", sash_col="ochre", leg_wrap=True, leg_wrap_col="frost",
        hold="staff", hold_rel=-10, weapon="staff", smile=True,
        idle_pose=dict(near_arm=10, elbow=0), walk_pose=dict(near_arm=10, elbow=0)),
    "ma_ping": dict(
        body="stocky", top="black", lower="jacket", trousers="black", shoes="boots", headwear="futou_black", collar="round",
        belt="leather", armor="brown", beard="full_grey", stern=True, weapon="sword", hold="sword", hold_rel=20),
    "wu_san": dict(
        body="stocky", dark_skin=True, bare_chest=True, vest="brown", vest_shoulder=True, bare_arms=True, tattoo=True, lower="trousers",
        trousers="greybrown", shorts=False, shoes="bare", headwear="red_band", earring=True, token=True, belt="sash", sash_col="pirate_red",
        beard="short", stern=True, weapon="sabre", hold="sabre", hold_rel=30),
    "pirate_blade": dict(
        body="lean", bare_chest=True, vest="greybrown", vest_shoulder=True, bare_arms=True, lower="trousers", trousers="seablue", shorts=True,
        shoes="bare", headwear="red_band", belt="sash", sash_col="pirate_red", weapon="sabre", hold="sabre", hold_rel=30, stern=True),
    "pirate_blade_b": dict(
        body="lean", dark_skin=True, bare_chest=True, vest="brown", vest_shoulder=True, bare_arms=True, lower="trousers", trousers="greybrown", shorts=True,
        shoes="bare", headwear="red_band", belt="sash", sash_col="pirate_red", weapon="sabre", hold="sabre", hold_rel=30, beard="moustache"),
    "pirate_fork": dict(
        body="stocky", top="greybrown", sleeve="greybrown", bare_arms=True, lower="trousers", trousers="brown", shorts=True, shoes="bare",
        headwear="red_band", belt="rope", collar="cross", beard="full", weapon="trident", hold="trident", hold_rel=0),
    "pirate_bow": dict(
        body="lean", top="frost", sleeve="frost", lower="jacket", lower_col="frost", trousers="seablue", shorts=True, shoes="bare",
        headwear="red_band", quiver=True, belt="sash", sash_col="pirate_red", salt=True, collar="cross", weapon="bow", hold="bow", hold_rel=0),
    "he_siniang": dict(
        body="woman", top="madder", lower="skirt", lower_col="black", trousers="black", shoes="bare", headwear="high_bun",
        collar="cross", belt="sash", sash_col="black", keys=True, smile=True, weapon=None, hold="abacus",
        idle_pose=dict(near_arm=40, elbow=70), walk_pose=dict(near_arm=40, elbow=70)),
    "a_you": dict(
        body="child", top="apricot", sleeve="apricot", lower="jacket", trousers="ochre", shoes="bare", headwear="buns2",
        collar="cross", belt="sash", sash_col="madder", big_eyes=True, blush=True, smile=True, weapon=None, hold="shuttlecock", battle=False,
        specials={"skill_jianzhu": [dict(near_leg=0, far_leg=0, near_arm=-40), dict(near_leg=-60, far_leg=0, near_lift=8, near_arm=-60, bob=-1),
                                    dict(near_leg=0, far_leg=0, near_arm=-40, item="shuttlecock", item_rel=180), dict(near_leg=-60, far_leg=0, near_lift=8, near_arm=-60)]},
        aliases={"busy": "skill_jianzhu"}),
    "old_wang": dict(
        body="old_w", hunch=2, top="frost_sh" if False else "frost", sleeve="frost", lower="robe", lower_col="frost", trousers="frost",
        shoes="straw", headwear="low_bun", grey=True, cape="straw", collar="cross", belt="sash", sash_col="greybrown", wrist_cord=False,
        smile=True, weapon=None, battle=False, bracelet=True),
    "zhou_sao": dict(
        body="woman", top="ochre", sleeve="skin", lower="skirt", lower_col="ochre", trousers="ochre", shoes="bare", headwear="low_bun",
        bun_cloth="indigo", baby=True, collar="cross", belt="sash", sash_col="indigo", weapon=None, battle=False),
}
