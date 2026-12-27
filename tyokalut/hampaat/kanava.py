# vertebral canal: centre + free widths at each level; foramina = where rays to the side do not meet bone
from lue import *
from shapely.geometry import Polygon,Point,LineString;from shapely.ops import unary_union,polygonize;from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
VB=[4,5,6,7,8,9,10,194,195,196,197,199,200,201,202,0,1,2,3,11,12,13,14,15];NM=['C%d'%i for i in range(1,8)]+['T%d'%i for i in range(1,13)]+['L%d'%i for i in range(1,6)]
if __name__=='__main__':
    C=[]
    for i,nm in zip(VB,NM):
        t=tm(i);b=t.bounds;R=[]
        for z in np.arange(b[0,2]+.5,b[1,2],1.):
            sg=trimesh.intersections.mesh_plane(t,[0,0,1],[0,0,z+.0037])
            if len(sg)<3:continue
            sg=sg[...,:2].round(4);fs=list(polygonize(unary_union([LineString(q) for q in sg if (q[0]!=q[1]).any()])))
            for h in fs:
                h=Polygon(h.exterior)
                rp=h.representative_point()
                if h.area>120 and h.area<900 and abs(h.centroid.x)<6:
                    # inside bone or hole? test by containment
                    if not t.contains([[rp.x,rp.y,z+.0037]])[0]:R.append((z,h.centroid.x,h.centroid.y,h.area,h.bounds[2]-h.bounds[0],h.bounds[3]-h.bounds[1]))
        R=np.array(R)
        if len(R):
            c=R.mean(0);C.append((nm,*c));print(nm,b[:,2].round(),R[0,0],R[-1,0],c.round(1).tolist(),'min',R[:,3:].min(0).round(1))
        else:print(nm,b[:,2].round(),'-')
    np.save('valmis/kanava.npy',np.array([c[1:] for c in C]));json.dump([c[0] for c in C],open('valmis/kanava.json','w'))
    # foramina
    K=np.array([c[1:] for c in C]);zs=K[::-1,0];bone=trimesh.util.concatenate([tm(i) for i in VB+[20]]);r=RM(bone)
    zz=np.arange(925,1475,.6);cy=np.interp(zz,zs,K[::-1,2]);from scipy import ndimage as nd
    for sx in(1,-1):
        dy=np.arange(-24,14,.6);O=np.array([[0,cy[a]+d,z] for a,z in enumerate(zz) for d in dy]);h=~r.intersects_any(O+[sx*4,0,0],np.tile([sx*1.,0,0],(len(O),1)));h=h.reshape(len(zz),-1);l,k=nd.label(nd.binary_opening(h,iterations=2))
        F=[]
        for q in range(1,k+1):
            w=np.argwhere(l==q);F.append((zz[w[:,0]].mean(),(cy[w[:,0]]+dy[w[:,1]]).mean(),len(w)*.36,np.ptp(zz[w[:,0]]),np.ptp(dy[w[:,1]])))
        F=[f for f in F if f[2]>8];print(sx,len(F));[print(' ',[round(float(x),1) for x in f]) for f in sorted(F,reverse=True)]
