# spinal cord from published widths (Frostell 2016) along this body's own vertebral canal; 31 root pairs to their own foramina
from kanava import *
from rakenna import man,tri,sd
import manifold3d as mf
FR='''C1 11.3 8.3 1.6;C2 11.5 8.2 2.2;C3 12 8 3.5;C4 12.8 7.7 3.5;C5 13.3 7.4 3.5;C6 13.1 7 3.3;C7 12.5 6.9 3.2;C8 11.3 6.8 3.4;T1 10.7 6.9 3.6;T2 10 6.9 3.9;T3 9.6 6.8 4.4;T4 9.5 6.6 5;T5 9.2 6.4 5.1;T6 8.7 6.4 5.6;T7 8.4 6.3 5.6;T8 8.3 6.3 5.4;T9 8.6 6.5 5.1;T10 8.6 6.5 4.7;T11 8.3 6.4 4.3;T12 8.2 6.4 3.9;L1 8.6 6.7 3.6;L2 9.1 7.2 2.8;L3 9.4 7.5 2.4;L4 9.3 7.5 2.2;L5 8.8 7.1 1.7;S1 8.4 6.8 1.5;S2 7.1 5.8 1.6;S3 6.3 5.2 1.4;S4 5.5 4.6 1.3;S5 4.7 3.9 .9'''
FR=[(a[0],*map(float,a[1:])) for a in(q.split() for q in FR.split(';'))]
K=np.load('valmis/kanava.npy');K=K[K[:,0]<1460]
WZ=[];WY=[]   # back wall of the vertebral bodies in the midline
for i in VB[7:]:
    sg=trimesh.intersections.mesh_plane(tm(i),[1,0,0],[.3,0,0])[...,1:];b=tm(i).bounds
    bod=[g for g in map(lambda h:Polygon(h.exterior),polygonize(unary_union([LineString(q.round(3)) for q in sg if (abs(q[0]-q[1])>2e-3).any()])))];bod=min(bod,key=lambda g:g.centroid.x)
    z0,z1=bod.bounds[1],bod.bounds[3]
    for z in np.linspace(z0+4,z1-4,5):q=bod.intersection(LineString([(-200,z),(100,z)]));WZ.append(z);WY.append(q.bounds[2])
WY=[y if not(i>=len(WZ)-5 and z>944) else np.nan for i,(z,y) in enumerate(zip(WZ,WY))];o=np.argsort(WZ);WZ=np.array(WZ)[o];WY=np.array(WY)[o];WY[(WZ<960)&(WY<-80)]=np.nan;k_=~np.isnan(WY);WZ,WY=WZ[k_],WY[k_];wall=lambda z:np.interp(z,WZ,WY)
K=K[K[:,0]>1050];K=np.vstack([K,[[z,-.4,wall(z)+8.7,0,0,0] for z in(1040,1025,1010,990,972,955,943,930)]])
Z=np.r_[1486,1480,1470,1461,K[:,0]];X=np.r_[-.5,-.5,-.5,-.5,K[:,1]*.6-.3];Y=np.r_[-67.8,-69.3,-71.6,-73.6,K[:,2]]
o=np.argsort(Z);from scipy.interpolate import UnivariateSpline;from scipy import ndimage as nd
zf=np.arange(895,1486.1,1.);yf=nd.gaussian_filter1d(np.interp(zf,np.r_[895,914,Z[o]],np.r_[-46,-52,Y[o]]),6,mode='nearest');xf=nd.gaussian_filter1d(np.interp(zf,Z[o],X[o]),14,mode='nearest')
ZT=1058.
C=np.c_[xf,yf,zf][::-1];C=C[C[:,2]>=ZT];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];L=s[-1];print('selkäytimen pituus mm',round(L,1),'kärki z',ZT)
fr=np.array([f[3] for f in FR]);fr/=fr.sum();e=np.r_[0,np.cumsum(fr)]*(L-4);mid=(e[1:]+e[:-1])/2
at=lambda q:np.array([np.interp(q,s,C[:,i]) for i in range(3)]).T
sm=lambda c:np.interp(np.arange(0,L+.1,.5),np.r_[0,mid,L-4,L],np.r_[c[0],c,c[-1]*.62,.25])
g=np.arange(0,L+.1,.5);W=nd.gaussian_filter1d(sm([f[1] for f in FR]),8);D=nd.gaussian_filter1d(sm([f[2] for f in FR]),8);W[-9:]=sm([f[1] for f in FR])[-9:];D[-9:]=sm([f[2] for f in FR])[-9:]
w=lambda q:np.interp(q,g,W);d=lambda q:np.interp(q,g,D)
def frame(q):
    t=at(min(q+2,L))-at(max(q-2,0));t/=np.linalg.norm(t);x=np.array([1.,0,0]);x-=t*(x@t);x/=np.linalg.norm(x);y=np.cross(t,x);y*=np.sign(y[1]);return x,y   # y toward the back
# --- cord surface with the deep front fissure and the shallow back groove
th=np.r_[0,.09,.2,.42,.75,1.1,1.45,1.8,2.15,2.5,2.8,3.0];th=np.r_[th,np.pi,2*np.pi-th[:0:-1]];m=len(th)
gr=1-.42*np.exp(-(np.minimum(th,2*np.pi-th)/.1)**2)-.10*np.exp(-((th-np.pi)/.13)**2)
rings=np.r_[np.arange(0,L-6,5.),np.linspace(L-6,L-.3,5)];V=[];F=[]
for q in rings:
    x,y=frame(q);V.append(at(q)+(np.sin(th)*gr*w(q)/2)[:,None]*x-(np.cos(th)*gr*d(q)/2)[:,None]*y)
V=np.vstack(V);n=len(rings)
for a in range(n-1):
    for i in range(m):j=(i+1)%m;F+=[[a*m+i,(a+1)*m+i,(a+1)*m+j],[a*m+i,(a+1)*m+j,a*m+j]]
V=np.vstack([V,at(0)+[0,0,1.2],at(L)]);F+=[[n*m,i,(i+1)%m] for i in range(m)]+[[n*m+1,(n-1)*m+(i+1)%m,(n-1)*m+i] for i in range(m)]
cord=trimesh.Trimesh(V,F,process=False);cord.volume<0 and cord.invert();print('ydin',cord.is_watertight,len(cord.faces),'til ml',round(cord.volume/1000,1))
bone=trimesh.util.concatenate([tm(i) for i in VB]);q=sd(V,bone);print('pienin väli luuhun mm',q.min().round(2),'kärkiä luussa',(q<0).sum(), V[q<.5].round()[:5].tolist())
# --- foramina (z, y, x of the middle): measured with rays through this body's vertebrae
FO=[('C1',1483.5,None),('C2',1470.6,-68.3),('C3',1459.2,0),('C4',1444.8,0),('C5',1429.7,0),('C6',1413.8,0),('C7',1400.5,0),('C8',1389.7,0),('T1',1375.8,-65),('T2',1356,-57),('T3',1335.5,-46.5),('T4',1311,-41),('T5',1284.,-37),('T6',1257,-34.5),('T7',1228.4,-35),('T8',1201,-39),('T9',1173.4,-43),('T10',1143.8,-50),('T11',1114,-58),('T12',1082,-67),('L1',1052.5,-77),('L2',1022,-83.5),('L3',991.5,-81.5),('L4',961,-76),('L5',934,-67)]
SA=dict(S1=(25,-63,886.5),S2=(19.5,-44,874.6),S3=(18.7,-31,860.),S4=(16.5,-31,838.),S5=(5,-19,822.),Co1=(2.5,-18,816.))
can=lambda z:np.array([np.interp(z,zf,xf),np.interp(z,zf,yf),z]) if z>=896 else np.array([0,np.interp(z,[815,845,868,885,896],[-19,-20,-26,-40,-47]),z])
wi=lambda z:np.interp(z,[815,870,900,940,1000,1060,1170,1230,1330,1380,1480],[2.5,3.2,5.5,7.5,8,7.5,7.,6.6,6.6,8.2,8.6]) # half width available inside the sac
def tube(p,r,k=6,cap=True):
    p=np.asarray(p,float);r=np.broadcast_to(r,(len(p),)) if np.ndim(r)==0 else np.asarray(r);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;u=np.cross(t[0],[.3,.9,.1]);V=[];F=[];n=len(p)
    for a in range(n):
        u=u-t[a]*(u@t[a]);u/=np.linalg.norm(u);v_=np.cross(t[a],u);c=2*np.pi*np.arange(k)/k;V.append(p[a]+r[a]*(np.cos(c)[:,None]*u+np.sin(c)[:,None]*v_))
    V=np.vstack(V+[p[:1],p[-1:]])
    for a in range(n-1):
        for i in range(k):j=(i+1)%k;F+=[[a*k+i,a*k+j,(a+1)*k+j],[a*k+i,(a+1)*k+j,(a+1)*k+i]]
    F+=[[n*k,(i+1)%k,i] for i in range(k)]+[[n*k+1,(n-1)*k+i,(n-1)*k+(i+1)%k] for i in range(k)];T_=trimesh.Trimesh(V,F,process=False);T_.volume<0 and T_.invert();return man(T_)
from scipy.interpolate import CubicSpline,PchipInterpolator
def spl(p,n):
    p=np.asarray(p,float);q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];k=np.r_[True,np.diff(q)>.3];return PchipInterpolator(q[k],p[k])(np.linspace(0,q[-1],n))
sub=[tm(i).vertices for i in(1133,1134,1176,1177,1178,1179)];sub=np.vstack(sub)
SID={1:[],-1:[]};CA=[];SEG={f[0]:(mid[i],e[i],e[i+1]) for i,f in enumerate(FR)};SEG['Co1']=(L-3.5,L-4,L-3);info=[];axes={}
NM2=[f[0] for f in FO]+list(SA);cau=set(NM2[NM2.index('L2'):])
for a,nm in enumerate(NM2):
    q=SEG[nm][0];lev='CTLS'.find(nm[0]);big=1.25 if nm in('C5','C6','C7','C8','L3','L4','L5','S1') else 1.
    for sx in(1,-1):
        x,y=frame(q)
        if nm in SA:fo=np.array(SA[nm])*[sx,1,1]+[0,0,0];di=np.array([sx*.5,-.6,-.6]);di/=np.linalg.norm(di);gc=can(min(SA[nm][2]+14,905) if nm not in('S5','Co1') else SA[nm][2]+10)*[1,1,1];gan=gc+(fo-gc)*.55
        else:
            z=FO[a][1];cc=can(z)
            if nm[0]=='C' and a>=2:di=np.array([sx*.75,-.66,-.12]);fo=cc+np.array([sx*.66,.75,0])*[1,1,1]*np.interp(a,[2,7],[4.2,7.5])+di*13
            elif nm=='C1':di=np.array([sx*.95,.25,-.05]);fo=cc+[sx*13,1.5,0]
            elif nm=='C2':di=np.array([sx*.95,-.05,-.1]);fo=np.array([sx*14,FO[a][2],z])
            else:di=np.array([sx*.93,0 if nm[0]=='T' else -.15,-.3]);fo=np.array([sx*(12.5 if nm[0]=='T' else 14.5),wall(z)+(4.5 if nm[0]=='T' else 5.5),z]);
            di/=np.linalg.norm(di)
            if a>1:   # the middle of the free opening
                oz,oy=np.meshgrid(np.arange(-5,5.1,1),np.arange(-3,5.1,1));of=np.c_[0*oz.ravel(),oy.ravel(),oz.ravel()];ts=np.arange(-5,9,1.5);Q=(fo+of[:,None]+di*ts[:,None]).reshape(-1,3);b_=trimesh.util.concatenate([tm(i) for i in VB[max(0,a-2):a+1]]);dq=sd(Q,b_).reshape(len(of),-1);sc=np.minimum(dq,2.6).min(1)-.02*(np.abs(of)**2).sum(1)*.3;fo=fo+of[sc.argmax()]
            gan=fo
        rr={'C':(.65,.8,1.9,1.55),'T':(.45,.55,1.45,1.05),'L':(.75,.9,2.6,1.9),'S':(.65,.8,2.2,1.6)}[nm[0] if nm!='Co1' else 'S'];rr=np.array(rr)*(big if nm!='S1' else 1.15)
        if nm in('S4','S5','Co1'):rr=rr*[.7,.7,.45,.5]
        parts=[];ends=[]
        for kind,(sy,r0) in enumerate(((-1,rr[0]),(1,rr[1]))): # front root, back root
            st=at(q)+x*sx*w(q)/2*(.62 if kind==0 else .74)+y*sy*d(q)/2*(.74 if kind==0 else .62);z1=gan[2]+(4 if gan[2]<st[2]-8 else 0)
            path=[st-(x*sx*.5+y*sy*.4)*.6, st+(x*sx*.6+y*sy*.35)*.9]
            if z1<st[2]-7:
                m_=max(3,int((st[2]-z1)/22)+2)
                for zq in np.linspace(st[2]-5,z1+1.5,m_):
                    c=can(zq);h=wi(zq);u=np.clip((st[2]-zq)/45,0,1);ordx=.92 if nm not in cau else np.interp(zq-gan[2],[0,25,90],[.98,.8,.30+.5*(1-(NM2.index(nm)-21)/9)])
                    path.append(c+[sx*h*ordx, sy*np.interp(zq,[815,900,1000,1100],[.8,1.5,3.2,2.6])*(.55 if kind==0 else 1.)+ (0 if nm not in cau else 1.2*np.sin(NM2.index(nm)*2.1)),0])
            off=np.array([0,sy*rr[2]*.55,-sy*0-(.7*rr[2] if kind==0 else 0)]);path.append(gan+off*(1 if kind==0 else .2)-di*rr[2]*1.6);
            if kind==0:path+= [gan+off,gan+di*rr[2]*1.9]
            else:path+=[gan-di*rr[2]*.8]
            path=np.array(path);n_=min(26,max(7,int(np.linalg.norm(np.diff(path,axis=0),axis=1).sum()/5)+4));p_=spl(path,n_);parts.append(tube(p_,r0,5));axes[nm,sx,kind]=p_
        G=tube([gan+di*rr[2]*u for u in(-1.75,-1.5,-.8,0,.8,1.5,1.9)],rr[2]*np.array([.42,.62,.93,1.,.88,.7,.6]),8)
        end=gan+di*(10 if nm[0]!='S' and nm!='Co1' else 1.);k=np.argmin(np.linalg.norm(sub-end,axis=1));dist=np.linalg.norm(sub[k]-end)
        if nm in SA:end=fo+di*2.5
        elif dist<9 and np.sign(sub[k][0])==sx:end=sub[k]
        N=tube(spl([gan+di*rr[2]*1.3,(gan+di*rr[2]*1.3+end)/2+di*.6,end],5),rr[3],7)
        if nm in cau:CA+=parts;SID[sx].append(G+N)
        else:SID[sx].append(parts[0]+parts[1]+G+N)
        info.append((nm,sx,at(q).round(1).tolist(),gan.round(1).tolist(),round(float(dist),1)))
fil=tube(spl([at(L-1.5),can(1000)+[0,2,0],can(930),can(890),can(868)],16),np.linspace(.6,.45,16),5);CA.append(fil)
def join(ms):r=[m.to_mesh64() for m in ms];o=np.cumsum([0]+[len(a.vert_properties) for a in r]);return trimesh.Trimesh(np.vstack([np.asarray(a.vert_properties)[:,:3] for a in r]),np.vstack([np.asarray(a.tri_verts).astype('i8')+b for a,b in zip(r,o)]),process=False)
R={1096:cord,1100:join(CA),1101:join(SID[1]),1102:join(SID[-1])}
for i,t in R.items():np.savez(f'valmis/s_{i}.npz',v=t.vertices,f=t.faces);print(i,len(t.vertices),len(t.faces),t.is_watertight,[len(tm(i).faces)])
for i in range(0,len(info),2):print(info[i][0],'jaokkeen z',info[i][2][2],'aukon z',info[i][3][2],'ero',round(info[i][2][2]-info[i][3][2]),'punokseen',info[i][4],info[i+1][4])
B2=trimesh.util.concatenate([tm(i) for i in VB])
for i in(1100,1101,1102):
    q=sd(R[i].vertices,B2);print(i,'luun sisällä % ',round(100*(q<-.3).mean(),1),'syvin',q.min().round(1),'z',np.unique((R[i].vertices[q<-.8][:,2]/5).round()*5)[:40])
hz=[(nm,round(float(np.interp(SEG[nm][0],s,C[:,2])))) for nm in('C5','C6','L2','L3','S1')];print(hz)
