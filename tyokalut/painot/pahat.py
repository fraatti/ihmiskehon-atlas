import sys;from lib import *
o=load(sys.argv[1]);B,N=poses()
for pid in sys.argv[2:]:
    k=o.k[pid];x=o.X[sl(o,k)];w=o.W[sl(o,k)];e=edges(tri(o,k));l0=np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1);q=l0>.4;e=e[q];l0=l0[q];m=np.zeros(len(e));a=np.zeros(len(e),int)
    for b in range(0,len(B),3): y=pose(x,w,B[b]);t=np.linalg.norm(y[e[:,0]]-y[e[:,1]],axis=1)/l0;z=t>m;m[z]=t[z];a[z]=b
    i=np.argsort(-m)[:400];c=x[e[i,0]];print(o.P[k]['n'],(m>2.5).sum())
    g={}
    for j,p in zip(i,c):
        if m[j]>2.5: g.setdefault(tuple((p/40).round().astype(int)*40),[]).append(j)
    for p,js in sorted(g.items(),key=lambda z:-len(z[1]))[:14]:
        j=js[0];print(p,len(js),'x%.1f'%m[j],N[a[j]][:2],x[e[j,0]].round(1),[(GN[w[v,r]],round(w[v,4+r]/255,2)) for v in e[j] for r in range(4) if w[v,4+r]])
