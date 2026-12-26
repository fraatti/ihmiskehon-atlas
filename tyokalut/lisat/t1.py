from luku import *
from sisa import comptri,near_,inside
import time
a=lue('site','tyo');t=time.time();U='../ulos/'
S=lambda ss:comptri(a.D,[i for i,p in a.I.items() if p['s'] in ss])
C={k:S(k.split()) for k in('bone tooth','artery vein','muscle','resp digest uro endo heart')};print('comps',time.time()-t)
skin=comptri(a.D,['FMA7163'])
for o in json.load(open(U+'osat.json')):
    z=np.load(U+o['id']+'.npz');v,f=z['v'].astype(float),z['f'];n=len(v);r=[]
    for k,CT in C.items():
        h,w=inside(v,near_(CT,v.min(0),v.max(0),5));
        if h.any(): r.append(k.split()[0]+' '+str({a.I[i]['n'][:28]+a.I[i]['e']:c for i,c in sorted(w.items(),key=lambda q:-q[1])[:6]}))
    s=~inside(v,skin)[0]
    if s.any(): r.append('OUTSIDE SKIN %d'%s.sum())
    print(o['id'],n,' | '.join(r))
print(time.time()-t)
