#!/bin/bash
# 自動試玩一條路線，跑到白沙澳章末（回歸測試用）。
# 用法（在 repo 根目錄）：ROUTE=fight tools/autoplay/run_route.sh [暫存資料夾]
#   ROUTE=fight／truth／hide，另外可加 TOUR=1、FORCE_DEFEAT=1、DIFF=hard（說明見 autoplay.gd 開頭）。
# 成功時最後一行是 ROUTE_OK <結尾>，結束碼 0；沒跑到章末、或結尾跟路線對不上時結束碼 1。
# 需要 godot 在 PATH 裡（或設 GODOT=Godot 執行檔的完整路徑）。
set -u
GODOT=${GODOT:-godot}
SRC=$(cd "$(dirname "$0")/../.." && pwd)
WORK=${1:-$(mktemp -d)}
ROUTE=${ROUTE:-hide}
rm -rf "$WORK" && mkdir -p "$WORK"
(cd "$SRC" && tar --exclude=.git --exclude=.godot --exclude=build -cf - .) | (cd "$WORK" && tar -xf -)
cp "$SRC/tools/autoplay/autoplay.gd" "$WORK/autoplay.gd"
sed -i 's|^Game="\*res://src/core/game.gd"|&\nAutoplay="*res://autoplay.gd"|' "$WORK/project.godot"
cd "$WORK"
timeout 300 "$GODOT" --headless --import >/dev/null 2>&1 || true
OUT=$(ROUTE=$ROUTE timeout 1200 "$GODOT" --headless --path . 2>&1 | grep -E "^BATTLE_|^AUTOPLAY_DONE|SCRIPT ERROR|NO_PATH|MISSING")
echo "$OUT" | cut -c1-200
END=$(echo "$OUT" | grep -o '"chapter_end": "[a-z]*"' | grep -o '[a-z]*"$' | tr -d '"')
case "$ROUTE" in
  fight) WANT=fight ;;
  truth) WANT=truth ;;
  *) WANT=hide ;;
esac
if [ "$END" = "$WANT" ]; then
  echo "ROUTE_OK $END"
  exit 0
fi
echo "ROUTE_FAILED 路線 $ROUTE 應該到 $WANT 結尾，實際：${END:-沒跑到章末}"
exit 1
