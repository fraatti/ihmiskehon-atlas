import json,ratkaise as r
from ratkaise import *
T=json.load(open('mh/taulu.json'));LO0=r.LO.copy()
for k,q in list(T.items()):
    p,L,v=map(float,k.split('|'));e={a:(q['c'][a]-q['t'][a])/SDm[a] for a in SDm}
    if e['pohje']<-.3 and not q.get('fix'): r.LO=LO0.copy();r.LO[4]=-.15;it=8
    elif p==40 and max(abs(e['pohje']),abs(e['reisi']))>.3 and not q.get('fix'): r.LO=LO0;it=16
    else: continue
    x,m,vv,V,t,c,dT,dS=solve(q['F'],L,v,it=it);q.update(x=x.tolist(),c={a:float(b) for a,b in c.items()},fix=1);print(k,{a:round(e[a],1) for a in e},'->',{a:round((c[a]-t[a])/SDm[a],1) for a in SDm},flush=True);json.dump(T,open('mh/taulu.json','w'))
