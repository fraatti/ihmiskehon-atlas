# the lump of finger ligaments: for each joint the capsule, the two side ligaments and the palmar plate
from rk import *
import re
FI={'index finger':2,'middle finger':3,'ring finger':4,'little finger':5}; OR={2:'second',3:'third',4:'fourth',5:'fifth'}
OUT={}
for pid,e,s,x in(('Z601a6','L','left',1),('Z93cc5','R','right',-1)):
    i=next(i for i,p in enumerate(P) if p['id']==pid); v,fa=raw(i); v=np.array(v,float)*[x,1,1]; u,inv=np.unique(np.round(v,2),axis=0,return_inverse=True); t=trimesh.Trimesh(u,inv.reshape(-1)[fa],process=False); C=trimesh.graph.connected_components(t.face_adjacency,nodes=np.arange(len(fa)),min_len=1); mid=v[fa].mean(1)
    g=lambda n:(lambda m:trimesh.Trimesh(np.array(m.vertices)*[x,1,1],m.faces,process=False))(osa(en(n)))
    J={}
    for f,n in FI.items():
        B=[g(f'{s} {OR[n]} metacarpal bone'),g(f'proximal phalanx of {s} {f}'),g(f'middle phalanx of {s} {f}'),g(f'distal phalanx of {s} {f}')]
        for q,(a,b) in enumerate(zip(B,B[1:])): c=near(b.centroid[None],a)[1][0]; c=(c+near(c[None],b)[1][0])/2; J[n,q]=(c,a,b)
    # directions of the hand: towards the thumb and to the palm
    m2,m5=g(f'{s} second metacarpal bone').centroid,g(f'{s} fifth metacarpal bone').centroid; fl=osa(next(i for i,p in enumerate(P) if p['n'].startswith('Sormien syvä koukistaja') and p['e']==e)).vertices*[x,1,1]; keys=list(J); JC=np.array([J[k][0] for k in keys]); rows=[]
    for c in C:
        m=mid[c].mean(0); k=keys[np.linalg.norm(JC-m,axis=1).argmin()]; j,a,b=J[k]; ax=b.centroid-a.centroid; ax/=np.linalg.norm(ax); rad=(m2-m5); rad-=rad@ax*ax; rad/=np.linalg.norm(rad); near_=fl[np.linalg.norm(fl-j,axis=1).argsort()[:15]].mean(0)-j; pal=near_-near_@ax*ax; pal-=pal@rad*rad; pal/=np.linalg.norm(pal); w=m-j; rows.append([k,len(c),w@rad,w@pal,w@ax,np.ptp(mid[c],0).round(1),c])
    print(pid)
    for r in sorted(rows,key=lambda r:(r[0],-r[1])):
        if r[1]>=20: print(r[0],r[1],'rad %.1f pal %.1f ax %.1f'%tuple(r[2:5]),r[5])
