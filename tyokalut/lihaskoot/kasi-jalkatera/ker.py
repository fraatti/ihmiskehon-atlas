import json,numpy as np,numba as nb
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter
import os;W=os.environ.get('W','.')+'/m0'
M=json.load(open(W+'/osat.json'));X=np.fromfile(W+'/x').reshape(-1,3);T=np.fromfile(W+'/t','<u4').reshape(-1,3).astype(np.int64)
def mesh(m,X=X): return X[m['v0']:m['v0']+m['v']],T[m['f0']:m['f0']+m['f']]
def vol(v,t): q=v[t];return abs((q[:,0]*np.cross(q[:,1],q[:,2])).sum())/6000
@nb.njit(cache=True)
def _vox(v,t,o,h,n):
    # winding number along z rays, so that overlapping closed pieces count as inside
    C=np.zeros((n[0],n[1],n[2]+1),np.int16)
    for k in range(len(t)):
        a=v[t[k,0]];b=v[t[k,1]];c=v[t[k,2]];d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if d==0: continue
        i0=max(0,int(np.ceil((min(a[0],b[0],c[0])-o[0])/h-.5)));i1=min(n[0]-1,int(np.floor((max(a[0],b[0],c[0])-o[0])/h-.5)))
        j0=max(0,int(np.ceil((min(a[1],b[1],c[1])-o[1])/h-.5)));j1=min(n[1]-1,int(np.floor((max(a[1],b[1],c[1])-o[1])/h-.5)))
        for i in range(i0,i1+1):
            x=o[0]+(i+.5)*h+1.3e-5
            for j in range(j0,j1+1):
                y=o[1]+(j+.5)*h+1.7e-5
                u=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/d;w=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/d
                if u<0 or w<0 or u+w>1: continue
                z=a[2]+u*(b[2]-a[2])+w*(c[2]-a[2]);q=int(np.ceil((z-o[2])/h-.5));q=min(max(q,0),n[2]);C[i,j,q]+=1 if d>0 else -1
    R=np.zeros((n[0],n[1],n[2]),np.bool_)
    for i in range(n[0]):
        for j in range(n[1]):
            s=0
            for q in range(n[2]):
                s+=C[i,j,q];R[i,j,q]=s!=0
    return R
class Grid:
    def __init__(g,lo,hi,h=.5): g.o=np.array(lo,float);g.h=h;g.n=np.ceil((np.array(hi)-g.o)/h).astype(np.int64)
    def vox(g,m,X=X): v,t=mesh(m,X);return _vox(v,t,g.o,g.h,g.n)
    def cm(g): return g.h**3/1000
    def ax(g,k): return g.o[k]+(np.arange(g.n[k])+.5)*g.h
def sdf(m,h): # negative inside
    return ((edt(~m)-edt(m))*h).astype(np.float32) if m.any() else np.full(m.shape,99.,np.float32)
def box(m,X=X): v,_=mesh(m,X);return v.min(0),v.max(0)
HAND=Grid((-330,-172,655),(-212,-85,832));FOOT=Grid((-150,-240,-14),(-46,14,75))
def inside(g): return [m for m in M if (box(m)[1]>g.o).all() and (box(m)[0]<g.o+g.n*g.h).all() and m['e']!='L']
