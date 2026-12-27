#!/bin/bash
# asenna2.sh <site folder> <julkaisu folder> : splits the combined ligaments of foot, ankle, elbow, shoulder, hip, knee, pelvis and breast bone in the CURRENT folders (after asenna.sh and vammat_korjaus.py). Can be run again.
# 1) parts -> <site>/data/{*.bin,osat.json}   2) atlas.js, haku.js, vammat.json, sairaudet.json, kipu.json of <julkaisu>
# Afterwards the caller converts the changed <site>/data/*.bin to *.muoto.json and copies osat.json as usual.
[ -d "$1/data" ] && [ -d "$2/data" ] || { echo "asenna2.sh <site> <julkaisu>"; exit 1; }
set -e; H=$(cd "$(dirname "$0")" && pwd); S=$(cd "$1" && pwd); J=$(cd "$2" && pwd)
node "$H/lisaa_jako.mjs" "$S/"; node "$H/viittaukset2.mjs" "$S/"; python3 -I "$H/jako_korjaus.py" "$J"; node --check "$J/atlas.js"; echo asennettu
