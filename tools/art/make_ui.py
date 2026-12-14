"""產生介面框的像素圖（ADR 0008）。顏色跟 src/art/palette.gd 一致。

用法：python3 tools/art/make_ui.py
輸出到 assets/ui/。這些是佔位美術，之後可以直接用同尺寸的圖換掉。
"""
from pathlib import Path

from PIL import Image, ImageDraw

INK = (34, 30, 28, 255)
PAPER = (236, 226, 200, 255)
PAPER_DARK = (214, 200, 170, 255)
CINNABAR = (160, 46, 38, 255)
GOLD = (214, 170, 80, 255)
INK_SOFT = (34, 30, 28, 230)
CLEAR = (0, 0, 0, 0)

OUT = Path(__file__).resolve().parents[2] / "assets" / "ui"


def rect(d, x, y, w, h, c):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)


def paper_frame():
    """對話框：墨色外框、紙色底、內側細線、四角朱紅方塊點金。九宮格邊距 10。"""
    size = 32
    im = Image.new("RGBA", (size, size), CLEAR)
    d = ImageDraw.Draw(im)
    rect(d, 0, 0, size, size, INK)
    rect(d, 3, 3, size - 6, size - 6, PAPER)
    d.rectangle([5, 5, size - 6, size - 6], outline=PAPER_DARK)
    for cx, cy in [(3, 3), (size - 9, 3), (3, size - 9), (size - 9, size - 9)]:
        rect(d, cx, cy, 6, 6, CINNABAR)
        rect(d, cx + 2, cy + 2, 2, 2, GOLD)
    im.save(OUT / "frame_paper.png")


def ink_frame():
    """狀態列與小提示：半透明墨底，金色細框。九宮格邊距 4。"""
    size = 16
    im = Image.new("RGBA", (size, size), CLEAR)
    d = ImageDraw.Draw(im)
    rect(d, 0, 0, size, size, INK_SOFT)
    d.rectangle([1, 1, size - 2, size - 2], outline=GOLD)
    # 四角缺一點，看起來像框而不是方塊
    for x, y in [(0, 0), (size - 1, 0), (0, size - 1), (size - 1, size - 1)]:
        im.putpixel((x, y), CLEAR)
    im.save(OUT / "frame_ink.png")


def name_tag():
    """說話者名牌：朱紅底，上下金線。九宮格邊距 3。"""
    w, h = 12, 12
    im = Image.new("RGBA", (w, h), CLEAR)
    d = ImageDraw.Draw(im)
    rect(d, 0, 0, w, h, CINNABAR)
    rect(d, 0, 0, w, 1, GOLD)
    rect(d, 0, h - 1, w, 1, GOLD)
    rect(d, 0, 0, 1, h, INK)
    rect(d, w - 1, 0, 1, h, INK)
    im.save(OUT / "name_tag.png")


def portrait_frame():
    """頭像框：墨色雙線，中間深色底。九宮格邊距 4。"""
    size = 16
    im = Image.new("RGBA", (size, size), CLEAR)
    d = ImageDraw.Draw(im)
    rect(d, 0, 0, size, size, INK)
    rect(d, 2, 2, size - 4, size - 4, (86, 74, 62, 255))
    d.rectangle([1, 1, size - 2, size - 2], outline=GOLD)
    im.save(OUT / "frame_portrait.png")


def choice_bar():
    """選項的反白：朱紅淡底，左邊一條實色。九宮格邊距 3。"""
    w, h = 12, 12
    im = Image.new("RGBA", (w, h), CLEAR)
    d = ImageDraw.Draw(im)
    rect(d, 0, 0, w, h, (160, 46, 38, 60))
    rect(d, 0, 0, 2, h, CINNABAR)
    im.save(OUT / "choice_bar.png")


def cursor_arrow():
    """下一句的小三角。"""
    im = Image.new("RGBA", (7, 4), CLEAR)
    d = ImageDraw.Draw(im)
    for row in range(4):
        rect(d, row, row, 7 - row * 2, 1, CINNABAR)
    im.save(OUT / "next_arrow.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    paper_frame()
    ink_frame()
    name_tag()
    portrait_frame()
    choice_bar()
    cursor_arrow()
    print("寫入", OUT)
