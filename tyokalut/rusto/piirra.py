# quick offline picture of the thumb ligaments: piirra.py <out.png>
from rk import *
import sys; sys.path.insert(0,H+'kirj')
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
from PIL import Image
U=lambda v:np.array(v,float)/np.linalg.norm(v)
def draw(items,ctr,dir_,up,half,W=420):
    z=U(dir_);up=np.array(up,float);y=U(up-up@z*z);x=np.cross(y,z); g=np.linspace(-half,half,W); X,Y=np.meshgrid(g,-g); O=np.array(ctr)+X[...,None]*x+Y[...,None]*y+z*80; O=O.reshape(-1,3)
    m=trimesh.util.concatenate([i[0] for i in items]); own=np.concatenate([np.full(len(i[0].faces),k) for k,i in enumerate(items)]); C=np.array([i[1] for i in items],float)
    r=RI(m); loc,ri,ti=r.intersects_location(O,np.tile(-z,(len(O),1)),multiple_hits=False); im=np.tile([18,45,48.],(len(O),1)); n=m.face_normals[ti]; s=n@U(z+.5*y-.4*x); back=(n@z)<0; c=C[own[ti]]*np.clip(.35+.65*np.clip(s,0,1),0,1)[:,None]; c[back]=[255,0,255]; im[ri]=c; return im.reshape(W,W,3).astype(np.uint8)
if __name__=='__main__':
    J=[z for z in json.load(open(H+'t/siteet.json')) if z['e']=='L']; col=dict(kyynar=(230,70,60),lisa_kyynar=(240,160,60),sade=(70,120,240),lisa_sade=(80,210,230),levy=(110,220,90),tyvi_dorsoradiaali=(230,70,60),tyvi_dorsaali=(240,200,60),tyvi_takavino=(70,120,240),tyvi_etuvino=(110,220,90),tyvi_kyynar=(200,110,230),tyvi_valiside=(80,220,220))
    b=[osa(en(n)) for n in('left first metacarpal bone','proximal phalanx of left thumb','left trapezium','left second metacarpal bone','distal phalanx of left thumb')]
    bo=[(m,(225,212,190)) for m in b]; T=lambda pre:[(trimesh.Trimesh(z['v'],z['f'],process=False),col[z['k']]) for z in J if z['k'].startswith('tyvi')==pre and z['k']!='kapseli']
    kap=[(trimesh.Trimesh(z['v'],z['f'],process=False),(250,250,250)) for z in J if z['k']=='kapseli']
    dm=np.array([.63,-.43,-.65]);uln=np.array([-.56,.63,-.54]);pal=np.array([-.75,-.66,.01]); rows=[]; c=np.mean([z['v'][5] for z in J if not z['k'].startswith('tyvi')],0); rows.append(np.hstack([draw(bo+T(False),c,d,-dm,13) for d in(uln,-uln,pal,uln+pal)]))
    rows.append(np.hstack([draw(bo+T(False)+kap,c,d,-dm,13) for d in(uln-.6*pal,-uln,pal,uln+pal)])); c=[276.5,-125,801.5]; rows.append(np.hstack([draw(bo+T(True),c,d,-dm,14) for d in(-pal,-pal-uln,pal,uln-pal*.3)]))
    Image.fromarray(np.vstack(rows)).save(sys.argv[1])
