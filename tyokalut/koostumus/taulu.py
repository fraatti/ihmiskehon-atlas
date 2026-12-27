import json,sys,os
from ratkaise import *
PP=[10,13,17.4,22,27,33,40];LL=[16.5,18.2,20.5,22.5,25,28];VV=[-1.5,0,2]
f='mh/taulu.json';T=json.load(open(f)) if os.path.exists(f) else {}
def FL(p,L): # fat % and lean -> FMI; bone mineral is in the rest of the weight
    F=5.
    for _ in range(30): F=p/100*float(pred(F,L,AGE)['bmi'][0])
    return F
for v in VV:
    for p in PP:
        for L in LL:
            k=f'{p}|{L}|{v}'
            if k in T: continue
            F=FL(p,L);x,m,vv,V,t,c,dT,dS=solve(F,L,v);T[k]=dict(F=F,x=x.tolist(),m=m,v=vv,V=V,t={a:float(b) for a,b in t.items()},c={a:float(b) for a,b in c.items()},dT=dT.tolist(),dS=dS);json.dump(T,open(f,'w'))
print('done',len(T))
