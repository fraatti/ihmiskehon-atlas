exec(open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/pohja.py').read())
H=json.load(open(T+'uusi/data/hermotus.json')); LT=json.load(open(T+'j/data/lihastiedot.json'))
bs=[i for i,p in enumerate(P) if p['s'] in('bone','cart')]; S={}
for k in bs:
    v,f=mesh(k); m=trimesh.Trimesh(v,f,process=False); n=int(np.clip(m.area/2,300,30000)); S[k]=(np.asarray(trimesh.sample.sample_surface(m,n,seed=1)[0]),m.area/n,v.min(0),v.max(0))
o=open(T+'kontakti.txt','w')
for i,p in enumerate(P):
    if p['s']!='muscle' or p['e']=='R': continue
    a=H['a'].get(p['id'],[0,0])
    if a[0] and a[1]: continue
    v,f=mesh(i); lo,hi=v.min(0)-12,v.max(0)+12; r=[]
    for k in bs:
        q,ar,a0,a1=S[k]
        if (a0>hi).any() or (a1<lo).any(): continue
        u=q[((q>lo)&(q<hi)).all(1)]
        if not len(u): continue
        d=dist(u,i)[0]
        if d.min()<10: c=u[d<max(3,d.min()+1)].mean(0); r.append((d.min(),f"{P[k]['n']}{P[k]['e']} {d.min():.1f}mm A2={int((d<2).sum()*ar)} A4={int((d<4).sum()*ar)} z{c[2]:.0f}"))
    l=LT.get(p['n'],{}); o.write(f"## {i} {p['n']} {a} z{v[:,2].min():.0f}..{v[:,2].max():.0f} | {l.get('alku')} | {l.get('kiinnitys')}\n   "+'; '.join(x for _,x in sorted(r))+'\n')
