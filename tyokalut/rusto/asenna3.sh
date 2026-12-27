#!/bin/bash
# asenna3.sh <site folder> <julkaisu folder> : adds the finger pulleys, other hand structures and the ligaments of the spine to the CURRENT folders (after asenna2.sh). Can be run again.
# 1) parts, last in the list -> <site>/data/{luut.bin,osat.json}   2) atlas.js, haku.js, data/tietoa.json of <julkaisu>
# Afterwards the caller converts <site>/data/luut.bin to luut.muoto.json and copies osat.json as usual.
[ -d "$1/data" ] && [ -d "$2/data" ] || { echo "asenna3.sh <site> <julkaisu>"; exit 1; }
set -e; H=$(cd "$(dirname "$0")" && pwd); S=$(cd "$1" && pwd); J=$(cd "$2" && pwd)
node "$H/lisaa_uudet.mjs" "$S/"; python3 -I "$H/uudet_korjaus.py" "$S" "$J"; node --check "$J/atlas.js"; echo asennettu
