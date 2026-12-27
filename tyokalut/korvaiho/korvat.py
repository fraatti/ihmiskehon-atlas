# The solid part "Korvat" (FMA52780): the trimmed measured auricles, 0.45 mm under the skin so that the two never fight. python3 korvat.py <tmp folder>
import sys,json,numpy as np,igl,trimesh
from scipy.spatial import cKDTree
from fast_simplification import simplify
T=sys.argv[1];v=np.fromfile(T+'/kapea.v','<f4').reshape(-1,3).astype(float);f=np.fromfile(T+'/kapea.f','<u4').reshape(-1,3);a=np.fromfile(T+'/kapea.a','u1');c=v.mean(0)
x,g=simplify((v-c).astype('f4'),f.astype('i4'),target_count=7000);m0=trimesh.Trimesh(x+c,g,process=True);VV,FF,NN,AA=[],[],[],[];o=0
for s,sd in((1,'L'),(-1,'R')):
    z=np.load(f'{T}/iho_{sd}.npz');K=trimesh.Trimesh(z['v'],z['f'],process=False);V=np.asarray(m0.vertices)*[s,1,1];F=np.asarray(m0.faces)[:,::s];n0=np.asarray(trimesh.Trimesh(V,F,process=False).vertex_normals);V=V-.45*n0
    for _ in range(3):
        d2,fi,cp=igl.point_mesh_squared_distance(V,np.asarray(K.vertices),np.asarray(K.faces).astype(np.int64))[:3];b=igl.barycentric_coordinates(cp,*[np.asarray(K.vertices)[K.faces[fi,i]] for i in range(3)]) if hasattr(igl,'barycentric_coordinates') else trimesh.triangles.points_to_barycentric(K.triangles[fi],cp);n=(K.vertex_normals[K.faces[fi]]*b[:,:,None]).sum(1);n/=np.linalg.norm(n,axis=1)[:,None];h=((V-cp)*n).sum(1);k=(h>-.35)&(np.sqrt(d2)<9);V[k]=cp[k]-.42*n[k]
    import scipy.sparse as sp
    e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),)*2).tocsr();P=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
    for _ in range(12): # small folds left by the offset are ironed out
        t=trimesh.Trimesh(V,F,process=False);b=(t.face_normals*t.vertex_normals[F].mean(1)).sum(1)<.6
        if not b.any():break
        i=np.unique(F[b]);V[i]+=.6*((P@V)[i]-V[i])
    print('taitoksia',int(b.sum()));print(sd,'siirretty ihon alle',int(k.sum()),'ulkona',int((h[k]>.0).sum()));VV.append(V);FF.append(F+o);o+=len(V);NN.append(np.asarray(trimesh.Trimesh(V,F,process=False).vertex_normals));AA.append(a[cKDTree(v*[s,1,1]).query(V)[1]])
np.vstack(VV).astype('<f4').tofile(T+'/korvat.v');np.vstack(FF).astype('<u4').tofile(T+'/korvat.f');np.round(np.vstack(NN)*127).astype('i1').tofile(T+'/korvat.n');np.concatenate(AA).tofile(T+'/korvat.a')
