from k3 import *
R=[]
for dn in sys.argv[2:]:
    s=sc2(D(dn));c=(82,-60,400);R.append(np.hstack([shoot(s,c,160,a,0,nx=420,asp=1.4) for a in(180,140,90,220,0)]))
Image.fromarray(np.vstack(R)).save(H+'kuvat/'+sys.argv[1])
