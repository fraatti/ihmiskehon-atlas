"""luuvara.py: keeps the tissue out of the bones. Wherever a point of the field would sink into a bone in one of the hard poses, its share is moved towards that bone, just enough, spread out smoothly. kentta.npz -> kentta2.npz"""
import time;from lib import *;from scipy.ndimage import distance_transform_edt as edt,binary_fill_holes as fill,binary_closing,gaussian_filter,map_coordinates
from multiprocessing.pool import ThreadPool
t0=time.time();lg=lambda *a:print('%.0f s'%(time.time()-t0),*a,flush=True)
o=load(H+'/d0');Z=np.load(H+'/kentta.npz');Z={k:Z[k] for k in Z.files};U,s,I,lo,n,arm,LG=[Z[k] for k in('U','s','I','lo','n','arm','LG')];h=4.;C=(lo+(I+.5)*h).astype(np.float32);LG=list(LG);ZA=float(Z['ZA']);AX=[GI[a] for a in('pelvis','L5','L4','L3','L2','chest','neck','head')];LGI=np.array([GI[g] for g in LG])
B,NM=poses();Bc=B.copy() # hard poses: farthest points in the space of relative joint motion
par=np.array([max(g['p'],0) for g in G]);R=B[:,:,:,:3];rel=np.einsum('pgji,pgjk->pgik',R[:,par],R);keep=[GI[g] for g in('chest','clavL','clavR','scapL','scapR','humL','humR','ulnaL','ulnaR','radL','radR','thighL','thighR','shinL','shinR','footL','footR')];X=rel[:,keep].reshape(len(B),-1);ch=[int(np.linalg.norm(X-X.mean(0),axis=1).argmax())];d=np.linalg.norm(X-X[ch[0]],axis=1)
while len(ch)<36: j=int(d.argmax());ch.append(j);d=np.minimum(d,np.linalg.norm(X-X[j],axis=1))
lg('poses',sorted({NM[i][0] for i in ch}));P=B[ch].astype(np.float64)
inv=np.zeros_like(P);inv[...,:3]=np.swapaxes(P[...,:3],-1,-2);inv[...,3]=-np.einsum('pgij,pgj->pgi',inv[...,:3],P[...,3])
gh=2.5;SD={}
def sdf(ks,close=0):
    V=[]
    for k in ks:
        x=o.X[sl(o,k)];t=tri(o,k);a,b,c=x[t[:,0]],x[t[:,1]],x[t[:,2]];V+=[x]+[a*u+b*v+c*(1-u-v) for u in(0,.2,.4,.6,.8) for v in(0,.2,.4,.6,.8) if u+v<=1.01]
    V=np.concatenate(V);l=V.min(0)-45;m=np.ceil((V.max(0)+45-l)/gh).astype(int);q=np.zeros(m,bool);q[tuple(((V-l)/gh).astype(int).T)]=True
    if close: q=binary_closing(q,iterations=close)
    for a in range(3):
        for i in range(m[a]): j=[slice(None)]*3;j[a]=i;q[tuple(j)]=fill(q[tuple(j)])
    q=fill(q);return l,(edt(~q)-edt(q)).astype(np.float32)*gh+gh*.5*0
own=lambda k:max(((dense(o.W[sl(o,k)]).mean(0)[g],g) for g in range(NG)))
bone={}
for k,p in enumerate(o.P):
    if p['s']=='bone': bone.setdefault(GN[own(k)[1]],[]).append(k)
GR=[g for g in('chest','pelvis','clavL','clavR','scapL','scapR','humL','humR','ulnaL','ulnaR','radL','radR','thighL','thighR','shinL','shinR','patL','patR')]
import re
for g in GR:
    ks=bone[g]
    if g=='chest': ks=ks+[k for k,p in enumerate(o.P) if re.search('intercostal|lobe of|costal cart',p['en'])]
    SD[g]=sdf(ks,4 if g=='chest' else 0)
lg('distance fields')
look=lambda g,x:map_coordinates(SD[g][1],((x-SD[g][0])/gh-.5).T,order=1,mode='nearest')
T=[];
for g in GR:
    q=(C>SD[g][0]).all(1)&(C<SD[g][0]+np.array(SD[g][1].shape)*gh).all(1);i=np.flatnonzero(q);d0=look(g,C[i]);k=(d0>-1)&(d0<32);i=i[k];d0=d0[k];z=C[i,2];ax=abs(C[i,0]);k=np.ones(len(i),bool)
    if g in('chest','pelvis') or g[:4] in('scap','clav'): k&=~((arm[i]>0)&(z<1226))
    if g[:3]=='hum' or g[:4]=='ulna' or g[:3]=='rad': k&=~((arm[i]==0)&(z<1226))&(np.sign(C[i,0])==(1 if g[-1]=='L' else -1))
    if g[:-1] in('thigh','shin','pat'): k&=np.sign(C[i,0])==(1 if g[-1]=='L' else -1)
    T.append((g,i[k],np.minimum(d0[k],1.5)))
def deep(i): # does the shoulder blade lie further out than this point? then nobody sees it, and it may be squeezed
    x=C[i].copy();e=2.;gr=np.stack([look('chest',x+e*np.eye(3,dtype=np.float32)[a])-look('chest',x-e*np.eye(3,dtype=np.float32)[a]) for a in range(3)],1);gr/=np.linalg.norm(gr,axis=1,keepdims=True)+1e-6;r=np.zeros(len(i),bool)
    for t in range(2,44,3):
        for q in('scapL','scapR'): r|=look(q,x+gr*t)<0
    return r
T=[(g,i[k],d[k]) for g,i,d in T for k in [~deep(i) if g=='chest' or g[:4]=='scap' else np.ones(len(i),bool)]]
ALL={}
for g in GR:
    q=(C>SD[g][0]).all(1)&(C<SD[g][0]+np.array(SD[g][1].shape)*gh).all(1);d=np.full(len(C),99.,np.float32);d[q]=look(g,C[q]);ALL[g]=d
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
KEEP={g:sst(2.,13.,np.min([ALL[k] for k in GR if k!=g],0)) for g in GR} # what is attached to another bone stays attached
lowb=np.min([ALL['scapL'],ALL['scapR']],0);KEEP['chest']=np.where(C[:,2]<1262,np.minimum(sst(0.,6.,lowb),sst(2.,13.,np.min([ALL[k] for k in GR if k!='chest' and k[:4]!='scap'],0))),KEEP['chest'])
m_=np.zeros(tuple(n),np.float32);m_[tuple(I.T.astype(int))]=1;v_=np.zeros_like(m_);v_[tuple(I.T.astype(int))]=KEEP['chest'];KEEP['chest']=(gaussian_filter(v_,1.)/np.maximum(gaussian_filter(m_,1.),1e-3))[tuple(I.T.astype(int))]
lg('pairs',sum(len(t[1]) for t in T))
def weights(i):
    W=np.zeros((len(i),NG));W[:,LGI]=np.clip(U[i,:-1],0,1);a=np.clip(U[i,-1],0,1);q=np.clip(s[i],0,7);j=np.minimum(q.astype(int),6);t=q-j;r=np.arange(len(i));x=np.array(AX);W[r,x[j]]+=a*(1-t);W[r,x[j+1]]+=a*t;v=-np.sort(-W,1)[:,4:5];W=np.maximum(W-v,0);return W/W.sum(1,keepdims=True)
U=U.astype(np.float64);s=s.astype(np.float64)
ids=np.full(tuple(n),-1,np.int64);ids[tuple(I.T.astype(int))]=np.arange(len(I));mask=ids>=0
def spread(a): # smooth envelope inside the body, never much below what is needed
    # arm and trunk side are spread on their own
    out=np.zeros(len(a))
    for side in(arm==0,arm>0):
        m=np.zeros(tuple(n),np.float32);m[tuple(I[side].T.astype(int))]=1;v=np.zeros_like(m);v[tuple(I[side].T.astype(int))]=a[side];r=v
        for sg in(4.5,3,1.8): g=gaussian_filter(r,sg,truncate=3)/np.maximum(gaussian_filter(m,sg,truncate=3),1e-3);r=np.maximum(np.minimum(g*1.6,1),r*.0+g)*m;r=np.maximum(r,v*(1 if sg>2 else .85))
        out[side]=(gaussian_filter(r,1.,truncate=3)/np.maximum(gaussian_filter(m,1.,truncate=3),1e-3))[tuple(I[side].T.astype(int))]
    return out
for it in range(5):
    A={};tot=0;mx=0;cnt=0
    def job(t):
        g,i,d0=t;W=weights(i);gi=GI[g];x=C[i].astype(np.float64);al=np.zeros(len(i));wd=np.zeros(len(i))
        for p in range(len(P)):
            M_=(W@P[p].reshape(NG,12)).reshape(-1,3,4);y=np.einsum('nij,nj->ni',M_[:,:,:3],x)+M_[:,:,3];l=y@inv[p,gi,:,:3].T+inv[p,gi,:,3];dl=np.linalg.norm(l-x,axis=1);c=dl>.7;dd=np.zeros(len(i))
            if c.any(): dd[c]=d0[c]-look(g,l[c])
            dd=np.maximum(dd,0);wd=np.maximum(wd,dd);al=np.maximum(al,np.clip(dd/np.maximum(dl,1),0,1)*(dd>.4))
        return g,i,al,wd
    with ThreadPool(4) as po: res=po.map(job,T)
    lg('round',it,{g:(int((w>2).sum()),round(float(w.max()),1)) for g,i,a,w in res if (w>2).any()})
    if it==4: break
    for g,i,al,wd in res:
        if al.max()<.02: continue
        a=np.zeros(len(U));a[i]=al;a=spread(a)*[.9,.7,.6,.5,.4][it];a*=KEEP[g];a[a<.01]=0;q=np.flatnonzero(a);b=a[q]
        ax0=U[q,-1].copy();U[q]*=(1-b)[:,None]
        if g in('chest','pelvis'): tg=5. if g=='chest' else 0.;s[q]=(ax0*(1-b)*s[q]+b*tg)/np.maximum(ax0*(1-b)+b,1e-9);U[q,-1]+=b
        else: U[q,LG.index(g)]+=b
Z['U']=U.astype(np.float32);Z['s']=s.astype(np.float32);np.savez(H+'/kentta2.npz',**Z,poses=np.array(ch),**{f'sd_{g}_{a}':v for g in('chest','scapL','scapR') for a,v in zip('lv',SD[g])},gh=gh);lg('done')
