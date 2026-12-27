# kylki.py <dirs>: order from above in the rib bundles: vein, artery, nerve. Share of the course (behind the armpit line) where the order holds
import re,sys;from verkko import *
def cen(X,rx,s):
    r=[]
    for k,p in enumerate(P):
        if p['s']==s and re.search(rx,p['n']):r.append(graph([k],X,link=0.)['C'])
    return np.vstack(r)
for dn in sys.argv[1:]:
    X=D(dn).X;v,a,n=[cen(X,'^Kylkiväli',s) for s in('vein','artery','nervep')]
    for nm_,p,q in(('laskimo valtimon yläpuolella',v,a),('valtimo hermon yläpuolella',a,n),('laskimo hermon yläpuolella',v,n)):
        d,j=cKDTree(q).query(p);m=(d<9)&(d>.3);dz=(p-q[j])[m,2];print(dn,nm_,'%.0f %%'%(100*(dz>0).mean()),'n',m.sum(),'mediaani %.1f mm'%np.median(dz),'| takana (y>-60): %.0f %%'%(100*(dz>0)[p[m][:,1]>-60].mean()))
