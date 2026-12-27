# The separate auricle part, trimmed: cheek skin in front of the tragus and beside the lobule is cut off along a rounded border. python3 kapea.py <auricle npz> <out prefix>
import sys,numpy as np,trimesh,igl
from scipy import ndimage as nd
from scipy.interpolate import splprep,splev
from skimage.measure import marching_cubes
from fast_simplification import simplify
from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
import shapely,shapely.geometry as sg
z=np.load(sys.argv[1]);V,F=z['v'].astype(float),z['f'].astype(np.int64)
# front border in the side view (y,z): in front of the helix root and the tragus, then down the crease between cheek and lobule
K=np.array([(-91,1556),(-96.5,1549.5),(-101,1543.5),(-104.6,1537),(-106.2,1530),(-106,1523),(-106.3,1516),(-106,1509),(-104.6,1503.5),(-103,1498.5),(-102.9,1494),(-103,1490.5),(-101.2,1487.6),(-97.5,1484.6),(-93,1482)],float)
t,_=splprep(K.T,s=.6);C=np.array(splev(np.linspace(0,1,300),t)).T;poly=sg.Polygon(np.r_[C,[[-40,1470],[-40,1570]]])
h=.4;lo=V.min(0)-2;n=np.ceil((V.max(0)+2-lo)/h).astype(int);ax=[np.arange(k)*h+l for k,l in zip(n,lo)]
G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3);sd=np.concatenate([igl.signed_distance(g,V,F,igl.SIGNED_DISTANCE_TYPE_PSEUDONORMAL)[0] for g in np.array_split(G,8)]).reshape(n)
Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij');P=shapely.points(Y.ravel(),Z.ravel());c=shapely.distance(sg.LineString(C),P)*np.where(shapely.contains(poly,P),-1,1);c=c.reshape(n[1:])[None]
# the block of tissue behind the lobule is taken off too: the lobule is a flap 5.5 mm thick
O=np.c_[np.full(Y.size,150.),Y.ravel(),Z.ravel()];l,r,_=RM(trimesh.Trimesh(V,F,process=False)).intersects_location(O,np.tile([-1.,0,0],(len(O),1)),multiple_hits=False);H=np.full(Y.size,np.nan);H[r]=l[:,0];H=H.reshape(Y.shape);H=H[tuple(nd.distance_transform_edt(np.isnan(H),return_distances=False,return_indices=True))];H=nd.gaussian_filter(H,3)
u=np.clip((Z-1497)/14,0,1);c2=(H-5.5-26*u*u*(3-2*u))[None]-ax[0][:,None,None]
smax=lambda a,b,k:(lambda w:np.maximum(a,b)+w*w*k/4)(np.maximum(k-np.abs(a-b),0)/k);f=smax(smax(sd,c,3.2),c2,2.)
v,fa,_,_=marching_cubes(np.pad(f,1,constant_values=5.),0.,spacing=(h,)*3);v=v+lo-h;m=trimesh.Trimesh(v,fa,process=True);m=max(m.split(only_watertight=False),key=lambda q:len(q.faces));m.invert() if m.volume<0 else 0
v=np.asarray(m.vertices).copy();A=m.edges_unique;import scipy.sparse as sp;a=sp.coo_matrix((np.ones(2*len(A)),(np.r_[A[:,0],A[:,1]],np.r_[A[:,1],A[:,0]])),(len(v),)*2).tocsr();D=sp.diags(1/np.asarray(a.sum(1)).ravel())@a
d,_,cp=igl.point_mesh_squared_distance(v,V,F)[:3];ci=nd.map_coordinates(np.repeat(c,2,0),[np.zeros(len(v)),(v[:,1]-lo[1])/h,(v[:,2]-lo[2])/h],order=1);c2i=nd.map_coordinates(c2,((v-lo)/h).T,order=1);keep=np.clip((-ci-3.3)/1.5,0,1)*np.clip((-c2i-2.2)/1.,0,1)
v=v+(cp-v)*keep[:,None] # away from the new border the measured surface is kept as it was
for _ in range(15):
    for q in(.5,-.52):v=v+q*(D@v-v)*(1-keep)[:,None]
c0=v.mean(0);v2,f2=simplify((v-c0).astype('f4'),np.asarray(m.faces,'i4'),target_count=20000);m=trimesh.Trimesh(v2+c0,f2,process=True);e=np.sqrt(igl.point_mesh_squared_distance(np.asarray(m.vertices),V,F)[0]);v=np.asarray(m.vertices);N=np.asarray(m.vertex_normals)
print('rajattu',len(v),len(m.faces),'umpinainen',m.is_watertight,'poikkeama mitatusta (yli 5 mm rajasta) p95',np.quantile(e[v[:,1]>-95],.95).round(3))
rng=np.random.default_rng(1);dd=rng.normal(size=(128,3));dd/=np.linalg.norm(dd,axis=1)[:,None];o=np.zeros(len(v));w=np.zeros(len(v));R=RM(m)
for q in dd:c=N@q;i=c>.05;hit=R.intersects_any(v[i]+N[i]*.05,np.repeat(q[None],i.sum(),0));o[i]+=c[i]*~hit;w[i]+=c[i]
O=sys.argv[2];v.astype('<f4').tofile(O+'.v');np.asarray(m.faces).astype('<u4').tofile(O+'.f');np.clip(np.round(N*127),-127,127).astype('i1').tofile(O+'.n');np.round(np.clip(o/w,0,1)*255).astype('u1').tofile(O+'.a')
