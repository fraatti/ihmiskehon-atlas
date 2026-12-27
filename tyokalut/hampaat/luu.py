# 3. jaw bones: healthy crest 1.8 mm from the enamel-cement border, a thin outer plate where the root was bare, sockets one ligament width wider than the root; and the ligament of each tooth
import sys;from rakenna import *;from lue import *
CR=1.8;U=.3
# facial plate mm (Rojo-Sanchis 2021 upper front and premolars), palatal/lingual and between teeth 1.3
FA=dict(central_incisor=.9,lateral_incisor=.9,canine=.9,first_premolar=1.2,second_premolar=1.6,first_molar=1.5,second_molar=1.6)
def wid(hv,cb,ap): # ligament width: rim .20, middle .14, tip .19 (Coolidge 1937)
    return np.interp(np.clip((cb-hv)/(cb-ap),0,1),[0,.5,1],[.20,.14,.19])
def load(ul):
    R=[]
    for sd_ in('right','left'):
        for k in T:
            z=np.load(H+f'valmis/k_{sd_}_{ul}_{k}.npz');O=trimesh.Trimesh(z['Ov'],z['Of'],process=False);R.append(dict(nm=f'{sd_}_{ul}_{k}',k=k,O=O,c=z['c'],ax=z['ax'],co=z['co']))
    return R
def crown(t,Q): # height over the enamel-cement border, + toward the crown
    q=Q-t['c'];x,y,zz=t['ax'];r=np.hypot(q@x,q@y);th=np.arctan2(q@y,q@x);return q@zz-(t['co'][0]+(four(th,t['co'])-t['co'][0])*np.clip(r/1.8,0,1)**2)
def jaw(ul):
    TT=load(ul);J=[tm(i) for i in((156,157) if ul=='upper' else(146,))]
    if ul=='lower':
        import subprocess;J=[trimesh.Trimesh(*vanha())]
    a=np.vstack([t['O'].vertices for t in TT]);lo=a.min(0)-5;n=np.ceil((a.max(0)+5-lo)/U).astype(int);A=[lo[i]+U*np.arange(n[i]) for i in range(3)]
    add=np.full(n,9.);dm=np.full(n,9.);wn=np.zeros(n);wd=np.zeros(n)
    for t in TT:
        v=t['O'].vertices;i0=np.maximum(((v.min(0)-4.5-lo)/U).astype(int),0);i1=np.minimum(((v.max(0)+4.5-lo)/U).astype(int),n);sl=tuple(slice(p_,q_) for p_,q_ in zip(i0,i1))
        G=np.stack(np.meshgrid(*[A[i][sl[i]] for i in range(3)],indexing='ij'),-1);X=G.reshape(-1,3);d=sd(X,t['O']).reshape(G.shape[:3]);h=crown(t,X).reshape(d.shape)+CR
        o=t['c']-np.array([0,-150,0.]);o[2]=0;o/=np.linalg.norm(o);e=(X-t['c']);e=(e@o/np.maximum(np.hypot(e[:,0],e[:,1]),.5)).reshape(d.shape)
        th=np.interp(e,[-1,.2,.7,1],[1.3,1.2,FA[t['k']],FA[t['k']]]);th=th*np.interp(-h,[0,1.5],[.55,1])
        add[sl]=np.minimum(add[sl],d-th);dm[sl]=np.minimum(dm[sl],d);w=1/(np.maximum(d,0)+.15)**3;wn[sl]+=w*np.clip(h,-6,6);wd[sl]+=w
    cr0=cr=np.where(wd>0,wn/np.maximum(wd,1e-9),9);cr=nd.gaussian_filter(cr,1.2)
    m=add<0;r=1.6;cl=nd.distance_transform_edt(np.pad(~m,8))[8:-8,8:-8,8:-8]*U>r   # closing: fills the gaps between neighbours
    cl=~(nd.distance_transform_edt(np.pad(~cl,8,constant_values=0))[8:-8,8:-8,8:-8]*U>r) if 0 else nd.distance_transform_edt(~cl)*U>r
    f=np.where(cl,np.minimum(add,-.15),add);f=nd.gaussian_filter(f,.9);f=np.maximum(f,cr)
    gi=1187 if ul=='upper' else 1188;gum=tm(gi);G=np.stack(np.meshgrid(*A,indexing='ij'),-1).reshape(-1,3);k=(f.ravel()<.6)&(dm.ravel()<4);sg=np.full(len(G),-9.);sg[k]=sd(G[k],gum)
    gz=gum.bounds[:,2];inz=(G[:,2]>gz[0]+1.5)&(G[:,2]<gz[1]-1.5);sg=np.where(inz,sg+.4,-9).reshape(f.shape);f=np.maximum(f,sg)   # .4 mm of gum stays over the bone
    f=nd.gaussian_filter(f,.8)
    def mc(F,tg,err,mn):
        F=np.pad(F,2,constant_values=5.);v,q,_,_=marching_cubes(F.astype('f4'),0,gradient_direction='ascent');t=trimesh.Trimesh((v-2)*U+lo,q,process=True);t.volume<0 and t.invert();t=simp(t.vertices,t.faces,tg,err);return man(t)
    # the plate melts into the old bone: closing of bone + plate near the plate, then smoothing
    fJ=np.full(len(G),9.);k=(f.ravel()<4.2);Ju=J if len(J)>1 else J
    for t in Ju:fJ[k]=np.minimum(fJ[k],sd(G[k],t))
    fJ=fJ.reshape(f.shape);un=np.minimum(fJ,f);r=2.6;m=un<0;ou=nd.distance_transform_edt(~m)*U;cl=nd.distance_transform_edt(ou<r)*U-r;cf=np.where(m,un,np.where(cl>0,-np.minimum(cl,.6),np.minimum(ou,.6)))
    cf=nd.gaussian_filter(cf,1.5);cf=np.maximum(cf,(f-3.)*.5);cf=np.maximum(cf,cr);cf=np.maximum(cf,sg);zz_=A[2][None,None,:];lim=np.interp(zz_,[gz[0]-3,gz[0]+1.5,gz[0]+6],[.6,.1,3]) if ul=='lower' else np.interp(zz_,[gz[1]-6,gz[1]-1.5,gz[1]+3],[3,.1,.6])   # where no gum covers, at most .5 mm of new bone
    cf=np.maximum(cf,fJ-lim);f=nd.gaussian_filter(cf,1.)+.13
    if ul=='lower':   # the mental foramina stay open
        XG=G.reshape(f.shape+(3,))
        for q in MF:f=np.maximum(f,3.2-np.linalg.norm((XG-q)*[1,.8,1],axis=-1))
    Ad=mc(f,9000,.07,0);rem=np.maximum(-(cr-.8*np.maximum(dm-1.,0)),dm-4.5);
    Re=mc(nd.gaussian_filter(rem,.8),6000,.08,0);print(ul,'levy',Ad.status(),round(Ad.volume()),'poisto',Re.status(),round(Re.volume()),flush=True)
    soc=[]
    for t in TT:
        O=t['O'];v=O.vertices;h=crown(t,v);hv=h;ap=h.min();w=np.where(h<0,wid(h,-CR,ap),.2);S=trimesh.Trimesh(v+O.vertex_normals*(w+.0)[:,None],O.faces,process=False);Si=trimesh.Trimesh(v+O.vertex_normals*GAP,O.faces,process=False)
        ms=man(S);soc.append(man(trimesh.Trimesh(v+O.vertex_normals*(w+GAP)[:,None],O.faces,process=False)));t['pdl']=tri(((ms-man(Si))^man(side(t,-CR+.25))).simplify(.012),.05)
    So=soc[0]
    for s in soc[1:]:So=So+s
    out=[]
    for j,(i,t) in enumerate(zip((156,157) if ul=='upper' else (146,),J)):
        t.volume<0 and t.invert();M=man(t);V0=M.volume();a=Ad
        if ul=='upper': # each half gets its own side
            b=trimesh.creation.box((80,200,200));b.apply_translation([(-40-.02) if i==156 else 40.02,-150,1480]);xm=-1.;b.apply_translation([xm,0,0]);a=Ad^man(b)
        K=((M-Re)+a)-So;K=tri(K.simplify(.05),8.);print(' ',i,M.status(),'til',round(V0),'->',round(K.volume),len(t.faces),'->',len(K.faces),K.is_watertight,flush=True);np.savez(H+f'valmis/leuka_{i}.npz',v=K.vertices,f=K.faces,v0=t.vertices,f0=t.faces)
    # bone cover of the roots
    from scipy.spatial import cKDTree
    B=trimesh.util.concatenate([trimesh.Trimesh(np.load(H+f'valmis/leuka_{i}.npz')['v'],np.load(H+f'valmis/leuka_{i}.npz')['f'],process=False) for i in((156,157) if ul=='upper' else(146,))]);kt=cKDTree(trimesh.sample.sample_surface(B,900000,seed=1)[0]);kj=cKDTree(trimesh.sample.sample_surface(trimesh.util.concatenate(J if ul=='upper' else [tm(146)]),900000,seed=1)[0])
    for t in TT:
        s=trimesh.sample.sample_surface(t['O'],6000,seed=2)[0];h=crown(t,s);q=h<-CR-.3;print(' ',t['nm'],'juuresta luun peitossa % ennen',round(100*(kj.query(s[q])[0]<.6).mean()),'nyt',round(100*(kt.query(s[q])[0]<.6).mean()),'PDL mm3',round(t['pdl'].volume,1),t['pdl'].is_watertight,len(t['pdl'].faces));np.savez(H+f"valmis/p_{t['nm']}.npz",v=t['pdl'].vertices,f=t['pdl'].faces)
MF=np.array([[20.5,-163,1449.8],[-22.3,-163.5,1449.8]])
def side(t,d):
    c=t['c'];x,y,zz=t['ax'];co=t['co'];rr=np.r_[0,np.linspace(.4,10,16)];tt=np.linspace(-np.pi,np.pi,73)[:-1];m=len(tt)
    P2=[c+zz*(co[0]+d)];[P2.extend(c+x*(a*np.cos(tt))[:,None]+y*(a*np.sin(tt))[:,None]+zz*(co[0]+(four(tt,co)-co[0])*min(1,(a/1.8)**2)+d)[:,None]) for a in rr[1:]];P2=np.array(P2);F=[[0,1+i,1+(i+1)%m] for i in range(m)]
    for q in range(len(rr)-2):
        a,b=1+q*m,1+(q+1)*m;F+=[z for i in range(m) for z in([a+i,b+i,b+(i+1)%m],[a+i,b+(i+1)%m,a+(i+1)%m])]
    F=np.array(F);nv=len(P2);far=P2+zz*(-40-(P2-c)@zz)[:,None];l=1+(len(rr)-2)*m;ed=[(l+i,l+(i+1)%m) for i in range(m)];s=trimesh.Trimesh(np.r_[P2,far],np.r_[F[:,::-1],F+nv,np.array([z for a,b in ed for z in([a,b,b+nv],[a,b+nv,a+nv])])],process=False);s.fix_normals();s.volume<0 and s.invert();return s
def vanha(): # the lower jaw as it was before the old sockets were cut
    raw=np.fromfile(S+'hammas/raw.bin','u1');q=json.load(open(S+'hammas/kohdat.json'));o=q['146'];V=raw[o['v']:o['f']].reshape(-1,16)[:,:6].copy().view('<u2').reshape(-1,3)/65535*M['sc']+np.array(M['lo']);F=raw[o['f']:q['156']['v']].copy().view('<u4').reshape(-1,3).astype(int);t=trimesh.Trimesh(V,F,process=False);t.merge_vertices(merge_tex=True,merge_norm=True);return t.vertices,t.faces
if __name__=='__main__':
    for u in sys.argv[1:]:jaw(u)
