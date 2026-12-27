#!/bin/bash
# builds the layers of all teeth given (default all 28), 2 at a time
cd /tmp/claude-0/s/453578437598/scratchpad/teht_hammas
for s in right left; do for u in upper lower; do for k in central_incisor lateral_incisor canine first_premolar second_premolar first_molar second_molar; do echo $s-$u-$k; done; done; done | grep -E "${1:-.}" | xargs -P 2 -n 3 python3 rakenna.py > rak.log 2> rak.err
