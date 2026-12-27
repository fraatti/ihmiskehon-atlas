import sys,os;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'/tmp/claude-0/s/453578437598/scratchpad/ulkokorva_kirjastot']
from kuva import *;from yhteis import *
import pymeshlab as ml;from scipy.spatial import cKDTree
i=sys.argv[1];a=lue(f'../ulkokorva/audioear/{int(i):03d}/left.ply');P=np.c_[a['x'],a['y'],a['z']].astype(float);N=np.c_[a['nx'],a['ny'],a['nz']].astype(float)
A=np.array([[-1,0,0],[0,0,1],[0,1,0]],float);P=P@A.T;N=N@A.T;N/=np.linalg.norm(N,axis=1)[:,None]+1e-9 # lateral +x, back +y, up +z
t=cKDTree(P);d,j=t.query(P,k=13);md=d[:,1:].mean(1);cons=np.einsum('ij,ikj->ik',N,N[j]).mean(1);k=(md<np.median(md)*4)&(cons>.6);print('pisteita',len(P),'pidetty',k.sum(),'pistevali mm',np.median(d[:,1]).round(3))
P,N=P[k],N[k];s=ml.MeshSet();s.add_mesh(ml.Mesh(vertex_matrix=P,v_normals_matrix=N));s.generate_surface_reconstruction_screened_poisson(depth=9,samplespernode=4.,pointweight=2.,preclean=True)
m=s.current_mesh();M=trimesh.Trimesh(m.vertex_matrix(),m.face_matrix(),process=True);print(len(M.faces),M.is_watertight,M.volume,M.bounds)
q=cKDTree(P).query(M.vertices)[0];e=np.abs(np.sqrt(__import__("igl").point_mesh_squared_distance(P[::400],np.asarray(M.vertices),np.asarray(M.faces).astype(np.int64))[0]));print('pinta vs mittauspisteet mm: med',np.median(e).round(3),'p95',np.quantile(e,.95).round(3))
np.savez(f'poisson{i}.npz',v=M.vertices,f=M.faces,q=q,P=P,N=N)
T=M.submesh([np.where(q[M.faces].max(1)<.9)[0]],append=True);C=sorted(T.split(only_watertight=False),key=lambda c:-len(c.faces));print([len(c.faces) for c in C[:5]]);T=C[0]
co=[.85,.68,.58];fig,ax=plt.subplots(2,4,figsize=(20,10));[piirra(ax[0,x],[T],[co],d,(0,0,0)) for x,d in enumerate([(1,0,0),(.6,-.8,0),(.6,.8,0),(-1,0,0)])];[piirra(ax[1,x],[M],[co],d,(0,0,0)) for x,d in enumerate([(1,0,0),(.6,-.8,0),(.7,0,-.7),(-1,0,0)])];plt.tight_layout();plt.savefig(f'p{i}.png',dpi=55)
