import json,numpy as np
exec(open('irti.py').read().split("bone=np")[0])
IX=np.fromfile('raw.i','<u4').astype(int);fo=np.cumsum([0]+[p['f'] for p in P]);o=[]
for k,p in enumerate(P):
  if p['s']=='skin':continue
  f=IX[fo[k]:fo[k+1]].reshape(-1,3)+vo[k];e=np.concatenate([f[:,:2],f[:,1:]]);a=np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1);b=np.linalg.norm(Y[e[:,0]]-Y[e[:,1]],axis=1);i=np.argmax(b-a);j=np.argmax(a);o.append((b[i]-a[i],a[j],k,p['n'],p['s'],X[e[i,0]].round().tolist(),X[e[i,1]].round().tolist()))
for z in sorted(o,reverse=True)[:14]:print(z)
print()
for z in sorted(o,key=lambda z:-z[1])[:10]:print(z)
