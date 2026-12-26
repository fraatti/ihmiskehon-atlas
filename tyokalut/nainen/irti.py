import json,numpy as np
from scipy.spatial import cKDTree
M=json.load(open('raw.json'));G=np.array(json.load(open('g.json'))).reshape(-1,3,4) if len(json.load(open('g.json'))[0])==12 else np.array(json.load(open('g.json'))).reshape(-1,4,4)[:,:3]
raw=np.fromfile('raw.v',np.uint8).reshape(-1,16);X=raw[:,:6].copy().view('<u2')/65535*M['sc']+np.array(M['lo']);w=np.fromfile('raw.w',np.uint8).reshape(-1,8);P=M['parts'];vo=np.cumsum([0]+[p['v'] for p in P])
H=np.c_[X,np.ones(len(X))];Y=np.zeros_like(X)
for j in range(4): Y+=np.einsum('nij,nj->ni',G[w[:,j]],H)*(w[:,4+j]/255)[:,None]
bone=np.concatenate([np.arange(vo[k],vo[k+1],3) for k,p in enumerate(P) if p['s']=='bone']);a=cKDTree(X[bone]);b=cKDTree(Y[bone]);o=[]
for k,p in enumerate(P):
  if p['s'] in('bone','skin'): continue
  i=np.arange(vo[k],vo[k+1],4);d=b.query(Y[i])[0]-a.query(X[i])[0];o.append((np.percentile(d,97),k,p['en'],p['n'],p['s'],Y[i[np.argmax(d)]].round().tolist()))
for z in sorted(o,reverse=True,key=lambda z:z[0])[:30]: print(round(z[0]),*z[1:])
print()
for k in (616,959,1139):
  i=np.arange(vo[k],vo[k+1]);d=b.query(Y[i])[0];g=[x['n'] for x in json.load(open('rig.json'))['groups']]
  for j in i[np.argsort(-d)[:200:40]]: print(k,X[j].round(),Y[j].round(),round(b.query(Y[j])[0]),{g[w[j,t]]:int(w[j,4+t]) for t in range(4) if w[j,4+t]})
