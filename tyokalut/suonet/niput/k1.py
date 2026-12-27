from kuva import *;d=D(sys.argv[1]);S=[]
for p in ('syn kasi 145/90','syn kasi 145/0','ojentajat|0|skin'):
    p=p.replace('syn ','');S.append([(d,p,(0,-40,1400),900,a,0) for a in (0,90,180)]+[(d,p,(150,-60,1350),420,30,-10)])
sheet(d,S,H+'kuvat/'+sys.argv[2])
