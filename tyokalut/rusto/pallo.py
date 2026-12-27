from lue import *
def sph(P):
    A=np.c_[2*P,np.ones(len(P))];x=np.linalg.lstsq(A,(P**2).sum(1),rcond=None)[0];return x[:3],np.sqrt(x[3]+x[:3]@x[:3])
def robust(m,c,r,cond=None,n=40000,tol=1.0,it=40):
    p,fi=trimesh.sample.sample_surface(m,n,seed=0);p=np.array(p);N=m.face_normals[fi]
    for i in range(it):
        d=np.linalg.norm(p-c,axis=1);k=(abs(d-r)<max(tol,4-i*.3))&((((p-c)*N).sum(1)*(cond or 1))/d>.85); c,r=sph(p[k])
    return c,r,k.mean()*m.area/100,np.std(d[k]-r)
if __name__=='__main__':
  for s,x in('left',1),('right',-1):
    f=osa(en(s+' femur'));h=osa(en(s+' hip bone')); c,r,a,e=robust(f,np.array([x*78.,-88,822]),24.); print(s,'femoral head',c.round(1),'r %.2f'%r,'area on sphere %.1f'%a,'rms %.2f'%e)
    c2,r2,a2,e2=robust(h,c,r+2,-1); print('   acetabulum',c2.round(1),'r %.2f'%r2,a2.round(1),e2.round(2),'offset',(c2-c).round(2))
    hu=osa(en(s+' humerus'));sc=osa(en(s+' scapula')); c,r,a,e=robust(hu,np.array([x*155.,-75,1322]),24.);print('   humeral head',c.round(1),'r %.2f'%r,a.round(1),e.round(2)); c2,r2,a2,e2=robust(sc,c,r+2,-1);print('   glenoid',c2.round(1),r2.round(2),a2.round(1),e2.round(2))
