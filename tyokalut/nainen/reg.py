from myo import *
from lm import V
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
import pickle
jid={nm(O.mjOBJ_JOINT,j):j for j in range(m.njnt)};adr={k:m.jnt_qposadr[j] for k,j in jid.items()};bid={nm(O.mjOBJ_BODY,b):b for b in range(m.nbody)}
EQ={}
for i in range(m.neq):
    if m.eq_type[i]==2:
        a=nm(O.mjOBJ_JOINT,m.eq_obj1id[i]);b=m.eq_obj2id[i];EQ[a]=(nm(O.mjOBJ_JOINT,b) if b>=0 else None,m.eq_data[i][:5].copy())
def setq(u):
    d.qpos[:]=m.qpos0
    for k,v in u.items(): d.qpos[adr[k]]=v
    for a,(b,c) in EQ.items():
        x=d.qpos[adr[b]] if b else 0; d.qpos[adr[a]]=sum(c[k]*x**k for k in range(5))
    mujoco.mj_kinematics(m,d);mujoco.mj_comPos(m,d)
def mv(b,exclude=()):
    P=[]
    for g in range(m.ngeom):
        if m.geom_bodyid[g]==bid[b] and m.geom_type[g]==7 and nm(O.mjOBJ_MESH,m.geom_dataid[g]) not in exclude:
            i=m.geom_dataid[g];v=m.mesh_vert[m.mesh_vertadr[i]:m.mesh_vertadr[i]+m.mesh_vertnum[i]]
            P.append(v@d.geom_xmat[g].reshape(3,3).T+d.geom_xpos[g])
    return np.concatenate(P)*1000
BO={'pelvis':['right hip bone','left hip bone'],'femur_r':['right femur'],'tibia_r':['right tibia','right fibula'],'patella_r':['right patella'],'calcn_r':['right calcaneus','right cuboid bone','right navicular bone of right foot']+[f'right {x} metatarsal bone' for x in 'first second third fourth fifth'.split()]+['right medial cuneiform bone','right lateral cuneiform bone','right intermediate cuneiform bone'],
 'clavicle_r':['right clavicle'],'scapula_r':['right scapula'],'humerus_r':['right humerus'],'ulna_r':['right ulna'],'radius_r':['right radius'],'thirdmc_r':['right third metacarpal bone'],'secondmc_r':['right second metacarpal bone'],'fifthmc_r':['right fifth metacarpal bone'],'lunate_r':['right lunate'],
 'lumbar5':['fifth lumbar vertebra'],'lumbar1':['first lumbar vertebra'],'3proxph_r':['proximal phalanx of right middle finger'],'midph3_r':['middle phalanx of right middle finger']}
BO['calcn_r'][2]='navicular bone of right foot'
def icp(A,Bv,R0=np.eye(3),fixs=None,it=70):
    rng=np.random.default_rng(0);A=A[rng.permutation(len(A))[:1500]];Bv=Bv[rng.permutation(len(Bv))[:9000]];T=cKDTree(Bv)
    s=fixs or np.linalg.norm(np.ptp(Bv@R0,axis=0))/np.linalg.norm(np.ptp(A,axis=0));R=R0;c=lambda X:(X.max(0)+X.min(0))/2
    t=c(Bv)-s*R@c(A)
    for k in range(it):
        X=s*A@R.T+t;dd,j=T.query(X);w=dd<=np.quantile(dd,.85);a,b=A[w],Bv[j[w]];ma,mb=a.mean(0),b.mean(0)
        U,S_,Vt=np.linalg.svd((b-mb).T@(a-ma));D=np.diag([1,1,np.linalg.det(U@Vt)]);R=U@D@Vt
        if not fixs: s=np.clip((S_*np.diag(D)).sum()/((a-ma)**2).sum(),.75,1.2)
        t=mb-s*R@ma
    dd,_=T.query(s*A@R.T+t);return R,s,t,np.sqrt(np.mean(np.sort(dd)[:int(.9*len(dd))]**2))
if __name__=='__main__':
    U0=dict(hip_flexion_r=0,knee_angle_r=.02,shoulder_elv_r=.2,elbow_flexion_r=.15,pro_sup_r=0.)
    out={}
    for b,names_ in BO.items():
        tgt=np.concatenate([V(n) for n in names_]);best=None
        for ps in ([-1.4,-.7,0] if b in('radius_r','thirdmc_r','secondmc_r','fifthmc_r','lunate_r','3proxph_r','midph3_r') else [0]):
            setq({**U0,'pro_sup_r':ps});r=icp(mv(b),tgt)
            Rb=r[0]@d.xmat[bid[b]].reshape(3,3)   # body orientation in the atlas frame
            pb=r[1]*r[0]@(d.xpos[bid[b]]*1000)+r[2]
            if best is None or r[3]<best[3]: best=(Rb,pb,r[1],r[3],ps,np.degrees(Ro.from_matrix(r[0]).magnitude()))
        out[b]=best;print(b,'scale %.3f rms %.1f mm  rot %.1f°  ps %.1f'%(best[2],best[3],best[5],best[4]))
    pickle.dump(out,open('reg.pkl','wb'))
