#!/usr/bin/env python3
"""檢查一棟斜俯視分層房子（docs/art/房子分層規格.md），並畫一張檢查圖。

用法：python3 tools/art/building_check.py assets/sprites/buildings/<id>
  - 讀 layout.json 和 roof.png、front.png、side.png、shadow.png
  - 檢查：四張圖一樣大、base 點在圖裡、正面牆底邊的寬度和占地寬度差多少、屋頂有沒有畫東西
  - 畫 check.png（放在同一個資料夾，不要推進 repo）：四層疊起來，32 像素格線對齊 base 點，
    紅框是占地（碰撞範圍），黃點是 base，灰色小人是 64 像素高的人站在門口的比例。
"""
import json
import os
import sys

from PIL import Image, ImageDraw

LAYERS = ["shadow", "side", "front", "roof"]
CELL = 32


def main(folder):
    layout = json.load(open(os.path.join(folder, "layout.json"), encoding="utf-8"))
    base = layout["base"]
    fw, fd = layout["footprint"]
    images = {}
    for name in LAYERS:
        path = os.path.join(folder, name + ".png")
        if os.path.exists(path):
            images[name] = Image.open(path).convert("RGBA")
    problems = []
    if "front" not in images or "roof" not in images:
        problems.append("少了 front.png 或 roof.png")
    sizes = {im.size for im in images.values()}
    if len(sizes) != 1:
        problems.append("四張圖大小不一樣：%s" % {k: v.size for k, v in images.items()})
    w, h = next(iter(sizes))
    if not (0 <= base[0] <= w and 0 < base[1] <= h):
        problems.append("base %s 不在圖裡（圖 %d×%d）" % (base, w, h))
    if "front" in images:
        row = base[1] - 1
        xs = [x for x in range(w) if images["front"].getpixel((x, row))[3] > 128]
        if not xs:
            problems.append("正面牆在 base 那一列（y=%d）沒有畫東西：牆的底邊要貼在 base 那條線上" % row)
        else:
            width = xs[-1] - xs[0] + 1
            print("正面牆底邊：x %d–%d，寬 %d；占地寬 %d（%d 格）" % (xs[0], xs[-1], width, fw * CELL, fw))
            if abs(xs[0] - base[0]) > 8:
                problems.append("正面牆左下角 x=%d 跟 base x=%d 差太多" % (xs[0], base[0]))
    if "roof" in images and images["roof"].getbbox() is None:
        problems.append("roof.png 是空的")
    # 檢查圖
    canvas = Image.new("RGBA", (w + 2 * CELL, h + 2 * CELL), (70, 96, 60, 255))
    for name in LAYERS:
        if name in images:
            canvas.alpha_composite(images[name], (CELL, CELL))
    d = ImageDraw.Draw(canvas)
    ox, oy = CELL + base[0], CELL + base[1]
    for x in range(ox % CELL, canvas.width, CELL):
        d.line([(x, 0), (x, canvas.height)], fill=(255, 255, 255, 40))
    for y in range(oy % CELL, canvas.height, CELL):
        d.line([(0, y), (canvas.width, y)], fill=(255, 255, 255, 40))
    d.rectangle([ox, oy - fd * CELL, ox + fw * CELL - 1, oy - 1], outline=(230, 40, 40, 255))
    d.ellipse([ox - 3, oy - 3, ox + 3, oy + 3], fill=(250, 220, 40, 255))
    door = layout.get("door_x", fw * CELL // 2)
    d.rectangle([ox + door - 8, oy - 64, ox + door + 8, oy - 1], fill=(120, 120, 120, 200))
    out = os.path.join(folder, "check.png")
    canvas.save(out)
    print("檢查圖：", out)
    if problems:
        print("要修的地方：")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("通過")


if __name__ == "__main__":
    main(sys.argv[1])
