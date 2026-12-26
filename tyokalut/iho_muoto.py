# reads raw/*.v (iho_pura.mjs), writes raw/*.v2 and vanha.bin: hair fitted to the scalp, closed lips, old-age relief of the face, normals of the aged shape
from lue import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from scipy.ndimage import gaussian_filter1d
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
g=lambda x,s:np.exp(-.5*(x/s)**2)
def weld(P,f):
    u,i=np.unique(P.round(2),axis=0,return_inverse=True);i=i.ravel();return i,i[f],len(u)
def lap(ft,n):
    e=np.unique(np.sort(np.r_[ft[:,[0,1]],ft[:,[1,2]],ft[:,[2,0]]],1),axis=0);e=e[e[:,0]!=e[:,1]];G=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();return diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))@G
def nrm(P,ft,i,n): # smooth normals over welded vertices
    Q=np.zeros((n,3));Q[i]=P;c=np.cross(Q[ft[:,1]]-Q[ft[:,0]],Q[ft[:,2]]-Q[ft[:,0]]);v=np.zeros((n,3));[np.add.at(v,ft[:,k],c) for k in range(3)];return (v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-9))[i]
ha,HP,HN,HD,HW,HX=rd(H);hf=tri(H);sa,P,N,D,W,_=rd(S);sf=tri(S);iw,ft,nw=weld(P,sf);L=lap(ft,nw);w2=np.zeros(nw,int);w2[iw]=np.arange(len(iw))
sm=lambda v,k,m=None:(lambda q:[q:=(L@q if m is None else q+(L@q-q)*m[w2][:,None]) for _ in range(k)][-1])(v[w2])[iw]
P0=P.copy();s=np.sign(P[:,0]);ax=abs(P[:,0]);y=P[:,1];z=P[:,2]
# ---------------- lips meet along one smooth line; what lies behind it stays behind it
import scipy.sparse.csgraph as cg
box=(ax<30)&(y>1450)&(y<1488)&(z>158);idx=np.flatnonzero(box[w2]);mp=np.full(nw,-1);mp[idx]=np.arange(len(idx));q=P[w2][idx]
e=mp[ft];e=e[(e>=0).all(1)];E=np.r_[e[:,[0,1]],e[:,[1,2]],e[:,[2,0]]];GG=coo_matrix((np.linalg.norm(q[E[:,0]]-q[E[:,1]],axis=1)+1e-6,E.T),shape=(len(idx),)*2).tocsr();GG=GG.maximum(GG.T)
near=lambda p:np.argmin(np.linalg.norm(q-p,axis=1))
gx=np.arange(-30,30.1,.5);gy=np.arange(1450,1488.1,.5);front=np.full((len(gx),len(gy)),-1e9)
for t in q[e]: # height map of what is seen from the front
    a,b,c_=t;dt=(b[1]-c_[1])*(a[0]-c_[0])+(c_[0]-b[0])*(a[1]-c_[1])
    if np.cross(b-a,c_-a)[2]<=0 or abs(dt)<1e-9: continue
    I=np.flatnonzero((gx>=t[:,0].min()-.3)&(gx<=t[:,0].max()+.3));J=np.flatnonzero((gy>=t[:,1].min()-.3)&(gy<=t[:,1].max()+.3))
    if not len(I) or not len(J): continue
    X_,Y_=np.meshgrid(gx[I],gy[J],indexing='ij');u1=((b[1]-c_[1])*(X_-c_[0])+(c_[0]-b[0])*(Y_-c_[1]))/dt;u2=((c_[1]-a[1])*(X_-c_[0])+(a[0]-c_[0])*(Y_-c_[1]))/dt;u3=1-u1-u2;o=np.minimum(np.minimum(u1,u2),u3)>-.08
    zz=np.minimum(u1*a[2]+u2*b[2]+u3*c_[2],t[:,2].max());B=front[np.ix_(I,J)];front[np.ix_(I,J)]=np.where(o,np.maximum(B,zz),B)
fz=front[np.clip(np.round((q[:,0]+30)*2).astype(int),0,len(gx)-1),np.clip(np.round((q[:,1]-1450)*2).astype(int),0,len(gy)-1)]
SE=1467.4;out=(q[:,2]>fz-.45)|(abs(q[:,1]-SE)>9)|(abs(q[:,0])>28.5)
Gb=(GG>0).astype(float);out=out&(Gb@out.astype(float)>0);tr=out&(Gb@(~out).astype(float)>0)&(abs(q[:,1]-SE)<6)
# an inner patch must hang on the seam: wrongly hidden bits of the front (under the lower lip) are given back
_,lb=cg.connected_components(coo_matrix(GG.multiply(0*GG)) if 0 else (lambda M:M)(diags((~out).astype(float))@Gb@diags((~out).astype(float))),directed=False)
for l in np.unique(lb[~out]):
    m_=(lb==l)&~out
    if m_.sum()<12 or abs(np.median(q[m_][:,1])-SE)>8: out[m_]=True
tr=out&(Gb@(~out).astype(float)>0)&(abs(q[:,1]-SE)<6)
seam=np.array([np.median(q[tr&(abs(q[:,0]-x)<3)][:,1]) if (tr&(abs(q[:,0]-x)<3)).sum()>3 else np.nan for x in gx]);ok=~np.isnan(seam);seam=np.interp(gx,gx[ok],seam[ok]);seam=gaussian_filter1d((seam+seam[::-1])/2,6)
zs=np.array([np.percentile(q[tr&(abs(q[:,0]-x)<3)][:,2],40) if (tr&(abs(q[:,0]-x)<3)).sum()>3 else np.nan for x in gx]);ok=~np.isnan(zs);zs=np.interp(gx,gx[ok],zs[ok]);zs=gaussian_filter1d((zs+zs[::-1])/2,6)
print('mouth line',seam[::12].round(1),zs[::12].round(1),'edge',tr.sum(),'x',q[tr][:,0].min(),q[tr][:,0].max(),'inner',(~out).sum())
ys=np.interp(q[:,0],gx,seam);zl=np.interp(q[:,0],gx,zs);up=q[:,1]>ys;Q=q.copy();Q[tr,1]=ys[tr];Q[tr,2]=zl[tr];Lb=diags(1/np.maximum(np.asarray(Gb.sum(1)).ravel(),1))@Gb
near_=out&~tr&(abs(q[:,1]-ys)<6)&(abs(q[:,0])<27);wo=diags(out.astype(float));Lo=Gb@wo;Lo=diags(1/np.maximum(np.asarray(Lo.sum(1)).ravel(),1))@Lo
for _ in range(4): Q[near_]=.5*Q[near_]+.5*(Lo@Q)[near_] # the lips round off evenly towards the line
inn=~out;Q[inn,2]=np.minimum(Q[inn,2],zl[inn]-4);Q[inn,1]=np.where(q[inn,1]>ys[inn],np.maximum(Q[inn,1],ys[inn]+.4),np.minimum(Q[inn,1],ys[inn]-.4))
V=P[w2].copy();V[idx]=Q;P=V[iw];print('lips moved',(np.linalg.norm(P-P0,axis=1)>.05).sum(),np.linalg.norm(P-P0,axis=1).max());INN=np.zeros(nw,bool);INN[idx[~out]]=True;INN=INN[iw];TR=np.zeros(nw,bool);TR[idx[tr]]=True;TR=TR[iw]
# ---------------- scalp as a radius around an axis
def par(P):
    c=np.c_[0*P[:,0],np.minimum(P[:,1],1560),0*P[:,0]+90];r=P-c;R=np.linalg.norm(r,axis=1);u=r/R[:,None];return c,R,u,np.c_[u*70,c[:,1]]
head=(P[:,1]>1440)&(P[:,1]<1700);ear=(ax>56)&(z>66)&(z<118)&(y>1478)&(y<1566);sc_=head&~ear&(z<185);_,R1,_,K1=par(P[sc_]);keep=R1>30;sci=np.flatnonzero(sc_)[keep];T1=cKDTree(K1[keep]);R1=R1[keep]
c,R,u,K=par(HP);dd,j=T1.query(K,k=8);w=1/(dd+1.5)**2;r0=(R1[j]*w).sum(1)/w.sum(1);h=R-r0;print('hair height',np.percentile(h,[0,5,25,50,75,95,100]).round(1))
inner=((HN*u).sum(1)<-.1)&(h<12);foot=c+u*r0[:,None]
cov=cKDTree(foot[inner]).query(P[sci])[0]<4.5;
wc=np.zeros(nw,bool);wc[iw[sci[~cov]]]=True;ek=wc[ft].sum(1)>=2;fe=ft[ek];E=np.r_[fe[:,[0,1]],fe[:,[1,2]],fe[:,[2,0]]];E=E[wc[E].all(1)];_,lb=cg.connected_components(coo_matrix((np.ones(len(E)),E.T),shape=(nw,nw)),directed=False)
bg=np.bincount(lb[wc]).argmax();cov=lb[iw[sci]]!=bg # holes in the inner side of the shell do not count
unc=sci[~cov];de=cKDTree(P[unc]).query(foot)[0];print('scalp covered',cov.sum(),'inner',inner.sum())
rim=ss(2.5,17,de);h2=np.where(inner,-2.,np.clip(h,0,40)*.62*rim*(.35+.65*ss(0,26,de))-1.3*(1-ss(3,9,de)));iH,fH,nH=weld(HP,hf);LH=lap(fH,nH);x=np.zeros(nH);x[iH]=h2
xi=np.zeros(nH,bool);xi[iH]=inner
for _ in range(3): x=np.where(xi,x,.55*x+.45*(LH@x)) # calmer locks
h2=x[iH];de2=cKDTree(P[ear]).query(c+u*(r0+h2)[:,None])[0];h2=np.where((HP[:,1]<1562)&(h2>-1.3),(h2+1.3)*ss(3,11,de2)-1.3,h2);HP2=c+u*(r0+h2)[:,None];HN2=nrm(HP2,fH,iH,nH);off=u*(h2+1.3)[:,None];off[inner]=0
wrp(ha,HP2);wrn(ha,HN2);o=np.c_[off[:,0],-off[:,2],off[:,1]];ha[:,12:15]=np.round(np.clip(o/KI,-127,127)).astype(np.int8).view(np.uint8);ha[:,11]=np.round(255*ss(2.5,15,de));ha.tofile(f'raw/{H}.v2');np.save('raw/hp2.npy',HP2);print('new height',np.percentile(h2,[5,50,95,100]).round(1))
# skin under hair: order of loss in the free byte, none elsewhere
root=np.zeros(len(P));t=cKDTree(foot[~inner]);dd,j=t.query(P[sci],k=10);nx=HX[~inner][j].mean(1);ds=np.where(cov,cKDTree(P[unc]).query(P[sci])[0],-cKDTree(P[sci[cov]]).query(P[sci])[0]);root[sci]=(.35+.65*nx)*ss(-2.5,8,ds);do=cKDTree(HP).query(P)[0];wa=ss(34,20,do)*(P[:,1]>1430)*~ear;sa[:,7]=np.round(sa[:,7]*(1-wa)+wa*np.maximum(sa[:,7],232));root=sm(root[:,None],3).ravel();root[(root<.02)|ear]=0;sa[:,15]=np.round(255*np.clip(root,0,1))
# ---------------- old-age relief (millimetres at 85)
y=P[:,1];z=P[:,2];cw=np.zeros(len(P));cw[sci]=cov;cw=sm(cw[:,None],4).ravel();D=D*(1-cw)[:,None]
m=(ax<36)&(y>1448)&(y<1486)&(z>150);D1=D.copy();t=cKDTree(P[m]);dd,j=t.query(P[m],k=min(220,m.sum()));w=g(dd,6)+1e-9;Dm=(D[m][j]*w[...,None]).sum(1)/w.sum(1)[:,None];f=ss(36,29,ax[m])*ss(1448,1454,y[m])*ss(1486,1480,y[m]);D1[m]+=(Dm-D[m])*f[:,None];D=D1 # both lips move together
F=ss(95,125,z)*(y>1400)*(~INN);A=np.zeros(len(P));V=np.zeros((len(P),3)) # A along the normal, V free
ysP=np.interp(P[:,0],gx,seam)
def curve(pts): # signed distance (outwards +) and position along a face line given for the left side
    a=np.array(pts,float);t=np.linspace(0,1,60);C=np.c_[np.interp(t,np.linspace(0,1,len(a)),a[:,0]),np.interp(t,np.linspace(0,1,len(a)),a[:,1])];C[:,0]=gaussian_filter1d(C[:,0],4,mode='nearest');C[:,1]=gaussian_filter1d(C[:,1],4,mode='nearest')
    d,j=cKDTree(C).query(np.c_[ax,y]);tg=np.gradient(C,axis=0)[j];r=np.c_[ax,y]-C[j];return np.where(tg[:,0]*r[:,1]-tg[:,1]*r[:,0]>0,d,-d),t[j]
d,t=curve([(17.5,1497),(22,1489),(27,1480),(31,1470)]);e=ss(0,.12,t)*ss(1,.8,t);A+=F*e*(-2.3*g(d,1.9)+3.0*g(d-6,4.2)*(d>-2)) # nasolabial
d,t=curve([(29,1464),(31,1456),(31.5,1446)]);e=ss(0,.1,t)*ss(1,.6,t);A+=F*e*(-2.0*g(d,1.8)+2.1*g(d-6,4.)) # marionette
A+=F*4.2*g(ax-43,8)*g(y-1438,8)*ss(118,135,z);V[:,1]-=F*4.*g(ax-43,9)*g(y-1438,9);A-=F*1.6*g(ax-27,5)*g(y-1431,6) # jowl and the dip before it
e=1510.5-.012*(ax-29)**2*-1;A+=F*(2.2*g(y-(1515.5+.018*(ax-29)**2),2.8)*g(ax-29,11)-2.0*g(y-(1508.5+.02*(ax-33)**2),2.2)*g(ax-29,11)) # bag under the eye, groove below
A+=F*1.1*g(ax-36,9)*g(y-1539,3.2);V[:,1]-=F*2.8*g(ax-38,11)*g(y-1543,6) # hooding, outer brow sinks
A-=F*2.6*g(ax-50,8)*g(y-1482,12)+2.8*g(ax-68,9)*g(y-1556,13)*ss(100,120,z)*(y>1400) # hollow cheek and temple
A-=F*.9*g(ax,1.6+0*ax)*0
lip=F*ss(27,20,ax);V[:,1]-=lip*np.clip(y-ysP,-9,9)*.24*g(y-ysP,5);A-=lip*1.0*(g(y-ysP-4,3)+g(y-ysP+4,3)) # thinner lips
nk=(y<1428)&(y>1330)&(z>60)&(ax<60);A+=nk*(2.4*g(ax-13-(1420-y)*.05,3.2)-1.3*g(ax-6,3))*ss(1335,1360,y)*ss(1428,1412,y) # neck bands
V[:,1]-=2.5*g(ax,26)*g(y-1424,8)*ss(100,125,z)*(z<176);A=sm(A[:,None],1).ravel()
dA=np.linalg.norm(A[:,None]*N+V,axis=1);print('relief max',dA.max());D=D+A[:,None]*N+V
m=(y>1400)&(z>60);D=np.where(m[:,None],sm(D,2),D) # even out the fitted shape on the head
j=np.flatnonzero(TR);Dg=np.array([(D[j]*g(P[j,0]-x,2.5)[:,None]).sum(0)/(g(P[j,0]-x,2.5).sum()+1e-9) for x in gx]);Dx=np.stack([np.interp(P[:,0],gx,Dg[:,k]) for k in range(3)],1);w=(ax<29)*(z>155)*g(y-ysP,1.3);w[TR]=1;w[INN]=1;D=D+(Dx-D)*w[:,None];D[INN,2]-=1 # the lips stay shut
D=np.clip(D,-27,27);dv=np.c_[D[:,0],-D[:,2],D[:,1]];sa[:,12:15]=np.round(np.clip(dv/KI,-127,127)).astype(np.int8).view(np.uint8)
# the chin and the lower lip hang on the jaw, so they follow the head (group 8), not the neck: the mouth stays shut when the neck bends
wt=np.fromfile(f'raw/{S}.w',np.uint8).reshape(-1,8).copy();tg=ss(1416,1436,P0[:,1])*ss(85,125,P0[:,2])*(P0[:,1]<1560);hw=((wt[:,:4]==8)*wt[:,4:]).sum(1)/255.;j=np.flatnonzero(tg>hw)
nb=np.where(wt[:,:4]==7,wt[:,4:],0).sum(1)
for k in j:
    o=[(b,v) for b,v in zip(wt[k,:4],wt[k,4:].astype(float)) if b!=8 and v>0];t_=sum(v for _,v in o);h_=round(tg[k]*255);r_=255-h_;q_=[(8,h_)]+([(b,int(v/t_*r_)) for b,v in o[:3]] if t_ else []);q_[0]=(8,255-sum(v for _,v in q_[1:]));q_+=[(0,0)]*(4-len(q_));wt[k]=[b for b,_ in q_]+[v for _,v in q_]
wt.tofile(f'raw/{S}.w2');print('chin follows the head',len(j))
n0=nrm(P0,ft,iw,nw);n1=nrm(P,ft,iw,nw);n2=nrm(P+D,ft,iw,nw);ch=np.linalg.norm(P-P0,axis=1)>.02;ch=(L@(L@ch[w2].astype(float)))[iw]>0;N2=N.copy();N2[ch]=n1[ch];wrp(sa,P);wrn(sa,N2);sa[~ch,:6]=np.fromfile(f'raw/{S}.v',np.uint8).reshape(-1,16)[~ch,:6];sa[~ch,8:11]=np.fromfile(f'raw/{S}.v',np.uint8).reshape(-1,16)[~ch,8:11];sa.tofile(f'raw/{S}.v2')
dn=np.c_[sm(n2-n1,1),0*A];dn=np.round(np.clip(dn*1.35,-1,1)*127).astype(np.int8);dn.tofile('site/data/vanha.bin');print('normal change',np.abs(dn).max(),len(dn)*4)
np.savez('raw/uusi.npz',P=P,D=D,N=N2)

bb,BP,*_=rd('FMA71098');dd,j=cKDTree(P).query(BP,k=4);DB=D[j].mean(1);v=np.c_[DB[:,0],-DB[:,2],DB[:,1]];bb[:,12:15]=np.round(np.clip(v/KI,-127,127)).astype(np.int8).view(np.uint8);bb.tofile(f'raw/FMA71098.v2') # eyebrows sink with the skin under them
