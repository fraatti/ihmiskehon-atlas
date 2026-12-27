from cl import *
B=[k for k,p in enumerate(P) if p['s']=='bone']
def rep(rx,bones,lab,syst=('muscle',)):
    for k in find(rx,syst):
        x=X[sl(k)];r=[]
        for b in [b for b in B if re.search(bones,P[b]['en'] or '')]:
            z,i,c=near(x,X[sl(b)],tri(b))
            if z.min()<60:j=z.argmin();r.append((round(float(z.min()),1),(P[b]['en'])[:25],x[j].round().astype(int).tolist()))
        lo=x[x[:,2].argmin()].round().astype(int).tolist();print(lab,nm(k),'alin',lo,sorted(r)[:2])
rep('sartorius|gracilis|semitendinosus','tibia','pes')
rep('deltoid|hartialih','humerus','delt')
for k in (973,974):print(nm(k));[print([ (l[0].round().astype(int).tolist(),round(l[1],1)) for l in L][::3]) for L in center(k)]
for k in find('valtim',('artery',)):
    if 'ääri' in P[k]['n'] or 'polvitaive' in P[k]['n'].lower():print(nm(k),[ (l[0].round().astype(int).tolist(),round(l[1],1)) for l in center(k)[0]][::6])
# loose nerve pieces in the palm: distance of each component to everything else of the nerves
al=[k for k,p in enumerate(P) if p['s']=='nervep'];pts=[];o=[];cid=0;inf={}
for k in al:
    n,l=comp(k)
    for i in range(n):q=X[sl(k)][l==i];pts.append(q);o.append(np.full(len(q),cid));inf[cid]=(k,q);cid+=1
A=np.concatenate(pts);o=np.concatenate(o);t=cKDTree(A)
pr=t.query_pairs(1.2,output_type='ndarray');n,l=cc(sp.coo_matrix((np.ones(len(pr)),(o[pr[:,0]],o[pr[:,1]])),shape=(cid,cid)),directed=False);big=np.bincount(l[o]).argmax()
for c in range(cid):
    if l[c]!=big:
        k,q=inf[c];m=l[o]==big;dd,j=cKDTree(A[m]).query(q);i=dd.argmin();print('irti',nm(k),len(q),q.mean(0).round().tolist(),np.ptp(q,0).round().tolist(),'etäisyys %.1f'%dd.min(),q[i].round().tolist(),A[m][j[i]].round().tolist(),nm(al[np.searchsorted(np.cumsum([P[a]['v'] for a in al]),np.flatnonzero(m)[j[i]],side='right')]))
