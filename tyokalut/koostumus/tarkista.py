from ratkaise import *;import json,igl
T=json.load(open('mh/taulu.json'));e={}
for q in T.values():
    for k in SDm: e.setdefault(k,[]).append((q['c'][k]-q['t'][k])/SDm[k])
print('girth error in SD of men, whole table: ',{k:'rms %.2f max %.2f'%(np.sqrt(np.mean(np.square(v))),np.abs(v).max()) for k,v in e.items()})
for k,q in T.items():
    b={a:round((q['c'][a]-q['t'][a])/SDm[a],1) for a in SDm if abs(q['c'][a]-q['t'][a])>SDm[a]*.7}
    if b: print('  off',k,b)
PP=[10,13,17.4,22,27,33,40];LL=[16.5,18.2,20.5,22.5,25,28];VV=[-1.5,0,2]
from scipy.interpolate import RegularGridInterpolator as RI
tab=RI((VV,PP,LL),np.array([[[T[f'{p}|{l}|{v}']['x']+[T[f'{p}|{l}|{v}']['m'],T[f'{p}|{l}|{v}']['v'],T[f'{p}|{l}|{v}']['F']] for l in LL] for p in PP] for v in VV]))
MUS=[k for k,p in enumerate(P) if p['s']=='muscle'];mv=np.concatenate([part(P[k])[0][::12] for k in MUS]);mv=mv[(mv[:,2]>100)&(mv[:,2]<1400)]
AMm,AVm=g.at(z['M'],mv),g.at(z['V'],mv)
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
w0=igl.fast_winding_number(SK,SF.astype(np.int64),mv)>.5;print('muscle points inside the skin at rest',w0.mean())
from ratkaise import _vt
rv=(np.load('mh/vis.npz')['c']>4);tm=cKDTree(mv)
reg=np.argmax(AR,1);RN=['vyo','rinta','lantio','reisi','pohje','olka','kyyn','kaula']
for n,s in dict(malli=(17.4,20.5,0),normaali=(17.8,19.2,0),ylipaino=(27.3,20.4,0),laiha_laski=(23.4,17.4,2),lihaksikas=(11.7,22.4,0),hormonit=(10.7,25.9,0),laiha=(10,17,0),lihava=(38,24,0)).items():
    o=tab([[s[2],s[0],s[1]]])[0];x,m,v,F=o[:8],o[8],o[9],o[10];X=shape(x,m,v);c=meas(X);t,p=target(F,s[1]);dm=mv+m*AMm+v*AVm
    ins=igl.fast_winding_number(X,SF.astype(np.int64),dm)>.5;new=w0&~ins
    q,i=cKDTree(X).query(dm[new]) if new.any() else (np.zeros(1),0);d,_=cKDTree(dm).query(X[rv][::3]);rr=reg[rv][::3]
    print(n,'BMI %.1f'%p['bmi'][0],'m %.2f v %.1f VAT+%.1f'%(m,v,np.interp(v,_vt[:,0],_vt[:,1])),{k:'%d/%d'%(c[k],t[k]) if k in t else '%d'%c[k] for k in c},'poke %.2f%% p95 %.1f max %.1f mm'%(100*new.mean(),np.percentile(q,95),q.max()),'gap',{RN[j]:round(float(np.median(d[rr==j])),1) for j in range(8)})
