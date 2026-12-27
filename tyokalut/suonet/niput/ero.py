# ero.py: decodes the present site to ../uusi and tells which parts differ from the base ../p0
import json,subprocess,numpy as np,shutil,os
S='/tmp/claude-0/s/453578437598/scratchpad/';H=S+'teht_iholapi/';shutil.rmtree(H+'uusi',ignore_errors=1);os.makedirs(H+'uusi');subprocess.run(['node','pura.mjs',S+'site',H+'uusi'],check=True);shutil.copy(S+'site/data/osat.json',H+'uusi/')
L=lambda d:(json.load(open(H+d+'/osat.json'))['parts'],np.fromfile(H+d+'/a.v','u1').reshape(-1,16),np.fromfile(H+d+'/a.w','u1').reshape(-1,8))
a,av,aw=L('p0');b,bv,bw=L('uusi');ia=np.cumsum([0]+[p['v'] for p in a]);ib=np.cumsum([0]+[p['v'] for p in b]);A={p['id']:k for k,p in enumerate(a)};B={p['id'] for p in b}
print(len(a),len(b),'poistettu',[p['id'] for p in a if p['id'] not in B]);new=[];ch=[]
for k,p in enumerate(b):
    if p['id'] not in A:new.append((p['id'],p['s'],p['n']));continue
    j=A[p['id']];x,y=av[ia[j]:ia[j+1]],bv[ib[k]:ib[k+1]];u,w=aw[ia[j]:ia[j+1]],bw[ib[k]:ib[k+1]]
    if x.shape!=y.shape or (x!=y).any():ch.append((p['id'],p['s'],p['n'],'g'))
    elif (u!=w).any():ch.append((p['id'],p['s'],p['n'],'w'))
print('uusia',len(new),new[:200:12]);from collections import Counter;print(Counter((c[1],c[3]) for c in ch),[c for c in ch if c[1] not in('lig',)][:60])
