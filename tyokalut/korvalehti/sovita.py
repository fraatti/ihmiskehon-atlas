import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kuva import *;from scipy.spatial import cKDTree
e=nyky('FMA52780');s=nyky('FMA7163');L=e.submesh([np.where(e.triangles_center[:,0]>0)[0]],append=True);z=np.load('poisson24.npz');P=z['P'][::40];N=z['N'][::40]
def osu(m,yz,x0=150):
    O=np.array([[x0,*q] for q in yz],float);l,r,t=RM(m).intersects_location(O,np.tile([-1.,0,0],(len(O),1)),multiple_hits=False);o=np.full((len(O),3),np.nan);o[r]=l;return o
M=trimesh.Trimesh(z['v'],z['f'],process=False)
A=osu(M,[(3,33),(19,12),(-10,-31),(-17,2),(-12,8),(-5,-17)]);B=osu(L,[(-92,1541),(-78,1524),(-98,1489),(-106,1513),(-99,1519),(-98,1500)]);print(A,B)
def umey(a,b,sc=None):
    ma,mb=a.mean(0),b.mean(0);u,d,v=np.linalg.svd((b-mb).T@(a-ma));D=np.diag([1,1,np.linalg.det(u@v)]);R=u@D@v;k=np.trace(np.diag(d)@D)/((a-ma)**2).sum() if sc is None else sc;return k,R,mb-k*R@ma
# lateral visible surface of the present ear
g=np.stack(np.meshgrid(np.arange(-112,-72,.5),np.arange(1484,1548,.5)),-1).reshape(-1,2);V=osu(L,g);V=V[~np.isnan(V[:,0])];V=V[V[:,0]>62];tv=cKDTree(V)
def icp(sc,it=200):
    k,R,T=umey(A,B,sc)
    for n in range(it):
        x=k*P@R.T+T;d,j=tv.query(x);e2,j2=cKDTree(x).query(V);q=d<np.quantile(d,.85);a=np.r_[P[q],np.repeat(P[j2],1,0)];b=np.r_[V[j[q]],V];k,R,T=umey(a,b,sc)
    x=k*P@R.T+T;d=tv.query(x)[0];d2=cKDTree(x).query(V)[0];ang=np.degrees(np.arccos((np.trace(R)-1)/2))
    print('skaala',round(k,3),'kierto',round(ang,1),'siirto',T.round(1),'virhe skannaus->nykyinen ka/med/p95',d.mean().round(2),np.median(d).round(2),np.quantile(d,.95).round(2),'nykyinen->skannaus',d2.mean().round(2),np.median(d2).round(2),np.quantile(d2,.95).round(2),x.min(0).round(1),x.max(0).round(1));return k,R,T,d.mean(),np.median(d),np.quantile(d,.95),d2.mean(),np.median(d2),np.quantile(d2,.95)
O={}
for n,sc in(('vapaa',None),('mitattu',1.)):
    r=icp(sc);O[n]=dict(s=float(r[0]),R=r[1].tolist(),T=r[2].tolist(),virhe=[float(x) for x in r[3:]])
json.dump(O,open('sovitus.json','w'))
h=osu(s,[(-112,1515),(-105,1515),(-125,1515),(-65,1515),(-60,1515),(-108,1540),(-90,1560),(-60,1540),(-110,1495),(-90,1485),(-65,1495),(-125,1490)]);print('iho x',h.round(1))
fig,ax=plt.subplots(2,4,figsize=(24,12))
for r,n in enumerate(O):
    o=O[n];w=M.copy();q=z['q'];w=M.submesh([np.where(q[M.faces].max(1)<.9)[0]],append=True);w.apply_transform(np.vstack([np.c_[o['s']*np.array(o['R']),o['T']],[0,0,0,1]]))
    for c,d in enumerate([(1,0,0),(1e-6,-1,0),(.6,-.8,0),(.6,.8,0)]):piirra(ax[r,c],[w,L,s],[[.85,.68,.58],[.9,.3,.3],[.6,.7,.9]],d,(80,-92,1515),h=90)
plt.tight_layout();plt.savefig('sov.png',dpi=50)
