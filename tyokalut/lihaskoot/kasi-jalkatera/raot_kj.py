"""gaps that opened between muscles, before and now: slices along y (foot) and z (hand), 3 mm apart. Pairs that were < 1.5 mm and are now > 0.8 mm farther"""
import sys;sys.argv=['x','foot'];from siisti_apu import *
S=[m for m in M if m['s']=='muscle' and m['e']=='R'];own=[m for m in S if m['id'] in V]
def cut(v,t,ax,c):
    q=v[t];s=q[:,:,ax]>c;k=s.any(1)&~s.all(1);q=q[k];s=s[k];o=[]
    for a,b in((0,1),(1,2),(2,0)):
        e=s[:,a]!=s[:,b];u=(c-q[e,a,ax])/(q[e,b,ax]-q[e,a,ax]);o.append(q[e,a]+(q[e,b]-q[e,a])*u[:,None])
    n=min(map(len,o)) if 0 else 0;return np.concatenate(o) if len(o) else np.zeros((0,3))
R={}
for reg,ax,g in(('hand',2,HAND),('foot',1,FOOT)):
    N=[m for m in S if (box(m)[1]>g.o).all() and (box(m)[0]<g.o+g.n*g.h).all()]
    for c in np.arange(g.o[ax],g.o[ax]+g.n[ax]*g.h,3):
        A={m['id']:cut(*mesh(m),ax,c) for m in N};Bn={m['id']:cut(*shape(m),ax,c) for m in N}
        for m in own:
            if m not in N: continue
            i=m['id']
            if len(A[i])<4 or len(Bn[i])<4: continue
            ta,tb=cKDTree(A[i]),cKDTree(Bn[i])
            for n in N:
                j=n['id']
                if j==i or (j in V and j<i) or len(A[j])<4 or len(Bn[j])<4: continue
                g0=ta.query(A[j])[0].min()
                if g0>1.5: continue
                g1=tb.query(Bn[j])[0].min()
                if g1-g0>.8: R.setdefault((m['n'],n['n']),[]).append((int(c),round(g0,1),round(g1,1)))
for k,v in sorted(R.items(),key=lambda q:-max(x[2]-x[1] for x in q[1])): print(k,len(v),'kohtaa, pahin',max(v,key=lambda x:x[2]-x[1]))
