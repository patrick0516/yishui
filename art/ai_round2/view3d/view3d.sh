#!/bin/bash
# view3d.sh out.png  (env GLB, PPL, SIZE, YAW, PITCH, CX, CY, CZ) : render in Godot, orthographic camera from above
G=/c/Users/User/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe; export APPDATA="$(cygpath -w $TEMP/gdata)"
D="$TEMP/v3d/o_$$"; mkdir -p "$D"; [ -z "$KEEP" ] && rm -f "$TEMP/v3d/override.cfg"; [ -z "$KEEP" ] && [ -n "$RES" ] && printf "[display]\nwindow/size/viewport_width=${RES%x*}\nwindow/size/viewport_height=${RES#*x}\n" > "$TEMP/v3d/override.cfg"; "$G" --path "$TEMP/v3d" --write-movie "$(cygpath -m $D/a.png)" --fixed-fps 10 --quit-after 4 res://m.tscn > "$D/log.txt" 2>&1; grep -iE "error" "$D/log.txt" | grep -v "still in use" | head -5; cp "$D/a00000003.png" "$1"
[ -z "$KEEP" ] && rm -f "$TEMP/v3d/override.cfg"; true   # KEEP=1: size file is managed by the caller, for parallel runs
