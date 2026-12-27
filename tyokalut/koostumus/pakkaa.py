# fields, table and envelope into one file: u32 length of the header, header (JSON), then the arrays; gzip + base64 like the other shapes
import numpy as np,json,gzip,base64
from scipy.ndimage import binary_dilation
from scipy.spatial import cKDTree
from tila import *
z=np.load('mh/kentat.npz');h=float(z['h']);O=z['O'];n=z['F'].shape[:3]
use=np.load('mh/kasvu.npz')['used'].copy()
i=np.floor((XYZ-O)/h).astype(int)
for c in np.ndindex(2,2,2): j=np.clip(i+c,0,np.array(n)-1);use[tuple(j.T)]=True
use=binary_dilation(use,iterations=1);print('nodes',use.sum(),'of',use.size)
arr=[];head=dict(n=list(n),O=[float(a) for a in O],h=h,k=[],m=int(use.sum()))
bits=np.packbits(use.ravel(order='F'),bitorder='little');arr.append(bits.tobytes());idx=use.transpose(2,1,0).ravel()
def put(name,F,step):
    a=F.transpose(2,1,0,3).reshape(-1,F.shape[-1])[idx]
    q=np.round(a/step).astype(np.int32);d=np.diff(q,axis=0,prepend=0).astype(np.int16);zz=((d<<1)^(d>>15)).astype(np.uint16);
    arr.append((zz&255).astype(np.uint8).T.tobytes()+(zz>>8).astype(np.uint8).T.tobytes());head['k'].append([name,F.shape[-1],step])
z_=lambda k:z[k].copy()
for k,s in(('F',.05),('M',.05),('V',.01),('MS',.05),('VS',.01),('R',1/250),('L',.1),('S',1/250)): put(k,z_(k),s)
T=json.load(open('mh/taulu.json'));PP=[10,13,17.4,22,27,33,40];LL=[16.5,18.2,20.5,22.5,25,28];VV=[-1.5,0,2]
head['p'],head['l'],head['v']=PP,LL,VV;head['t']=[[round(q,4) for q in T[f'{p}|{l}|{v}']['x']+[T[f'{p}|{l}|{v}']['m'],T[f'{p}|{l}|{v}']['v']]+[T[f'{p}|{l}|{v}']['c'][s]-T[f'{p}|{l}|{v}']['t'][s] for s in ('vyotaro','olkavarsi')]] for v in VV for p in PP for l in LL]
from reg import O as RG
head['reg']={k:[round(float(a),5) for a in RG[k][0]]+[round(float(RG[k][2]),2)] for k in('bmi','waist','thigh','calf','arm','hip')}
head['fmi']=[round(float(a),2) for a in FMIB];head['vat']=[2.8,5.0,7.0,8.7,9.7];head['vsd']=[1.3,1.7,1.8,2.1,2.2]
e=np.load('mh/ontelo.npz');V,Fc=e['V'],e['F'];nr=np.cross(V[Fc[:,1]]-V[Fc[:,0]],V[Fc[:,2]]-V[Fc[:,0]]);N=np.zeros_like(V)
for k in range(3): np.add.at(N,Fc[:,k],nr)
N/=np.linalg.norm(N,axis=1)[:,None];head['vn'],head['fn']=len(V),len(Fc);print('outward',(np.einsum('ij,ij->i',N,V-V.mean(0))>0).mean())
# lids over the open edges of the skin (the genitals are a part of their own): only for counting what is inside
import scipy.sparse as sp
sv,sf=part(byid('FMA7163'));he=np.r_[sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]];_,iv,c=np.unique(np.sort(he,1),axis=0,return_inverse=True,return_counts=True);b=he[c[iv.ravel()]==1]
_,l=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(b)),(b[:,0],b[:,1])),(len(sv),)*2),directed=False);LV,LF=[],[];o=0
for q in np.unique(l[b[:,0]]):
    e=b[l[b[:,0]]==q]
    if len(e)<60: continue
    u,k=np.unique(e,return_inverse=True);k=k.reshape(-1,2);LV+=[sv[u],sv[u].mean(0)[None]];LF.append(np.c_[k[:,1],k[:,0],np.full(len(k),len(u))]+o);o+=len(u)+1
LV=np.concatenate(LV);LF=np.concatenate(LF);head['lv'],head['lf']=len(LV),len(LF);print('lid',len(LV),len(LF))
arr+=[np.round(V*10).astype('<i2').T.tobytes(),np.round(N*127).astype(np.int8).T.tobytes(),Fc.astype('<u2').tobytes(),np.round(LV*10).astype('<i2').T.tobytes(),np.zeros((3,len(LV)),np.int8).tobytes(),LF.astype('<u2').tobytes()]
H=json.dumps(head,separators=(',',':')).encode();H+=b' '*(-len(H)%4);b=len(H).to_bytes(4,'little')+H+b''.join(arr);g=gzip.compress(b,9,mtime=0)
o=json.dumps({'selite':'Kehonkoostumuksen muotokentät, ks. koostumuskuva.js','koodaus':'gzip+base64','tavut':len(b),'data':base64.b64encode(g).decode()},ensure_ascii=False,separators=(',',':'));open('../uusi/koostumus.muoto.json','w').write(o);print('bytes',len(b),'file',len(o))
