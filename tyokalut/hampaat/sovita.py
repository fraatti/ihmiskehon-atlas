# 1. brings the measured inside (dentine core W and pulp Q) of every tooth type into this body's own tooth: scale + pose, then a smooth deformation outer surface -> outer surface
import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/tark/hampaat');from verk import *;import json,trimesh
from lue import tm,ham,T,H
from skimage.measure import marching_cubes
def vm(m,U,s=1.):
    q=nd.gaussian_filter(np.pad(m.astype('f4'),4),s);v,f,_,_=marching_cubes(q,.5);M=trimesh.Trimesh(((v-4)*U)[:,::-1]*[1,-1,1],f,process=True);M=max(M.split(only_watertight=False),key=lambda x:len(x.faces))
    if M.volume<0:M.invert()
    return M
def dec_(M,n):
    if len(M.faces)<=n:return M
    v,f=fs.simplify(M.vertices.astype('f4'),M.faces.astype('i4'),target_count=n,agg=4);return trimesh.Trimesh(v,f,process=True)
def one(sd,ul,k):
    N=max(tm(ham(sd,ul,k)).split(only_watertight=False),key=lambda x:len(x.faces));N.volume<0 and N.invert()
    if ul=='lower' and k in('central_incisor','lateral_incisor','second_molar'):
        z=np.load(H+f'../tark/hampaat/valmis/muovattu_{sd}_{ul}_{k}.npz');W=trimesh.Trimesh(z['v_hammasluu'],z['f_hammasluu'].astype(int));Q=trimesh.Trimesh(z['v_ydin'],z['f_ydin'].astype(int));K=trimesh.Trimesh(z['v_kuori'],z['f_kuori'].astype(int));r={}
        W=max(W.split(only_watertight=False),key=lambda x:abs(x.volume));W.volume<0 and W.invert()
    else:
        import sys as _s;_a=_s.argv[1];_s.argv[1]='/tmp/claude-0/s/453578437598/scratchpad/tark/hampaat';import tee;_s.argv[1]=_a
        z=np.load(H+f'seg/{ul}_{k}.npz');U=float(z['U']);t,E,P_=z['t'],z['E'],z['P'];K,W,Q=dec_(vm(t,U,1.5),9000),dec_(vm(t&~E,U,1.2),12000),dec_(vm(P_,U,.8),4000)
        mir=(sd=='left')!=(k=='lateral_incisor')     # measured: right side teeth, lateral incisor from the left side
        if mir:
            for m in(K,W,Q):m.vertices[:,0]*=-1;m.invert()
        A,B=trimesh.sample.sample_surface(K,2500,seed=1)[0],trimesh.sample.sample_surface(N,2500,seed=2)[0];best=None;s0=np.ptp(B[:,2])/np.ptp(A[:,2])
        for a in(-35,-15,0,15,35):
            for b in(-15,0,15):
                R=trimesh.transformations.euler_matrix(np.radians(b),0,np.radians(a))[:3,:3];o=icp(A[::3],B[::3],s0,R,B.mean(0)-s0*R@A.mean(0),30)
                if best is None or o[3]<best[3]:best=o
        s,R,t_,rms=icp(A,B,*best[:3],80)
        for m in(K,W,Q):m.vertices=s*m.vertices@R.T+t_
        e0=err(K,N);X=tee.morph(K,N,[K.vertices,W.vertices,Q.vertices])
        for m,x in zip((K,W,Q),X):m.vertices=x
        r=dict(skaala=round(float(s),3),kierto_ast=round(float(np.degrees(np.arccos((np.trace(R)-1)/2))),1),ero_ennen=e0)
    r['ero_jalkeen']=err(K,N);r.update(til=round(float(N.volume)),W=round(float(W.volume)),Q=round(float(Q.volume),1),kiinni=[bool(W.is_watertight),bool(Q.is_watertight)])
    np.savez(H+f'valmis/s_{sd}_{ul}_{k}.npz',Nv=N.vertices,Nf=N.faces,Wv=W.vertices,Wf=W.faces,Qv=Q.vertices,Qf=Q.faces);print(sd,ul,k,json.dumps(r),flush=True);return r
if __name__=='__main__':
    import multiprocessing as mp
    J=[(s,u,k) for s in('right','left') for u in('upper','lower') for k in T]
    if len(sys.argv)>1:J=[j for j in J if j[1]==sys.argv[1] and j[0]==sys.argv[2]]
    with mp.Pool(2) as p:R=p.starmap(one,J)
    json.dump({'_'.join(j):r for j,r in zip(J,R)},open(H+f'valmis/sov_{sys.argv[1]}_{sys.argv[2]}.json','w'),indent=1)
