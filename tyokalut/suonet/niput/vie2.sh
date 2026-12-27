# vie2.sh <result dir>: package against the base ../p0 -> trial install on the present site in ../koe -> check
set -e
S=/tmp/claude-0/s/453578437598/scratchpad
python3 ero.py | cut -c1-250; python3 paketti.py $1
rm -rf ../koe ../koe_d; mkdir -p ../koe/data; cp $S/site/data/osat.json ../koe/data/
python3 -c "
import json,shutil;S='$S/'
for c in json.load(open(S+'site/data/osat.json'))['chunks']:shutil.copy(S+'site/'+c['f'],S+'teht_iholapi/koe/'+c['f'])"
node ../asenna.mjs ../koe; python3 lopputarkistus.py | cut -c1-900
