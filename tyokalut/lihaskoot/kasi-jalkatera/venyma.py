# python3 venyma.py <työkansio> [muoto, oletus x1] : tubes whose triangles have been stretched or flattened against the start
import json,sys,numpy as np
W=sys.argv[1].rstrip('/')+'/';M=json.load(open(W+'osat.json'));r=lambda f:np.fromfile(W+f).reshape(-1,3);a,b=r('x'),r(sys.argv[2] if len(sys.argv)>2 else 'x1');T=np.fromfile(W+'t','<u4').reshape(-1,3).astype(int)
for m in M:
    s=slice(m['v0'],m['v0']+m['v'])
    if m['s'] not in('artery','vein','nervep','lymf') or np.abs((b-a)[s]).max()<.05: continue
    t=T[m['f0']:m['f0']+m['f']];x,y=a[s],b[s];e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);l0=np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1);l1=np.linalg.norm(y[e[:,0]]-y[e[:,1]],axis=1);q=(l1-l0);k=(q>1.5)&(l1>1.6*l0)
    if k.any(): j=q.argmax();print(m['id'],m['n'],m['e'],'venyneitä',k.sum(),'pahin %.1f -> %.1f mm'%(l0[j],l1[j]),'kohdassa',y[e[j,0]].round())
