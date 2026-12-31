#!/bin/sh
# parts -> a clean copy of the site
set -e
rm -rf $W/site3; cp -r $W/site0 $W/site3; cd $REPO
[ -d $ATLAS_NPM/node_modules ] || (mkdir -p $ATLAS_NPM && cd $ATLAS_NPM && npm init -y >/dev/null && npm i --no-save meshoptimizer@0.25 three playwright@1.63 >/dev/null 2>&1)
ATLAS_NPM=${ATLAS_NPM:?} node tyokalut/sukuelimet/asenna.mjs $W/site3 $W/osat | tail -4
KIRJASTOT=$ATLAS_NPM/node_modules node tyokalut/lataus/alku.mjs $W/site3 $W/site3 | tail -2
python3 tyokalut/leima.py $W/site3 | tail -1
