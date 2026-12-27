# measured checks of the finished skin: parts inside it, holes, hair-free zone
import json,numpy as np,igl
S='/tmp/claude-0/s/453578437598/scratchpad/as/';V=np.fromfile(S+'t.bin','<f4').reshape(-1,3).astype(float);F=np.fromfile(S+'t.idx','<u4').reshape(-1,3).astype(np.int64);P={n:(V[a:a+k],F[fa:fa+f]) for n,a,k,fa,f in json.load(open(S+'t.json'))}
v,f=P['skin'];print('iho',len(v),len(f),'indeksit ok',f.max()<len(v))
for n,(q,_) in P.items():
    if n=='skin':continue
    w=igl.fast_winding_number(v,f,q) if hasattr(igl,'fast_winding_number') else igl.winding_number(v,f,q);d=np.sqrt(igl.point_mesh_squared_distance(q,v,f)[0]);out=w<.5;print(f'{n:32s} ulkona {out.sum():4d}/{len(q)}  pisin ylitys {d[out].max() if out.any() else 0:.1f} mm')
new=f[(f>=64475).any(1)];e=np.sort(np.concatenate([new[:,[0,1]],new[:,[1,2]],new[:,[2,0]]]),1);u,c=np.unique(e,axis=0,return_counts=True);rim=np.unique(u[c==1]);print('uuden ihon reunapisteitä',len(rim),'joista vartalon ihon ulkopuolella',(igl.fast_winding_number(v,f[(f<64475).all(1)],v[rim])<.5).sum(),'; yli kahden kolmion särmiä',(c>2).sum())
