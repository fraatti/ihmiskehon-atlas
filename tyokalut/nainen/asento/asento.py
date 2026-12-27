# Standing pose for the female skeleton: every arm bone gets the direction it has in the male model; shoulders come down, ankles to a right angle, legs apart as his.
import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/as')
from lib import *;import pickle,re;from scipy.spatial import cKDTree;from scipy.spatial.transform import Rotation as R
W=nainen();M=mies();B={p['en']:p['V'] for p in W['parts'] if p['s']=='bone'};I=pickle.load(open(S+'as/icp.pkl','rb'))
FI=['thumb','index finger','middle finger','ring finger','little finger'];MC=['first','second','third','fourth','fifth']
CAR=['scaphoid','lunate','triquetral','pisiform','trapezium','trapezoid','capitate','hamate']
ct=lambda a,b,n=40:(lambda d,j:(a[np.argsort(d)[:n]].mean(0)+b[j[np.argsort(d)[:n]]].mean(0))/2)(*cKDTree(b).query(a))
def kab(a,b): # rotation taking a -> b
    a=a-a.mean(0);b=b-b.mean(0);u,s,vt=np.linalg.svd(b.T@a);return u@np.diag([1,1,np.linalg.det(u@vt)])@vt
def swing(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);s=np.linalg.norm(c);return np.eye(3) if s<1e-9 else R.from_rotvec(c/s*np.arctan2(s,a@b)).as_matrix()
def H(Q,c,t=None): # rotate about c, put c to t
    m=np.eye(4);m[:3,:3]=Q;m[:3,3]=(c if t is None else t)-Q@c;return m
ap=lambda m,v:v@m[:3,:3].T+m[:3,3]
def sphere(v): A=np.c_[2*v,np.ones(len(v))];x=np.linalg.lstsq(A,(v**2).sum(1),rcond=None)[0];return x[:3],np.sqrt(x[3]+x[:3]@x[:3])
def pose(abd=(0,0),leg=True):
    G={'body':np.eye(4)};own={}
    for si,s in enumerate(('right','left')):
        b=lambda n:B[f'{s} {n}'];m=lambda n:M[f'{s} {n}'];q=lambda n:I[f'{s} {n}'][1];sx=1 if s=='left' else -1
        SC=ct(b('clavicle'),B['manubrium']);AC=ct(b('clavicle'),b('scapula'));hum=b('humerus');top=hum[hum[:,2]>hum[:,2].max()-45]
        # head of the humerus: points near the shoulder blade socket
        d,_=cKDTree(b('scapula')).query(hum);GH,r=sphere(hum[np.argsort(d)[:220]]) ;EL=ct(b('ulna'),hum,60);WR=np.concatenate([b(c) for c in CAR[:3]]).mean(0)*.5+ct(b('radius'),np.r_[b('scaphoid'),b('lunate')],40)*.5
        g={};mid=lambda Q:Q
        cl=q('clavicle').T;g['clav']=H(cl,SC)
        sc=q('scapula').T;g['scap']=H(sc,AC,ap(g['clav'],AC))
        ab=R.from_rotvec([0,-sx*np.radians(abd[si]),0]).as_matrix()
        g['hum']=H(ab@q('humerus').T,GH,ap(g['scap'],GH))
        g['ulna']=H(ab@q('ulna').T,EL,ap(g['hum'],EL))
        RH=b('radius')[np.argsort(-((b('radius')-WR)**2).sum(1))[:60]].mean(0);g['rad']=H(ab@q('radius').T,RH,ap(g['ulna'],RH))
        # the hand as a whole from the middles of its bones (his -> hers), fingers by their directions
        names=[f'{s} {c}' for c in CAR]+[f'{s} {c} metacarpal bone' for c in MC]+[f'proximal phalanx of {s} {f}' for f in FI[1:]]
        QH=kab(np.array([M[n].mean(0) for n in names]),np.array([B[n].mean(0) for n in names]));g['hand']=H(ab@QH.T,WR,ap(g['rad'],WR))
        for i,f in enumerate(FI):
            par='hand';prev=f'{s} {MC[i]} metacarpal bone';mp=prev
            if i==0:
                c=ct(B[prev],b('trapezium'));cm=ct(M[mp],m('trapezium'));nx=f'proximal phalanx of {s} thumb';e=ct(B[nx],B[prev]);em=ct(M[nx],M[mp]);Q=swing(g['hand'][:3,:3]@(e-c),ab@(em-cm))@g['hand'][:3,:3];g['mc1']=H(Q,c,ap(g['hand'],c));par='mc1'
            for k in (['proximal','distal'] if i==0 else ['proximal','middle','distal']):
                n=f'{k} phalanx of {s} {f}';c=ct(B[n],B[prev]);cm=ct(M[n],M[prev]);far=lambda V,c:V[np.argsort(-((V-c)**2).sum(1))[:30]].mean(0);P=g[par][:3,:3];Q=swing(P@(far(B[n],c)-c),ab@(far(M[n],cm)-cm))@P;key=f'f{i}{k[0]}';g[key]=H(Q,c,ap(g[par],c));own[n]=(key,s);par=key;prev=n
        fe=b('femur');d,_=cKDTree(b('hip bone')).query(fe);HJ,_=sphere(fe[np.argsort(d)[:250]]);AN=ct(b('talus'),b('tibia'),60)
        fm=m('femur');d,_=cKDTree(m('hip bone')).query(fm);HM,_=sphere(fm[np.argsort(d)[:60]]);AM=ct(m('talus'),m('tibia'),30)
        g['leg']=H(swing(AN-HJ,AM-HM),HJ)
        tar=['calcaneus','cuboid bone','talus'];nm=[f'{s} {t}' for t in tar]+[f'navicular bone of {s} foot'];
        def mt(k,D):
            for n in(f'{s} metatarsal {k}',f'{s} {MC[k-1]} metatarsal bone',f'{MC[k-1]} metatarsal bone of {s} foot'):
                if n in D:return D[n]
        a=[M[n].mean(0) for n in nm]+[mt(k,M).mean(0) for k in range(1,6)];c=[B[n].mean(0) for n in nm]+[mt(k,B).mean(0) for k in range(1,6)];QF=kab(np.array(a),np.array(c));g['foot']=H(QF.T,AN,ap(g['leg'],AN))
        for k,v in g.items():G[k+s[0].upper()]=v
        for n in('clavicle','scapula','humerus','ulna','radius'):own[f'{s} {n}']=({'clavicle':'clav','scapula':'scap','humerus':'hum','ulna':'ulna','radius':'rad'}[n],s)
        for c in CAR:own[f'{s} {c}']=('hand',s)
        for i,c in enumerate(MC):own[f'{s} {c} metacarpal bone']=('mc1' if i==0 else 'hand',s)
        for n in('femur','patella','tibia','fibula'):own[f'{s} {n}']=('leg',s)
        for n in B:
            if s in n and re.search('calcaneus|cuboid|cuneiform|talus|navicular|metatarsal|toe',n):own[n]=('foot',s)
        J=dict(SC=SC,AC=AC,GH=GH,EL=EL,WR=WR,HJ=HJ,AN=AN);print(s,'olkapään säde',round(r,1),{k:v.round().tolist() for k,v in J.items()});print('  kulmat',{k:round(np.degrees(np.arccos(np.clip((np.trace(v[:3,:3])-1)/2,-1,1)))) for k,v in g.items()})
    return G,{n:k+s[0].upper() for n,(k,s) in own.items()}
if __name__=='__main__':
    ab=float(sys.argv[1]) if len(sys.argv)>1 else 0;G,own=pose((ab,ab));print([n for n in B if n not in own and not re.search('rib|vertebra|stern|manub|sacrum|coccyx|xiph|hip bone|atlas|axis|mandible|cranium|hyoid',n)])
    P={n:ap(G[own.get(n,'body')],v) for n,v in B.items()};lo=min(v[:,2].min() for v in P.values());print('alin',lo,{n:P[n][:,2].min().round(1) for n in('left calcaneus','right calcaneus','left metatarsal 1','left metatarsal 5','right metatarsal 1')})
    for s in('left','right'):
        t=cKDTree(np.concatenate([P[n] for n in P if 'rib' in n]));d,_=t.query(P[f'{s} scapula']);d0,_=cKDTree(np.concatenate([B[n] for n in B if 'rib' in n])).query(B[f'{s} scapula']);print(s,'lapa–kylkiluu nyt',np.percentile(d0,[0,5,50]).round(1),'uusi',np.percentile(d,[0,5,50]).round(1))
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;fig,ax=plt.subplots(1,5,figsize=(28,15));f=np.concatenate(list(P.values()));mm=np.concatenate([v for k,v in M.items() if k!='skin'])
    for a,(v,u) in zip(ax,((f,0),(mm,0),(f,1),(mm,1))):a.plot(v[:,u],v[:,2],'k,');a.set_aspect('equal')
    a=ax[4];o=np.concatenate([P[n] for n in P if own.get(n,'x')[:-1] in('clav','scap','hum','ulna','rad','hand','mc1') or own.get(n,'x')[0]=='f' and own[n][:4]!='foot']);a.plot(o[:,1],o[:,2],'k,');a.set_aspect('equal')
    plt.tight_layout();plt.savefig(S+'as/p.png',dpi=55);pickle.dump((G,own),open(S+'as/pose.pkl','wb'))
