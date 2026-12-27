# kuva.py <dir> <pose> <out.png> cx cy cz(rest-independent, pelvis frame) width az el [nx] ; az 0 = from the front, 90 = from the body's left
import sys;from lib import *;import trimesh;from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI;from PIL import Image
COL=dict(muscle=(190,60,50),bone=(235,225,190),cart=(150,200,220),lig=(225,225,225),artery=(255,0,0),vein=(0,60,255),nervep=(255,220,0),lymf=(0,200,60),uro=(255,0,255))
_c={}
def scene(d,g,noskin=False):
    X,W=d.X,d.W;V=[];Fc=[];K=[];n=0
    for k,p in enumerate(P):
        if p['s'] in('sense','nerve','tooth') or p['id'] in('FMA70751','FMA71098') or (noskin and k==SKIN):continue
        x=pose(X[sl(k)],W[sl(k)],g);V.append(x);Fc.append(tri(k)+n);n+=len(x);K.append(np.tile((222,184,160) if k==SKIN else COL.get(p['s'],(120,60,120)),(len(tri(k)),1)))
    m=trimesh.Trimesh(np.concatenate(V),np.concatenate(Fc),process=False);return m,RMI(m),np.concatenate(K)
def shoot(sc,c,w,az,el,nx=420,asp=1.):
    m,r,K=sc;a,e=np.radians(az),np.radians(el);f=-np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);u=np.array([np.cos(a),np.sin(a),0]);v=np.cross(u,f);v=v if v[2]>=0 or abs(e)>1.5 else -v;ny=int(nx*asp);gx,gy=np.meshgrid((np.arange(nx)/nx-.5)*w,(.5-np.arange(ny)/ny)*w*asp)
    O=np.array(c)-f*900+gx.reshape(-1,1)*u+gy.reshape(-1,1)*v;h=r.intersects_first(O,np.tile(f,(len(O),1)));im=np.full((len(O),3),250.);q=h>=0;N=np.asarray(m.face_normals)[h[q]];s=np.abs(N@f)*.75+.25;im[q]=K[h[q]]*s[:,None];return im.reshape(ny,nx,3).clip(0,255).astype('u1')
def getpose(n):
    S=syn()
    if n in S:return S[n]
    C,N=clips(1);a=n.split('|');return C[[i for i,x in enumerate(N) if x[0]==a[0] and str(x[1])==a[1] and x[2]==a[2]][0]]
def sheet(d,rows,out,nx=420): # rows: list of lists of (pose, c, w, az, el)
    R=[];c={}
    for row in rows:
        L=[]
        for dd,po,*v in row:
            if (id(dd),po) not in c:c.clear();c[(id(dd),po)]=scene(dd,getpose(po))
            L.append(shoot(c[(id(dd),po)],*v,nx=nx))
        R.append(np.hstack(L))
    Image.fromarray(np.vstack(R)).save(out)
