"""evens a group of neighbouring muscles together, so that their seams and the common surface become smooth: python yhdessa.py id,id,... [mm]  (right side ids; OHITA=artery,vein,... : families that are not walls)
Each muscle keeps its volume. Thin tendons keep their place."""
import sys,os;ids=sys.argv[1].split(',');S0=float(sys.argv[2]) if len(sys.argv)>2 else 2.5;OH=os.environ.get('OHITA','').split(',');RAJA=float(os.environ.get('OHUT','1.5'))
sys.argv=['x','hand'];from verkot import attrs;import siisti_apu as S;from siisti_apu import *;from kasvu import _vox;import scipy.sparse as sp,fast_simplification as fs
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter as G_,label
h=.35;lo=np.min([V[i].min(0) for i in ids],0)-4;hi=np.max([V[i].max(0) for i in ids],0)+4;n=np.ceil((hi-lo)/h).astype(np.int64);A=[_vox(V[i],F[i],lo,h,n) for i in ids]
U=np.any(A,0);BL=np.zeros_like(U);o1=OFF['hand' if V[ids[0]][:,2].mean()>500 else 'foot'];tw=[L[(B[i]['n'],'L')] for i in ids]
for m in M:
    if m['id'] in ids or m['id'] in tw or m['s'] in OH or m['s'] in('skin','iho','fat') or m['v']==0 or 'iho' in m['n'].lower() and m['s'] not in('muscle','bone'): continue
    x,t=shape(m)
    for x1 in(x,(x+o1)*MIR):
        if (x1.max(0)<lo).any() or (x1.min(0)>hi).any(): continue
        BL|=_vox(x1,t,lo,h,n)
# the skin is a wall too: its points must stay outside
OWN=BL&U;BL&=~U;free=edt(~BL)*h
for k in range(len(ids)):
    for j in range(k): A[k]&=~A[j]
vol0=np.array([a.sum() for a in A]);f=[]
for a in A:
    d=edt(a)*h;w=np.maximum(G_(a.astype(np.float32),2./h),1e-3);th=G_(np.where(a,d,0).astype(np.float32),2./h)/w;keep=np.clip((RAJA-th)/.6,0,1);keep=np.clip(G_(np.where(a,keep,0).astype(np.float32),1./h)/np.maximum(G_(a.astype(np.float32),1./h),1e-3),0,1);x=a.astype(np.float32);f.append(keep*G_(x,.4/h)+(1-keep)*G_(x,S0/h))
f=np.array(f);bias=np.zeros(len(ids));ok=(free>.2)|U;R=np.full(U.shape,-1,np.int8)
box_=ok&(f.max(0)>.03);q=f[:,box_]
for it in range(60):
    g=q+bias[:,None];b=g.argmax(0);inn=np.take_along_axis(g,b[None],0)[0]>.42;v=np.bincount(b[inn],minlength=len(ids));bias+=np.clip((vol0-v)/vol0,-.3,.3)*.12
R[box_]=np.where(inn,b,-1);print('koko',(v/vol0).round(3),'raja',bias.round(2))
for k,i in enumerate(ids):
    s=R==k;l,c=label(s);sz=np.bincount(l.ravel());c0=label(A[k])[1];s&=np.isin(l,[z for z in range(1,c+1) if sz[z]*h**3>12])
    p,t,_,_=marching_cubes(np.pad(G_(s.astype(np.float32),.8),1),.5);v=lo+(p-1+.5)*h;t=t.astype(int)
    E=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);D=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(v),)*2).tocsr();D=((D+D.T)>0).astype(float);D=sp.diags(1/np.asarray(D.sum(1)).ravel())@D
    for r in range(15): v=v+.5*(D@v-v);v=v-.53*(D@v-v)
    if (v[t[:,0]]*np.cross(v[t[:,1]],v[t[:,2]])).sum()<0: t=t[:,::-1]
    goal=len(F[i])
    for ag in(4,6,7,8):
        if len(t)<goal*1.1: break
        v,t=fs.simplify(np.array(v,np.float32,order='C'),np.array(t,np.int32,order='C'),target_reduction=1-goal/len(t),agg=ag)
    v=v.astype(float);t=t.astype(int);j=tw[k]
    print(i,B[i]['n'],'%.2f -> %.2f'%(vol(V[i],F[i]),vol(v,t)),'kappaleita',c0,'->',label(s)[1],flush=True)
    for a_,x,y in((i,v,t),(j,v*MIR-o1,t[:,::-1])):
        raw,w1=attrs(B[a_],x,y);z=Z[a_];z.update(V=x.round(3).ravel().tolist(),raw=raw.ravel().tolist(),W=w1.ravel().tolist(),F=y.ravel().tolist());json.dump(z,open('osat/%s.json'%a_,'w'));json.dump(z,open('varm/osat4/%s.json'%a_,'w'))
