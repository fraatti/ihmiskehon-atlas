# joint surfaces found by moving the opposite bone through the measured range of motion about a fitted axis
from rk import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
def rot(ax,pt,ang,X): return (Ro.from_rotvec(ax*ang).as_matrix()@(X-pt).T).T+pt
def frame(a):
    a=a/np.linalg.norm(a);b=np.cross(a,[0.3,.5,.8]);b/=np.linalg.norm(b);return a,b,np.cross(a,b)
def axisfit(facet,head,ax0,p0,angs,free=1.):
    """the hinge axis that keeps the facet at an even distance from the head over the arc angs (radians, relative to rest)"""
    hp=np.array(trimesh.sample.sample_surface(head,60000,seed=2)[0]);T=cKDTree(hp);a0,b,c=frame(np.array(ax0,float)); d0=T.query(facet)[0]
    def un(x): a=a0+x[0]*b*.3+x[1]*c*.3;a/=np.linalg.norm(a);return a,p0+x[2]*b*3+x[3]*c*3
    def f(x):
        a,p=un(x);r=[]
        for g in angs: r.append(T.query(rot(a,p,g,facet))[0]-d0)
        return np.r_[np.concatenate(r)/np.sqrt(len(facet)),.15*x*free]
    s=least_squares(f,np.zeros(4),diff_step=.02,loss='soft_l1');a,p=un(s.x);return a,p,np.sqrt(np.mean(f(s.x)[:-4]**2)*len(facet))
def sweep(V,facet,ax,pt,angs):
    d=np.full(len(V),1e9)
    for g in angs: d=np.minimum(d,cKDTree(rot(ax,pt,g,facet)).query(V)[0])
    return d
def facing(m,other,g,cos=.3,n=30000):
    p,fi=trimesh.sample.sample_surface(m,n,seed=3);p=np.array(p);N=np.array(m.face_normals[fi]);d,c=near(p,other);u=(c-p)/np.maximum(d,1e-6)[:,None];k=(d<g)&(((u*N).sum(1)>cos)|(d<.6));return p[k],d[k]
