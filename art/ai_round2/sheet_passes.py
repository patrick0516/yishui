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
