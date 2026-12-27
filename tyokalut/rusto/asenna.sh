#!/bin/bash
# asenna.sh <site folder> <julkaisu folder> : applies everything of this folder to the CURRENT folders. Both can be run again.
# 1) parts: hip, thumb, wrist and finger ligaments, joint cartilage, menisci -> <site>/data/{luut.bin,osat.json}   2) atlas.js, haku.js, sairaudet.json, vammat.json of <julkaisu>
# Afterwards the caller converts <site>/data/luut.bin to luut.muoto.json and copies osat.json as usual.
[ -d "$1/data" ] && [ -d "$2/data" ] || { echo "asenna.sh <site> <julkaisu>"; exit 1; }
set -e; H=$(cd "$(dirname "$0")" && pwd); S=$(cd "$1" && pwd); J=$(cd "$2" && pwd)
bash "$H/aja.sh" "$S"; for f in js json haku; do python3 -I "$H/${f}_korjaus.py" "$J"; done; node --check "$J/atlas.js"; echo asennettu
