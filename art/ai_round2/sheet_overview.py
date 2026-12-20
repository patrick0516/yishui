# -*- coding: utf-8 -*-
"""Annotated overview of the hero opening design sheet for review."""
import os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
F = "C:/Windows/Fonts/msjhbd.ttc" if os.path.exists("C:/Windows/Fonts/msjhbd.ttc") else "C:/Windows/Fonts/msjh.ttc"
def font(s): return ImageFont.truetype(F, s)
sheet = Image.open(os.path.join(D, "sheet/hero_sheet_open_2x.png")).convert("RGB")
W = 2432; top = sheet.crop((0, 20, 2432, 1660))
details = [  # (box in 2x sheet, label)
    ((400, 200, 640, 440), "臉：取候選 D（清瘦、冷、倦）"),
    ((396, 40, 646, 250), "素色布幞頭（軟巾子＋後垂兩腳）"),
    ((420, 380, 640, 520), "圓領（右肩繫結，白中衣領緣）"),
    ((590, 760, 690, 890), "麻繩腰帶＋腰側舊玉銙"),
    ((1980, 300, 2120, 480), "環首橫刀（舊布纏，背在身後）"),
    ((280, 1490, 480, 1615), "編織草鞋（非人字拖）"),
    ((570, 1200, 700, 1320), "補丁＋鹽漬（褪色的好料子）"),
]
th = 260; cells = []
for box, lab in details:
    c = sheet.crop(box); sc = th / c.height; c = c.resize((int(c.width * sc), th), Image.LANCZOS); cells.append((c, lab))
H = 150 + top.height + 60 + 2 * (th + 120) + 160
im = Image.new("RGB", (W, H), (250, 248, 242)); d = ImageDraw.Draw(im)
d.text((60, 40), "裴燼（海生）開場定裝  ·  正面 / 側面 / 背面", font=font(64), fill=(30, 40, 42))
d.text((60, 118), "結構取候選 B（真側面、麻繩腰帶、白中衣），臉取候選 D；交領改圓領、髮髻改布幞頭、背刀、草鞋皆以局部重繪＋手繪修正。黑幞頭＋完整玉銙蹀躞帶留待恢復身分後。",
       font=font(30), fill=(80, 86, 88))
im.paste(top, (0, 170))
y = 170 + top.height + 40; x = 60
for c, lab in cells:
    cw = max(c.width, 300)
    if x + cw > W - 40:
        x = 60; y += th + 120
    im.paste(c, (x + (cw - c.width) // 2, y)); d.rectangle([x + (cw - c.width) // 2 - 1, y - 1, x + (cw + c.width) // 2, y + th], outline=(170, 170, 160), width=2)
    l1, _, l2 = lab.partition("（")
    d.text((x, y + th + 10), l1, font=font(28), fill=(30, 40, 42))
    if l2: d.text((x, y + th + 48), "（" + l2, font=font(24), fill=(90, 96, 98))
    x += cw + 40
y += th + 110
notes = ["自評：①正面帽子的巾子圓鼓偏大、像包住的髮髻；②側面背刀只露出細長一條，讀起來偏弱；③袖口原本的圓點織紋與下襬葉紋保留為「原本是好料子」，補丁為手繪平塗、略顯貼上感；",
         "④正面兩頰保留一點顴骨陰影線，配清瘦感但不夠乾淨。模型：FLUX.1 dev fp8（無 LoRA），種子與提示全記在 generation_log.txt。"]
for i, n in enumerate(notes):
    d.text((60, y + i * 44), n, font=font(28), fill=(110, 70, 50))
im = im.crop((0, 0, W, y + 44 * len(notes) + 40))
im.save(os.path.join(D, "sheet/hero_sheet_open_overview.png")); print(im.size)
