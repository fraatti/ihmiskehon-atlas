# fresh data from site0 + new weights of $1 -> site; checks that only weights changed
set -e; cd "$(dirname "$0")"; rm -rf ../site/data chk; cp -r ../site0/data ../site/data; node kirjoita.mjs ../site $1; mkdir chk; node pura.mjs ../site chk; for c in v i j; do cmp chk/a.$c d0/a.$c && echo "identical: a.$c"; done; cmp chk/a.w $1/a.w && echo weights ok
