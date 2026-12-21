"""產生後製用的 3D LUT（0.33.0）。

每個時段一張 assets/lut/<時段>.png：32×32×32 的色彩對照表攤成 1024×32 的橫條，第 b 格是藍色第 b 階，
格子裡橫軸紅、直軸綠。內容 = shaders/scene_post.gdshader 的 grade()（照 data/art/lighting.json 的 post 參數）
再加上一點時段色調（LOOKS：暗部、亮部各往哪個顏色偏）。美術想換調色，可以直接拿這張圖進修圖軟體改，
改完放回同一個檔名就生效。

輸入範圍：shader 進 LUT 前把顏色除以 1.25（太陽光乘上去會超過 1），所以這裡取樣的是 0..1.25。

用法：python3 tools/art/make_lut.py
"""
import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
S = 32
IN_RANGE = 1.25

# 時段色調：shadow 加在暗部（越暗加越多），high 加在亮部；數字是 0..1 的色彩偏移，刻意很輕
LOOKS = {
    "day":   {"shadow": [-0.004, 0.006, 0.012], "high": [0.01, 0.006, -0.012]},
    "dawn":  {"shadow": [0.0, 0.004, 0.02],    "high": [0.022, 0.006, -0.004]},
    "dawn2": {"shadow": [0.0, 0.004, 0.02],    "high": [0.022, 0.006, -0.004]},
    "dusk":  {"shadow": [-0.012, 0.012, 0.026], "high": [0.03, 0.008, -0.03]},
    "night": {"shadow": [-0.01, 0.004, 0.04],  "high": [0.024, 0.004, -0.03]},
}


def grade(c, post):
    lo = np.array(post.get("lo", [18, 28, 30]), float) / 255.0
    hi = np.array(post.get("hi", [250, 242, 214]), float) / 255.0
    expo = float(post.get("exp", 1.0))
    sat = float(post.get("sat", 1.0))
    x = np.clip(c, 0.0, 1.6)
    l = (x * np.array([0.299, 0.587, 0.114])).sum(-1, keepdims=True)
    x = l + (x - l) * sat
    x = x * 0.92 * expo
    x = np.where(x >= 0.62, 0.62 + (1.0 - np.exp(-(x - 0.62) / 0.34)) * 0.34, x)
    x = np.clip(x, 0.0, 1.0)
    x = x * x * (3.0 - 2.0 * x) * 0.62 + x * 0.38
    return lo * 0.35 + x * (hi - lo * 0.35)


def build(preset_id, post):
    v = np.arange(S) / (S - 1) * IN_RANGE
    b, g, r = np.meshgrid(v, v, v, indexing="ij")   # [藍][綠][紅]
    c = np.stack([r, g, b], -1)
    out = grade(c, post)
    look = LOOKS.get(preset_id, {"shadow": [0, 0, 0], "high": [0, 0, 0]})
    l = (out * np.array([0.299, 0.587, 0.114])).sum(-1, keepdims=True)
    out = out + (1.0 - l) ** 2 * np.array(look["shadow"]) + l ** 2 * np.array(look["high"])
    out = np.clip(out, 0.0, 1.0)
    strip = out.transpose(1, 0, 2, 3).reshape(S, S * S, 3)   # 列 = 綠；欄 = 藍格 × 32 + 紅
    return Image.fromarray((strip * 255.0 + 0.5).astype(np.uint8), "RGB")


def main():
    presets = json.loads((ROOT / "data/art/lighting.json").read_text(encoding="utf-8"))
    out_dir = ROOT / "assets/lut"
    out_dir.mkdir(parents=True, exist_ok=True)
    for preset_id, preset in presets.items():
        if preset_id.startswith("_") or "post" not in preset:
            continue
        build(preset_id, preset["post"]).save(out_dir / f"{preset_id}.png")
        print("wrote", out_dir / f"{preset_id}.png")


if __name__ == "__main__":
    main()
