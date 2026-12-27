# the gums get a hole for every tooth: before, the gum surface ran through the teeth and showed in the cut faces
from luu import *
for u,i in(('upper',1187),('lower',1188)):
    t=tm(i);print(i,P[i]['id'],t.is_watertight,len(t.faces),P[i]['f1']//3,t.volume,len(t.split()));G=man(t);print(G.status(),G.volume())
    if str(G.status()).endswith('NoError') or 'No error' in str(G.status()):
        S_=mf.Manifold()
        J=trimesh.util.concatenate([trimesh.Trimesh(z['v'],z['f'],process=False) for z in [np.load(f'valmis/leuka_{k}.npz') for k in((156,157) if u=='upper' else(146,))]])
        for q in load(u):O=simp(q['O'].vertices,q['O'].faces,260,.2);S_=S_+man(trimesh.Trimesh(O.vertices+O.vertex_normals*.06,O.faces,process=False))
        K=(G-S_);print('palat',[round(c.volume(),1) for c in K.decompose()][:20]);K=tri(K.simplify(.05),2.);print(len(K.faces),K.is_watertight,K.volume);np.savez(f'valmis/ien_{i}.npz',v=K.vertices,f=K.faces)
        s=trimesh.sample.sample_surface(J,60000,seed=1)[0];d=sd(s,t);print('luuta ikenen alueella ulkona',(d>0).mean())
