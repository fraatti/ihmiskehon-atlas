from myo import *
mujoco.mj_forward(m,d)
for b in range(m.nbody):
    n=nm(O.mjOBJ_BODY,b)
    if n.endswith('_l'): continue
    g=[nm(O.mjOBJ_MESH,m.geom_dataid[i]) for i in range(m.ngeom) if m.geom_bodyid[i]==b and m.geom_type[i]==7]
    print(b,n,'<',nm(O.mjOBJ_BODY,m.body_parentid[b]),round(m.body_mass[b],2),g[:9])
print('EQ')
for i in range(m.neq):
    if m.eq_type[i]==2:
        a,b=m.eq_obj1id[i],m.eq_obj2id[i]; n=nm(O.mjOBJ_JOINT,a)
        if n.endswith('_l'): continue
        print(n,'=',nm(O.mjOBJ_JOINT,b) if b>=0 else None,m.eq_data[i][:5].round(4))
i=mujoco.mj_name2id(m,O.mjOBJ_ACTUATOR,'BIClong');print(m.actuator_gainprm[i],m.actuator_biasprm[i],m.actuator_lengthrange[i],m.actuator_dyntype[i],m.actuator_gear[i][:2])
