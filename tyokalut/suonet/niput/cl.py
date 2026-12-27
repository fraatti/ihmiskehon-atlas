from p1 import *;from scipy.sparse.csgraph import dijkstra
def center(k,c=None,step=4.,start=None): # centre line of a tube piece by geodesic distance from its farthest end: (centre, radius)
    x=X[sl(k)];f=tri(k);n,l=comp(k);_,w=np.unique(d.raw[sl(k)][:,:6].copy().view('<u2').astype(int),axis=0,return_inverse=True);w=w.ravel();N=w.max()+1;W=np.zeros((N,3));W[w]=x;lw=np.zeros(N,int);lw[w]=l
    e=np.vstack([w[f][:,[0,1]],w[f][:,[1,2]],w[f][:,[2,0]]]);e=e[e[:,0]!=e[:,1]];g=sp.coo_matrix((np.linalg.norm(W[e[:,0]]-W[e[:,1]],axis=1)+1e-6,(e[:,0],e[:,1])),shape=(N,N)).tocsr()
    R=[]
    for i in range(n) if c is None else [c]:
        q=np.flatnonzero(lw==i);s=q[0] if start is None else q[np.linalg.norm(W[q]-start,axis=1).argmin()]
        if start is None:D=dijkstra(g,False,s);s=q[D[q].argmax()]
        D=dijkstra(g,False,s)[q];L=[]
        for t in np.arange(0,D.max(),step):
            m=(D>=t)&(D<t+step)
            if m.sum()>2:C=W[q[m]].mean(0);L.append((C,np.linalg.norm(W[q[m]]-C,axis=1).mean(),m.sum()))
        R.append(L)
    return R
if __name__=='__main__':
    for id_,c in (('Zbcb25',0),('Zbeeae',0),('Zbeeae',1),('Z4f646',0),('Z4d3cd',0),('Z4d3cd',1)):
        print(nm(ID[id_]),c);L=center(ID[id_],c)[0];z=[ (l[0].round(1).tolist(),round(l[1],1)) for l in L if 795<l[0][2]<870];print(z)
    for id_ in('oba_L','Ze5d92'):
        for L in center(ID[id_]):print(id_,[ (l[0].round().astype(int).tolist(),round(l[1],1)) for l in L])
    print([nm(k) for k in range(1225,1348)])
    k=ID['oba_L'];print(P[k]);B=[b for b in range(len(P)) if P[b]['s'] in('artery','bone','lig','muscle') and b!=k];q=[(round(float(z),1),nm(b),p.round().astype(int).tolist()) for b in B for z,p in [dist(k,b)] if z<16];print(sorted(q,key=lambda t:t[0])[:20])
