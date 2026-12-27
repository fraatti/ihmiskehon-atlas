#!/bin/bash
# test copy: kj = published form with my changes
S=/tmp/claude-0/s/453578437598/scratchpad; cd $S/teht_hammas; rm -rf koe kj am; cp -r $S/site koe; cp -r $S/julkaisu kj; bash kaikki_muutokset.sh koe kj && bash kaikki_muutokset.sh koe kj | tail -9; mkdir am; cp koe/data/{luut,lihakset,elimet,suonet,hermosto,iho,lisat,vanha}.bin am/; python3 -I $S/t/muotoile.py am | tail -1; cp am/*.json kj/data/; rm -rf am koe; node tt/testit/data.mjs
