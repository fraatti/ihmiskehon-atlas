exec(open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/yht.py').read())
import trimesh
VI=pickle.load(open(T+'viivat.pkl','rb')); sf=pickle.load(open(T+'sovitus.pkl','rb')); la={}
for l in open('/tmp/claude-0/s/453578437598/scratchpad/ext_src/za/TA2.csv',encoding='utf-8-sig',errors='replace'):
    a=l.split(';')
    if len(a)>2: la.setdefault(a[1].strip().lower(),a[2].strip())
la0=json.load(open(T+'skr/latina.json')) if __import__('os').path.exists(T+'skr/latina.json') else {}
out=[];miss=set()
for n,o in za.items():
    if o['ty']!='FONT' or not n.endswith('.t') or o['par'] not in sf: continue
    e=n[:-2]; j=za.get(e+'.j')
    if j is None or len(j.get('V',[]))<2: print('ei viivaa',e); continue
    s=sf[o['par']]; v,f=mesh(s['k']); tr=v[f].astype(float); JV=np.array(VI[e+'.j']); XX=np.c_[JV*1000,np.ones(len(JV))]@s['B']
    l=la0.get(e) or la.get(e.strip('()').lower())
    if not l: miss.add(e)
    R=[]
    for x in XX:
        a=trimesh.triangles.closest_point(tr,np.repeat(x[None],len(tr),0)); dd=np.linalg.norm(a-x,axis=1); R.append((dd.min(),a[dd.argmin()],x))
    R.sort(key=lambda r:r[0]); d=[R[0][0]]; q=[R[0][1]]; x=R[0][2]
    out.append(dict(e=e,l=l,k=s['k'],x=x,q=q[0],d=float(d[0]),z=o['par'],nv=len(XX),d2=R[1][0]))
D=np.array([o['d'] for o in out]); print(len(out),'mediaani',np.median(D),'p95',np.percentile(D,95),'yli 5:',[(o['e'],o['z'],round(o['d'],1),o['nv']) for o in out if o['d']>5])
print('ei latinaa',sorted(miss))
pickle.dump(out,open(T+'kohdat.pkl','wb'))
print('epaselva',[(o['e'],round(o['d'],1),round(o['d2'],1)) for o in out if o['d2']<4])
