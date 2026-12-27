from mus import *
import mus,pairs,time
G={k:np.array(m).reshape(-1,3,4) for k,m in json.load(open('../tark/kiinni/pose.json')).items()}
def posed(i,g):
    X=v(i);k=s(i);w=k[:,4:].astype(float)/255;A=np.einsum('nj,njab->nab',w,g[k[:,:4]]);return np.einsum('nab,nb->na',A[:,:,:3],X)+A[:,:,3]
if __name__=='__main__':
    prs=set()
    for (i,sd),t in JO:
        if i is not None:
            for k in t.split(','):
                for b in B(k,sd): prs.add((i,b))
    for i,k in EX:
        for b in B(k,side(i) or 'R'): prs.add((i,b))
    # generic neighbours
    ALL=[i for i,p in enumerate(P) if p['s'] not in('skin','lymf','nervep')]
    src=[i for i in ALL if P[i]['s'] in('cart','lig','artery','vein','digest','resp','uro','heart')]
    X=np.concatenate([v(i) for i in ALL]);o=np.repeat(ALL,[len(v(i)) for i in ALL]);t=cKDTree(X)
    for i in src:
        d,j=t.query(v(i)[::max(1,IX[i][1]//600)],k=24,distance_upper_bound=2.0)
        for b in np.unique(o[j[np.isfinite(d)]]):
            if b!=i: prs.add((i,int(b)))
    prs=[p for p in prs];print(len(prs),flush=True)
    data=[]
    for a,b in prs:
        d,ti,c=pdist(v(a),b)
        m=d<max(.5,d.min()+.5)
        if d.min()>1.2: continue
        id=np.where(m)[0]
        if len(id)>150: id=id[np.linspace(0,len(id)-1,150).astype(int)]
        tri=f(b)[ti[id]];T3=v(b)[tri];q=c[id]  # barycentric
        e0=T3[:,1]-T3[:,0];e1=T3[:,2]-T3[:,0];e2=q-T3[:,0];d00=(e0*e0).sum(1);d01=(e0*e1).sum(1);d11=(e1*e1).sum(1);d20=(e2*e0).sum(1);d21=(e2*e1).sum(1);den=d00*d11-d01**2+1e-12;vv=(d11*d20-d01*d21)/den;ww=(d00*d21-d01*d20)/den
        data.append((a,b,id,tri,np.stack([1-vv-ww,vv,ww],1)))
    print(len(data),flush=True);res={}
    for n,g in G.items():
        if n=='rest':continue
        c={}
        for a,b,id,tri,bc in data:
            for z in(a,b):
                if z not in c:c[z]=posed(z,g)
            q=(c[b][tri]*bc[:,:,None]).sum(1);d=np.linalg.norm(c[a][id]-q,axis=1)
            mn=d.min()
            if mn>2:
                r=pdist(c[a][id],b,c[b])[0];res.setdefault((a,b),[]).append((r.min(),mn,np.median(r),n,c[a][id][r.argmin()].round().tolist()))
    L=[]
    for (a,b),x in res.items():
        x.sort(reverse=True);L.append((x[0],a,b,sum(y[0]>1.5 for y in x)))
    L.sort(reverse=True,key=lambda t:t[0][0])
    for x,a,b,n in L:
        if x[0]>1.5: print(f"gap{x[0]:.1f} slip{x[1]:.1f} med{x[2]:.1f} {x[3]} (poses{n}) {nm(a)} <> {nm(b)} rest patch at {v(a)[[y for y in data if y[0]==a and y[1]==b][0][2]].mean(0).round().tolist()}")
