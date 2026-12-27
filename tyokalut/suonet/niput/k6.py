# k6.py <out> <dirs>: front of the knee with tendons, retinacula and muscles
from k3 import *
R=[]
for dn in sys.argv[2:]:
    s=sc2(D(dn),('bone','cart','artery','vein','lig','muscle'));R.append(np.hstack([shoot(s,(-85,-110,415),130,a,0,nx=520,asp=1.3) for a in(0,40,-40,90)]))
Image.fromarray(np.vstack(R)).save(H+'kuvat/'+sys.argv[1])
