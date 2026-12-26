import myo_sim,mujoco,numpy as np
m=myo_sim.load_model('myofullbody')
if hasattr(m,'compile'): m=m.compile()
d=mujoco.MjData(m)
nm=lambda t,i:mujoco.mj_id2name(m,t,i)
O=mujoco.mjtObj
if __name__=='__main__':
    mujoco.mj_forward(m,d)
    print(m.nq,m.nv,m.nu,m.neq, 'keys',m.nkey, 'mass',m.body_mass.sum())
    for j in range(m.njnt):
        n=nm(O.mjOBJ_JOINT,j)
        if n.endswith('_l') or 'left' in n: continue
        print(j,n,nm(O.mjOBJ_BODY,m.jnt_bodyid[j]),m.jnt_type[j],np.degrees(m.jnt_range[j]).round(1),d.xanchor[j].round(3),d.xaxis[j].round(2),sep=' | ')
    print([nm(O.mjOBJ_ACTUATOR,i) for i in range(m.nu) if not nm(O.mjOBJ_ACTUATOR,i).endswith('_l')])
