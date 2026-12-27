from polvi import *
from rk import *
import pickle
don=pickle.load(open(H+'t/luovuttaja.pkl','rb')); out={}
class M: pass
def donor(k):
    v,f,t,raw=don[k]; m=trimesh.Trimesh(v,f,process=False); return m,t
Z={'fem':('femur',lambda b:(lambda p:p[:,2]<b[0,2]+62)),'tib':('tibia',lambda b:(lambda p:p[:,2]>b[1,2]-55)),'pat':('patella',lambda b:(lambda p:p[:,2]>-1e9))}
for s in 'left','right':
    for k,(en1,c) in Z.items():
        o=osa(en(s+' '+en1)); mir=s=='right'
        if mir: o=trimesh.Trimesh(o.vertices*[-1,1,1],o.faces[:,::-1],process=False)
        cut=c(o.bounds); m,t=donor(k)
        f=register(o,m,cut,k+' '+s)
        V,F=fine(o,cut if k!='tib' else (lambda p:p[:,2]>o.bounds[1,2]-32),1.6)
        q=f(V); d,c2=near(q,m); w,i=cKDTree(m.vertices).query(c2,k=6); th=(t[i]/(w+.2)).sum(1)/(1/(w+.2)).sum(1)
        N=normals(V,F,3); mn=np.array(m.face_normals)[igl.point_mesh_squared_distance(Fl(q),Fl(m.vertices),I64(m.faces))[1]]; th=th*((N@f.r.T*mn).sum(1)>.2)
        A=Lap(F,len(V))
        for _ in range(4): th=A@th
        ar=igl.doublearea(Fl(V),I64(F))/200; ft=th[F].mean(1);print('   area cm2 %.1f mean %.2f'%(ar[ft>.35].sum(),(ar*ft)[ft>.35].sum()/ar[ft>.35].sum()))
        if mir: V=V*[-1,1,1];F=F[:,::-1]
        out[s,k]=(V,F,th,f.s)
pickle.dump(out,open(H+'t/polvi_kuvaus.pkl','wb'))
