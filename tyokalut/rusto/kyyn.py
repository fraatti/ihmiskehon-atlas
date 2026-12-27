from tee_sarana import *
def setup(s,e,x):
    hi,ui=en(s+' humerus'),en(s+' ulna');H_,U=osa(hi),osa(ui);a0,p0=jt('ulna'+e,'eF'+e)
    fc,gm,a,p,rm=hinge(H_,U,a0,p0,5.5); a=a*np.sign(a[0])*x # lateral
    v=np.array(H_.vertices);lg=np.linalg.svd(v-v.mean(0),full_matrices=False)[2][0];lg*=np.sign(lg[2]); up=lg-lg@a*a;up/=np.linalg.norm(up);an=np.cross(a,up);an*=np.sign(-an[1])
    return H_,a,p,up,an
if __name__=='__main__':
    H_,a,p,up,an=setup('left','L',1); print(a.round(2),p.round(1),up.round(2),an.round(2))
    q,fi=trimesh.sample.sample_surface(H_,400000,seed=0);q=np.array(q);w=q-p;X=w@a;U_=w@up;A_=w@an;r=np.hypot(U_,A_);th=np.degrees(np.arctan2(A_,U_))%360; N=H_.face_normals[fi]
    k=(r<26); rn=((N@up)*U_+(N@an)*A_)/r
    print('x\\th',' '.join('%5d'%t for t in range(0,360,30)))
    for x0 in range(-26,30,3):
        print('%4d'%x0,' '.join((lambda s:('%5.1f'%np.percentile(r[s],60) if s.sum()>4 else '   . '))(k&(abs(X-x0)<1.5)&(abs((th-t+180)%360-180)<8)&(rn>.3)) for t in range(0,360,30)))
