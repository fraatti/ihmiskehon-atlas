from luku import *;from sisa import *
import pickle
a=lue('site','tyo')
for n,(L,R) in dict(sciatic=('Z88161','Z7bc02'),tibial=('Z897ab','Z7aac8'),cfibular=('Zddff7','Z2e294'),radial=('Z3f89a','Zcc5f9'),axillary=('Z9deb4','Z6e3d7'),mcn=('Zb3888','Z405eb'),saphenous=('Zef1d7','Z1ccb4')).items():
    for i,S in((L,'L'),(R,'R')):
        v,f=a.D[i];l=kompo(v,f);nv=pickle.load(open(f'osat/{n}_{S}.pkl','rb'))[0];t=cKDTree(nv);o=[]
        for c in np.unique(l):
            ff=f[l==c];q=v[np.unique(ff)];x=q[ff-ff] if 0 else v[ff];A=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1).sum()/2;V=abs(np.einsum('ij,ij->i',x[:,0]-q.mean(0),np.cross(x[:,1]-q.mean(0),x[:,2]-q.mean(0))).sum()/6);d=t.query(q)[0]
            o.append((round(V),int(q[:,2].min()),int(q[:,2].max()),round(4*V/A,1),round(float(np.median(d)),1),round(float(d.min()),1)))
        print(n,S,i,len(o),sorted(o,reverse=True)[:7])
