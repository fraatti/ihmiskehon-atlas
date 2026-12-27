#!/bin/bash
# own test copy from the current site: data parts, scripts, texts
set -e; cd /tmp/claude-0/s/453578437598/scratchpad/teht_rusto
cp ../site/data/*.bin ../site/data/osat.json site/data/; bash aja.sh site
rsync -a --delete ../julkaisu/ julkaisu/ 2>/dev/null || { rm -rf julkaisu; cp -r ../julkaisu julkaisu; }
python3 -I js_korjaus.py julkaisu; python3 -I json_korjaus.py julkaisu; python3 -I haku_korjaus.py julkaisu; bash muunna.sh; node --check julkaisu/atlas.js; node tk/testit/data.mjs
