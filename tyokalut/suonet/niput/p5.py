from cl import *
for s,v,a,fa in (('R',977,886,892),('L',978,887,893)):
    vv=X[sl(v)];t=cKDTree(vv)
    for k in (a,fa):
        for L in center(k):
            C=np.array([l[0] for l in L]);dd,j=t.query(C);m=C[:,2]<125
            if m.sum()>2 and len(C)>8:print(nm(k),[(c.round().astype(int).tolist(),round(float(x),1)) for c,x in zip(C[m][::2],dd[m][::2])][:40])
    for L in center(v):
        C=np.array([l[0] for l in L]);print(' laskimo',len(C),C[C[:,2].argmax()].round().tolist(),C[C[:,2].argmin()].round().tolist())
    ks=[k for k,p in enumerate(P) if p['s']=='vein'];
print([(nm(k),X[sl(k)].min(0).round().tolist(),X[sl(k)].max(0).round().tolist()) for k in (977,951,973,975)])
print(P[973].get('silta'),P[973].get('mi'),{p.get('silta') for p in P},[ (p['id'],p.get('mi')) for p in P if p.get('silta')][:3]);
