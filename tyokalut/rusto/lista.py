from lue import *
import igl
# what lies near the joint surfaces: menisci in donor vs model heights
fe=osa(en('left femur'));ti=osa(en('left tibia'))
for x in (55,60,65,80,88,96):
    for y in (-80,-70,-60):
        def hit(m,up):
            from polvi import trimesh as T
            rm=__import__("trimesh.ray.ray_pyembree",fromlist=["x"]).RayMeshIntersector(m);l=rm.intersects_location([[x,y,300 if not up else 430]],[[0,0,1 if not up else -1]])[0];return l[:,2] if len(l) else np.array([np.nan])
        a=hit(ti,True).max();b=hit(fe,False).min();print(x,y,'tibia top %.1f femur bottom %.1f gap %.1f'%(a,b,b-a))
