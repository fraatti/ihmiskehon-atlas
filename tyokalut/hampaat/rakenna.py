# 2. builds the closed nested layers of one tooth: enamel, dentine, pulp, cementum (ligament and socket: kuoppa.py)
import sys,json,numpy as np,trimesh,igl
from scipy import ndimage as nd
from skimage.measure import marching_cubes
import manifold3d as mf
from lue import H,T
GAP=.045
# labial crown height, whole length, curvature of the enamel-cement border mesially and distally, mm (Nelson, Wheeler's Dental Anatomy, tables of average measurements)
KR=dict(upper_central_incisor=(10.5,23.5,3.5,2.5),upper_lateral_incisor=(9,22,3,2),upper_canine=(10,27,2.5,1.5),upper_first_premolar=(8.5,22.5,1,0),upper_second_premolar=(8.5,22.5,1,0),upper_first_molar=(7.5,19.5,1,0),upper_second_molar=(7,18,1,0),lower_canine=(11,27,2.5,1),lower_first_premolar=(8.5,22.5,1,0),lower_second_premolar=(8,22.5,1,0),lower_first_molar=(7.5,21.5,1,0))
def pn(M):  # one curved subdivision (PN triangles) of the outer surface, old points stay
    v=np.asarray(M.vertices);f=np.asarray(M.faces);n=np.asarray(M.vertex_normals);e=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1);u,inv=np.unique(e,axis=0,return_inverse=True);inv=inv.ravel();a,b=u.T;d=v[b]-v[a];w1=(d*n[a]).sum(1);w2=(-d*n[b]).sum(1)
    m=(4*v[a]+4*v[b]-w1[:,None]*n[a]-w2[:,None]*n[b])/8;h=(v[a]+v[b])/2;L=np.linalg.norm(d,axis=1)[:,None];q=m-h;l=np.linalg.norm(q,axis=1)[:,None];m=h+q*np.minimum(1,.12*L/np.maximum(l,1e-9))
    k=len(f);i=inv.reshape(3,k)+len(v);x,y,z=f.T;ab,bc,ca=i;return trimesh.Trimesh(np.r_[v,m],np.r_[np.c_[x,ab,ca],np.c_[ab,y,bc],np.c_[ca,bc,z],np.c_[ab,bc,ca]],process=False)
def simp(v,f,n,err=.02):
    import subprocess,os,tempfile
    d=tempfile.mkdtemp(dir=H+'valmis');v=np.ascontiguousarray(v,'<f4');v.tofile(d+'/v');np.ascontiguousarray(f,'<u4').tofile(d+'/i')
    subprocess.run(['node','-e',f"const fs=require('fs');import('{H}../npm/node_modules/meshoptimizer/index.module.js').then(async({{MeshoptSimplifier:M}})=>{{await M.ready;const r=f=>new Uint8Array(fs.readFileSync('{d}/'+f)).buffer;const a=M.simplify(new Uint32Array(r('i')),new Float32Array(r('v')),3,{n}*3,{err},['ErrorAbsolute'])[0];fs.writeFileSync('{d}/o',a)}})"],check=True)
    a=np.fromfile(d+'/o','<u4').reshape(-1,3).astype(int);[os.remove(d+'/'+x) for x in 'vio'];os.rmdir(d);u,i=np.unique(a,return_inverse=True);return trimesh.Trimesh(v[u].astype(float),i.reshape(-1,3),process=False)
def man(t):return mf.Manifold(mf.Mesh64(np.asarray(t.vertices,float),np.asarray(t.faces,np.uint64)))
def tri(m,mn=.15):
    c=[x for x in m.decompose() if x.volume()>mn];r=[x.to_mesh64() for x in c];q=np.cumsum([0]+[len(x.vert_properties) for x in r]);return trimesh.Trimesh(np.vstack([np.asarray(x.vert_properties)[:,:3] for x in r]),np.vstack([np.asarray(x.tri_verts).astype('i8')+a for x,a in zip(r,q)]),process=False)
def sd(Q,t):return igl.signed_distance(np.asfortranarray(Q),np.asfortranarray(np.asarray(t.vertices,float)),np.asfortranarray(np.asarray(t.faces,np.int64)),sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]
def four(th,c):return sum(c[2*k-1]*np.cos(k*th)+c[2*k]*np.sin(k*th) for k in(1,2,3))+c[0]
def build(sd_,ul,k,nO=960,nB=820,nP=430,u=.125):
    nm=f'{sd_}_{ul}_{k}';z=np.load(H+f'valmis/s_{nm}.npz');mk=lambda a:trimesh.Trimesh(z[a+'v'],z[a+'f'],process=False);N,W,Q=mk('N'),mk('W'),mk('Q');up=ul=='upper';mol='molar' in k and 'pre' not in k
    if not mol:nO,nB,nP=760,600,270
    O=simp(*(lambda t:(t.vertices,t.faces))(pn(N)),nO,.06);O=O if O.is_watertight else N
    lo=N.bounds[0]-.5;n=np.ceil((np.ptp(N.bounds,0)+1)/u).astype(int);A=[lo[i]+u*np.arange(n[i]) for i in range(3)];G=np.stack(np.meshgrid(*A,indexing='ij'),-1);X=G.reshape(-1,3);S=n
    fO=np.full(len(X),1.);coarse=sd(G[::3,::3,::3].reshape(-1,3),O).reshape(G[::3,::3,::3].shape[:3]);near=nd.map_coordinates(coarse,np.indices(tuple(S)).reshape(3,-1)/3.,order=1,mode='nearest')<.4
    fO=np.where(near,0,1.);fO[near]=sd(X[near],O);fW=np.full(len(X),1.);fW[near]=sd(X[near],W);fQ=np.full(len(X),1.);fQ[near]=sd(X[near],Q)
    fO,fW,fQ=[q.reshape(S) for q in(fO,fW,fQ)]
    # long axis and enamel-cement border (depth of the measured core under the outer surface)
    s=trimesh.sample.sample_surface(O,20000,seed=1)[0];c=N.center_mass;w,V=np.linalg.eigh(np.cov((s-c).T));zz=V[:,2]
    if abs(zz[2])<.75:zz=np.array([0,0,1.])
    zz=zz*np.sign(zz[2])*(-1 if up else 1)   # toward the crown
    x=np.cross(zz,[0,1,.1]);x/=np.linalg.norm(x);y=np.cross(zz,x)
    cy=lambda p:((p-c)@zz,np.arctan2((p-c)@y,(p-c)@x),np.hypot((p-c)@x,(p-c)@y))
    h,th,r=cy(s);dep=nd.map_coordinates(fW,((s-lo)/u).T,order=1);tip=h.max();L=np.ptp(h);tb=np.linspace(-np.pi,np.pi,25)[:-1];hb=[]
    for t in tb:
        q=np.abs((th-t+np.pi)%(2*np.pi)-np.pi)<.25;hh=np.linspace(tip-L*.62,tip-1.5,60);m=np.array([np.median(dep[q&(abs(h-a)<.3)]) if (q&(abs(h-a)<.3)).sum()>4 else np.nan for a in hh])
        ok=np.isnan(m)|(m>.22);j=len(hh)-1
        while j>0 and ok[j]:j-=1
        hb.append(hh[j])
    hb=np.array(hb);D=np.stack([np.ones(24)]+[f(kk*tb) for kk in(1,2,3) for f in(np.cos,np.sin)],1);wt=np.ones(24)
    for _ in range(8):co=np.linalg.lstsq(np.r_[D*wt[:,None],np.diag([0,.3,.3,.8,.8,2,2])],np.r_[hb*wt,np.zeros(7)],rcond=None)[0];rs=hb-D@co;wt=1/(1+(rs/.4)**2)
    cm=co.copy();mt=ul=='lower' and k in('central_incisor','lateral_incisor','second_molar')
    if not mt:   # border level: labial crown height and its curvature from the published tables, scaled by the length of this tooth
        LH,LT,cM,cD=KR[ul+'_'+k];o=c-np.array([0,-150,0.]);o[2]=0;o-=o@zz*zz;o/=np.linalg.norm(o);me=np.cross(zz,o);me*=np.sign(me@np.array([-c[0],0,0])+.6*me@np.array([0,-1.,0]))
        fi=np.arctan2(np.cos(tb)*(x@me)+np.sin(tb)*(y@me),np.cos(tb)*(x@o)+np.sin(tb)*(y@o));co=np.linalg.lstsq(D,tip-LH*L/LT+(cM+cD)/4*(1-np.cos(2*fi))+(cM-cD)/2*np.sin(fi),rcond=None)[0]
    ho,tho,ro=cy(X);fall=np.clip(ro/1.8,0,1)**2;bord=lambda:(co[0]+(four(tho,co)-co[0])*fall)
    cr=(ho-bord()).reshape(S)   # >0 crown
    ap=h.min();cem=np.interp(np.clip(-cr/(co[0]-ap),0,1),[0,1],[.07,.17])+GAP
    en=GAP+np.interp(cr,[0,.25,1.5,3,4.5],[.03,.11,.30,.45,.45] if 'incisor' in k or k=='canine' else [.03,.11,.35,.6,.8]);fW=nd.gaussian_filter(fW,1.6)
    B=np.where(cr>0,np.maximum(fO+en,fW-np.interp(cr,[0,.8],[.5,0])),fO+cem);B=nd.gaussian_filter(B,.7);
    def mc(F,n_,big_=True):
        v,f,_,_=marching_cubes(F.astype('f4'),0,gradient_direction='ascent');t=trimesh.Trimesh(v*u+lo,f,process=True);t=max(t.split(only_watertight=False),key=lambda q:abs(q.volume));t.volume<0 and t.invert();t=simp(t.vertices,t.faces,n_,.07);return t
    Bm=mc(B,nB);
    def push(t,fld,mn,it=6):   # keeps points of an inner surface at least mn inside
        for _ in range(it):
            i=((t.vertices-lo)/u).T;d=nd.map_coordinates(fld,i,order=1)+mn;b=d>0
            if not b.any():break
            g=np.stack([nd.map_coordinates(gg,i,order=1) for gg in np.gradient(fld,u)],1);t.vertices=t.vertices-np.where(b,d,0)[:,None]*g/np.maximum(np.linalg.norm(g,axis=1),.3)[:,None]
        return t
    Bm=push(Bm,fO,GAP+.05)
    # pulp: measured, kept 0.45 mm inside the core; a canal is carried into every root
    PU=np.maximum(fQ,B+np.interp(cr,[.5,3],[.45,1.25]));ins=PU<0;l,nn=nd.label(ins);pul=l==(np.bincount(l.ravel())[1:].argmax()+1) if nn else ins
    act=[];rz=np.where((fO<-.05).any((0,1)))[0];rng=range(rz[-1],rz[0],-1) if up else range(rz[0],rz[-1]);mid=lo[2]+0
    for iz in rng:
        if (A[2][iz]-(c+zz*co[0])[2])*(1 if up else -1)<2:break
        l,nn=nd.label(fO[:,:,iz]<-.1)
        for j in range(1,nn+1):
            q=l==j
            if q.sum()*u*u<.35:continue
            hit=[a for a in act if (q&a['m']).any()]
            if not hit:e=np.argwhere(q);act.append(dict(m=q,z=iz,n=1,c=e[(-fO[:,:,iz])[q].argmax()]))
            else:
                for a in hit:a['m']=q;a['n']+=1
    from skimage.graph import MCP_Geometric
    cost=np.where(B<-.3,.03+np.exp(B/.35)+np.clip((fQ+.1)*.35,0,.6),1e4);mcp=MCP_Geometric(cost);mcp.find_costs(np.argwhere(pul&~nd.binary_erosion(pul)).tolist());roots=0;ext=[]
    for a in act:
        if a['n']*u<2.5:continue
        roots+=1;iz=a['z']+(-1 if up else 1)*round(.75/u);l,_=nd.label(fO[:,:,iz]<-.1);cx=a['c'];q=l==l[tuple(cx)] if l[tuple(cx)] else l>0;d=np.where(q,B[:,:,iz],9);st=np.unravel_index(d.argmin(),d.shape)
        p_=nd.gaussian_filter1d(np.array(mcp.traceback(tuple(st)+(iz,)))[::-1].astype(float),5,axis=0,mode='nearest');ext.append(round(len(p_)*u,1))
        for i_,q in enumerate(p_):
            R=.21+.05*min(1,i_*u/3);l0=np.maximum(np.floor(q-5).astype(int),0);sl=tuple(slice(a_,a_+11) for a_ in l0);g=np.stack(np.indices(PU[sl].shape),-1)+l0;PU[sl]=np.minimum(PU[sl],np.linalg.norm(g-q,axis=-1)*u-R)
    PU=nd.gaussian_filter(PU,.4);Pm=tri(man(mc(PU,nP)),.02)
    off=lambda t,d:trimesh.Trimesh(t.vertices+t.vertex_normals*d,t.faces,process=False)
    # border sheet: everything on the crown side
    rr=np.r_[0,np.linspace(.4,9,16)];tt=np.linspace(-np.pi,np.pi,73)[:-1]
    def side(d,root):
        P2=[c+zz*(co[0]+d)];[P2.extend(c+x*(a*np.cos(tt))[:,None]+y*(a*np.sin(tt))[:,None]+zz*(co[0]+(four(tt,co)-co[0])*min(1,(a/1.8)**2)+d)[:,None]) for a in rr[1:]];P2=np.array(P2);m=len(tt);F=[[0,1+i,1+(i+1)%m] for i in range(m)]
        for q in range(len(rr)-2):
            a,b=1+q*m,1+(q+1)*m;F+=[t for i in range(m) for t in([a+i,b+i,b+(i+1)%m],[a+i,b+(i+1)%m,a+(i+1)%m])]
        F=np.array(F);nv=len(P2);far=P2+zz*((-40 if root else 40)-(P2-c)@zz)[:,None];ed=[(1+(len(rr)-2)*m+i,1+(len(rr)-2)*m+(i+1)%m) for i in range(m)];t=trimesh.Trimesh(np.r_[P2,far],np.r_[F[:,::-1],F+nv,np.array([t for a,b in ed for t in([a,b,b+nv],[a,b+nv,a+nv])])],process=False);t.fix_normals()
        if t.volume<0:t.invert()
        return man(t)
    MO,MB=man(O),man(Bm);sh=MO-man(off(Bm,GAP));den=MB-man(off(Pm,GAP))
    K=dict(kiille=tri(sh^side(.02,0)),hammasluu=tri(den),ydin=Pm,juurisementti=tri(sh^side(-.02,1)))
    st=[str(q.status()) for q in(MO,MB,man(off(Bm,GAP)),man(off(Pm,GAP)))]
    es=trimesh.sample.sample_surface(O,20000,seed=3)[0];he=cy(es)[0]-(co[0]+(four(cy(es)[1],co)-co[0]));o=es[he>.1];dB=igl.point_mesh_squared_distance(np.asfortranarray(o),np.asfortranarray(Bm.vertices),np.asfortranarray(Bm.faces.astype(np.int64)))[0]**.5
    ed=Bm.triangles_center;hq,tq,_=cy(ed);ar=Bm.area_faces[hq>(co[0]+(four(tq,co)-co[0]))].sum()
    inf=dict(raja_mitattu=round(tip-cm[0],1),tila=[q for q in st if 'NoError' not in q],juuria=roots,kanavat=ext,pituus=round(L,1),kruunu=round(tip-co[0],1),til={a:round(float(b.volume),1) for a,b in K.items()},kolmiot={a:len(b.faces) for a,b in K.items()},kiinni=[bool(b.is_watertight) for b in K.values()],AET=round(float(K['kiille'].volume/ar),2),kiille_min=round(float(dB.min()),3),kiille_p95=round(float(np.quantile(dB,.95)),2),ydin_pros=round(100*Pm.volume/N.volume,1))
    np.savez_compressed(H+f'valmis/k_{nm}.npz',**{a+b:q for a,t in K.items() for b,q in(('_v',np.asarray(t.vertices)),('_f',np.asarray(t.faces)))},Ov=O.vertices,Of=O.faces,c=c,ax=np.array([x,y,zz]),co=co)
    print(nm,json.dumps(inf),flush=True);return inf
if __name__=='__main__':
    for a in sys.argv[1:]:
        s_,ul,k=a.split('-');R=build(s_,ul,k);json.dump(R,open(H+f'valmis/i_{s_}_{ul}_{k}.json','w'))
