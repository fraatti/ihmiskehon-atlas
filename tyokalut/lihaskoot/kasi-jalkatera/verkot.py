"""The label field becomes meshes for both sides, with the bone shares, shading and fibre directions of the old muscle: python verkot.py hand|foot -> osat/<id>.json"""
import sys;from kasvu import *
from kasvu import _vox
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
import scipy.sparse as sp,fast_simplification as fs,os
from concurrent.futures import ProcessPoolExecutor as PP
z=np.load('jako_%s.npz'%reg);lab=z['lab'];U=units();OLD=np.unpackbits(z['old'],count=len(U)*lab.size).reshape((len(U),)+lab.shape).astype(bool) if PRI else None;U=[u[:5]+(OLD[i],) for i,u in enumerate(U)] if PRI else U;wl=np.load('seinat_%s.npz'%reg);dw=wl['dw'].astype(np.float32);LO=json.load(open(W+'/lo.json'));RAW=np.fromfile(W+'/raw',np.uint8).reshape(-1,16);WG=np.fromfile(W+'/w',np.uint8).reshape(-1,8);SG=1.1 if PRI else .62
def seedfield(m,ex):
    v,t=mesh(m);q=v[t];a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);n=int(a.sum()/2/.12**2);r=np.random.default_rng(0);i=r.choice(len(q),n,p=a/a.sum());b=r.random((n,2));b[b.sum(1)>1]=1-b[b.sum(1)>1];p=q[i,0]+b[:,:1]*(q[i,1]-q[i,0])+b[:,1:]*(q[i,2]-q[i,0])
    ins=G.vox(m);near=binary_dilation(ins|surf(m),iterations=3)[ex];g=np.where(near);x=G.o+(np.stack(g,1)+[e.start for e in ex]+.5)*H;d=cKDTree(p).query(x,workers=1)[0];f=np.full(near.shape,-9.,np.float32);f[g]=np.where(ins[ex][g],d,-d);return f
def build(n):
    ids=[i for i,u in enumerate(U) if u[0]==n];m=next(m for m in M if m['n']==n and m['e']=='R');me=np.isin(lab,ids);k=np.where(me|binary_dilation(U[ids[0]][5] if len(ids)==1 else np.any([U[i][5] for i in ids],0),iterations=2));ex=tuple(slice(max(0,a.min()-7),a.max()+8) for a in k)
    L=lab[ex];gi=gaussian_filter(me[ex].astype(np.float32),SG/H);best=gaussian_filter(((L<0)&(dw[ex]>.05)).astype(np.float32),SG/H)
    for j in np.unique(L):
        if j>=0 and j not in ids: best=np.maximum(best,gaussian_filter((L==j).astype(np.float32),SG/H))
    f=(gi-best)*SG*np.sqrt(2*np.pi)/2-.08;f=np.where(gi+best<.02,-3.,f);f=np.minimum(f,gaussian_filter(np.minimum(dw[ex],3),.4/H)-.25)
    sf=seedfield(m,ex);sf=np.where(edt(~np.any([U[i][5][ex] for i in ids],0))*H<1.,sf,-9.) if PRI else sf;own=np.where((L>=0)&~me[ex],-9.,sf);f=np.maximum(f,own);hd=gaussian_filter(edt(dw[ex]<=0)*H,.6);f=np.where(hd>.35,np.minimum(f,np.where(sf>-.2,1.4,.7)-hd if PRI and n!='Isovarpaan loitontaja' else .7-hd),f) # the old muscle went into bones and tendons: only as far as it takes to touch
    if os.environ.get('UURRE') and os.path.exists('uurre_%s.npz'%reg): # a narrow groove where a vessel found no way to the border
        z_=np.load('uurre_%s.npz'%reg);lo_=G.o+np.array([e.start for e in ex])*H
        for p0,p1 in zip(z_['a'],z_['b']):
            i0=np.maximum(np.floor((np.minimum(p0,p1)-2.6-lo_)/H).astype(int),0);i1=np.minimum(np.ceil((np.maximum(p0,p1)+2.6-lo_)/H).astype(int),f.shape)
            if (i1<=i0).any(): continue
            g_=np.stack(np.meshgrid(*[np.arange(a,b_) for a,b_ in zip(i0,i1)],indexing='ij'),-1);x_=lo_+(g_+.5)*H-p0;dd=p1-p0;tt_=np.clip((x_@dd)/max(dd@dd,1e-6),0,1);r_=np.linalg.norm(x_-tt_[...,None]*dd,axis=-1)-1.;sl=tuple(slice(a,b_) for a,b_ in zip(i0,i1));f[sl]=np.minimum(f[sl],r_)
    if PRI: f=gaussian_filter(np.clip(f,-1.5,3),.42/H) # no comb of voxels at thin rims
    f=np.pad(f,1,constant_values=-3.);v,t,_,_=marching_cubes(np.clip(f,-3,3),0.);v=G.o+(v-1+[e.start for e in ex]+.5)*H
    # pieces: drop crumbs that the old muscle did not have
    e=sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(len(v),)*2);nc,l=sp.csgraph.connected_components(e);vv=np.array([abs(vol(v,t[l[t[:,0]]==c])) for c in range(nc)]);od=cKDTree(mesh(m)[0]);ok=[c for c in range(nc) if vv[c]>.05 or (vv[c]>.004 and np.median(od.query(v[l==c])[0])<.8)];t=t[np.isin(l[t[:,0]],ok)];uq,t=np.unique(t,return_inverse=True);v=v[uq];t=t.reshape(-1,3)
    # even out the steps of the grid without shrinking (Taubin)
    E=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(v),)*2).tocsr();A=((A+A.T)>0).astype(float);D=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    for r in range(30 if PRI else 14): v=v+.5*(D@v-v);v=v-.53*(D@v-v)
    if (v[t[:,0]]*np.cross(v[t[:,1]],v[t[:,2]])).sum()<0: t=t[:,::-1]
    q=v[t];area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1).sum()/2;old=m['f'];goal=int(min(max(old*1.15,area/2.3),7000));v,t=fs.simplify(np.array(v,np.float32,order="C"),np.array(t,np.int32,order="C"),target_reduction=max(0,1-goal/len(t)),agg=4);return n,v.astype(float),t.astype(int),area,nc-len(ok)
def smp(v,t,st=.35):
    q=v[t];a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);n=int(a.sum()/2/st**2)+50;r=np.random.default_rng(0);i=r.choice(len(q),n,p=a/a.sum());b=r.random((n,2));b[b.sum(1)>1]=1-b[b.sum(1)>1];return q[i,0]+b[:,:1]*(q[i,1]-q[i,0])+b[:,1:]*(q[i,2]-q[i,0])
def pull(a):
    """where the old muscle lay on a bone and the new one ends a little before it, the nearest end is drawn out to the same place"""
    n,v,t,area,cr=a;v=v.copy();o=smp(*mesh(next(m for m in M if m['n']==n and m['e']=='R')));k=0
    for tb in BT:
        p=o[tb.query(o)[0]<.8]
        if len(p)<12: continue
        tr=cKDTree(p);l=sp.csgraph.connected_components(tr.sparse_distance_matrix(tr,1.2))[1]
        for c in range(l.max()+1):
            q=p[l==c]
            if len(q)<12: continue
            for it in range(3):
                w=smp(v,t);qt=cKDTree(q);near=w[qt.query(w)[0]<2.]
                if len(near) and tb.query(near)[0].min()<.35: break
                d,j=qt.query(v);i=d.argmin();g=q[j[i]]-v[i]
                if d[i]>7: break
                g=g*(1-.1/max(d[i],.1));R=max(2.2,1.3*np.linalg.norm(g),np.sqrt(len(q)*.1225)*.6);v+=np.exp(-(((v-v[i])**2).sum(1)/R**2))[:,None]*g;k+=1
    if k: print('vedetty luuhun',n,k)
    return n,v,t,area,cr
def attrs(m,v,t):
    o,_=mesh(m);a=slice(m['v0'],m['v0']+m['v']);R=RAW[a];w=WG[a];d,i=cKDTree(o).query(v,k=10);q=1/(d+.6)**2;q/=q.sum(1)[:,None];nb=int(w[:,:4].max())+1
    D=np.zeros((len(o),nb));[np.add.at(D,(np.arange(len(o)),w[:,c]),w[:,4+c]/255) for c in range(4)];S=np.einsum('ij,ijk->ik',q,D[i]);k=np.argsort(-S,1,kind='stable')[:,:4];S=np.take_along_axis(S,k,1);S[S<.01]=0;S=S/S.sum(1)[:,None]*255;f=np.floor(S).astype(int);rest=255-f.sum(1);od=np.argsort(-(S-f),1,kind='stable')
    if k.shape[1]<4: pad=4-k.shape[1];k=np.pad(k,((0,0),(0,pad)));f=np.pad(f,((0,0),(0,pad)));od=np.pad(od,((0,0),(0,pad)))
    for c in range(4): f[np.arange(len(f)),od[:,c]]+=(rest>c)
    w1=np.c_[np.where(f>0,k,0),f].astype(np.uint8)
    n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);N=np.zeros_like(v);[np.add.at(N,t[:,c],n) for c in range(3)];N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
    raw=np.zeros((len(v),16),np.uint8);u=np.round((v-LO['lo'])/LO['sc']*65535).clip(0,65535).astype('<u2');raw[:,:6]=u.view(np.uint8).reshape(-1,6)
    ao=R[:,6:8].copy().view('<u2').ravel().astype(float);raw[:,6:8]=np.round((q*ao[i]).sum(1)).astype('<u2')[:,None].view(np.uint8);raw[:,8:11]=np.round(N*127).astype(np.int8).view(np.uint8)
    td=(q*R[:,11][i]).sum(1)*np.clip(1.6-d[:,0]/2,.15,1);raw[:,11]=td.round().astype(np.uint8)
    fb=R[:,12:15].copy().view(np.int8).astype(float)[i];s=np.sign((fb*fb[:,:1]).sum(2));s[s==0]=1;fd=(q[...,None]*s[...,None]*fb).sum(1);fd/=np.maximum(np.linalg.norm(fd,axis=1),1e-9)[:,None];raw[:,12:15]=np.round(fd*127).astype(np.int8).view(np.uint8);return raw,w1
if __name__=='__main__':
    os.makedirs('osat',exist_ok=True);T0=time.time();sym=[]
    for a in [m for m in M if m['s']=='bone' and m['e']=='R' and (box(m)[0][2]>690 and box(m)[0][0]<-212 if reg=='hand' else box(m)[1][2]<75)]:
        b=next(q for q in M if q['n']==a['n'] and q['e']=='L');x=mesh(a)[0]*[-1,1,1];sym.append(np.quantile(cKDTree(mesh(b)[0]).query(x)[0],.5));
    cx=mesh(next(m for m in M if m['n']==('3. kämmenluu' if reg=='hand' else '3. jalkapöydänluu') and m['e']=='R'))[0].mean(0),mesh(next(m for m in M if m['n']==('3. kämmenluu' if reg=='hand' else '3. jalkapöydänluu') and m['e']=='L'))[0].mean(0);off=cx[0]*[-1,1,1]-cx[1];print('peilikuvan ero mm',np.round(max(sym),2),off.round(2))
    with PP(4) as p: B=list(p.map(build,SET))
    BT=[cKDTree(smp(*mesh(m))) for m in inside(G) if m['s'] in('bone','cart') and m['e']=='R']
    with PP(4) as p: B=list(p.map(pull,B))
    for n,v,t,area,cr in B:
        r=[]
        for e in 'RL':
            m=next(m for m in M if m['n']==n and m['e']==e);x,y=(v,t) if e=='R' else (v*[-1,1,1]-off,t[:,::-1]);raw,w1=attrs(m,x,y);json.dump(dict(id=m['id'],V=x.round(3).ravel().tolist(),raw=raw.ravel().tolist(),W=w1.ravel().tolist(),F=y.ravel().tolist(),virhe=[.1,.45],t={},c=[]),open('osat/%s.json'%m['id'],'w'));r.append(vol(x,y))
        g=SET[n][0];g=sum(g) if isinstance(g,tuple) else g;print('%-44s ennen %.2f nyt %.2f tavoite %.2f  pisteitä %d -> %d'%(n,vol(*mesh(next(m for m in M if m['n']==n and m['e']=='R'))),r[0],g,next(m for m in M if m['n']==n)['v'],len(v)))
    print('%.0f s'%(time.time()-T0))
