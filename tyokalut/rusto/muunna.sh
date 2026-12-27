#!/bin/bash
cd /tmp/claude-0/s/453578437598/scratchpad/teht_rusto; rm -f m/*; cp site/data/{luut,lihakset,elimet,suonet,hermosto,iho,lisat}.bin m/; python3 -I ../t/muotoile.py m | tail -1; for f in m/*.json; do cmp -s $f julkaisu/data/$(basename $f) || { cp $f julkaisu/data/; echo $(basename $f); }; done; cp site/data/osat.json julkaisu/data/
