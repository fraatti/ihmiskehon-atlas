# how far the skin may sink at each node: the local gap between skin and muscle, less 1.5 mm
from geo import *;from scipy.spatial import cKDTree;from scipy.ndimage import gaussian_filter,minimum_filter,distance_transform_edt
z=dict(np.load('mh/kentat.npz'));O=z['O'];h=float(z['h']);n=z['F'].shape[:3];f=np.load('mh/F.npz');A,N=f['V'],f['N']
m=np.concatenate([part(p)[0][::2] for p in P if p['s'] in('muscle','tendon')]);t=cKDTree(A);q,i=t.query(m,distance_upper_bound=60);k=np.isfinite(q);m,q,i=m[k],q[k],i[k]
dep=-np.einsum('ij,ij->i',m-A[i],N[i]);dep=np.where(dep<q*.5,q,dep)          # depth under the skin
lim=np.full(n,np.inf);j=np.round((A[i]-O)/h).astype(int);np.minimum.at(lim,tuple(j.T),dep);kn=np.isfinite(lim);ix=distance_transform_edt(~kn,return_distances=False,return_indices=True);lim=minimum_filter(np.minimum(lim[tuple(ix)],40),3);lim=np.clip(gaussian_filter(lim,.7)-1.5,0,40)
z['L']=lim[...,None];np.savez('mh/kentat.npz',**z);print('limit mm on the skin',np.percentile(lim[tuple(np.round((A-O)/h).astype(int).T)],[5,25,50,75,95]).round(1))
