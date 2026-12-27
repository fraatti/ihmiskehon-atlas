# k7.py <out> <dirs>: rib bundles and the leg from behind
from k3 import *
R=[]
for dn in sys.argv[2:]:
    s=sc2(D(dn));R.append(np.hstack([shoot(s,(75,-60,1190),90,a,b,nx=440,asp=1.3) for a,b in((150,0),(90,0),(200,-25))]+[shoot(s,(85,-50,280),170,a,0,nx=440,asp=1.3) for a in(180,60)]))
Image.fromarray(np.vstack(R)).save(H+'kuvat/'+sys.argv[1])
