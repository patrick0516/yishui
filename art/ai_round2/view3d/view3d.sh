#!/bin/bash
# view3d.sh out.png  (env GLB, PPL, SIZE, YAW, PITCH, CX, CY, CZ) : render in Godot, orthographic camera from above
G=/c/Users/User/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe; export APPDATA="$(cygpath -w $TEMP/gdata)"
mkdir -p "$TEMP/v3d"; cp "$(dirname "$0")"/{m.gd,m.tscn,project.godot} "$TEMP/v3d/"
D="$TEMP/v3d/o_$$"; mkdir -p "$D"; "$G" --path "$TEMP/v3d" --write-movie "$(cygpath -m $D/a.png)" --fixed-fps 10 --quit-after 4 res://m.tscn > "$D/log.txt" 2>&1; grep -iE "error" "$D/log.txt" | grep -v "still in use" | head -5; cp "$D/a00000003.png" "$1"
