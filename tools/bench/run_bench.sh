#!/bin/bash
# 畫面效果效能量測：複製一份專案到暫存資料夾、把 render_bench.gd 掛成 autoload，用 xvfb 開 960×540 視窗跑。
# 用法：tools/bench/run_bench.sh [repo 路徑]；可用 BENCH_X、BENCH_Y、BENCH_TIME 換位置和時段。
SRC=${1:-$(cd "$(dirname "$0")/../.." && pwd)}
TMP=$(mktemp -d)
(cd "$SRC" && tar --exclude=.git -cf - .) | (cd "$TMP" && tar -xf -)
sed -i 's|^Game="\*res://src/core/game.gd"|&\nRenderBench="*res://tools/bench/render_bench.gd"|' "$TMP/project.godot"
cd "$TMP" && timeout 300 godot --headless --import >/dev/null 2>&1
timeout 900 xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --resolution 960x540 2>&1 | grep BENCH
rm -rf "$TMP"
