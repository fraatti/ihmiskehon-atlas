"""a small fold is opened: python oikaise.py id x,y,z [mm] (right side place): Laplacian there, both sides"""
import sys;I=sys.argv[1];p=[float(q) for q in sys.argv[2].split(',')];R=float(sys.argv[3]) if len(sys.argv)>3 else 4;from siisti_apu import *;import scipy.sparse as sp
v=V[I];f=F[I];u,k=np.unique(v.round(3),axis=0,return_inverse=True);k=k.ravel();e=k[f];E=np.r_[e[:,[0,1]],e[:,[1,2]],e[:,[2,0]]];A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(u),)*2).tocsr();A=((A+A.T)>0).astype(float);D=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
w=np.exp(-((u-np.array(p))**2).sum(1)/R**2)[:,None];x=u.copy()
for r in range(12): x+=.5*w*(D@x-x)
j=L[(B[I]['n'],'L')];off=OFF['hand' if u[:,2].mean()>500 else 'foot'];save(I,x[k]);save(j,x[k]*MIR-off);print('siirtymä enintään %.2f'%np.linalg.norm(x-u,axis=1).max())
