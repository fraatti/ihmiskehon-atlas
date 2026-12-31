#!/bin/sh
# Back and neck: sh selka.sh <work folder with osat.json, t and x>. Two passes of siirto.py (the second starts from the first and gets nearer to the measured profiles),
# a third that makes the sides alike, then the muscles off each other, under the sheets that cover them, and last the vessels and nerves out of the muscles.
set -e
W=$(cd "$1" && pwd); cd "$(dirname "$0")"; export ALUE=selka
if [ -z "$VAISTO" ]; then # VAISTO=1: the sizes are there already (vaihe4), only the fitting again
KIERROKSIA=6 python3 siirto.py "$W"; cp "$W/x_siirto" "$W/vaihe1"
ALKU=vaihe1 KIERROKSIA=6 python3 siirto.py "$W"; cp "$W/x_siirto" "$W/vaihe2"
TASAA=1 ALKU=vaihe2 KIERROKSIA=4 python3 siirto.py "$W"
cp "$W/x_siirto" "$W/vaihe3"; fi
[ "$VAISTO" = 2 ] || { python3 vaisto.py "$W" vaihe3 14; cp "$W/x1" "$W/vaihe4"; }
python3 silota.py "$W" vaihe4 vaihe4s 7 # the bumps of the change away, not the fibres
python3 silota_rajaa.py "$W" vaihe4 vaihe4s x1
python3 peita.py "$W" x1; python3 tasaa.py "$W" x1; cp "$W/x1" "$W/vaihe5"
VAIHE=lihakset python3 vaisto.py "$W" vaihe5 16; python3 peita.py "$W" x1; python3 tasaa.py "$W" x1; cp "$W/x1" "$W/vaihe5"
VAIHE=lihakset python3 vaisto.py "$W" vaihe5 12; cp "$W/x1" "$W/vaihe6"
VAIHE=suonet python3 vaisto.py "$W" vaihe6 24; cp "$W/x1" "$W/vaihe7"
VAIHE=uurre python3 vaisto.py "$W" vaihe7 10
