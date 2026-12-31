"""a clean outer surface for muscles whose surface goes through itself: python siloita.py id,id (right side ids)"""
import sys;ids=sys.argv[1].split(',');FINE=len(sys.argv)>2;sys.argv=['x','hand'];from verkot import attrs;import siisti_apu as S;from siisti_apu import *;import scipy.sparse as sp,fast_simplification as fs
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
h=.2 if FINE else .35;TRI={'FMA37390':3214,'FMA45971':3112,'FMA74140':9952}
def links(v,f): # a loose tip of a thin tendon is joined to its muscle again: thin rods (a,b) across the gap
    u,k=np.unique(v.round(2),axis=0,return_inverse=True);k=k.ravel();e=k[f];A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),(len(u),)*2);l=sp.csgraph.connected_components(A,directed=False)[1];b=np.bincount(l);out=[]
    for c in np.where(b<300)[0]:
        p=u[l==c];q=u[b[l]>=300];d,j=cKDTree(q).query(p);a=d.argmin();x,y=p[a],q[j[a]];w=(y-x)/max(d[a],1e-6);out.append((x-w*1.2,y+w*1.2));print('jänteen kärki kiinni, rako %.1f mm'%d[a],x.round(0))
    return out
LK=[]
def solid(v,f): # as in menetelma/muoto/suorista.py: what the folded surface holds
    lo=v.min(0)-3*h+1e-4;Sx=np.ceil((v.max(0)-lo)/h).astype(int)+3;q=(v[f]-lo)/h;D=np.zeros(Sx,np.int16);n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);sg=np.sign(np.einsum('ij,ij->',q[:,0]-q.mean((0,1)),n))
    a=np.ceil(q[:,:,:2].min(1)).astype(int);b=np.floor(q[:,:,:2].max(1)).astype(int);c=np.maximum(b-a+1,0);cnt=c[:,0]*c[:,1];k=np.repeat(np.arange(len(q)),cnt);r=np.arange(cnt.sum())-np.repeat(np.cumsum(cnt)-cnt,cnt);i=a[k,0]+r//np.maximum(c[k,1],1);j=a[k,1]+r%np.maximum(c[k,1],1)
    A,B_,C=q[k,0],q[k,1],q[k,2];den=(B_[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(B_[:,1]-A[:,1]);ok=abs(den)>1e-12;dd=np.where(ok,den,1);u=((i-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(j-A[:,1]))/dd;w=((B_[:,0]-A[:,0])*(j-A[:,1])-(i-A[:,0])*(B_[:,1]-A[:,1]))/dd;ok&=(u>=0)&(w>=0)&(u+w<=1)
    z=A[:,2]+u*(B_[:,2]-A[:,2])+w*(C[:,2]-A[:,2]);z=np.ceil(z[ok]).astype(int);np.add.at(D,(i[ok],j[ok],z),(-np.sign(den[ok])*sg).astype(np.int16));D=np.cumsum(D,2)
    for a_,b_ in LK:
        I=np.stack(np.meshgrid(*[np.arange(n_) for n_ in D.shape],indexing='ij'),-1)*h+lo if D.size<2e6 else None;c=(a_+b_)/2;R=np.linalg.norm(b_-a_)/2+1.5;s0=np.maximum(((c-R-lo)/h).astype(int),0);s1=np.minimum(((c+R-lo)/h).astype(int)+1,D.shape);G_=np.stack(np.meshgrid(*[np.arange(x_,y_) for x_,y_ in zip(s0,s1)],indexing='ij'),-1)*h+lo;w=b_-a_;tt=np.clip((G_-a_)@w/(w@w),0,1);z_=np.linalg.norm(G_-a_-tt[...,None]*w,axis=-1)<.75;D[s0[0]:s1[0],s0[1]:s1[1],s0[2]:s1[2]][z_]=1
    p,g,_,_=marching_cubes(gaussian_filter((D>0).astype(np.float32),.9),.5);return p*h+lo,g.astype(int)
for i in ids:
    v0,f0=V[i],F[i];LK=links(v0,f0);v,t=solid(v0,f0);E=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(v),)*2).tocsr();A=((A+A.T)>0).astype(float);l=sp.csgraph.connected_components(A)[1];big=np.bincount(l);t=t[big[l[t[:,0]]]>150];uq,t=np.unique(t,return_inverse=True);v=v[uq];t=t.reshape(-1,3)
    E=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(v),)*2).tocsr();A=((A+A.T)>0).astype(float);Dg=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
    for r in range(12): v=v+.5*(Dg@v-v);v=v-.53*(Dg@v-v)
    if (v[t[:,0]]*np.cross(v[t[:,1]],v[t[:,2]])).sum()<0: t=t[:,::-1]
    goal=min(TRI.get(i,len(f0)),len(f0))
    for ag in (4,6,7,8,9):
        if len(t)<goal*1.1: break
        v,t=fs.simplify(np.array(v,np.float32,order='C'),np.array(t,np.int32,order='C'),target_reduction=1-goal/len(t),agg=ag)
    v=v.astype(float);t=t.astype(int)
    j=L[(B[i]['n'],'L')];off=OFF['hand' if v[:,2].mean()>500 else 'foot']
    for k,x,y in((i,v,t),(j,v*MIR-off,t[:,::-1])):
        raw,w1=attrs(B[k],x,y);z=Z[k];z.update(V=x.round(3).ravel().tolist(),raw=raw.ravel().tolist(),W=w1.ravel().tolist(),F=y.ravel().tolist());json.dump(z,open('osat/%s.json'%k,'w'));json.dump(z,open('varm/osat4/%s.json'%k,'w'))
    print(B[i]['n'],len(f0),'->',len(t),'tilavuus %.2f -> %.2f'%(vol(v0,f0),vol(v,t)))
