import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/ikamuoto')
import json,pickle,numpy as np,trimesh,scipy.sparse as sp,scipy.sparse.linalg as sl
from mh import *; from r import *
H='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/'
RACE={'asian':1/3,'caucasian':1/3,'african':1/3}
RIG=json.load(open(D+'rigs/standard/rig.default.json'));WG=json.load(open(D+'rigs/standard/weights.default.json'))['weights']
CUBE={}
for q,g in zip(F0,G0):
    if g.startswith('joint-'): CUBE.setdefault(g,set()).update(q)
def jp(v,h):
    s=h['strategy']
    if s=='CUBE': return v[sorted(CUBE[h['cube_name']])].mean(0)
    if s=='VERTEX': return v[h['vertex_index']]
    if s=='MEAN': return v[h['vertex_indices']].mean(0)
    raise Exception(s)
def joints(v): return {b:(jp(v,x['head']),jp(v,x['tail'])) for b,x in RIG.items()}
def minrot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);d=a@b
    K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]);return np.eye(3)+K+K@K/(1+d)
def axrot(a,t):
    a=a/np.linalg.norm(a);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proc(A,B,scale=True):
    a=A.mean(0);b=B.mean(0);U,s,Vt=np.linalg.svd((B-b).T@(A-a));E=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]);R=U@E@Vt
    k=(s*np.diag(E)).sum()/((A-a)**2).sum() if scale else 1.
    return k*R,b-k*R@a
def bone(h0,t0,h1,t1,k=1.,pre=np.eye(3)):
    "affine h0->h1,t0->t1; cross-section scale k"
    d=t0-h0;l0=np.linalg.norm(d);u=d/l0;R=pre if pre is not None else np.eye(3)
    d1=t1-h1;S=k*(np.eye(3)-np.outer(u,u))+np.linalg.norm(d1)/l0*np.outer(u,u)
    M=minrot(R@d,d1)@R@S;return M,h1-M@h0
if __name__=='__main__':
    y=model('young',RACE);o=model('old',RACE);NB=13380
    yb,ob=y[:NB],o[:NB]
    jy,jo=joints(y),joints(o)
    S,O=pickle.load(open(H+'skin.pkl','rb'));av,af,_=S['FMA7163'];of=np.load(H+'outer.npz')['f']
    ou=np.unique(of);rem=-np.ones(len(av),int);rem[ou]=np.arange(len(ou));AV=av[ou];AF=rem[of];AN=vn(AV,AF)
    rg={g['n']:np.array(g['j'][0]['p'] if g['j'] else [0,0,0.]) for g in json.load(open(H+'../rig.json'))['groups']}
    k=1641.7+13.8;k/= (yb[:,2].max()-yb[:,2].min());print('k',k)
    J={}   # MH joint cube name -> atlas
    def C(n,v=y): return v[sorted(CUBE[n])].mean(0)
    for s,Sx in(('l','L'),('r','R')):
        J[f'joint-{s}-upper-leg']=rg['thigh'+Sx];J[f'joint-{s}-knee']=rg['shin'+Sx];J[f'joint-{s}-ankle']=rg['foot'+Sx]
        J[f'joint-{s}-shoulder']=rg['hum'+Sx];J[f'joint-{s}-elbow']=(rg['ulna'+Sx]+rg['rad'+Sx])/2;J[f'joint-{s}-hand']=rg['hand'+Sx]
        J[f'joint-{s}-clavicle']=rg['clav'+Sx]
        for i in range(1,6):
            for m,c in enumerate('abc'): J[f'joint-{s}-finger-{i}-{m+1}']=rg[f'd{i}{c}{Sx}']
            a,b=rg[f'd{i}b{Sx}'],rg[f'd{i}c{Sx}'];mm=[C(f'joint-{s}-finger-{i}-{q}') for q in(2,3,4)]
            J[f'joint-{s}-finger-{i}-4']=b+(b-a)/np.linalg.norm(b-a)*np.linalg.norm(mm[2]-mm[1])*np.linalg.norm(b-a)/np.linalg.norm(mm[1]-mm[0])
    for s in 'lr': J[f'joint-{s}-shoulder']=J[f'joint-{s}-shoulder']-np.array([0,0,18.])
    # spine joints: height fraction + depth ratio in the midline section
    def dep(v,f,z):
        m=trimesh.Trimesh(v,f,process=False);p=trimesh.intersections.mesh_plane(m,[0,0,1],[0,0,z]).reshape(-1,3);p=p[abs(p[:,0])<12];return p[:,1].min(),p[:,1].max()
    zh=C('joint-l-upper-leg')[2];zn=C('joint-neck')[2];zh1=rg['thighL'][2];zn1=1378.
    print('MH z',{n:C(n).round() for n in('joint-pelvis','joint-spine-4','joint-spine-3','joint-spine-2','joint-spine-1','joint-neck','joint-head','joint-head-2','joint-l-clavicle','joint-l-shoulder')})
    for n in('joint-pelvis','joint-spine-4','joint-spine-3','joint-spine-2','joint-spine-1','joint-neck','joint-head'):
        p=C(n);z=zh1+(p[2]-zh)*(zn1-zh1)/(zn-zh)
        a,b=dep(yb,FB,p[2]);a1,b1=dep(AV,AF,z);
        J[n]=np.array([0,a1+(p[1]-a)/(b-a)*(b1-a1),z])
    # head: similarity from face landmarks
    LM={'glab':(234,[0,-189,1553]),'nas':(133,[0,-183,1529]),'prn':(294,[0,-210,1498]),'sn':(343,[0,-194,1485]),'ls':(455,[0,-196,1475]),'li':(496,[0,-190,1460]),'subl':(733,[0,-182,1450]),'pg':(5162,[0,-184,1438]),'gn':(780,[0,-166,1424]),'vert':(881,[0,-85,1641.6])}
    # paired landmarks by coordinates in the young model
    def near(p,ids=None):
        d=np.linalg.norm(yb-np.array(p),axis=1);return int(d.argmin())
    vis=None
    m=trimesh.Trimesh(yb,FB,process=False)
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    R=RayMeshIntersector(m);nn=vn(yb,FB);rng=np.random.default_rng(0);vis=np.zeros(NB)
    for q in range(40):
        d=rng.normal(size=(NB,3));d/=np.linalg.norm(d,axis=1,keepdims=True);d*=np.sign((d*nn).sum(1))[:,None];vis+=~R.intersects_any(yb+nn*.05,d)
    print('MH visible',(vis>3).mean())
    # snap atlas landmarks to outer mesh by casting from the front
    RA=RayMeshIntersector(trimesh.Trimesh(AV,AF,process=False))
    def snapf(x,z):
        loc,_,_=RA.intersects_location([[x,-600,z]],[[0,1,0]],multiple_hits=False);return loc[0]
    A={}
    for n,(i,p) in LM.items():
        A[i]=np.array(p,float) if n in('vert','gn') else snapf(0.3,p[2])
        print(n,i,yb[i].round(1),A[i].round(1))
    def mirror(i): return near(yb[i]*[-1,1,1])
    PL={'en':([20.5,-131,800],[17,None,1526]),'ex':([44,-122,800],[40.5,None,1527]),'al':([18.5,-143,763],[17,None,1494]),'ch':([26,-137,730],[27,None,1467])}
    for n,(p,q) in PL.items():
        c=np.where(vis>3)[0];i=int(c[np.linalg.norm((yb[c]-p)*[1,.3,1],axis=1).argmin()]);j=mirror(i)
        for a,s in((i,1),(j,-1)): A[a]=snapf(s*q[0],q[2]);print(n,a,yb[a].round(1),A[a].round(1))
    ears=S  # ear part centre
    li=np.array(list(A));Mh,th=proc(yb[li],np.array([A[i] for i in li]))
    print('head scale',np.cbrt(np.linalg.det(Mh)),'rms',np.sqrt((((yb[li]@Mh.T+th)-np.array([A[i] for i in li]))**2).sum(1).mean()))
    J['joint-head']=C('joint-head')@Mh.T+th;J['joint-head-2']=C('joint-head-2')@Mh.T+th
    # joints for non-cube ends: interpolate along the parent segment
    T={}
    SEG={'spine01':1,'spine02':1,'spine03':1,'spine04':1,'spine05':1}
    def seg(b,n0,n1,pre=None): # bone inside the chain n0->n1
        return bone(C(n0),C(n1),J[n0],J[n1],k,pre)
    To={}  # old->young
    def Co(n): return o[sorted(CUBE[n])].mean(0)
    def sego(n0,n1): return bone(Co(n0),Co(n1),C(n0),C(n1),1.)
    # cranium procrustes for head
    cr=np.where((yb[:,2]>815)|((yb[:,2]>770)&(yb[:,1]>-30)))[0]
    Th=proc(ob[cr],yb[cr],False);print('old head align rms',np.sqrt((((ob[cr]@Th[0].T+Th[1])-yb[cr])**2).sum(1).mean()))
    for b in RIG:
        s='l' if b.endswith('.L') else 'r' if b.endswith('.R') else ''
        n=b.split('.')[0];P=f'joint-{s}-'
        if n in('spine01','spine02','spine03','spine04','spine05'):
            i=int(n[-1]);a=('joint-pelvis' if i==5 else f'joint-spine-{i}');c=('joint-neck' if i==1 else f'joint-spine-{i-1}');c=c if i<=5 else c
            T[b]=seg(b,a,c);To[b]=sego(a,c)
        elif n in('root','pelvis'): T[b]=seg(b,'joint-pelvis','joint-spine-4');To[b]=sego('joint-pelvis','joint-spine-4')
        elif n=='breast': T[b]=seg(b,'joint-spine-2','joint-spine-1');To[b]=sego('joint-spine-2','joint-spine-1')
        elif n in('clavicle',): T[b]=seg(b,P+'clavicle',P+'shoulder');To[b]=sego(P+'clavicle',P+'shoulder')
        elif n=='shoulder01': T[b]=seg(b,P+'clavicle',P+'shoulder');To[b]=sego(P+'clavicle',P+'shoulder')
        elif n in('upperarm01','upperarm02'): T[b]=seg(b,P+'shoulder',P+'elbow');To[b]=sego(P+'shoulder',P+'elbow')
        elif n in('lowerarm01','lowerarm02'):
            M,t=seg(b,P+'elbow',P+'hand')
            names=[P+'hand']+[P+f'finger-{i}-1' for i in(2,3,4,5)]
            Rh,_=proc(np.array([C(q) for q in names]),np.array([J[q] for q in names]));Rh/=np.cbrt(np.linalg.det(Rh))
            u=C(P+'hand')-C(P+'elbow');U,_,Vt=np.linalg.svd(M);Rf=U@Vt;ax=J[P+'hand']-J[P+'elbow'];ax/=np.linalg.norm(ax)
            Q=Rh@Rf.T;tw=2*np.arctan2(np.array([Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1]])@ax,1+np.trace(Q))
            tw=(tw+np.pi)%(2*np.pi)-np.pi
            if b.endswith('01.L') or b.endswith('01.R'): print('twist',b,np.degrees(tw).round())
            X=axrot(ax,tw*(.3 if '01' in n else .75));M2=X@M;T[b]=(M2,J[P+'elbow']-M2@C(P+'elbow'));To[b]=sego(P+'elbow',P+'hand')
        elif n in('wrist','metacarpal1','metacarpal2','metacarpal3','metacarpal4'):
            names=[P+'hand']+[P+f'finger-{i}-1' for i in(2,3,4,5)]
            T[b]=proc(np.array([C(q) for q in names]),np.array([J[q] for q in names]))
            To[b]=proc(np.array([Co(q) for q in names]),np.array([C(q) for q in names]))
        elif n.startswith('finger'):
            i,m1=n[6],int(n[8]);a,c=P+f'finger-{i}-{m1}',P+f'finger-{i}-{m1+1}'
            nm=[P+'hand']+[P+f'finger-{q}-1' for q in(2,3,4,5)];Rh=proc(np.array([C(q) for q in nm]),np.array([J[q] for q in nm]))[0]
            T[b]=bone(C(a),C(c),J[a],J[c],np.cbrt(np.linalg.det(Rh)),Rh/np.cbrt(np.linalg.det(Rh)));To[b]=sego(a,c)
        elif n in('upperleg01','upperleg02'): T[b]=seg(b,P+'upper-leg',P+'knee');To[b]=sego(P+'upper-leg',P+'knee')
        elif n in('lowerleg01','lowerleg02'): T[b]=seg(b,P+'knee',P+'ankle');To[b]=sego(P+'knee',P+'ankle')
        elif n=='foot' or n.startswith('toe'):
            sg=1 if s=='l' else -1;w=(yb[:,0]*sg>0)&(yb[:,2]<yb[:,2].min()+70);wa=(AV[:,0]*sg>0)&(AV[:,2]<60)
            def ft(v,ank):  # heel & toe extents
                lo=v[v[:,2]<v[:,2].min()+45];d=lo[:,:2]-lo[:,:2].mean(0);e=np.linalg.svd(d,full_matrices=False)[2][0];e=e*np.sign(-e[1]);p=d@e;zz=v[:,2].min()
                h=np.array([*(lo[:,:2].mean(0)+e*p.min()),zz]);t_=np.array([*(lo[:,:2].mean(0)+e*p.max()),zz]);return h,t_
            h0,t0=ft(yb[w],0);h1,t1=ft(AV[wa],0);T[b]=bone(h0,t0,h1,t1,k)
            wo=(ob[:,0]*sg>0)&(ob[:,2]<ob[:,2].min()+70);h2,t2=ft(ob[wo],0);To[b]=bone(h2,t2,h0,t0,1.)
        elif n.startswith('neck'): T[b]=seg(b,'joint-neck','joint-head');To[b]=sego('joint-neck','joint-head')
        else: T[b]=(Mh,th);To[b]=Th
    miss=[b for b in RIG if b not in T];assert not miss,miss
    B=list(RIG);W=np.zeros((NB,len(B)))
    for j,b in enumerate(B):
        for i,w in WG.get(b,[]):
            if i<NB: W[i,j]=w
    print('weight sum',W.sum(1).min());W/=W.sum(1,keepdims=True)
    # smooth weights slightly
    E=trimesh.Trimesh(yb,FB,process=False).edges_unique;Ad=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(NB,NB)).tocsr();Dg=np.asarray(Ad.sum(1)).ravel();Pm=sp.diags(1/Dg)@Ad
    for _ in range(4): W=.5*W+.5*(Pm@W)
    def lbs(v,TT):
        r_=np.zeros_like(v)
        for j,b in enumerate(B):
            c=W[:,j]>0;M,t=TT[b];r_[c]+=W[c,j:j+1]*(v[c]@M.T+t)
        return r_
    X=lbs(yb,T)
    comp={b:(T[b][0]@To[b][0],T[b][0]@To[b][1]+T[b][1]) for b in B}
    Xo=lbs(ob,comp)
    pickle.dump(dict(yb=yb,ob=ob,X=X,Xo=Xo,W=W,B=B,A=A,vis=vis,AV=AV,AF=AF,ou=ou,Mh=Mh,th=th),open(H+'fit0.pkl','wb'))
    P=lambda v,f,a:render(v,f,a,[0,-80,815],1720,380,820)
    save([[P(AV,AF,0),P(X,FB,0),P(Xo,FB,0),P(X,FB,90),P(Xo,FB,90)]],H+'f0.png')
