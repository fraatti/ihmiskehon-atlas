exec(open('ranne2.py').read().split('def bones')[0])
R=json.load(open(H+'t/ranne_nimet.json'))
i=next(i for i,p in enumerate(P) if p['id']=='Z230d6'); v,fa=raw(i); v=np.array(v,float)
for q,r in enumerate(R['Z230d6']):
    if r['cost']>1.9:
        s=trimesh.Trimesh(v,fa[r['faces']],process=False); D={}
        for z in Z: D[z[0]]=min(D.get(z[0],(99,)),(round(float(np.median(near(s.sample(120,seed=0),z[1])[0])+np.median(near(z[2],s)[0])),1),z[2].mean(0).round().tolist()))
        print(q,r['z'][:-2],len(r['faces']),r['c'],r['ext'],[ (k[:-2],*D[k]) for k in sorted(D,key=lambda k:D[k][0])[:4]])
S=json.load(open(H+'t/siteet.json'))
for z in S: 
    if 'vali' in z['k'] : a=np.array(z['v']); print(z['k'],z['e'],a.mean(0).round(1),np.ptp(a,0).round(1))
print([ (r['z'],r['c'],r['ext']) for p in('Z230d6','Zd0db5') for r in R[p] if '1. k' in r['bones'][0][0]])
