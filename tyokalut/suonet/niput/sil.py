# do the old bridges carry sensible distances? compare jumps of the value over edges
from lib import *;d=D('d0')
for k,p in enumerate(P):
    if p.get('silta') and p['s'] in('artery','vein','nervep'):
        f=tri(k);r=d.raw[sl(k)][:,12:14].copy().view('<u2').ravel().astype(float)/10;x=d.X[sl(k)];e=np.unique(np.sort(np.vstack([f[:,:2],f[:,1:]]),1),axis=0);b=np.abs(r[e[:,0]]-r[e[:,1]])>np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1)*4+30
        if b.any():print(nm(k),b.sum(),'viimeisistä pisteistä',(np.unique(e[b])>.8*len(x)).mean())
