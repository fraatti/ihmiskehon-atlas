"""draws the nearest end of a muscle back to where the old muscle lay on a bone: python veda.py muscle:bone[:most mm] ... (right side)"""
import sys;J=[a.split(':') for a in sys.argv[1:]];sys.argv=['x','foot'];from siisti_apu import *
from verkot import smp
for q in J:
    i,b=q[:2];R=float(q[2]) if len(q)>2 else 5.;o=smp(*mesh(B[i]));bt=cKDTree(smp(*mesh(B[b])));d=bt.query(o)[0];p=o[d<max(.8,d.min()+.3)];v=V[i].copy();t=cKDTree(p)
    for k in range(4):
        e,j=t.query(v);m=e.argmin();g=p[j[m]]-v[m];
        # the middle of the old attachment is the goal
        c=p.mean(0);m2=np.linalg.norm(v-c,axis=1).argmin();g=(p[np.linalg.norm(p-v[m2],axis=1).argsort()[:max(12,len(p)//3)]].mean(0)-v[m2]);l=np.linalg.norm(g)
        if l<.4: break
        g*=min(1,1.6/l);v=v+np.exp(-((v-v[m2])**2).sum(1)/max(2.5,1.5*l)**2)[:,None]*g
    print(i,b,len(p),'ennen %.1f'%np.median(cKDTree(smp(V[i],F[i])).query(p)[0]),'nyt %.1f'%np.median(cKDTree(smp(v,F[i])).query(p)[0]),'siirto %.1f'%np.linalg.norm(v-V[i],axis=1).max());V[i]=v;save(i,v);j=L[(B[i]['n'],'L')];save(j,v*MIR-OFF['hand' if v[:,2].mean()>500 else 'foot'])
