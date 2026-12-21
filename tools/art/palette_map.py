#!/usr/bin/env python3
"""把圖的顏色對到風格樣板的 60 色色盤（docs/art/風格樣板.md 第二節，數值抄自 art/ai_round2/style_assets.py 的 RAMPS）。

用在還沒照新規格重畫、先頂著用的舊房子圖（CHANGELOG 0.30.0）：屋頂原本是中性灰，對到色盤後變成黛瓦那種帶藍的灰，
跟村中心樣板同一個色調。做法跟樣板一樣：Lab 色彩空間裡找最近的顏色，半透明的像素不動。
用法：python3 tools/art/palette_map.py 圖1.png 圖2.png ...   （直接覆寫）
"""
import sys

import numpy as np
from PIL import Image

RAMPS = {
    "墨": "15151a 23242a 34373e 4a4f56 666c70 868b89",
    "黛瓦": "1c2530 2b3845 3e4f5d 566a76 748992 9babac",
    "赭木": "23160f 3a2418 553724 744d32 946a46 b58c60",
    "素壁": "6b6152 8d816c ab9d84 c7ba9d ded3b7 f2ead2",
    "土黃": "4a3b2a 66523a 836b4b a0855e bba075 d4bd92",
    "松綠": "121e17 1d3023 2b4530 3d5c3a 547546 6f8f54",
    "秋香": "2f3516 48501f 65692b 85873c a8a552 cbc573",
    "石青": "14303a 1f4853 2f656d 478488 6fa5a2 a3c8bd",
    "茜紅": "35120f 561e19 7c2e25 a04534 bf674c d99577",
    "燈金": "6e3d12 98591c c27d2c e0a348 f2c974 fdebb0",
}
PAL = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for r in RAMPS.values() for h in r.split()], float)


def to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


PLAB = to_lab(PAL)


def remap(path):
    img = np.asarray(Image.open(path).convert("RGBA")).astype(float)
    solid = img[..., 3] >= 200
    lab = to_lab(img[..., :3][solid])
    nearest = ((lab[:, None, :] - PLAB[None]) ** 2).sum(-1).argmin(1)
    out = img.copy()
    out[..., :3][solid] = PAL[nearest]
    Image.fromarray(out.astype(np.uint8), "RGBA").save(path)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        remap(p)
        print("對到色盤：", p)
