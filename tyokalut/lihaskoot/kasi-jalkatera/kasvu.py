"""The small muscles of the hand and the foot grow from where they are (origins and tendons stay) into the free room of their own compartment, until they have the measured size.
python kasvu.py hand|foot  ->  kentta_<reg>.npz : one signed field per muscle (right side)"""
from ker import *
from ker import _vox
from scipy.ndimage import binary_closing
import os,sys,pickle,skfmm,time
from scipy.ndimage import label,binary_erosion,binary_dilation
from concurrent.futures import ProcessPoolExecutor as PP,ThreadPoolExecutor as TP
reg=sys.argv[1] if len(sys.argv)>1 else 'hand'
H=.45;G=Grid((-330,-172,690),(-212,-95,832),H) if reg=='hand' else Grid((-150,-222,-13),(-37,-15,62),H)
def P_(n,e='R'): return mesh([m for m in M if m['n']==n and m['e']==e][0])[0]
# name: (goal cm3, [profile (s, speed)...] along the muscle from its origin (0) to its insertion (1), floor/ceiling against the sheet of the metacarpals in mm)
HD={'Peukalon lyhyt loitontaja':(3.5,((0,.1),(.2,.35),(.38,2),(.68,2),(.85,.2),(1,.05)),None),
'Peukalon lyhyt koukistaja, pinnallinen pää':(2.8,((0,.4),(.2,1),(.65,1),(.88,.2),(1,.05)),None),
'Peukalon lyhyt koukistaja, syvä pää':(1.5,((0,.4),(.2,1),(.65,1),(.88,.2),(1,.05)),None),
'Peukalon vasta-asettaja':(4.,((0,.6),(.15,1),(.8,1),(1,.5)),None),
'Peukalon lähentäjä, vino pää':(4.4,((0,.4),(.15,1),(.7,1),(.9,.25),(1,.05)),(-25,-1)),
'Peukalon lähentäjä, poikittainen pää':(5.2,((0,.8),(.1,1),(.7,1),(.9,.25),(1,.05)),(-25,-1)),
'Pikkusormen loitontaja':(5.6,((0,.5),(.15,1),(.6,1),(.88,.2),(1,.05)),None),
'Pikkusormen lyhyt koukistaja':(1.9,((0,.4),(.2,1),(.6,1),(.88,.2),(1,.05)),None),
'Pikkusormen vasta-asettaja':(3.8,((0,.6),(.15,1),(.85,1),(1,.5)),(-30,1.)),
'Käden selänpuoleiset luuvälilihakset':((5.4,2.2,2.7,2.2),((0,.8),(.1,1),(.62,1),(.85,.2),(1,.05)),(-9,3.2)),
'Kämmenenpuoleiset luuvälilihakset':((1.5,1.25,1.4),((0,.8),(.1,1),(.62,1),(.85,.2),(1,.05)),(-8,0))}
FT={'Isovarpaan loitontaja':(21.5,((0,.5),(.12,1),(.6,1),(.8,.25),(1,.05)),None),
'Varpaiden lyhyt koukistaja':(16.8,((0,.5),(.12,1),(.55,1),(.72,.15),(1,.02)),None),
'Pikkuvarpaan loitontaja':(12.,((0,.6),(.1,1),(.45,1),(.75,.4),(1,.05)),None),
'Nelikulmainen jalkapohjalihas':(11.2,((0,.6),(.1,1),(.8,1),(1,.3)),None),
'Pikkuvarpaan lyhyt koukistaja':(2.6,((0,.5),(.15,1),(.7,1),(.9,.2),(1,.05)),None),
'Pikkuvarpaan vasta-asettaja':(.9,((0,.5),(.15,1),(.85,1),(1,.3)),None),
'Isovarpaan lyhyt koukistaja, sisempi pää':(4.9,((0,.3),(.2,1),(.66,1),(.84,.12),(1,.02)),None),
'Isovarpaan lyhyt koukistaja, ulompi pää':(8.,((0,.3),(.2,1),(.66,1),(.84,.12),(1,.02)),None),
'Isovarpaan lähentäjä, vino pää':(12.8,((0,.4),(.2,1),(.8,1),(.95,.2),(1,.05)),(-40,-1.5)),
'Isovarpaan lähentäjä, poikittainen pää':(1.6,((0,.6),(.1,1),(.8,1),(1,.3)),(-40,-1.5)),
'Jalan selänpuoleiset luuvälilihakset':((3.7,3.1,3.1,3.1),((0,.7),(.1,1),(.68,1),(.88,.2),(1,.05)),(-10,3.5)),
'1. jalkapohjan luuvälilihas':(1.6,((0,.6),(.1,1),(.68,1),(.88,.2),(1,.05)),(-14,-1)),
'2. jalkapohjan luuvälilihas':(1.8,((0,.6),(.1,1),(.68,1),(.88,.2),(1,.05)),(-14,-1)),
'3. jalkapohjan luuvälilihas':(1.8,((0,.6),(.1,1),(.68,1),(.88,.2),(1,.05)),(-14,-1))}
DEEP={'Käden selänpuoleiset luuvälilihakset':5.2,'Kämmenenpuoleiset luuvälilihakset':9.,'Peukalon lähentäjä, poikittainen pää':8.5,'Peukalon vasta-asettaja':4.,'Jalan selänpuoleiset luuvälilihakset':4.2} # these came through the skin in a push-up and on a handlebar
RC=2. if reg=='hand' else 2.4 # small dents and tunnels up to this radius are filled, mm
CAP={'Pikkuvarpaan loitontaja':10.,'Peukalon lyhyt loitontaja':6.} # never further than this from the old muscle, mm
OP=.7 if reg=='hand' else .95
SET=HD if reg=='hand' else FT
def rays():
    """the five long bones as line pieces, from thumb/big toe to the little one; and the direction of the back of the hand/foot"""
    N_=['%d. kämmenluu'%i if reg=='hand' else '%d. jalkapöydänluu'%i for i in range(1,6)];S=[]
    dist=P_('Keskisormen tyvijäsen').mean(0) if reg=='hand' else P_('3. varpaan tyvijäsen').mean(0)
    for i,n in enumerate(N_):
        v=P_(n);c=v.mean(0);ax=np.linalg.svd(v-c,full_matrices=False)[2][0];far=P_((['Peukalon tyvijäsen','Etusormen tyvijäsen','Keskisormen tyvijäsen','Nimettömän tyvijäsen','Pikkusormen tyvijäsen'] if reg=='hand' else ['Isovarpaan tyvijäsen','2. varpaan tyvijäsen','3. varpaan tyvijäsen','4. varpaan tyvijäsen','Pikkuvarpaan tyvijäsen'])[i]).mean(0)
        if ax@(far-c)<0: ax=-ax
        s=(v-c)@ax;S.append((c+ax*s.min(),c+ax*s.max()))
    return S
RAY=rays()
def back(): # unit vector to the back of the hand / foot
    a=RAY[2][1]-RAY[2][0];b=(RAY[1][0]+RAY[1][1]-RAY[4][0]-RAY[4][1])/2;n=np.cross(a,b);n/=np.linalg.norm(n)
    t=(P_('Pitkä kämmenlihas').mean(0) if 0 else (mesh([m for m in M if m['n']=='Käden käämilihakset' and m['e']=='R'][0])[0].mean(0)) ) if reg=='hand' else np.array([0,0,-1e4]);return -n if n@(t-RAY[2][0])>0 else n
BK=back()
def sheet(p):
    """between which two bones a point is (0..4) and how far it is from their common sheet towards the back; also the place along the bones"""
    best=np.full(len(p),1e9);gap=np.zeros(len(p),int);up=np.zeros(len(p));lam=np.zeros(len(p));web=np.zeros(len(p))
    for i in range(4):
        (a0,a1),(b0,b1)=RAY[i],RAY[i+1];lo=np.zeros(len(p));hi=np.ones(len(p));s=np.full(len(p),.5);t=s.copy()
        for _ in range(6): # nearest point of the bilinear patch
            A=a0+(a1-a0)*s[:,None];B=b0+(b1-b0)*s[:,None];d=B-A;t=np.clip(((p-A)*d).sum(1)/(d*d).sum(1),0,1)
            A=a0+(b0-a0)*t[:,None];B=a1+(b1-a1)*t[:,None];d=B-A;s=np.clip(((p-A)*d).sum(1)/(d*d).sum(1),-.15,1.15)
        q=(a0+(b0-a0)*t[:,None])*(1-s)[:,None]+(a1+(b1-a1)*t[:,None])*s[:,None];r=p-q;n=np.cross((a1-a0)+(b1-b0),(b0-a0)+(b1-a1));n/=np.linalg.norm(n);n=n if n@BK>0 else -n
        d=np.linalg.norm(r,axis=1);k=d<best;best[k]=d[k];gap[k]=i;up[k]=(r@n)[k];lam[k]=s[k];web[k]=t[k]
    sheet.web=web;return gap,up,lam
def pts(ix): return G.o+(np.stack(ix,-1)+.5)*G.h
def units():
    out=[]
    for n,(g,pr,sh) in SET.items():
        m=[m for m in M if m['n']==n and m['e']=='R'][0];s=G.vox(m);ix=np.where(s);p=pts(ix)
        if isinstance(g,tuple):
            gap,_,_=sheet(p)
            if n.startswith('Kämmenen'): # the bones they lie on: 2, 4 and 5
                ax=np.stack([np.linalg.norm(np.cross(p-RAY[i][0],(RAY[i][1]-RAY[i][0])/np.linalg.norm(RAY[i][1]-RAY[i][0])),axis=1) for i in(1,3,4)],1);gap=ax.argmin(1)
            for i,q in enumerate(g):
                z=np.zeros_like(s);k=gap==i;z[tuple(c[k] for c in ix)]=1;out.append((n,i,q,pr,sh,z))
        else: out.append((n,-1,g,pr,sh,s))
    return out
def along(p,dist): # 0 at the origin, 1 at the insertion
    c=p.mean(0);a=np.linalg.svd(p[::max(1,len(p)//4000)]-c,full_matrices=False)[2][0]
    if a@dist<0: a=-a
    s=(p-c)@a;l,h=np.quantile(s,[.004,.996]);return c,a,l,h
def front(a):
    U,free,slow,lo=a;n,i,g,pr,sh,seed=U;p=pts(np.where(seed));d=RAY[2][1]-RAY[2][0]
    if n.startswith('Peukalon lähentäjä'): d=RAY[0][1]-p.mean(0)
    elif n.startswith('Isovarpaan lähentäjä, poik'): d=RAY[0][1]-RAY[4][1]
    c,ax,l,h=along(p,d);bb=[slice(max(0,q.min()-int(12/H)),q.max()+int(12/H)) for q in np.where(seed)]
    sub=free[tuple(bb)]|seed[tuple(bb)];o=[b.start for b in bb];I=np.stack(np.meshgrid(*[np.arange(k)+q for k,q in zip(sub.shape,o)],indexing='ij'),-1).reshape(-1,3);x=G.o+(I+.5)*G.h
    s=((x-c)@ax-l)/(h-l);sp=np.interp(s,[q[0] for q in pr],[q[1] for q in pr],left=.05,right=.03)
    if sh: 
        gap,up,lam=sheet(x);sp=sp*np.clip(1-np.maximum(sh[0]-up,up-sh[1])/1.2,.02,1)
        if 'selänpuol' in n: sp=np.where(gap==i,sp,.02)*np.where((lam>-.02)&(lam<np.where((gap==0)&(reg=='hand'),.52+.44*sheet.web,1.)),1,.04)
    if n=='Pikkuvarpaan loitontaja': # under the outer edge of the foot, not beside the fifth metatarsal
        yb=np.arange(-170,-10,6.);B=np.concatenate([P_(q) for q in('5. jalkapöydänluu','Kuutioluu','Kantaluu')])
        def ed(v,f,c): r=np.array([f(v[np.abs(v[:,1]-y)<5][:,c]) if (np.abs(v[:,1]-y)<5).any() else np.nan for y in yb]);k=np.isfinite(r);return np.interp(x[:,1],yb[k],r[k])
        side=ed(p,np.min,0)-2.;mid=(ed(p,np.min,0)+ed(p,np.max,0))/2;top=ed(p,np.max,2)+np.where(x[:,0]<mid,.3,3.5);sp=np.where((x[:,0]<side)|(x[:,2]>top),.001,sp)
    q=RAY[2][1]-RAY[2][0];q=q/np.linalg.norm(q);y=x@q;e=p@q;sp=np.where((y<e.min()-1)|(y>e.max()+1),.001,sp) # not past its own ends
    sp=sp.reshape(sub.shape)*slow[tuple(bb)]
    if n=='Peukalon lyhyt loitontaja': sp=np.where(edt(~seed[tuple(bb)])*H>4.4,.001,sp) # a plump belly over the opponens, no arms around it
    phi=np.ma.MaskedArray(np.where(seed[tuple(bb)],-1.,1.),~sub);t=skfmm.travel_time(phi,np.maximum(sp,.001),dx=H,order=1,narrow=13.5);t=np.where(np.ma.getmaskarray(t),1e3,np.ma.filled(t,1e3));t[seed[tuple(bb)]]=0
    return bb,t.astype(np.float32)
PRI=os.path.exists('prior_%s.npy'%reg) and not os.environ.get('VANHA') # borders read from real cross-sections
TOUCH=None # where the old muscles lie on a bone: there they stay
def touching():
    b=np.zeros(G.n,bool)
    for m in inside(G):
        if m['s']=='bone': b|=G.vox(m)
    return edt(~b)*H<2.3
def dist(t): # how far from t, up to 16 mm
    b=tuple(slice(max(0,int(k.min()-18/H)),int(k.max()+18/H)) for k in np.where(t));o=np.full(t.shape,16.,np.float32);o[b]=np.minimum(edt(~t[b])*H,16);return o
def ins(t):
    b=tuple(slice(max(0,k.min()-1),k.max()+2) for k in np.where(t));o=np.zeros(t.shape,np.float32);o[b]=edt(t[b])*H;return o
def drawn(a):
    """the drawn border of one muscle instead of the time it takes to grow there; of the old muscle only what lies in the drawn place, and its ends"""
    U,free,k=a;n,i,g,pr,sh,seed=U;z=np.repeat(np.repeat(np.repeat(np.load('prior_%s.npy'%reg,mmap_mode='r')[k],2,0),2,1),2,2)[tuple(slice(0,q) for q in seed.shape)].astype(np.float32);z=gaussian_filter(z,1.)
    far={'Pikkuvarpaan loitontaja':(3.5,-90),'Varpaiden lyhyt koukistaja':(2.,-122),'Isovarpaan lyhyt koukistaja, sisempi pää':(3.5,0),'Isovarpaan lyhyt koukistaja, ulompi pää':(3.5,-138)}.get(n)
    if far: # where the muscle narrows to its tendon it stays near it, with no steps or side branches
        w=np.clip((far[1]-G.ax(1))/8,0,1)[None,:,None];z=z+(np.clip(edt(~seed)*H-far[0],0,5)*1.5*w).astype(np.float32)
    near={'Peukalon lyhyt loitontaja':4.,'Peukalon lyhyt koukistaja, pinnallinen pää':2.5,'Peukalon lyhyt koukistaja, syvä pää':2.5,'Peukalon vasta-asettaja':2.,'Pikkusormen lyhyt koukistaja':2.5,'Pikkusormen vasta-asettaja':2.,'Kämmenenpuoleiset luuvälilihakset':2.,'Peukalon lähentäjä, poikittainen pää':3.5,'Peukalon lähentäjä, vino pää':4.,'Käden selänpuoleiset luuvälilihakset':4.5}.get(n)
    if near: z=z+np.clip(edt(~seed)*H-near,0,6).astype(np.float32)*1.4 # the thumb of the atlas is held a little differently: not far from the old muscle
    if n=='Pikkuvarpaan vasta-asettaja': z=np.minimum(z,edt(~seed).astype(np.float32)*H-1.)
    if reg=='foot': # at the heel and near its places on the bones the drawn border turns gradually into the old muscle
        ho=n=='Pikkuvarpaan loitontaja';seed=seed&~((G.ax(1)>-66)[None,:,None]&(G.ax(0)>-79.5)[:,None,None]) if ho else seed;sc=binary_closing(seed,iterations=int(4/H))|seed if ho else seed;zo=gaussian_filter(dist(sc)-ins(sc),1.6 if ho else .8);w=np.clip((G.ax(1)+80)/35,0,1);w=(w*w*(3-2*w))[None,:,None];z=(z*(1-w)+zo*w).astype(np.float32)
        t=seed&TOUCH
        if t.any(): z=np.minimum(z,zo+dist(t)*.5)
    q=np.where(seed);p=pts(q);d=RAY[2][1]-RAY[2][0]
    if n.startswith('Isovarpaan lähentäjä, poik'): d=RAY[0][1]-RAY[4][1]
    if n.startswith('Peukalon lähentäjä'): d=RAY[0][1]-p.mean(0)
    c,ax,l,h=along(p,d);s=((p-c)@ax-l)/(h-l);e=np.interp(s,[w[0] for w in pr],[w[1] for w in pr],left=.05,right=.03);ok=(z[q]<.8)|((e<.8)&(s>.5))|((s<.06)&(z[q]<3));ok|=n in('Pikkuvarpaan vasta-asettaja','Peukalon lyhyt loitontaja','Peukalon lyhyt koukistaja, syvä pää','Pikkusormen lyhyt koukistaja','Nelikulmainen jalkapohjalihas','2. jalkapohjan luuvälilihas','Isovarpaan lähentäjä, poikittainen pää');ok|=(s<.22)&(reg=='hand');ok|=TOUCH[q]&(z[q]<9)&(reg=='hand');ok|=(z[q]<(4 if n=='Pikkuvarpaan loitontaja' else 2.5))&(s>.3);old=np.zeros_like(seed);old[tuple(w[ok] for w in q)]=1
    if n=='Pikkuvarpaan loitontaja': old|=sc&(dw>.5)&~(seedall&~seed)&(G.ax(1)>-78)[None,:,None] # its torn heel end made whole
    use=(z<7.5)&free|old;bb=[slice(max(0,w.min()-2),w.max()+3) for w in np.where(use)];t=np.where(use,np.maximum(z+6,.01),1e3);t[old]=0;return bb,t[tuple(bb)].astype(np.float32),old
def vox2(m):
    q=G.vox(m)
    if not q.any(): return q
    v,t=mesh(m);p=_vox(v[:,[1,2,0]],t,G.o[[1,2,0]],G.h,G.n[[1,2,0]]);return q&p.transpose(2,0,1)
def surf(m): # the voxels its surface goes through: thin sheets must be tight
    v,t=mesh(m);q=v[t];a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);n=int(a.sum()/2/(H*.4)**2)+10;r=np.random.default_rng(0);i=r.choice(len(q),n,p=a/a.sum());b=r.random((n,2));b[b.sum(1)>1]=1-b[b.sum(1)>1];p=q[i,0]+b[:,:1]*(q[i,1]-q[i,0])+b[:,1:]*(q[i,2]-q[i,0]);k=np.floor((p-G.o)/H).astype(int);k=k[((k>=0)&(k<G.n)).all(1)];z=np.zeros(G.n,bool);z[tuple(k.T)]=1;return z
def shadow(tend): # in front of the bending tendons, seen from the back of the hand: no place for the deep muscles
    z=binary_dilation(tend,iterations=3);g=np.stack(np.where(z),1);p=G.o+(g+.5)*H;_,up,lam=sheet(p);g=g[(up<-2)&(lam>-.1)];out=np.zeros(z.shape,bool)
    for d in np.arange(0,16,H*.9): k=np.round(g-BK*d/H).astype(int);k=k[((k>=0)&(k<G.n)).all(1)];out[tuple(k.T)]=1
    return out
def rays_from(z,dirs,far=22): # everything seen from these voxels in these directions
    g=np.stack(np.where(z),1);out=np.zeros(G.n,bool)
    for u in dirs:
        u=np.array(u,float);u/=np.linalg.norm(u)
        for d in np.arange(.5,far,H*.9): k=np.round(g+u*d/H).astype(int);k=k[((k>=0)&(k<G.n)).all(1)];out[tuple(k.T)]=1
    return gaussian_filter(out.astype(np.float32),1.6)>.45 # no comb of rays
def cover(m,far=22): # outside a sheet of the palm or the sole, towards the skin
    g=np.stack(np.where(binary_dilation(surf(m),iterations=1)),1);z=np.zeros(G.n,bool)
    for d in np.arange(.5,far,H*.9): k=np.round(g-BK*d/H).astype(int);k=k[((k>=0)&(k<G.n)).all(1)];z[tuple(k.T)]=1
    return z
def prepare():
    L=inside(G);names=set(SET);S=G.vox([m for m in L if m['n']=='Iho'][0]);depth=edt(S)*H;hard=np.zeros(S.shape,bool);soft=hard.copy();keep=hard.copy()
    tend=hard.copy()
    for m in L:
        if m['n'] in names or m['s'] in('skin','fat','imu','lymf'): continue
        q=(vox2(m)|surf(m)) if m['s'] in('lig','cart') else G.vox(m)
        if m['s']=='muscle': tend|=q
        if m['s'] in('artery','vein','nervep'): soft|=q
        elif m['s'] in('bone','cart','lig','muscle'): hard|=q
    return S,depth,hard,soft,tend
if __name__=='__main__':
    t0=time.time();cf='tila_%s.pkl'%reg # the room does not change between tries
    if os.path.exists(cf): S,depth,hard,soft,tend=pickle.load(open(cf,'rb'))
    else: S,depth,hard,soft,tend=prepare();pickle.dump((S,depth,hard,soft,tend),open(cf,'wb'))
    print('tila %.0f s'%(time.time()-t0));U=units();seedall=np.any([u[5] for u in U],0);dw=edt(~hard)*H
    skin=2.6 if reg=='hand' else 3.2;room=depth>skin
    if reg=='foot': # the fat pad of the sole stays under the muscles
        Z=np.zeros(S.shape,bool);zlow=np.where(S.any(2),S.argmax(2),0).astype(float);w_=S.any(2).astype(float);zlow=gaussian_filter(zlow*w_,4)/np.maximum(gaussian_filter(w_,4),.05);k=np.arange(S.shape[2]);y=G.ax(1);pad=np.interp(y,[-175,-150,-110,-70,-45],[6.5,6.5,6,8,11]);pad=pad[None,:]-2.*(G.ax(0)<-112)[:,None];room&=(k[None,None]-zlow[...,None])*H>pad[:,:,None]
    for m in M:
        if m['n'] in('Kämmenen jännekalvo','Jalkapohjan jännekalvo') and m['e']=='R': room&=~cover(m);print('kalvo',m['n'])
    free=room&(dw>.4);dt=edt(~tend)*H;shade=shadow(tend);slow=np.where(binary_dilation(soft,iterations=1),1.,1.)*np.clip(dt/1.8,.12,1)
    if PRI: TOUCH=touching()
    if PRI and reg=='hand':
        with PP(4) as pool: F=list(pool.map(drawn,[(u,free&(depth>DEEP.get(u[0],0))&~(shade&bool(u[4])),k) for k,u in enumerate(U)]))
    elif PRI:
        mf='maskit_foot.pkl'
        if os.path.exists(mf): side,fb,und,deep=pickle.load(open(mf,'rb'))
        else:
            ap=binary_dilation(surf(next(m for m in M if m['n']=='Jalkapohjan jännekalvo' and m['e']=='R')),iterations=1);lim=np.interp(G.ax(1),[-180,-125,-110,-45],[-100,-106,-93,-93]);ap&=(G.ax(0)[:,None]<lim[None])[...,None]
            ed_=ap&(np.arange(ap.shape[0])[:,None,None]-np.where(ap.any((0,2)),ap.any(2).argmax(0),0)[None,:,None]<3/H)
            side=rays_from(ap,[(-1,0,a) for a in(-.6,-.3,0,.3,.6)],16)|rays_from(ed_,[(-1,0,1),(-.6,0,1),(-.3,0,1),(0,0,1)],16) # outside the sheet at the outer edge of the foot
            ft=np.any([G.vox(m) for m in M if m['e']=='R' and m['n'] in('Isovarpaan pitkä koukistaja','Varpaiden pitkä koukistaja')],0);print('jänteet',ft.sum());ft[:,G.ax(1)>-85]=0
            und=rays_from(binary_dilation(ft,iterations=2),[(0,0,-1)],16) # the deep muscles do not wrap the long tendons
            fb=rays_from(binary_dilation(ft,iterations=1),[(0,0,-1),(.5,0,-1),(1,0,-1),(1,0,-.4),(1,0,-.1)],16)
            lp=np.any([vox2(m)|surf(m) for m in M if m['e']=='R' and m['n'] in('Pitkä jalkapohjaside','Lyhyt jalkapohjaside')],0);above=rays_from(lp,[(0,0,1),(-.4,0,1)],14);side|=above
            for u in U:
                if u[0].startswith('Nelik'): print('nelikulmaisesta siteen yläpuolella',(u[5]&above).sum()/u[5].sum())
            tt_=np.any([G.vox(m)|surf(m) for m in M if m['e']=='R' and m['n'] in('Takimmainen säärilihas','Etummainen säärilihas')],0);deep=rays_from(binary_dilation(tt_,iterations=1),[(-1,0,0),(-1,0,.5),(-.5,0,1)],9)|binary_dilation(tt_,iterations=1) # the abductor of the big toe passes these tendons on the outside
            pickle.dump((side,fb,und,deep),open(mf,'wb'))
        top=('Isovarpaan loitontaja','Varpaiden lyhyt koukistaja','Pikkuvarpaan loitontaja')
        with PP(4) as pool: F=list(pool.map(drawn,[(u,free&(depth>DEEP.get(u[0],0))&~(deep if u[0]==top[0] else side if u[0]=='Pikkuvarpaan loitontaja' else fb if u[0].endswith('ulompi pää') else und if u[0] not in top else np.zeros(1,bool)),k) for k,u in enumerate(U)]))
        pass
    elif len(sys.argv)>2: F=pickle.load(open('rintamat_%s.pkl'%reg,'rb'))
    else:
      with PP(4) as pool: F=list(pool.map(front,[(u,free&(depth>DEEP.get(u[0],0))&~(seedall&~u[5])&~(shade&~u[5]&bool(u[4])),slow,0) for u in U]))
    if PRI: U=[u[:5]+(f[2],) for u,f in zip(U,F)];F=[f[:2] for f in F];CAP.clear();CAP['Pikkuvarpaan loitontaja']=8.;seedall=np.any([u[5] for u in U],0)
    pickle.dump(F,open('rintamat_%s.pkl'%reg,'wb'));print('rintamat %.0f s'%(time.time()-t0));cm=G.cm();goal=np.array([u[2] for u in U]);N=len(U);c=np.full(N,1.)
    # the borders: every place goes to the muscle that gets there first, with a head start that gives the size
    ix=[];tt=[];who=[]
    shp=S.shape
    for i,(bb,t) in enumerate(F): t=np.where(t>CAP.get(U[i][0],14.),1e3,t);q=np.where(t<14);ix.append(np.ravel_multi_index([a+b.start for a,b in zip(q,bb)],shp));tt.append(t[q]);who.append(np.full(len(q[0]),i))
    ix=np.concatenate(ix);tt=np.concatenate(tt);who=np.concatenate(who);uq,inv=np.unique(ix,return_inverse=True)
    for it in range(130):
        v=tt-c[who];v=np.where(tt<=0,-1e3,v);m=np.full(len(uq),1e9);np.minimum.at(m,inv,v);win=(v<=m[inv])&(v<0);V=np.bincount(who[win],minlength=N)*cm
        c=np.clip(c+np.clip((goal-V)/goal,-.5,.5)*(.8 if it<70 else .35),0,13)
    lab=np.full(np.prod(shp),-1,np.int16);lab[ix[win]]=who[win];lab=lab.reshape(shp)
    # rounding: what the neighbourhood is mostly made of; walls have no say; no thin sheets; the sizes are kept
    sd=np.full(shp,-1,np.int16);late=[]
    for i,u in enumerate(U): sd[u[5]]=i
    for i,(bb,t) in enumerate(F): z=np.zeros(shp,bool);z[tuple(bb)]=t<min(c[i]+1.2,CAP.get(U[i][0],14.)+.6);late.append(z)
    want=goal.copy();first=lab;ball=lambda r:(np.add.outer(np.add.outer(np.arange(-4,5)**2,np.arange(-4,5)**2),np.arange(-4,5)**2)*H*H<=r*r)[tuple([slice(4-int(r/H),5+int(r/H))]*3)]
    den={s:np.maximum(gaussian_filter(free.astype(np.float32),s/H),.02) for s in(1.1,.8)}
    for rnd in range(2):
        lab=first.copy()
        for sig in(1.1,.8):
            act=binary_dilation(lab>=0,iterations=3)&free;ia=np.where(act);sc=np.empty((N,len(ia[0])),np.float32)
            def one(i): # each muscle in its own box, side by side
                z=lab==i
                if not z.any(): sc[i]=0;return
                b=tuple(slice(max(0,k.min()-12),k.max()+13) for k in np.where(z));w=np.zeros(shp,np.float32);w[b]=gaussian_filter(z[b].astype(np.float32),sig/H,mode='constant')/den[sig][b];sc[i]=np.where(late[i][ia],w[ia],0)
            with TP(4) as tp: list(tp.map(one,range(N)))
            fixed=sd[ia];bias=np.zeros(N)
            for it in range(28):
                q=sc+bias[:,None]*(sc>.03);j=q.argmax(0);ins=q.max(0)>.5;j=np.where(fixed>=0,fixed,j);ins|=fixed>=0;V=np.bincount(j[ins],minlength=N)*cm;bias=np.clip(bias+np.clip((want-V)/want,-.3,.3)*.4,-.4,.4)
            lab=np.full(shp,-1,np.int16);lab[ia]=np.where(ins,j,-1)
        new=np.full(shp,-1,np.int16)
        for i,u in enumerate(U):
            z=lab==i;bb=tuple(slice(max(0,k.min()-6),k.max()+7) for k in np.where(z));y=z[bb];y|=(edt(edt(~y)*H<=RC)*H>RC)&free[bb]&(lab[bb]<0);e=edt(np.pad(y,1))[1:-1,1:-1,1:-1]*H;y=(edt(~(e>OP))*H<=OP)&y|u[5][bb];l,n=label(y);k=np.unique(l[u[5][bb]]);k=k[k>0];y=np.isin(l,k);new[bb]=np.where(y,i,new[bb])
        V=np.bincount(new[new>=0],minlength=N)*cm;print('  kierros',rnd,(V/goal).round(2));lab=new
        if rnd<1: want=np.clip(want*np.clip(goal*1.02/V,.8,1.3),0,goal*1.7)
    for u,a,b,q in zip(U,V,c,goal): print('%-44s %d  ennen %.2f nyt %.2f tavoite %.2f  etumatka %.1f'%(u[0],u[1],u[5].sum()*cm,a,q,b))
    print('yhteensä',V.sum().round(1),'%.0f s'%(time.time()-t0));np.savez_compressed('jako_%s.npz'%reg,old=np.packbits(np.stack([u[5] for u in U]),axis=None),lab=lab,seed=np.where(seedall,1,0),names=json.dumps([[u[0],u[1],u[2]] for u in U]))
    np.savez_compressed('seinat_%s.npz'%reg,depth=depth.astype(np.float16),dw=dw.astype(np.float16),soft=soft,room=room)
