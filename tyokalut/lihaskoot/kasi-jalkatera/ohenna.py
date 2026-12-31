"""the two heel ends of quadratus plantae thin out against the bone instead of ending in a square cut. python ohenna.py [length mm]"""
import siisti_apu as S;from siisti_apu import *;from kohdille import smp
i='FMA37465';j=L[(B[i]['n'],'L')];off=OFF['foot'];v=V[i].copy();t=F[i];v0=vol(v,t)
seat=[m for m in M if m['e']=='R' and m['s'] in('bone','lig') and re.search('Kantaluu|kanta|Pitkä jalkapohjaside|Lyhyt jalkapohjaside',m['n'])];print([m['n'] for m in seat])
s=np.concatenate([smp(*mesh(m),.4) for m in seat]);tr=cKDTree(s);LEN=9.
k=v[:,1]>v[:,1].max()-22;import scipy.sparse as sp # the prongs: pieces of the hind part
u,kk=np.unique(v.round(2),axis=0,return_inverse=True);kk=kk.ravel();h=u[:,1]>v[:,1].max()-16;e=kk[t];E=np.concatenate([e[:,[0,1]],e[:,[1,2]]]);E=E[h[E].all(1)];l=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(u),)*2),directed=False)[1]
for c in np.unique(l[h]):
    q=h&(l==c)
    if q.sum()<30: continue
    p=u[q];top=p[:,1].max();s_=np.clip((top-p[:,1])/LEN,0,1);f=s_*s_*(3-2*s_);d,a=tr.query(p);near=s[a];w=(1-f)
    print('haara',q.sum(),'y',p[:,1].min().round(1),top.round(1),'x',p[:,0].mean().round(1),'paksuus luusta päässä %.1f'%np.quantile(d[s_<.3],.9))
    keep=.12+.88*f;new=near+(p-near)*np.where(d>.4,np.maximum(keep,.4/np.maximum(d,1e-6)),1)[:,None]
    end=s_<.35;cx=p[end].mean(0);r=.45+.55*np.sqrt(np.clip(s_/.6,0,1));ax=np.array([1.,0,0]);new[:,0]=cx[0]+(new[:,0]-cx[0])*np.where(s_<.6,r,1);d2,a2=tr.query(new);u[q]=new
v=u[kk];print('tilavuus %.2f -> %.2f'%(v0,vol(v,t)),'liike %.1f'%np.linalg.norm(v-V[i],axis=1).max());save(i,v);save(j,v*MIR-off)
