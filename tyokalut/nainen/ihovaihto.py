# swaps the coarse outer skin for the finely fitted one; runs on parts.pkl once
import pickle,shutil,os,numpy as np,trimesh
from scipy.spatial import cKDTree
if not os.path.exists('parts0.pkl'): shutil.copy('parts.pkl','parts0.pkl')
parts,info=pickle.load(open('parts0.pkl','rb'));z=np.load('ikamuoto/iho_tarkka.npz');A0=np.load('ikamuoto/ika.npz')
print({p[0]:(info[p[0]][0],len(p[1])) for p in parts if info[p[0]][2] in('skin','sense')},parts[0][3].shape)
v,f=z['v'].astype(float),z['f'];k=[i for i,p in enumerate(parts) if p[0]=='FMA7163'][0];V0,F0,N0=parts[k][1:4]
def nrm(v,f):
    n=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);[np.add.at(n,f[:,j],c) for j in range(3)];return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
e=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1),axis=0);from scipy.sparse import coo_matrix,diags
G=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(v),)*2).tocsr();G=diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))@G
# tissue under the skin must stay under it
T=np.concatenate([p[1][::2] for p in parts if info[p[0]][2] in('muscle','bone','cart')])
for it in range(3):
    n=nrm(v,f);d,j=cKDTree(v).query(T,workers=4);q=np.einsum('ij,ij->i',T-v[j],n[j])+1.2;ok=(q>0)&(d<16)&((v[j,2]<1470)|(q<5))&((v[j,2]>45)|(q<2.5))&~((np.abs(T[:,0])<70)&(T[:,2]>690)&(T[:,2]<900)&(T[:,1]<-60));p=np.zeros(len(v));np.maximum.at(p,j[ok],np.minimum(q[ok],9));print('poking out',ok.sum(),p.max())
    s=p.copy()
    for _ in range(8): s=np.maximum(.5*s+.5*(G@s),p*.9)
    for _ in range(3): s=.4*s+.6*(G@s)
    v=v+n*s[:,None]
# the scalp stays under the hair: hair moves out from the middle of the head, the scalp a little in
hi=[i for i,p in enumerate(parts) if p[0]=='FMA70751'][0];hv=parts[hi][1].astype(float);C=np.array([0,hv[:,1].mean(),1560.]);r=hv-C;hv=hv+r/np.linalg.norm(r,axis=1,keepdims=True)*2.2;parts[hi]=(parts[hi][0],hv.astype(parts[hi][1].dtype),*parts[hi][2:])
dh=cKDTree(hv).query(v)[0];w=np.clip(1-(dh-3)/9,0,1)*(v[:,2]>1530);
for _ in range(4): w=.5*w+.5*(G@w)
v=v-nrm(v,f)*(w*2.6)[:,None]
# keep the atlas skin where the fitted one has no such structure (genitals)
sel=(np.abs(V0[:,0])<42)&(V0[:,2]>690)&(V0[:,2]<815)&(V0[:,1]<-60);n=nrm(v,f);d,j=cKDTree(v).query(V0);out=np.einsum('ij,ij->i',V0-v[j],n[j]);m=sel&(out>-6);keep=m[F0].all(1);u=np.unique(F0[keep]);mp=np.full(len(V0),-1);mp[u]=np.arange(len(u));print('kept',keep.sum(),len(u),V0[u].min(0),V0[u].max(0),out[sel].max())
nv=np.concatenate([v,V0[u]]);nf=np.concatenate([f,mp[F0[keep]]+len(v)]);nn=np.concatenate([n,N0[u]]);parts[k]=(parts[k][0],nv.astype(V0.dtype),nf.astype(F0.dtype),nn.astype(N0.dtype))
B={x:A0[x] for x in A0.files}
for a in('disp','wr','wdir','norw'): B[a+'_FMA7163']=np.concatenate([z[a],A0[a+'_FMA7163'][u]])
np.savez('ikamuoto/ika2.npz',**B);pickle.dump((parts,info),open('parts.pkl','wb'))
