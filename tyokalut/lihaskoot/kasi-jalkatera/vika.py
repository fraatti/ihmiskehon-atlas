"""last repairs: pairs that lost touch are drawn together, and sharp creases of a moved vessel are eased by evening out how far its points have moved. python vika.py"""
import siisti_apu as S;from siisti_apu import *;from kohdille import smp;import scipy.sparse as sp
from collections import defaultdict
for i,o,c in(('FMA45971','FMA65019',(62,-111,26)),):
    j=L[(B[i]['n'],'L')];off=OFF['hand' if V[i][:,2].mean()>500 else 'foot'];p=smp(*mesh(B[o]),.4);p=p if B[o]['e']=='R' else (p+off)*MIR;c=np.array(c,float);c=c if c[0]<0 else (c+off)*MIR
    for r in range(8):
        s=smp(V[i],F[i],.4);k=np.linalg.norm(s-c,axis=1)<14;d,q=cKDTree(p).query(s[k]);a=d.argmin();print(B[i]['n'],r,'rako %.2f'%d[a],s[k][a].round(0))
        if d[a]<.15: break
        h=np.argsort(d)[:60];mv=(p[q[h]]-s[k][h]);mv*=np.minimum(1,1./np.linalg.norm(mv,axis=1))[:,None];g=s[k][a];V[i]=V[i]+mv.mean(0)*np.exp(-((V[i]-g)**2).sum(1)/2.6**2)[:,None]
    save(i,V[i]);save(j,V[i]*MIR-off)
def crease(v,t):
    u,k=np.unique(v.round(3),axis=0,return_inverse=True);k=k.ravel();f=k[t];n=np.cross(u[f[:,1]]-u[f[:,0]],u[f[:,2]]-u[f[:,0]]);n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None];e=defaultdict(list)
    for a,q in enumerate(f):
        for x,y in((0,1),(1,2),(2,0)): e[tuple(sorted((q[x],q[y])))].append(a)
    return u,k,e,np.array([[a,b] for (a,b),q in e.items() if len(q)==2 and n[q[0]]@n[q[1]]<.5]).reshape(-1,2),n
for i in ():
    o,t=mesh(B[i]);v=V[i];u0,k0,e,c0,_=crease(o,t);n=len(u0);E=np.array(list(e));A=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();Dg=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    d=np.zeros((n,3));d[k0]=v-o;old={tuple(x) for x in c0.tolist()};ln=lambda w,c:np.linalg.norm(w[c[:,0]]-w[c[:,1]],axis=1).sum()
    def cr(w): q=crease(w[k0],t);m=np.zeros(len(q[0]),int);m[q[1]]=k0;c=np.sort(m[q[3]],1);return c
    print(i,'terävää alussa %.0f'%ln(u0,c0),'nyt %.0f'%ln(u0+d,cr(u0+d)))
    for r in range(12):
        c=cr(u0+d);new=np.array([x for x in c.tolist() if tuple(x) not in old]).reshape(-1,2)
        if not len(new): break
        w=np.zeros(n);w[new.ravel()]=1
        for _ in range(4): w=np.maximum(w,.85*(Dg@w)+0)
        w=np.clip(w*2.5,0,1)[:,None]
        for _ in range(3): d=d+w*(Dg@d-d)
    print('  lopuksi %.0f'%ln(u0+d,cr(u0+d)));x=o+d[k0];save(i,x)
