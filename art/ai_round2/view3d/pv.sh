#!/bin/bash
# pv.sh id...: 25 degree preview of single models (env S size, C centre height)
B=$(cygpath -m $PWD)/out/models
for h in "$@"; do GLB="${G:-$B/$h/$h.glb@0@0@0}" PPL="$PP" SIZE=${S:-9.5} YAW=${Y:-25} PITCH=${P:-35} CX=${X:-0} CY=${C:-2.4} CZ=${Z:-0} bash view3d.sh out/models/$h/preview.png; done
