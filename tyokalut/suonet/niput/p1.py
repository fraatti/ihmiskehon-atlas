import re;from lib import *;from scipy.sparse.csgraph import connected_components as cc;d=D('d1');X=d.X
def comp(k):
    x=X[sl(k)];f=tri(k);_,w=np.unique(np.round(d.raw[sl(k)][:,:6].copy().view('<u2').astype(int)//1),axis=0,return_inverse=True);w=w.ravel();n,l=cc(sp.coo_matrix((np.ones(len(f)*2),(np.r_[w[f[:,0]],w[f[:,1]]],np.r_[w[f[:,1]],w[f[:,2]]])),shape=(w.max()+1,)*2),directed=False);return n,l[w]
def find(r,s=None): return [k for k,p in enumerate(P) if re.search(r,(p['n']+' '+(p['en'] or '')),re.I) and (s is None or p['s'] in s)]
def dist(a,b): z,i,c=near(X[sl(a)],X[sl(b)],tri(b));j=z.argmin();return z[j],X[sl(a)][j]
if __name__=='__main__':
    for r in ('lonkkavaltimo|reisivaltimo|peittyneen aukon valt','Etumm.* säärilask|säärilask','Kivesvalt|kiveslask|testis|epididym|deferent'):
        ks=find(r,('artery','vein','uro'))
        for k in ks:
            n,l=comp(k);x=X[sl(k)];print(nm(k),'palat',[(int((l==i).sum()),x[l==i].min(0).round().astype(int).tolist(),x[l==i].max(0).round().astype(int).tolist()) for i in range(n)][:6])
        for a in ks:
            print('  ',nm(a),[(nm(b)[:30],round(float(dist(a,b)[0]),1),dist(a,b)[1].round().astype(int).tolist()) for b in ks if a!=b and dist(a,b)[0]<12])
