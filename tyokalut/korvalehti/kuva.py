import numpy as np,trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
def nz(v):return v/np.linalg.norm(v)
def nyky(i,S='/tmp/claude-0/s/453578437598/scratchpad/ulkokorva_skriptit/nyky/'):
    return trimesh.Trimesh(np.fromfile(S+i+'.v','<f4').reshape(-1,3).astype(float),np.fromfile(S+i+'.f','<u4').reshape(-1,3).astype(int),process=True)
def piirra(ax,ms,cols,d,c,h=80,n=420,smooth=True,up=(0,0,1.),wire=False):
    # d: from target toward the camera
    d=nz(np.array(d,float));r=nz(np.cross(up,d));u=np.cross(d,r);g=(np.arange(n)+.5)/n*h-h/2;X,Y=np.meshgrid(g,g)
    O=np.array(c)+X.reshape(-1,1)*r+Y.reshape(-1,1)*u+d*100;I=np.ones((n*n,3));Z=np.full(n*n,1e9)
    for m,co in zip(ms,cols):
        tri=RM(m);loc,ir,it=tri.intersects_location(O,np.tile(-d,(len(O),1)),multiple_hits=False)
        if not len(ir):continue
        z=(O[ir]-loc)@d
        if smooth:
            b=trimesh.triangles.points_to_barycentric(m.triangles[it],loc);N=(m.vertex_normals[m.faces[it]]*b[:,:,None]).sum(1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
        else:N=m.face_normals[it]
        back=(N@d)<0;L=nz(d*.6+np.array(up)*.7-r*.5);s=.25+.75*np.clip(np.abs(N@L) if 0 else N@L,0,1)
        C=co[it] if np.ndim(co)==2 and len(co)==len(m.faces) else np.tile(np.array(co,float),(len(it),1))
        C=C*s[:,None];C[back]=[.8,.2,.8]*np.array([.6])if 0 else C[back]*.5+np.array([.3,0,.3])
        k=z<Z[ir];I[ir[k]]=C[k];Z[ir[k]]=z[k]
    ax.imshow(I.reshape(n,n,3).clip(0,1),origin='lower',extent=[-h/2,h/2,-h/2,h/2]);ax.axis('off')
