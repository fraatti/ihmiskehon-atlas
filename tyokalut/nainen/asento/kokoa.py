from taivuta import *;import sys,trimesh,igl,scipy.sparse as sp,scipy.sparse.linalg as sl,time
t0=time.time();A_=float(sys.argv[1]);old=[p for p in asento.W['parts'] if p['en']=='skin'][0];V0,F0=old['V'],old['F'].astype(np.int64)
def loops(f):
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);s=set(map(tuple,e.tolist()));nx={a:b for a,b in s if (b,a) not in s};out=[]
    while nx:
        a=next(iter(nx));L=[a];b=nx.pop(a)
        while b!=a and b in nx:L.append(b);b=nx.pop(b)
        out.append(L)
    return sorted(out,key=len)[::-1]
def cut(v,f,z,up): m=trimesh.intersections.slice_mesh_plane(trimesh.Trimesh(v,f,process=False),[0,0,1 if up else -1],[0,0,z]);m.merge_vertices(digits_vertex=4);f=np.asarray(m.faces);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];return np.asarray(m.vertices),f
S_=np.load('iho_s.npz');v,f,new=S_['v'],S_['f'],S_['new'];t=cKDTree(v);va,fa=cut(V0,F0,1424.,True);vb,fb=cut(v,f,1422.6,False)
la,lb=loops(fa),loops(fb);print('silmukat',[len(x) for x in la[:4]],[len(x) for x in lb[:4]]);a,b=la[0],lb[0]
P=np.r_[va,vb];b=[x+len(va) for x in b][::-1];j=int(np.argmin(((P[b]-P[a[0]])**2).sum(1)));b=b[j:]+b[:j];i=k=0;Tz=[];na,nb=len(a),len(b)
while i<na or k<nb:
    p,q,pn,qn=a[i%na],b[k%nb],a[(i+1)%na],b[(k+1)%nb]
    if k>=nb or (i<na and ((P[pn]-P[q])**2).sum()<=((P[qn]-P[p])**2).sum()):Tz.append([pn,p,q]);i+=1
    else:Tz.append([p,q,qn]);k+=1
F=np.r_[fa,fb+len(va),np.array(Tz)];V=P;d,j=t.query(vb);nw=np.r_[np.zeros(len(va),bool),new[j]&(d<4)]
l=trimesh.graph.connected_component_labels(trimesh.Trimesh(V,F,process=False).edges_unique,node_count=len(V))[F[:,0]];c=np.bincount(l);print('osat',np.sort(c)[-8:]);
u,i=np.unique(F,return_inverse=True);V,F,nw=V[u],i.reshape(-1,3),nw[u];print('auki',[len(x) for x in loops(F)[:5]],'iho',len(V),len(F))
def ring(F,n): e=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0);W=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();return sp.diags(1/np.maximum(1,np.asarray(W.sum(1)).ravel()))@W
def even(w,F,k): # the bones pull the skin over a wider area than one point: weights spread along the surface
    D=ring(F,len(w)).astype(np.float32)
    for _ in range(k):w=.4*w+.6*(D@w)
    return w/w.sum(1,keepdims=True)
fn_=lambda X,F:np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]])
def dimples(X,F,name): # triangles turned over against their neighbours
    n=fn_(X,F);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;vn=np.zeros_like(X)
    for k in range(3):np.add.at(vn,F[:,k],n)
    D=ring(F,len(X));q=D@(D@vn);q/=np.linalg.norm(q,axis=1)[:,None]+1e-12;b=(np.einsum('ij,ikj->ik',n,q[F]).min(1)<-.1);print(name,'kääntyneitä kolmioita',b.sum(),flush=True);return b
dimples(V,F,'alkuasento');w=even(weights(V),F,150);lg=V[:,2]<868;wl=w[lg];G,own=make((A_,A_),V[lg],wl);Q=quats(G);X=bend(V,w,Q)
def fair(X,F,m,it=1):
    n=len(X);e=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0);W=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();L=sp.identity(n)-sp.diags(1/np.maximum(1,np.asarray(W.sum(1)).ravel()))@W;Y=X.copy()
    B=(L.T@L+.004*L).tocsr();i=np.flatnonzero(m);o_=np.flatnonzero(~m);lu=sl.splu(B[i][:,i].tocsc());Y[i]=lu.solve(-(B[i][:,o_]@X[o_]));return Y
dimples(X,F,'taivutettu');Y=fair(X,F,nw);dimples(Y,F,'siloitettu');
for r in range(4): # tiny turned-over spots are relaxed
    b=dimples(Y,F,'kierros');m=np.zeros(len(Y),bool);m[F[b].ravel()]=True;m&=~((V[:,2]>1430));D_=ring(F,len(Y));m=(D_@m.astype(float)>0)|m;m&=V[:,2]<1430;Y=fair(Y,F,m)
print('siirtymä uudella pinnalla mm',np.percentile(np.linalg.norm(Y-X,axis=1)[nw],[50,95,100]).round(1),time.time()-t0)
z0=min(Y[(V[:,0]*s>0)&lg][:,2].min() for s in(-1,1));print('pohjat',[(Y[(V[:,0]*s>0)&lg][:,2].min()-z0).round(1) for s in(-1,1)]);Y[:,2]-=z0
R_=np.load('rasva_s.npz');rv,rf,rn=R_['v'],R_['f'],R_['new'];ry=bend(rv,even(weights(rv),rf,60),Q);ry[:,2]-=z0;rl=ry[:,2]>0;
sd,fi,cp=igl.signed_distance(ry,Y,F.astype(np.int64))[:3];nf=trimesh.Trimesh(Y,F,process=False).face_normals[fi];bad=sd>-1.4;print('rasva ihon läpi',bad.sum(),'pisin',sd.max().round(1));ry[bad]=cp[bad]-nf[bad]*1.5
pickle.dump(dict(G=G,own=own,z0=z0,Q=Q,iho=(Y,F),iho0=V,rasva=(ry,rf),rasva0=rv,new=nw),open('koottu.pkl','wb'));print(time.time()-t0)
b=dimples(X,F,'taivutettu');c=V[F[b]].mean(1);j=np.abs(np.linalg.norm(X[F[:,0]]-X[F[:,1]],axis=1))
print('uudella pinnalla',nw[F[b]].any(1).sum(),'korkeus',np.histogram(c[:,2],bins=np.arange(0,1800,100))[0]);b0=dimples(V,F,'alku');print('jo alussa',(b&b0).sum());sd_=side(V);print('puolirajalla',(np.ptp(sd_[F[b]],axis=1)>0).sum(),'kaikki rajakolmiot',(np.ptp(sd_[F],axis=1)>0).sum())
np.save('pilkut.npy',c)
