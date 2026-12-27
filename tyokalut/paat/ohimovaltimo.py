# The upper part of the external carotid artery ran through the auricle. Its course is moved in front of the ear by the measurements of men in
# CT angiography (PMC12248265): origin 15 mm below the tragus, 8.1 mm in front of it at its level, division 26.5 mm above and 12.6 mm in front, 5.4 mm under the skin.
from mittaa import *
import re
from scipy.interpolate import PchipInterpolator as PI
tr=np.array([float(x) for x in re.search(r'"Tragus",([-\d.,]+)',open(S+'julkaisu/atlas.js').read()).group(1).split(',')])
sk=ID['FMA7163'];out={}
dep=lambda Q,i:(lambda r:(r[0],np.abs(igl.fast_winding_number(np.asfortranarray(v(i)),np.asfortranarray(f(i)),np.asfortranarray(Q)))>.5))(d(Q,i))
for n,s in(('Zab983',1),('Z584e0',-1)):
    i=ID[n];X=v(i)*[s,1,1]
    zs=np.arange(1474,1566,4.);C=np.array([X[np.abs(X[:,2]-z)<4].mean(0) for z in zs])
    K=np.array([[*C[0][:2],1474],[*C[1][:2],1478],[49.5,-97.2,1494],[49.5,-96.6,tr[2]-15],[55.5,-98.8,tr[2]-7],[60.6,tr[1]-8.1,tr[2]],[62.3,tr[1]-10.6,tr[2]+13],[63.4,tr[1]-12.6,tr[2]+26.5],[65,tr[1]-14.5,1563],[65,tr[1]-14.5,1567]])
    ty=PI(K[:,2],K[:,:2]);cx=PI(C[:,2]+np.arange(len(C))*1e-6,C[:,:2])
    z=X[:,2];m=z>1474;Y=X.copy();Y[m,:2]+=ty(np.clip(z[m],1474,1567))-cx(np.clip(z[m],C[0,2],C[-1,2]))
    others=[q for q,p in enumerate(P) if q!=i and 'Ohimo-pää' not in p['n'] and p['s'] in('bone','muscle','cart') and p['en'] not in('ear',) and ((v(q)*[s,1,1]>Y[m].min(0)-3)&(v(q)*[s,1,1]<Y[m].max(0)+3)).all(1).any()]
    W=Y*[s,1,1]
    for it in range(12): # out of the bone and muscle, sideways, smoothly along the vessel
        need=np.zeros(len(z))
        for q in others:
            dd,ins=dep(W[m],q);t=np.where(ins,dd+.6,np.clip(.6-dd,0,None));need[m]=np.maximum(need[m],t)
        if need.max()<.35:break
        g=np.array([max((need*np.exp(-((z-a)/7)**2)).max(),0) for a in z]);Y[m,0]+=g[m]*.6;W=Y*[s,1,1]
    ds,ins=dep(W[m],sk);de,_=dep(W[m],ID['korvalehti_'+'LR'[s<0]])
    print(n,'iho: ulkona',(~ins).sum(),'syvyys pinnasta min',ds[ins].min().round(1),'korvaan',de.min().round(1),'muihin',need.max().round(1),[P[q]['n'] for q in others])
    for a in(tr[2]-15,tr[2],tr[2]+26.5):
        c=Y[np.abs(z-a)<4].mean(0);q,_=dep((c*[s,1,1])[None],sk);print('  taso',round(a-tr[2],1),'edessä',(tr[1]-c[1]).round(1),'syvyys',q[0].round(1),'x',c[0].round(1))
    out[i]=W
json.dump({int(k):y.round(3).tolist() for k,y in out.items()},open('uudet.json','w'))
