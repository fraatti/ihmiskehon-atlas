# vie.sh <result dir>: present site -> package -> trial install in ../koe
set -e
S=/tmp/claude-0/s/453578437598/scratchpad
rm -rf ../uusi ../koe; mkdir ../uusi; node pura.mjs $S/site ../uusi; cp $S/site/data/osat.json ../uusi/
python3 pohja.py $1 ff; cp ../d3/a.w ../ff/a.w
python3 jatko.py ff; python3 paketti.py ff
mkdir -p ../koe/data; cp $S/site/data/osat.json ../koe/data/; python3 - <<'P'
import json,shutil;S='/tmp/claude-0/s/453578437598/scratchpad/'
for c in json.load(open(S+'site/data/osat.json'))['chunks']:shutil.copy(S+'site/'+c['f'],S+'teht_iholapi/koe/'+c['f'])
P
node ../asenna.mjs ../koe
