# -*- coding: utf-8 -*-
"""Paint-over passes for the hero opening design sheet (base = candidate B s5102 upscaled 2x; face from candidate D s5104).
Coordinates are in sheet/base2x.png pixels (2432x1664). Front figure x 192-864, side 960-1520, back 1600-2272."""

ROBE = (46, 75, 74); ROBE_L = (64, 96, 92); BAND = (30, 56, 56); RIM = (70, 104, 100)
WHITE = (236, 232, 218); SKIN = (254, 204, 170); BG = (255, 255, 255)
CAP = (62, 64, 70); CAP_HI = (92, 96, 102); CAP_SH = (40, 42, 48)
STRAW = (196, 166, 104); STRAW_D = (138, 108, 62); CLOTH = (150, 136, 108); CLOTH_D = (104, 92, 72)
JADE = (190, 212, 186); JADE_D = (120, 150, 124); LEATHER = (74, 50, 36); SALT = (214, 218, 206); STITCH = (206, 188, 140)

STYLE = ("Full-body character design sheet art, flat colours with simple two-tone cel shading, thick clean dark outline, "
         "clean elegant 2D game character concept art, plain white background")

FRONT_PROMPT = ("Front view of a lean young man standing upright, arms at his sides. "
                "On his head a plain dark grey cloth futou cap: a soft cloth cap wrapping the whole skull, with a smooth rounded raised knob on top, no hair bun visible. "
                "He wears a long deep teal robe with a ROUND CREW-NECK collar: a neat round collar band hugging the base of his neck, a thin white undershirt rim inside it, "
                "a small cloth knot fastening at his right shoulder, the chest is one smooth fabric panel with no lapels and no centre opening, faded fabric with pale salt stains "
                "and a few mended patches with coarse hemp stitches on the sleeves and hem. A hemp rope tied around the waist as a belt, a small old pale jade plaque hangs on a "
                "short leather strap at his left hip. A cloth-wrapped sword is carried on his back, a round iron ring pommel wrapped in old cloth peeks above his right shoulder, "
                "a cloth strap runs diagonally across his chest. White trousers, woven straw sandals with braided straw straps crossing over the instep and tied around the ankles. "
                + STYLE)


def front_a():
    paints = [
        # ---- head: bun + green band -> plain cloth futou
        ("rectangle", (380, 30, 660, 175), BG),
        ("chord", (404, 118, 632, 330), CAP),                       # upper half dome
        ("ellipse", (462, 62, 574, 176), CAP),                      # raised knob (jinzi)
        ("ellipse", (482, 76, 522, 112), CAP_HI),
        ("line", [(408, 228), (626, 228)], (CAP_SH, 8)),            # lower edge of the cap
        # ---- torso: crossed lapels -> smooth panel + round collar
        ("blur", (404, 476, 640, 748), 30), ("blur", (404, 476, 640, 748), 30),
        ("polygon", [(392, 470), (648, 470), (660, 746), (384, 746)], ROBE),
        ("blur", (400, 472, 644, 750), 10),
        ("polygon", [(476, 400), (556, 400), (560, 450), (472, 450)], SKIN),          # throat
        ("ellipse", (444, 414, 588, 482), WHITE),
        ("ellipse", (462, 404, 570, 460), SKIN),
        ("polygon", [(474, 395), (558, 395), (566, 440), (466, 440)], SKIN),
        ("ring", (438, 410, 594, 490), (BAND, 14)),
        ("ring", (438, 408, 594, 486), (RIM, 3)),
        ("ellipse", (424, 438, 452, 466), BAND),                    # knot at wearer's right shoulder (viewer left)
        # centre opening line + dark gap below the belt -> plain robe
        ("rectangle", (452, 812, 502, 1388), ROBE),
        ("blur", (440, 806, 512, 1392), 10),
        ("rectangle", (456, 1380, 492, 1424), ROBE),
        # ---- wear: salt stains + patches
        ("stain", (300, 1300, 420, 1380), (SALT, .45, 14)), ("stain", (560, 1320, 700, 1390), (SALT, .4, 16)),
        ("stain", (250, 860, 320, 930), (SALT, .35, 12)), ("stain", (600, 1180, 660, 1240), (SALT, .25, 12)),
        ("polygon", [(262, 880), (318, 870), (326, 930), (270, 940)], ROBE_L),
        ("dash", [(262, 880), (318, 870)], (STITCH, 3)), ("dash", [(318, 870), (326, 930)], (STITCH, 3)),
        ("dash", [(326, 930), (270, 940)], (STITCH, 3)), ("dash", [(270, 940), (262, 880)], (STITCH, 3)),
        ("polygon", [(600, 1300), (660, 1296), (662, 1350), (602, 1356)], ROBE_L),
        ("dash", [(600, 1300), (660, 1296)], (STITCH, 3)), ("dash", [(660, 1296), (662, 1350)], (STITCH, 3)),
        ("dash", [(662, 1350), (602, 1356)], (STITCH, 3)), ("dash", [(602, 1356), (600, 1300)], (STITCH, 3)),
        # ---- jade plaque at wearer's left hip (viewer right)
        ("rectangle", (628, 796, 644, 846), LEATHER),
        ("rectangle", (620, 840, 654, 876), JADE_D), ("rectangle", (624, 844, 650, 872), JADE),
        # ---- sword on back: cloth-wrapped grip + ring pommel above wearer's right shoulder, strap across chest
        ("line", [(400, 474), (356, 392)], (CLOTH, 22)),
        ("dash", [(400, 474), (356, 392)], (CLOTH_D, 4)),
        ("ring", (322, 346, 364, 388), ((58, 54, 50), 8)),
        ("line", [(420, 478), (650, 760)], (CLOTH_D, 16)),
        # ---- feet: flip-flops -> woven straw sandals
        ("polygon", [(300, 1580), (462, 1574), (466, 1600), (304, 1606)], STRAW),
        ("polygon", [(578, 1574), (742, 1580), (738, 1606), (574, 1600)], STRAW),
        ("line", [(320, 1586), (450, 1582)], (STRAW_D, 3)), ("line", [(590, 1582), (722, 1586)], (STRAW_D, 3)),
        ("line", [(330, 1572), (400, 1536), (452, 1574)], (STRAW, 8)), ("line", [(360, 1576), (420, 1524)], (STRAW, 8)),
        ("line", [(400, 1500), (440, 1520), (456, 1500)], (STRAW, 7)),
        ("line", [(590, 1574), (640, 1536), (716, 1574)], (STRAW, 8)), ("line", [(690, 1576), (630, 1524)], (STRAW, 8)),
        ("line", [(596, 1500), (614, 1520), (650, 1500)], (STRAW, 7)),
    ]
    masks = [("ellipse", (392, 40, 646, 248)), ("rectangle", (380, 125, 420, 170)),
             ("rectangle", (366, 396, 672, 760)), ("rectangle", (436, 800, 518, 1430)),
             ("ellipse", (290, 1290, 430, 1390)), ("ellipse", (550, 1290, 710, 1400)), ("ellipse", (240, 850, 336, 950)),
             ("ellipse", (590, 1170, 670, 1250)), ("rectangle", (614, 790, 660, 882)),
             ("line", [(410, 480), (340, 360)]), ("line", [(420, 478), (650, 760)]),
             ("rectangle", (286, 1490, 476, 1616)), ("rectangle", (564, 1490, 752, 1616))]
    return dict(name="front_a", base="sheet/base2x.png", tile=(192, 0, 864, 1664), paints=paints, masks=masks,
                grow=8, blur=6, denoise=0.62, seeds=[6101, 6102], prompt=FRONT_PROMPT,
                note="front view: futou, round collar, wear, jade plaque, back sword, straw sandals")


PASSES = {"front_a": front_a}


# ---------------- front, region passes on front_a_s6101 (tiles upscaled x2 for detail) ----------------
CAP_PROMPT = ("Close-up of a young man's head wearing a plain dark grey soft cloth futou cap: the cloth wraps the whole skull with soft natural folds and creases, "
              "a smooth rounded raised knob on top of the head, the lower edge of the cloth sits neatly on the forehead, no hair bun, no brim, not a knitted beanie. "
              + STYLE)
NECK_PROMPT = ("Chest and neck of a young man in a deep teal robe with a LOW ROUND CREW-NECK collar: a flat neat round collar band lying low around the base of the neck, "
               "a thin white undershirt rim showing just inside it, the bare neck clearly visible above it, a small cloth knot at his right shoulder, smooth chest with no lapels, "
               "no necklace, no choker, no turtleneck. " + STYLE)
FEET_PROMPT = ("Feet of a young man wearing traditional woven straw sandals (caoxie): a thick sole of braided rice straw, thin twisted straw cords run from the toe loop, "
               "cross in an X over the top of the foot through small side loops and wrap around the ankle, bare toes visible, white trousers above. " + STYLE)
FACE_PROMPT = ("Front view face of a lean young man in his late twenties: a narrow refined face with slightly hollow cheeks and a defined jaw, "
               "narrow almond-shaped dark eyes under half-lowered eyelids, straight thin dark eyebrows, a straight nose, closed lips in a neutral line, "
               "pale skin with faint shadows under the eyes, cold, calm, weary and dignified, adult, not a child, not angry. " + STYLE)
DFACE = "raw/hero_sheet_cand_s5104.png"


def f_cap():
    b = "sheet/front_a_s6101.png"
    paints = [("blur", (404, 186, 634, 236), 6),
              ("line", [(410, 222), (470, 230), (520, 232), (570, 230), (630, 222)], (CAP_SH, 5)),
              ("line", [(430, 150), (470, 186), (500, 196)], (CAP_SH, 4)), ("line", [(610, 150), (570, 184), (540, 194)], (CAP_SH, 4)),
              ("line", [(480, 126), (520, 136), (560, 126)], (CAP_SH, 4))]
    masks = [("ellipse", (396, 52, 642, 250)), ("rectangle", (398, 182, 640, 240))]
    return dict(name="f_cap", base=b, tile=(320, 0, 720, 400), scale=2, paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.58, seeds=[6111, 6112], prompt=CAP_PROMPT, note="front: beanie-like cap -> soft cloth futou")


def f_neck():
    b = "sheet/f_cap_best.png"
    paints = [("polygon", [(404, 462), (636, 462), (648, 540), (392, 540)], ROBE),
              ("blur", (400, 458, 640, 544), 8),
              ("polygon", [(490, 396), (556, 396), (562, 462), (484, 462)], SKIN),
              ("ellipse", (452, 440, 590, 500), WHITE),
              ("ellipse", (470, 430, 572, 478), SKIN), ("polygon", [(484, 420), (562, 420), (568, 456), (478, 456)], SKIN),
              ("ring", (446, 436, 596, 512), (BAND, 13)), ("ring", (446, 434, 596, 508), (RIM, 3)),
              ("ellipse", (432, 462, 458, 488), BAND)]
    masks = [("rectangle", (420, 392, 624, 520)), ("rectangle", (396, 456, 646, 548))]
    return dict(name="f_neck", base=b, tile=(320, 304, 720, 624), scale=2, paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.55, seeds=[6121, 6122], prompt=NECK_PROMPT, note="front: turtleneck + choker -> low round collar")


def _sandal(cx, flip):
    s = -1 if flip else 1
    X = lambda x: cx + s * x
    ops = [("polygon", [(X(-130), 1590), (X(40), 1586), (X(42), 1612), (X(-128), 1614)], STRAW)]
    for i in range(-124, 40, 9):
        ops.append(("line", [(X(i), 1614), (X(i + 6), 1590)], (STRAW_D, 2)))
    ops += [("polygon", [(X(-110), 1556), (X(-40), 1562), (X(-40), 1592), (X(-120), 1592)], SKIN),
            ("line", [(X(-112), 1584), (X(-30), 1540), (X(20), 1520)], (STRAW_D, 8)), ("line", [(X(-112), 1584), (X(-30), 1540), (X(20), 1520)], (STRAW, 4)),
            ("line", [(X(-60), 1590), (X(-20), 1536), (X(-10), 1516)], (STRAW_D, 8)), ("line", [(X(-60), 1590), (X(-20), 1536), (X(-10), 1516)], (STRAW, 4)),
            ("line", [(X(20), 1594), (X(18), 1520)], (STRAW_D, 7)), ("line", [(X(20), 1594), (X(18), 1520)], (STRAW, 3))]
    return ops


def f_feet():
    b = "sheet/f_neck_best.png"
    paints = _sandal(430, False) + _sandal(620, True)
    masks = [("rectangle", (286, 1496, 480, 1620)), ("rectangle", (570, 1496, 770, 1620))]
    return dict(name="f_feet", base=b, tile=(272, 1440, 784, 1632), scale=2, paints=paints, masks=masks, grow=6, blur=5,
                denoise=0.6, seeds=[6131, 6132], prompt=FEET_PROMPT, note="front: slide sandals -> woven straw sandals")


def f_face():
    b = "sheet/f_feet_best.png"
    paints = [("ellipse", (444, 236, 596, 340), SKIN),
              ("paste", None, ("sheet/dface_hr_s6162_hr.png", (140, 170, 435, 490), (439, 239, 604, 418), 14))]
    masks = [("ellipse", (434, 234, 606, 420))]
    return dict(name="f_face", base=b, tile=(368, 176, 672, 480), scale=2, paints=paints, masks=masks, grow=4, blur=8,
                denoise=0.36, seeds=[6171, 6172, 6173], prompt=FACE_PROMPT, note="front: face replaced with candidate D (s5104) face, blended")


PASSES.update({"f_cap": f_cap, "f_neck": f_neck, "f_feet": f_feet, "f_face": f_face})


def f_strap():
    b = "sheet/f_neck_s6121.png"
    R = (190, 150, 100); RD = (60, 52, 44)
    paints = [("line", [(398, 458), (476, 556)], (RD, 16)), ("line", [(398, 458), (476, 556)], (R, 11))]
    masks = [("line", [(396, 454), (480, 560)])]
    return dict(name="f_strap", base=b, tile=(304, 368, 624, 688), scale=2, paints=paints, masks=masks, grow=2, blur=5,
                denoise=0.45, seeds=[6151, 6152], note="front: reconnect sword carrying rope across the chest",
                prompt="A twisted hemp rope strap running diagonally across the chest of a young man in a deep teal robe, from his shoulder down to his waist, "
                       "carrying a sword on his back. " + STYLE)


PASSES["f_strap"] = f_strap


def dface_hr():
    """Sharpen candidate D's face at high resolution (identity source for the front face)."""
    return dict(name="dface_hr", base=DFACE, tile=(544, 64, 672, 192), scale=4.75, paints=[], masks=[("rectangle", (544, 64, 672, 192))],
                grow=0, blur=0, denoise=0.38, seeds=[6161, 6162], prompt=FACE_PROMPT.replace("Front view face", "Close-up front view head and face"),
                note="hi-res re-render of candidate D's face, used as the face reference")


PASSES["dface_hr"] = dface_hr


def f_face2():
    from PIL import Image
    b = "sheet/f_face_s6173.png"; src = Image.open(b).convert("RGB")
    SKL = src.getpixel((470, 238)); SKR = src.getpixel((576, 238)); NSH = (226, 170, 140)
    paints = [("ellipse", (446, 246, 474, 268), SKL), ("ellipse", (570, 244, 598, 266), SKR),
              ("polygon", [(456, 332), (468, 362), (490, 388), (512, 400), (500, 414), (470, 398), (450, 372), (442, 340)], NSH),
              ("polygon", [(590, 332), (578, 362), (556, 388), (534, 400), (546, 414), (576, 398), (596, 372), (602, 340)], NSH)]
    masks = [("polygon", [(436, 236), (608, 236), (610, 424), (434, 424)])]
    return dict(name="f_face2", base=b, tile=(368, 176, 672, 480), scale=2, paints=paints, masks=masks, grow=2, blur=6,
                denoise=0.42, seeds=[6184, 6185, 6186], prompt=FACE_PROMPT + " Narrow tapered jaw with a soft shadow on the neck under the jaw.",
                note="front: clean leftover brow tails / double jaw line after the face swap")


PASSES["f_face2"] = f_face2


# ---------------- side view (facing right) ----------------
SIDE_UP_PROMPT = ("Strict side profile view of a lean young man in his late twenties facing right. On his head a plain dark grey soft cloth futou cap wrapping the whole skull "
                  "with soft folds, a rounded raised knob on top, two short cloth tails hanging down behind his head, no hair bun, no ponytail, his ear visible. "
                  "A narrow refined adult face in profile: straight nose, narrow half-lowered dark eye, straight thin eyebrow, slightly hollow cheek, defined jaw, "
                  "closed lips, cold, calm and weary. He wears a deep teal robe with a LOW ROUND collar band circling the base of his neck with a thin white undershirt rim, "
                  "no crossed lapels. The ring pommel of a cloth-wrapped sword carried on his back shows behind his neck. " + STYLE)
SIDE_LOW_PROMPT = ("Side view of the lower body of a young man in a long faded deep teal robe with pale salt stains and a mended patch with coarse hemp stitches, "
                   "white trousers, the lower end of a long sword wrapped in old cloth sticks out behind his back, a hemp rope belt with a hanging rope end, "
                   "woven straw sandals with a braided straw sole and thin straw cords crossing over the foot and tied around the ankle. " + STYLE)


def s_up():
    b = "sheet/front_done.png"
    HAIR = (24, 24, 28)
    paints = [
        ("rectangle", (1086, 36, 1296, 186), BG),
        ("polygon", [(1108, 328), (1198, 328), (1200, 398), (1174, 408), (1162, 446), (1104, 446)], BG),
        ("chord", (1138, 128, 1378, 336), CAP),
        ("polygon", [(1138, 230), (1366, 230), (1362, 236), (1300, 238), (1262, 246), (1236, 262), (1222, 300), (1206, 340), (1176, 360), (1150, 320)], CAP),
        ("ellipse", (1196, 72, 1292, 162), CAP), ("ellipse", (1214, 86, 1246, 112), CAP_HI),
        ("line", [(1150, 200), (1250, 180), (1330, 200)], (CAP_SH, 4)), ("line", [(1170, 250), (1240, 228)], (CAP_SH, 4)),
        ("line", [(1186, 300), (1160, 420)], (CAP, 16)), ("line", [(1202, 306), (1186, 430)], (CAP_SH, 14)),
        # round collar seen from the side
        ("polygon", [(1182, 420), (1290, 452), (1336, 530), (1176, 530)], ROBE),
        ("blur", (1180, 436, 1320, 528), 8),
        ("line", [(1180, 404), (1214, 420), (1246, 436), (1280, 450)], (WHITE, 6)),
        ("line", [(1180, 412), (1214, 430), (1246, 446), (1284, 460)], (BAND, 14)),
        # sword ring pommel + wrapped grip behind the neck
        ("behind", None, ("line", [(1168, 370), (1150, 520)], (CLOTH, 22))),
        ("behind", None, ("ring", (1144, 326, 1188, 370), ((58, 54, 50), 8))),
    ]
    masks = [("rectangle", (1090, 40, 1300, 190)), ("chord", (1130, 120, 1386, 344)), ("polygon", [(1130, 230), (1380, 230), (1230, 330), (1150, 380)]),
             ("polygon", [(1100, 320), (1210, 320), (1214, 450), (1100, 450)]), ("rectangle", (1172, 392, 1340, 534)),
             ("ellipse", (1250, 220, 1390, 410))]
    return dict(name="s_up", base=b, tile=(1056, 0, 1456, 560), scale=2, paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.6, seeds=[6201, 6202, 6203], prompt=SIDE_UP_PROMPT, note="side: bun/ponytail -> cloth futou, cross -> round collar, lean face, sword pommel")


def s_low():
    b = "sheet/s_up_best.png"
    paints = [
        ("behind", None, ("line", [(1156, 700), (1112, 1060)], (CLOTH, 24))),
        ("behind", None, ("dash", [(1156, 700), (1112, 1060)], (CLOTH_D, 5))),
        ("stain", (1110, 1280, 1250, 1390), (SALT, .4, 14)), ("stain", (1330, 1300, 1430, 1390), (SALT, .35, 14)),
        ("polygon", [(1214, 700), (1262, 694), (1266, 748), (1218, 754)], ROBE_L),
        ("dash", [(1214, 700), (1262, 694)], (STITCH, 3)), ("dash", [(1262, 694), (1266, 748)], (STITCH, 3)),
        ("dash", [(1266, 748), (1218, 754)], (STITCH, 3)), ("dash", [(1218, 754), (1214, 700)], (STITCH, 3)),
        ("polygon", [(1176, 1590), (1364, 1584), (1362, 1606), (1176, 1610)], STRAW),
    ]
    for i in range(1180, 1360, 9):
        paints.append(("line", [(i, 1610), (i + 6, 1588)], (STRAW_D, 2)))
    paints += [("line", [(1338, 1584), (1290, 1556), (1240, 1520)], (STRAW_D, 8)), ("line", [(1338, 1584), (1290, 1556), (1240, 1520)], (STRAW, 4)),
               ("line", [(1300, 1590), (1262, 1540), (1250, 1516)], (STRAW_D, 8)), ("line", [(1300, 1590), (1262, 1540), (1250, 1516)], (STRAW, 4)),
               ("line", [(1196, 1514), (1250, 1520)], (STRAW_D, 8)), ("line", [(1196, 1514), (1250, 1520)], (STRAW, 4)),
               ("line", [(1210, 1590), (1214, 1520)], (STRAW_D, 7))]
    masks = [("line", [(1160, 690), (1108, 1070)]), ("ellipse", (1100, 1270, 1260, 1400)), ("ellipse", (1320, 1290, 1440, 1400)),
             ("rectangle", (1206, 688, 1274, 762)), ("rectangle", (1170, 1480, 1380, 1616))]
    return dict(name="s_low", base=b, tile=(1024, 640, 1504, 1632), scale=1.5, paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.6, seeds=[6211, 6212, 6213], prompt=SIDE_LOW_PROMPT, note="side: sword tail behind back, wear, straw sandals")


PASSES.update({"s_up": s_up, "s_low": s_low})


def s_up2():
    b = "sheet/s_up_s6202.png"; R = (44, 73, 72)
    paints = [("polygon", [(1274, 426), (1304, 436), (1336, 504), (1328, 524), (1300, 474), (1286, 450)], R),
              ("line", [(1300, 434), (1336, 504), (1328, 526)], ((22, 30, 32), 4)),
              ("line", [(1262, 440), (1280, 438), (1296, 428)], (BAND, 12)),
              ("line", [(1262, 432), (1280, 430), (1292, 420)], (WHITE, 4))]
    masks = [("polygon", [(1262, 414), (1306, 420), (1340, 506), (1326, 528), (1290, 470), (1260, 446)])]
    return dict(name="s_up2", base=b, tile=(1136, 320, 1456, 640), scale=2, paints=paints, masks=masks, grow=3, blur=4,
                denoise=0.58, seeds=[6225, 6226, 6227], prompt=NECK_PROMPT.replace("Chest and neck of a young man", "Side view of the neck and chest of a young man facing right,"),
                note="side: remove leftover crossed-lapel strip, close the round collar at the throat")


PASSES["s_up2"] = s_up2


# ---------------- back view ----------------
BACK_UP_PROMPT = ("Back view of a young man's head and shoulders. On his head a plain dark grey soft cloth futou cap wrapping the whole skull with soft folds, "
                  "a rounded raised knob on top, the cloth is knotted at the back of the head and two short cloth tails hang down behind the neck, no hair bun, "
                  "a little black hair visible at the nape. He wears a deep teal robe with a LOW ROUND collar band lying flat around the base of the neck, "
                  "a thin white undershirt rim, no standing collar. " + STYLE)
BACK_FEET_PROMPT = ("Back view of the heels of a young man wearing woven straw sandals: braided rice straw soles, thin twisted straw cords wrapped around the ankles "
                    "and tied at the back of the heel, white trousers above. " + STYLE)


def b_up():
    b = "sheet/side_done.png"
    paints = [
        ("rectangle", (1796, 36, 2040, 160), BG),
        ("chord", (1816, 126, 2044, 420), CAP),
        ("polygon", [(1816, 266), (2044, 266), (2036, 330), (1824, 330)], CAP),
        ("ellipse", (1878, 62, 1984, 166), CAP), ("ellipse", (1898, 78, 1930, 104), CAP_HI),
        ("line", [(1836, 200), (1930, 180), (2026, 200)], (CAP_SH, 4)), ("line", [(1830, 300), (1930, 312), (2032, 300)], (CAP_SH, 5)),
        ("ellipse", (1906, 296, 1956, 336), CAP_SH),
        ("line", [(1916, 330), (1904, 470)], (CAP, 18)), ("line", [(1946, 330), (1960, 470)], (CAP, 18)),
        ("polygon", [(1852, 392), (2008, 392), (2014, 450), (1846, 450)], ROBE),
        ("polygon", [(1878, 380), (1984, 380), (1994, 414), (1868, 414)], SKIN),
        ("line", [(1856, 404), (1890, 420), (1930, 426), (1970, 420), (2004, 404)], (WHITE, 5)),
        ("line", [(1856, 414), (1890, 430), (1930, 436), (1970, 430), (2004, 414)], (BAND, 14)),
    ]
    masks = [("rectangle", (1800, 40, 2040, 166)), ("chord", (1808, 118, 2052, 428)), ("rectangle", (1810, 260, 2050, 340)),
             ("rectangle", (1840, 330, 2020, 476))]
    return dict(name="b_up", base=b, tile=(1696, 0, 2176, 560), scale=2, paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.6, seeds=[6301, 6302, 6303], prompt=BACK_UP_PROMPT, note="back: bun -> cloth futou with tails, standing collar -> low round collar")


def b_feet():
    b = "sheet/b_up_best.png"
    paints = []
    for x0 in (1736, 1990):
        paints += [("polygon", [(x0, 1584), (x0 + 136, 1584), (x0 + 134, 1604), (x0 + 2, 1604)], STRAW)]
        for i in range(x0 + 2, x0 + 134, 9):
            paints.append(("line", [(i, 1604), (i + 6, 1586)], (STRAW_D, 2)))
        paints += [("line", [(x0 + 30, 1530), (x0 + 68, 1546), (x0 + 106, 1530)], (STRAW_D, 8)), ("line", [(x0 + 30, 1530), (x0 + 68, 1546), (x0 + 106, 1530)], (STRAW, 4)),
                   ("line", [(x0 + 68, 1546), (x0 + 68, 1586)], (STRAW_D, 7)), ("line", [(x0 + 68, 1546), (x0 + 68, 1586)], (STRAW, 3))]
    masks = [("rectangle", (1726, 1500, 1886, 1612)), ("rectangle", (1980, 1500, 2140, 1612))]
    return dict(name="b_feet", base=b, tile=(1696, 1440, 2176, 1632), scale=2, paints=paints, masks=masks, grow=6, blur=5,
                denoise=0.6, seeds=[6311, 6312], prompt=BACK_FEET_PROMPT, note="back: flip-flops -> woven straw sandals")


PASSES.update({"b_up": b_up, "b_feet": b_feet})


# ======================= v2 sheet (adult base raw/hero_sheet_v2_s5202, upscaled x2 -> sheet/v2_base2x.png) =======================
R2 = (72, 101, 103); R2S = (58, 83, 87); R2D = (40, 60, 64); SK2 = (222, 149, 121); INK2 = (24, 30, 34)
ROPE2 = (176, 142, 96); ROPE2D = (118, 90, 56); CREAM = (222, 210, 186)
V2_FRONT = ("Front view of a tall slender grown man standing upright, arms hanging at his sides. On his head a plain dark grey soft cloth futou cap wrapped tightly over "
            "the skull with a rounded raised crown, no hair bun. A long gaunt face, tired heavy-lidded eyes, gloomy and aloof, noble bearing. He wears a long faded "
            "deep teal robe with a small ROUND CREW-NECK collar band closed at the right shoulder and a thin white undershirt rim, the front of the robe is closed with no "
            "lapels and no opening, NARROW TIGHT SLEEVES fitted along the whole arm down to the wrist, a hemp rope tied around the waist as a belt with a short hanging rope end, "
            "loose white trousers, straw sandals. " + STYLE)


def _rope_band(x0, y0, x1, y1):
    ops = [("rectangle", (x0, y0, x1, y1), ROPE2), ("line", [(x0, y0), (x1, y0)], (ROPE2D, 3)), ("line", [(x0, y1), (x1, y1)], (ROPE2D, 3)),
           ("line", [(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], (ROPE2D, 2))]
    for x in range(x0, x1, 10):
        ops += [("line", [(x, y0 + 2), (x + 7, (y0 + y1) // 2 - 1)], (ROPE2D, 2)), ("line", [(x, (y0 + y1) // 2 + 2), (x + 7, y1 - 2)], (ROPE2D, 2))]
    return ops


def fv_a():
    paints = [
        # head: bun -> cloth futou
        ("rectangle", (522, 50, 612, 100), BG),
        ("chord", (503, 88, 634, 300), CAP), ("ellipse", (528, 58, 608, 138), CAP), ("ellipse", (544, 70, 570, 90), CAP_HI),
        ("line", [(508, 188), (568, 196), (630, 188)], (CAP_SH, 4)), ("line", [(520, 150), (568, 136), (616, 150)], (CAP_SH, 3)),
        # torso: crossed lapels -> round collar
        ("blur", (444, 336, 700, 628), 26), ("blur", (444, 336, 700, 628), 26),
        ("polygon", [(450, 360), (694, 360), (700, 628), (444, 628)], R2), ("blur", (446, 340, 698, 626), 10),
        ("polygon", [(544, 270), (600, 270), (606, 330), (538, 330)], SK2),
        ("ellipse", (520, 312, 628, 368), WHITE), ("ellipse", (536, 300, 612, 352), SK2), ("polygon", [(542, 280), (604, 280), (608, 330), (538, 330)], SK2),
        ("ring", (516, 306, 632, 374), (R2D, 12)), ("ellipse", (504, 334, 528, 358), R2D),
        # leather sash -> hemp rope belt
        ("polygon", [(536, 696), (612, 696), (612, 772), (536, 772)], R2S),
        ("rectangle", (452, 690, 500, 860), R2S),
    ] + _rope_band(450, 640, 690, 688) + [
        ("ellipse", (500, 650, 546, 690), ROPE2D), ("ellipse", (506, 654, 540, 686), ROPE2),
        ("line", [(512, 686), (506, 760), (512, 800)], (ROPE2D, 12)), ("line", [(512, 686), (506, 760), (512, 800)], (ROPE2, 8)),
        ("line", [(530, 686), (536, 750)], (ROPE2D, 12)), ("line", [(530, 686), (536, 750)], (ROPE2, 8)),
        # closed robe front below the belt
        ("polygon", [(500, 690), (640, 690), (650, 1294), (480, 1294)], R2S), ("blur", (470, 692, 660, 1290), 12),
        # narrow sleeves
        ("polygon", [(404, 384), (342, 836), (296, 806), (272, 776), (300, 690), (346, 560), (392, 430)], BG),
        ("polygon", [(724, 384), (790, 836), (830, 806), (858, 786), (822, 650), (776, 480)], BG),
        ("polygon", [(412, 372), (474, 392), (466, 640), (418, 838), (344, 832)], R2),
        ("polygon", [(718, 372), (664, 392), (672, 640), (736, 838), (800, 832)], R2),
        ("polygon", [(344, 820), (418, 826), (414, 846), (340, 842)], R2D), ("polygon", [(736, 826), (800, 820), (804, 842), (740, 846)], R2D),
    ]
    masks = [("ellipse", (496, 44, 640, 210)), ("rectangle", (436, 300, 708, 636)), ("rectangle", (440, 630, 700, 870)),
             ("rectangle", (470, 690, 660, 1300)), ("polygon", [(410, 370), (270, 780), (300, 850), (430, 850), (480, 390)]),
             ("polygon", [(720, 370), (862, 790), (830, 850), (720, 850), (660, 390)])]
    return dict(name="fv_a", base="sheet/v2_base2x.png", tile=(256, 0, 880, 1664), paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.62, seeds=[6401, 6402, 6403], prompt=V2_FRONT, note="v2 front: futou, round collar, rope belt, closed robe, narrow sleeves")


PASSES["fv_a"] = fv_a


def fv_hem():
    from PIL import Image
    b = "sheet/fv_a_clean.png"; src = Image.open(b).convert("RGB"); RC = src.getpixel((560, 1000)); RE = src.getpixel((400, 1100))
    paints = [("polygon", [(366, 1140), (770, 1140), (790, 1284), (560, 1296), (340, 1284)], RC), ("blur", (350, 1146, 780, 1280), 8),
              ("line", [(340, 1284), (560, 1296), (790, 1284)], ((26, 36, 40), 4))]
    masks = [("polygon", [(356, 1130), (780, 1130), (800, 1300), (330, 1300)])]
    return dict(name="fv_hem", base=b, tile=(256, 832, 880, 1456), scale=1, paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.55, seeds=[6411, 6412], note="v2 front: one continuous robe hem at the shins (no layered apron look)",
                prompt="Front view of the lower half of a long faded deep teal robe falling straight to the shins with one continuous hem, soft vertical folds, "
                       "loose white trousers below, " + STYLE)


PASSES["fv_hem"] = fv_hem


V2_SIDE = ("Strict side profile of a tall slender grown man standing and facing LEFT. On his head a plain dark grey soft cloth futou cap wrapped tightly over the skull "
           "with a rounded raised crown at the back of the head and two short cloth tails hanging behind his neck, no hair bun, no ponytail. A long gaunt adult face in profile, "
           "gloomy, noble. A long faded deep teal robe with a small round collar band around the base of the neck, NARROW TIGHT SLEEVES fitted along the whole arm, "
           "his arm hanging straight down at his side, a hemp rope tied around the waist with the rope end hanging at the back, loose white trousers. Nothing at his hip. " + STYLE)


def sv_a():
    paints = [
        ("polygon", [(1312, 140), (1380, 140), (1380, 300), (1312, 300)], BG),
        ("polygon", [(1288, 296), (1356, 296), (1360, 392), (1300, 392)], R2),
        ("chord", (1156, 104, 1312, 304), CAP), ("polygon", [(1250, 196), (1312, 196), (1306, 250), (1284, 286), (1256, 290)], CAP),
        ("ellipse", (1236, 66, 1312, 146), CAP), ("ellipse", (1250, 78, 1272, 96), CAP_HI),
        ("line", [(1160, 196), (1230, 190), (1300, 200)], (CAP_SH, 4)),
        ("line", [(1292, 240), (1306, 330)], (CAP, 12)), ("line", [(1278, 248), (1286, 334)], (CAP_SH, 11)),
        # whole old wide sleeve -> robe body, then a narrow sleeve tube
        ("polygon", [(1142, 396), (1300, 396), (1316, 812), (1118, 812), (1130, 620)], R2),
        ("polygon", [(1096, 430), (1140, 420), (1130, 620), (1112, 800), (1090, 800)], BG),
        ("blur", (1146, 404, 1296, 806), 10),
        ("polygon", [(1186, 392), (1262, 398), (1224, 846), (1158, 840)], R2S),
        ("line", [(1186, 392), (1158, 840)], (INK2, 3)), ("line", [(1262, 398), (1224, 846)], (INK2, 3)),
        # collar: crossed -> round band at the neck base
        ("blur", (1146, 290, 1270, 420), 16), ("polygon", [(1150, 318), (1266, 300), (1280, 420), (1146, 420)], R2),
        ("line", [(1270, 288), (1240, 304), (1205, 318), (1170, 322)], (WHITE, 5)),
        ("line", [(1272, 298), (1240, 314), (1205, 328), (1168, 334)], (R2D, 12)),
        # hip sword -> removed (sword is carried on the back, drawn later)
        ("polygon", [(1336, 630), (1508, 752), (1508, 856), (1336, 744)], BG),
        ("polygon", [(1256, 636), (1336, 636), (1336, 744), (1270, 706)], R2),
    ] + _rope_band(1124, 616, 1326, 656) + [
        ("line", [(1318, 656), (1326, 720), (1320, 766)], (ROPE2D, 12)), ("line", [(1318, 656), (1326, 720), (1320, 766)], (ROPE2, 8)),
    ]
    masks = [("ellipse", (1146, 56, 1320, 310)), ("rectangle", (1280, 130, 1390, 400)), ("rectangle", (1088, 280, 1344, 860)),
             ("polygon", [(1330, 620), (1512, 744), (1512, 864), (1330, 760)])]
    return dict(name="sv_a", base="sheet/fv_hem_s6411.png", tile=(1024, 0, 1520, 1024), scale=1, paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.62, seeds=[6421, 6422, 6423], prompt=V2_SIDE, note="v2 side: futou, round collar, narrow sleeve, rope belt, hip sword removed")


PASSES["sv_a"] = sv_a


def sv_b():
    from PIL import Image
    b = "sheet/sv_a_s6421.png"; RC = Image.open(b).convert("RGB").getpixel((1250, 450))
    paints = [("polygon", [(1300, 298), (1370, 298), (1370, 404), (1346, 404), (1320, 344)], BG),
              ("polygon", [(1150, 318), (1296, 300), (1322, 348), (1344, 404), (1146, 404)], RC),
              ("line", [(1296, 298), (1322, 346), (1344, 404)], (INK2, 4)),
              ("line", [(1146, 330), (1142, 404)], (INK2, 4)),
              ("line", [(1294, 290), (1258, 302), (1224, 310), (1196, 314)], (WHITE, 5)),
              ("line", [(1296, 300), (1258, 312), (1222, 322), (1192, 326)], (R2D, 12)),
              ("line", [(1192, 326), (1150, 332)], (INK2, 4))]
    masks = [("polygon", [(1136, 296), (1374, 290), (1376, 412), (1360, 480), (1136, 480)])]
    return dict(name="sv_b", base=b, tile=(1024, 128, 1504, 608), scale=2, paints=paints, masks=masks, grow=4, blur=5,
                denoise=0.52, seeds=[6434, 6435, 6436], note="v2 side: remove hood/shawl collar, low round collar band",
                prompt=NECK_PROMPT.replace("Chest and neck of a young man", "Strict side view facing left of the neck, shoulders and chest of a grown man,") + " No hood.")


PASSES["sv_b"] = sv_b


V2_BACK = ("Back view of a tall slender grown man standing upright, arms hanging at his sides. On his head a plain dark grey soft cloth futou cap wrapped tightly "
           "over the skull with a rounded raised crown, the cloth knotted at the back of the head with two short cloth tails hanging down, no hair bun, no ponytail. "
           "A long faded deep teal robe with a low round collar band around the base of the neck, NARROW TIGHT SLEEVES fitted along the whole arm down to the wrist, "
           "a hemp rope tied around the waist, a long sword in a scabbard strapped diagonally across his back. " + STYLE)


def bv_a():
    paints = [
        ("rectangle", (1850, 50, 1940, 100), BG),
        ("chord", (1832, 82, 1966, 330), CAP), ("polygon", [(1832, 200), (1966, 200), (1958, 252), (1840, 252)], CAP),
        ("ellipse", (1862, 56, 1940, 136), CAP), ("ellipse", (1876, 68, 1900, 88), CAP_HI),
        ("line", [(1840, 180), (1900, 170), (1960, 180)], (CAP_SH, 4)), ("ellipse", (1886, 238, 1914, 262), CAP_SH),
        ("line", [(1892, 256), (1884, 340)], (CAP, 12)), ("line", [(1908, 256), (1918, 340)], (CAP_SH, 12)),
        ("polygon", [(1788, 252), (1856, 252), (1850, 300), (1752, 352), (1786, 300)], BG),
        ("polygon", [(1858, 248), (1942, 248), (1948, 300), (1852, 300)], SK2),
        ("polygon", [(1780, 300), (2010, 300), (2010, 420), (1760, 420)], R2), ("blur", (1790, 304, 2000, 416), 8),
        ("line", [(1846, 290), (1900, 300), (1954, 290)], (WHITE, 5)), ("line", [(1844, 300), (1900, 312), (1956, 300)], (R2D, 12)),
        # narrow sleeves
        ("polygon", [(1740, 362), (1688, 874), (1648, 862), (1586, 832), (1608, 700), (1680, 480)], BG),
        ("polygon", [(2060, 362), (2142, 874), (2182, 862), (2218, 832), (2182, 640), (2110, 450)], BG),
        ("polygon", [(1742, 368), (1800, 392), (1762, 876), (1690, 872)], R2S),
        ("polygon", [(2058, 368), (2000, 392), (2070, 876), (2142, 872)], R2S),
        ("line", [(1742, 368), (1690, 872)], (INK2, 3)), ("line", [(2058, 368), (2142, 872)], (INK2, 3)),
        # rope belt
        ("polygon", [(1786, 688), (2006, 688), (2006, 724), (1786, 724)], R2), ("rectangle", (1916, 690, 1950, 868), R2),
    ] + _rope_band(1786, 640, 2006, 690) + [
        ("line", [(1938, 690), (1944, 770), (1936, 820)], (ROPE2D, 12)), ("line", [(1938, 690), (1944, 770), (1936, 820)], (ROPE2, 8)),
    ]
    masks = [("ellipse", (1824, 44, 1974, 270)), ("rectangle", (1750, 240, 2030, 430)), ("polygon", [(1748, 360), (1580, 836), (1650, 880), (1770, 880), (1806, 392)]),
             ("polygon", [(2052, 360), (2222, 836), (2150, 880), (2060, 880), (1994, 392)]), ("rectangle", (1780, 630, 2012, 872))]
    return dict(name="bv_a", base="sheet/sv_b_s6435.png", tile=(1568, 0, 2240, 1024), scale=1, paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.62, seeds=[6441, 6442, 6443], prompt=V2_BACK, note="v2 back: futou with tails, no ponytail, round collar, narrow sleeves, rope belt")


PASSES["bv_a"] = bv_a


def _straw_recolor(src_path, boxes):
    """guide: recolour the black sandal soles/straps inside boxes to straw, with a little hatching"""
    from PIL import Image, ImageDraw
    im = Image.open(src_path).convert("RGB"); px = im.load()
    for x0, y0, x1, y1 in boxes:
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, g, b = px[x, y]
                if max(r, g, b) < 90:
                    k = (x + y) % 9 < 2
                    px[x, y] = STRAW_D if k else STRAW
    out = src_path.replace(".png", "_straw.png"); im.save(out); return out


FEET2_PROMPT = ("Feet of a grown man wearing traditional woven straw sandals: thick soles of braided rice straw and thin twisted straw cords crossing over the foot, "
                "dark cloth bindings at the ankles, loose white trousers above. " + STYLE)


def ft_v2():
    b = _straw_recolor("sheet/bv_a_s6443.png", [(300, 1452, 480, 1552), (650, 1452, 830, 1552), (1270, 1452, 1510, 1552),
                                                  (1670, 1452, 1830, 1552), (2000, 1452, 2165, 1552)])
    masks = [("rectangle", (300, 1446, 480, 1556)), ("rectangle", (650, 1446, 830, 1556)), ("rectangle", (1270, 1446, 1510, 1556)),
             ("rectangle", (1670, 1446, 1830, 1556)), ("rectangle", (2000, 1446, 2165, 1556))]
    return dict(name="ft_v2", base=b, tile=(0, 1344, 2432, 1600), scale=1, paints=[], masks=masks, grow=4, blur=5,
                denoise=0.55, seeds=[6451, 6452], prompt=FEET2_PROMPT, note="v2: black sandals -> woven straw sandals (all views, one strip tile)")


PASSES["ft_v2"] = ft_v2


def ft_side():
    b = _straw_recolor("sheet/ft_v2_s6451.png", [(1076, 1452, 1310, 1552)])
    return dict(name="ft_side", base=b, tile=(992, 1344, 1504, 1600), scale=2, paints=[], masks=[("rectangle", (1076, 1446, 1310, 1556))], grow=4, blur=5,
                denoise=0.55, seeds=[6461, 6462], prompt=FEET2_PROMPT.replace("Feet of a grown man", "Side view facing left of the foot of a grown man"),
                note="v2 side: black sandal -> woven straw sandal")


PASSES["ft_side"] = ft_side


def sv_seam():
    return dict(name="sv_seam", base="sheet/ft_side_s6462.png", tile=(992, 640, 1504, 1152), scale=2,
                paints=[("rectangle", (1080, 800, 1114, 856), BG)], masks=[("rectangle", (1066, 806, 1330, 920))], grow=4, blur=8,
                denoise=0.5, seeds=[6471, 6472], note="v2 side: blend the hard seam where the old wide sleeve met the skirt",
                prompt="Side view facing left of a grown man's hip and thigh in a long faded deep teal robe, his narrow sleeve and hand hanging at his side, "
                       "the robe falls smoothly from the rope belt to the shins with a side slit showing white trousers. " + STYLE)


PASSES["sv_seam"] = sv_seam


# ---------------- opening bust (raw/bust_open_s5304) ----------------
PARCH = (234, 220, 186); BR = (44, 76, 74); BSK = (222, 170, 140)
BUST_PROMPT = ("Refined painterly half-body portrait of a tall gaunt grown man in three-quarter view facing right, gloomy and weary, noble bearing, "
               "a plain dark grey soft cloth futou cap with two short cloth tails, no long loose hair, his hair fully covered except a few short strands at the temple. "
               "He wears a faded deep teal robe with a small ROUND CREW-NECK collar band hugging the base of his neck and a thin white undershirt rim, "
               "the chest is one smooth fabric panel with no lapels, pale salt stains on the fabric, narrow fitted sleeves, a hemp rope belt. "
               "Muted cool colors, plain warm parchment background.")


def bust_a():
    paints = [
        ("polygon", [(0, 300), (360, 300), (330, 420), (220, 520), (120, 640), (90, 900), (0, 940)], PARCH),
        ("polygon", [(200, 520), (330, 420), (380, 430), (360, 600), (220, 600)], BR),
        ("polygon", [(0, 760), (70, 760), (70, 920), (0, 920)], PARCH),
        ("polygon", [(496, 360), (530, 360), (530, 470), (500, 470)], PARCH),          # stray hair strand under the chin
        ("blur", (340, 440, 610, 950), 30), ("blur", (340, 440, 610, 950), 30),
        ("polygon", [(350, 460), (600, 470), (612, 950), (340, 950)], BR), ("blur", (344, 446, 606, 946), 12),
        ("polygon", [(430, 380), (500, 380), (506, 456), (420, 456)], BSK),
        ("ellipse", (384, 430, 540, 500), WHITE), ("ellipse", (404, 420, 522, 478), BSK), ("polygon", [(424, 386), (500, 386), (510, 456), (414, 456)], BSK),
        ("ring", (376, 424, 548, 512), ((30, 54, 54), 16)), ("ellipse", (530, 452, 558, 480), (30, 54, 54)),
    ]
    masks = [("polygon", [(0, 290), (370, 290), (340, 430), (230, 520), (130, 640), (100, 940), (0, 960)]), ("rectangle", (190, 410, 390, 620)),
             ("rectangle", (330, 370, 620, 960)), ("rectangle", (0, 750, 80, 930)), ("rectangle", (490, 350, 540, 480))]
    return dict(name="bust_a", base="raw/bust_open_s5304.png", tile=(0, 0, 832, 1216), scale=1, paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.62, seeds=[6501, 6502, 6503], prompt=BUST_PROMPT, note="opening bust: remove loose long hair, crossed -> round collar")


PASSES["bust_a"] = bust_a


def bust_b():
    b = "sheet/bust_a_s6502.png"
    paints = [("polygon", [(86, 536), (204, 528), (182, 700), (150, 820), (118, 910), (86, 910)], PARCH),
              ("polygon", [(296, 296), (344, 296), (334, 420), (296, 420)], PARCH),
              ("polygon", [(340, 300), (400, 300), (404, 410), (346, 420)], PARCH)]
    masks = [("polygon", [(80, 520), (214, 520), (194, 700), (160, 830), (126, 920), (80, 920)]), ("rectangle", (290, 220, 420, 440))]
    return dict(name="bust_b", base=b, tile=(0, 0, 832, 1216), scale=1, paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.55, seeds=[6513, 6514], prompt=BUST_PROMPT, note="opening bust: remove the remaining long hair behind the neck and down the back")


PASSES["bust_b"] = bust_b


def bust_c():
    b = "sheet/bust_b_s6514.png"
    paints = [("polygon", [(0, 600), (190, 560), (176, 800), (158, 1216), (0, 1216)], PARCH),
              ("polygon", [(640, 900), (720, 900), (740, 1216), (650, 1216)], PARCH)]
    masks = [("polygon", [(0, 540), (230, 520), (220, 800), (200, 1216), (0, 1216)]), ("rectangle", (600, 860, 760, 1216))]
    return dict(name="bust_c", base=b, tile=(0, 0, 832, 1216), scale=1, paints=paints, masks=masks, grow=6, blur=6,
                denoise=0.6, seeds=[6521, 6522], note="opening bust: wide hanging sleeves -> narrow fitted sleeves",
                prompt="Refined painterly half-body portrait of a gaunt grown man in a faded deep teal robe with NARROW FITTED SLEEVES that hug the arm, "
                       "his arm hanging close to his body, pale salt stains, a hemp rope belt, muted cool colors, plain warm parchment background.")


PASSES["bust_c"] = bust_c
