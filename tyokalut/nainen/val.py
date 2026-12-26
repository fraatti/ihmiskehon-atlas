# independent check: gravity torques and muscle curves from MuJoCo itself
from mus import *
pairs=dict(eF=('elbow_flexion_r',90),aE=('shoulder_elv_r',90))
def Q(u,k):
    h=1e-3;o=[]
    for s in(1,-1):
        setq({**u,k:u[k]+s*h});b0=bid['clavicle_r'];o.append(sum(m.body_mass[b]*9.81*d.xipos[b][2] for b in range(bid['clavicle_r'],bid['myoarm_l_root'])))
    return (o[0]-o[1])/(2*h)
u=dict(elv_angle_r=np.radians(0),shoulder_elv_r=np.radians(90),shoulder_rot_r=-.12,elbow_flexion_r=.2,pro_sup_r=-1.48)
print('MuJoCo abduct 90 torque Nm (84 kg)',round(Q(u,'shoulder_elv_r'),1),'-> 70 kg',round(Q(u,'shoulder_elv_r')*70/84.27,1))
u=dict(elv_angle_r=-.19,shoulder_elv_r=.02,shoulder_rot_r=-.12,elbow_flexion_r=np.radians(90),pro_sup_r=-1.48)
print('MuJoCo elbow 90 torque Nm -> 70 kg',round(Q(u,'elbow_flexion_r')*70/84.27,2))
i=mujoco.mj_name2id(m,O.mjOBJ_ACTUATOR,'BIClong');lr=m.actuator_lengthrange[i];g=m.actuator_gainprm[i]
for x in np.linspace(lr[0],lr[1],6): print(round(x,3),round(-mujoco.mju_muscleGain(x,0,lr,m.actuator_acc0[i],g[:9])/g[2],3),round(-mujoco.mju_muscleBias(x,lr,m.actuator_acc0[i],g[:9])/g[2],3),'n',round(g[0]+(x-lr[0])/((lr[1]-lr[0])/(g[1]-g[0])),3),g[4:9])
