"""muscle ends lie on the outside of a joint capsule, not in it: python kapselista.py capsuleR id,id [allowed mm]"""
import sys;c_,ids=sys.argv[1:3];AL=float(sys.argv[3]) if len(sys.argv)>3 else .45;import siisti_apu as S;from siisti_apu import *;import trimesh
cv,ct=mesh(B[c_]);tm=trimesh.Trimesh(cv,ct,process=True);c=(cv.min(0)+cv.max(0))/2
for i in ids.split(','):
    v=V[i];k=np.where(np.linalg.norm(v-c,axis=1)<np.linalg.norm(cv-c,axis=1).max()+1)[0];d=v[k]-c;l=np.linalg.norm(d,axis=1);u=d/l[:,None]
    loc,r,_=tm.ray.intersects_location(np.repeat(c[None],len(k),0),u,multiple_hits=True);R=np.zeros(len(k));np.maximum.at(R,r,np.linalg.norm(loc-c,axis=1));need=np.where(R>0,np.maximum(R-AL-l,0),0)
    if not (need>0).any(): print(i,'ei');continue
    p=v[k];tr=cKDTree(p);dd,ii=tr.query(v,k=min(40,len(k)),distance_upper_bound=5);f=np.isfinite(dd);ii=np.where(f,ii,0);w=np.where(f,np.exp(-(np.minimum(dd,9)/1.6)**2),0)*(need[ii]+.02);mv=((u*need[:,None])[ii]*w[...,None]).sum(1)/np.maximum(w.sum(1),1e-9)[:,None]*np.where(f,np.exp(-(np.minimum(dd,9)/1.6)**2)*(need[ii]>0),0).max(1)[:,None]
    v=v+mv;V[i]=v;j=L[(B[i]['n'],'L')];save(i,v);save(j,v*MIR-OFF['foot']);print(B[i]['n'],'syvin %.2f'%need.max(),(need>0).sum(),'siirto %.2f'%np.linalg.norm(mv,axis=1).max())
