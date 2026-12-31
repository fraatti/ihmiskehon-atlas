# final parts -> site_f with new shades: sh sulje.sh
set -e; cd $W; P=python3; export KIRJASTOT=$ATLAS_NPM/node_modules ATLAS_NPM=${ATLAS_NPM:?} NODE_PATH=$ATLAS_NPM/node_modules
rm -rf site_f ty; cp -r site0 site_f; mkdir -p ty/ulos; cd $REPO
node tyokalut/sukuelimet/asenna.mjs $W/site_f $W/osat | tail -1; node tyokalut/sukuelimet/pura.mjs $W/site_f $W/ty/raw --kaikki
$P - > $W/ty/lista.txt <<'X'
import os,sys;W=os.environ['W'];os.environ['ATLAS_TYO']=W+'/ty';sys.path.insert(0,'tyokalut/sukuelimet');from kirjasto import Keho;import numpy as np;from scipy.spatial import cKDTree
K=Keho();O={f[:-5] for f in os.listdir(W+'/osat')};mu=[i for i in K.P if K.P[i]['s'] in('muscle','lig') and K.P[i]['f']];own=[i for i in mu if i in O];T=cKDTree(np.concatenate([K.v(i) for i in own]))
nb=[i for i in mu if i not in O and K.P[i]['s']=='muscle' and (T.query(K.v(i),distance_upper_bound=2.)[0]<2).mean()>.03]
print(' '.join(own+nb));print([K.P[i]['n']+K.P[i]['e'] for i in nb],file=sys.stderr)
X
