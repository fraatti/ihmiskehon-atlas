from reg import *
reg=pickle.load(open('reg.pkl','rb'))
D2=np.radians
# --- posture of the atlas body, expressed in MyoSim coordinates
DO=dict(leg=['hip_flexion_r','hip_adduction_r','hip_rotation_r','knee_angle_r','ankle_angle_r'],arm=['elv_angle_r','shoulder_elv_r','shoulder_rot_r','elbow_flexion_r','pro_sup_r','deviation_r','flexion_r'])
def fit(ds,bs,x0,wt=None):
    lo=[m.jnt_range[jid[k]][0] for k in ds];hi=[m.jnt_range[jid[k]][1] for k in ds]
    lo=[a if a<0 else a-.12 for a in lo]
    def f(x):
        setq(dict(zip(ds,x)));r=[]
        for b in bs: r+=list(Ro.from_matrix(reg[b][0]@d.xmat[bid[b]].reshape(3,3).T).as_rotvec())
        return np.r_[r,.05*np.array(x)]
    s=least_squares(f,np.clip(x0,np.array(lo)+.01,np.array(hi)-.01),bounds=(lo,hi));return dict(zip(ds,s.x)),np.degrees(np.sqrt(np.mean(s.fun[:3*len(bs)]**2)*3))
qL,eL=fit(DO['leg'],['femur_r','tibia_r','calcn_r'],[0,0,0,.05,0])
best=None
for ea in (0,.8,1.5,-.8):
    q,e=fit(DO['arm'],['humerus_r','ulna_r','radius_r','thirdmc_r'],[ea,.2,-ea,.2,-1,0,0])
    if best is None or e<best[1]: best=(q,e)
qA,eA=best
q0={**qL,**qA}
if __name__=='__main__':
    print('leg',{k:round(np.degrees(v),1) for k,v in qL.items()},'err°',round(eL,1));print('arm',{k:round(np.degrees(v),1) for k,v in qA.items()},'err°',round(eA,1))
    setq(q0)
    for b in ['femur_r','tibia_r','calcn_r','patella_r','clavicle_r','scapula_r','humerus_r','ulna_r','radius_r','secondmc_r','thirdmc_r','fifthmc_r']: print(b,round(np.degrees(Ro.from_matrix(reg[b][0]@d.xmat[bid[b]].reshape(3,3).T).magnitude()),1))
    # moving-direction check of each dof on the hand / foot (mm, front = -y, up = +z)
    for k in DO['leg']+DO['arm']:
        b='toes_r' if k in DO['leg'] else 'midph3_r';setq(q0);a=d.xpos[bid[b]].copy();setq({**q0,k:q0[k]+.3});print(k,((d.xpos[bid[b]]-a)*1000).round())
