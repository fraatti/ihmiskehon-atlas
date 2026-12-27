from rk import *
import json
a=np.fromfile(H+'t/a.bin',np.uint8); print(a.size,len(P)); nv=sum(p['v'] for p in P); print(a.size/nv)
A=a.reshape(nv,-1); IX=json.load(open(H+'t/ix.json'))
for i,p in enumerate(P):
    if p['e']=='L' and (p['id'].startswith('ranne_') or p['id'].startswith('sormi3') or p['id'].startswith('peukalo') or p['id']=='Zd0db5'):
        v,f=raw(i); v=np.array(v,float); u,inv=np.unique(np.round(v,2),axis=0,return_inverse=True); t=trimesh.Trimesh(u,inv.reshape(-1)[f],process=False); q=A[IX[i][0]:IX[i][0]+IX[i][1]].astype(float)
        print(p['id'],'closed',t.is_watertight,'wind',t.is_winding_consistent,'vol %.1f'%t.volume,'area %.0f'%t.area,q.mean(0).round())
