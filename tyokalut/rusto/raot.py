from lue import *
from scipy.spatial import cKDTree
import igl
PA=[('left femur','left tibia'),('left femur','left patella'),('left femur','left hip bone'),('left humerus','left scapula'),('left humerus','left ulna'),('left humerus','left radius'),('left radius','left ulna'),('left talus','left tibia'),('left talus','left fibula'),('left talus','left calcaneus'),('left talus','navicular bone of left foot'),('left radius','left scaphoid'),('left radius','left lunate'),('left first metacarpal bone','left trapezium'),('left first metacarpal bone','proximal phalanx of left thumb'),('proximal phalanx of left thumb','distal phalanx of left thumb'),('left second metacarpal bone','proximal phalanx of left index finger'),('proximal phalanx of left index finger','middle phalanx of left index finger'),('left first metatarsal bone','proximal phalanx of left big toe'),('left calcaneus','left cuboid bone'),('left scaphoid','left capitate'),('left tibia','left fibula')]
for s in 'left','right':
  for a,b in PA:
    A,B=[osa(en(x.replace('left',s))) for x in(a,b)]
    p,fi=trimesh.sample.sample_surface(A,60000,seed=1); d=igl.signed_distance(np.array(p),np.array(B.vertices,float),np.array(B.faces,np.int64))[0]
    n=A.face_normals[fi]; ar=A.area/60000/100
    q=d[d<8]; print(s[0],a.replace('left ',''),'-',b.replace('left ',''),'min %.2f'%d.min(),'cm2 <0:%.1f <1:%.1f <2:%.1f <3:%.1f <5:%.1f <8:%.1f'%tuple((d<k).sum()*ar for k in(0,1,2,3,5,8)),flush=True)
