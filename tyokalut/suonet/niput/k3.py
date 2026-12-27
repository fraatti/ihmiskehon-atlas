# k3.py <out> <dir...>: bones + vessels + nerves (no muscles): knee, shin, chest, thigh
from kuva import *;import kuva
def sc2(d,sysn=('bone','cart','artery','vein','nervep')):
    V=[];Fc=[];K=[];n=0
    for k,p in enumerate(P):
        if p['s'] not in sysn:continue
        x=d.X[sl(k)];V.append(x);Fc.append(tri(k)+n);n+=len(x);K.append(np.tile(COL[p['s']],(len(tri(k)),1)))
    m=trimesh.Trimesh(np.concatenate(V),np.concatenate(Fc),process=False);return m,RMI(m),np.concatenate(K)
if __name__=='__main__':
    R=[]
    for dn in sys.argv[2:]:
        s=sc2(D(dn));R.append(np.hstack([shoot(s,(80,-60,400),260,a,0,nx=400,asp=1.3) for a in(180,90,0)]+[shoot(s,(85,-60,230),330,60,0,nx=400,asp=1.3)]+[shoot(s,(20,-60,1200),420,a,0,nx=400,asp=1.3) for a in (0,150)]))
    Image.fromarray(np.vstack(R)).save(H+'kuvat/'+sys.argv[1])
