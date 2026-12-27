# uria.py <in> <out>: muscles give way: where a vessel or nerve that does not pierce the muscle lies in its surface layer, the surface gets a shallow groove (at most 3.5 mm, at most a third of the thickness)
import sys,os,shutil;from verkko import *;from saannot import *
d=D(sys.argv[1]);X=d.X.copy();KS=[k for k,p in enumerate(P) if p['s'] in('artery','vein','nervep') and liikkuu(k)];C=[];R=[];K=[]
for k in KS:
    G=graph([k],X,link=0.);C.append(G['C']);R.append(G['R']);K.append(np.full(len(G['C']),k))
C,R,K=np.concatenate(C),np.concatenate(R).clip(.3,6),np.concatenate(K);tot=0;mx=0;ms=0;zsk=None
for m in [k for k,p in enumerate(P) if p['s']=='muscle']:
    v=X[sl(m)];f=tri(m);j=np.flatnonzero(((C>v.min(0)-6)&(C<v.max(0)+6)).all(1))
    if len(j):j=j[~np.isin(K[j],[k for k in np.unique(K[j]) if saa_lapi(k,m)])]
    if not len(j):continue
    z,_,cp=sd(C[j],v,f);need=R[j]+.2-z;q=(need>.2)&(z>-5);j,z,cp,need=j[q],z[q],cp[q],need[q]
    if not len(j):continue
    g=(C[j]-cp)*np.where(z<0,1,-1)[:,None];g/=np.linalg.norm(g,axis=1,keepdims=True).clip(1e-6) # into the muscle
    RM=RMI(trimesh.Trimesh(v,f,process=False));l,ri,_=RM.intersects_location(cp+g*.4,g,multiple_hits=False);th=np.full(len(j),3.);th[ri]=np.linalg.norm(l-cp[ri],axis=1);am=np.minimum(np.minimum(need,3.5),th/3)
    # welded muscle points near the course follow it
    x,wi=np.unique(np.round(v*50),axis=0,return_inverse=True);wi=wi.ravel();x=x/50.;t=cKDTree(cp);a,b=t.query(x,k=min(12,len(j)),distance_upper_bound=12);a=a.reshape(len(x),-1);b=b.reshape(len(x),-1);ok=np.isfinite(a);b=np.where(ok,b,0);rr=R[j][b]+1.;w=np.where(ok,np.exp(-(np.maximum(a-rr,0)/3.)**2),0)
    amt=(w*am[b]).max(1);dr=(w[:,:,None]*am[b][:,:,None]*g[b]).sum(1);n_=np.linalg.norm(dr,axis=1,keepdims=True);co=n_[:,0]/(w*am[b]).sum(1).clip(1e-9);dx=dr/n_.clip(1e-9)*(amt*co)[:,None]
    for k in KS[:0]:pass
    v2=v+dx[wi];N0=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N1=np.cross(v2[f[:,1]]-v2[f[:,0]],v2[f[:,2]]-v2[f[:,0]]);fl=((N0*N1).sum(1)<0)
    for _ in range(4): # no folds: the displacement is lowered where a triangle would turn over
        if not fl.any():break
        bad=np.zeros(len(x),bool);bad[wi[f[fl]].ravel()]=1;dx[bad]*=.4;v2=v+dx[wi];N1=np.cross(v2[f[:,1]]-v2[f[:,0]],v2[f[:,2]]-v2[f[:,0]]);fl=((N0*N1).sum(1)<0)
    X[sl(m)]=v2;tot+=(np.linalg.norm(dx,axis=1)>.1).sum();mx=max(mx,np.linalg.norm(dx,axis=1).max());ms+=1
print('lihaksia',ms,'pisteitä',tot,'enint %.1f mm'%mx);os.makedirs(H+sys.argv[2],exist_ok=True);np.save(H+sys.argv[2]+'/x.npy',X)
for a in('a.v','a.w'):shutil.copy(H+sys.argv[1]+'/'+a,H+sys.argv[2])
