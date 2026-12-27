# how near does each candidate nerve / artery part come to the muscle?
exec(open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/yht.py').read())
import trimesh; from scipy.spatial import cKDTree
N=[i for i,p in enumerate(P) if p['s'] in('nervep','artery') and p['e']!='R']
S={}
import time
def pis(v,f,n):
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; w=np.linalg.norm(np.cross(b-a,c-a),axis=1); rg=np.random.default_rng(1); k=rg.choice(len(f),n,p=w/w.sum()); u=rg.random((n,2)); u[u.sum(1)>1]=1-u[u.sum(1)>1]; return a[k]+(b-a)[k]*u[:,:1]+(c-a)[k]*u[:,1:]
def sm(i,n):
    return pis(*mesh(i),n)
t={i:cKDTree(sm(i,6000)) for i in N}
out={}
for m,p in enumerate(P):
    if p['s']!='muscle' or p['e']=='R': continue
    x=sm(m,1500); r=sorted((float(t[i].query(x)[0].min()),i) for i in N); out[m]=r[:14]
pickle.dump(out,open(T+'matka.pkl','wb'))
for m,r in out.items():
    print(P[m]['n'],'| H:',', '.join('%s %.0f'%(P[i]['n'],d) for d,i in r if P[i]['s']=='nervep' and d<12)[:230],'| V:',', '.join('%s %.0f'%(P[i]['n'],d) for d,i in r if P[i]['s']=='artery' and d<8)[:230])
