# which named nerves and arteries of Z-Anatomy does each of our joined parts contain?
exec(open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/yht.py').read())
from scipy.spatial import cKDTree; import trimesh
G=pickle.load(open(T+'sovitus.pkl','rb'))['G']; res={}
Z={n:np.c_[o['C']*1000,np.ones(len(o['C']))]@G for n,o in za.items() if 'C' in o and not re.search('vein|venous|vena',n) and n.endswith('.l') and len(o['C'])>1}
for i,p in enumerate(P):
    if p['s']!='nervep' and not re.search('kilpi|palleav|lonkkav|vatsanp|reisi|polv|kainalo|olka|kyynär|värttinä|käden|sääri|pohje|jalka|solis|ulompi kaula|lanne',p['n'].lower()) or p['e']=='R': continue
    t=cKDTree(trimesh.sample.sample_surface(trimesh.Trimesh(*mesh(i),process=False),15000,seed=1)[0]); r=[]
    for n,x in Z.items():
        d=t.query(x)[0]; f=(d<5).mean()
        if f>.6: r.append((n,round(f,2)))
    print(i,p['n'],':',[a for a,b in sorted(r,key=lambda q:-q[1])][:25])

