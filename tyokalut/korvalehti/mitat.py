import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kuva import *
z=np.load('poisson24.npz');P=z['P'];S0='/tmp/claude-0/s/453578437598/scratchpad/ulkokorva_skriptit/nyky/'
def mitta(yz):
    b=None
    for a in np.radians(np.arange(-5,35,.5)):
        u=np.array([np.sin(a),np.cos(a)]);p=yz@u;q=yz@[u[1],-u[0]];L=np.ptp(p);W=np.ptp(q)
        if b is None or L>b[0]:b=(L,W,np.degrees(a))
    return np.round(b,1)
P2=P[~((P[:,1]<-8)&(P[:,2]<-33.2))];print('024 pituus,leveys,kulma',mitta(P2[:,1:]))
e=nyky('FMA52780').vertices;e=e[e[:,0]>62];print('nykyinen',mitta(e[:,1:]))
import collections
sk=trimesh.Trimesh(np.fromfile(S0+'FMA7163.v','<f4').reshape(-1,3).astype(float),np.fromfile(S0+'FMA7163.f','<u4').reshape(-1,3).astype(int),process=False)
K=np.load('paa_kerroin.npy');B=lambda u:np.c_[np.ones(len(u)),u,u**2,u[:,:1]*u[:,1:],u[:,:1]**3,u[:,1:]**3]
c=sk.triangles_center;n=np.linalg.norm(c-[72,-90,1520],axis=1)<42;xs=B((c[:,1:]-[-90,1520])/40)@K
y=c[:,1]+(c[:,2]-1520)*.12;kor=n&((c[:,0]>xs+2.2)|((sk.face_normals[:,0]<.15)&n)|(c[:,0]<xs-2.2))&(c[:,1]>-112)&(c[:,1]<-66);v=c[kor];print('ihon oma korva',kor.sum(),v.min(0),v.max(0),mitta(v[:,1:]))
d=np.load('../ulkokorva/tulos/korvalehti_anatominen_L.npz');E=trimesh.Trimesh(d['v'],d['f'],process=False)
# skin that would show inside the outline of the new ear
o=np.c_[np.full(len(c),150.),c[:,1:]];_,ri,_=RM(E).intersects_location(o,np.tile([-1.,0,0],(len(o),1)),multiple_hits=False);al=np.zeros(len(c),bool);al[ri]=1
pois=n&(al|kor);print('ihon kolmioita uuden alla tai omassa korvassa',pois.sum())
np.save('../ulkokorva/tulos/ihon_poistettavat_kolmiot_L.npy',np.where(pois)[0].astype(np.uint32))
sk2=trimesh.Trimesh(sk.vertices,sk.faces[~pois],process=True)
fig,ax=plt.subplots(1,4,figsize=(32,8.5))
for a,dr in zip(ax,[(1,0,0),(.6,-.8,.1),(.5,.85,0),(.8,.1,-.6)]):piirra(a,[E,sk2],[[.87,.69,.59],[.8,.66,.58]],dr,(80,-90,1518),h=95,n=800)
plt.tight_layout();plt.savefig('koe.png',dpi=48)
v=d['v'];q=v[(d['alue']==14)&(d['n'][:,0]>.3)];h=B((q[:,1:]-[-90,1520])/40)@K;print('etureuna suhteessa paan pintaan mm',np.quantile(q[:,0]-h,[0,.25,.5,.75,1]).round(1))
