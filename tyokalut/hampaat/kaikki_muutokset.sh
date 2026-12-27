#!/bin/bash
# kaikki_muutokset.sh <folder with data/osat.json + data/*.bin> <published folder with ydin.js, toiminnot.js, data/sairaudet.json, data/tietoa.json>
# 1 geometry into the first folder  2 small code and text changes into the second. Convert the .bin files afterwards as in muunna.sh. Safe to run again.
set -e; H=$(cd "$(dirname "$0")" && pwd); node "$H/asenna.mjs" "$1"; [ "$1" -ef "$2" ] || cp "$1/data/osat.json" "$2/data/osat.json"; node "$H/ydin_muutos.mjs" "$2"; node "$H/sairaudet_muutos.mjs" "$2"
