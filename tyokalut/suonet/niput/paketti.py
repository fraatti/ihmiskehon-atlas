# paketti.py <final dir>: collects everything that changed against d0 into ../paketti/{muutos.json,muutos.bin}
import sys,hashlib,os;from lib import *;a=D('d0');b=D(sys.argv[1]);os.makedirs(H+'paketti',exist_ok=True);out=[];B=[];pos=0
def put(x):
    global pos;y=np.ascontiguousarray(x).tobytes();B.append(y);o=pos;pos+=len(y);return [o,len(y)]
def vn(X,f,wi,n):
    N=np.cross(X[f[:,1]]-X[f[:,0]],X[f[:,2]]-X[f[:,0]]);r=np.zeros((n,3));[np.add.at(r,wi[f[:,i]],N) for i in range(3)];return r/np.linalg.norm(r,axis=1,keepdims=True).clip(1e-9)
gm=gw=0;FX={}
for k in range(len(P)):
    s=sl(k);x0,x1=a.X[s],b.X[s];mv=np.linalg.norm(x1-x0,axis=1)>.02;wc=(a.W[s]!=b.W[s]).any(1)
    if k==SKIN:assert not mv.any()
    if P[k]['s'] in('bone','cart','lig') or P[k]['id'].startswith('nivelrusto') or 'kierukka' in P[k]['n'].lower():
        if mv.any() or wc.any():print('OHITETAAN',nm(k),mv.sum(),wc.sum())
        continue
    if P[k]['id'] in('spinal_cord','spinal_n_L','spinal_n_R','cauda') or (not mv.any() and not wc.any() and k not in FX):continue
    r=dict(id=P[k]['id'],v=P[k]['v'],h=hashlib.sha1(a.raw[s].tobytes()).hexdigest())
    if mv.any() or k in FX:
        raw=FX.get(k,a.raw[s]).copy();f=tri(k);_,wi=np.unique(np.round(x0*20),axis=0,return_inverse=True);wi=wi.ravel();n0=vn(x0,f,wi,wi.max()+1)[wi];n1=vn(x1,f,wi,wi.max()+1)[wi];n=raw[:,8:11].copy().view('i1')/127.;sg=np.sign((n*n0).sum());m=n+sg*(n1-n0)*1.;m/=np.linalg.norm(m,axis=1,keepdims=True).clip(1e-9);q=mv&((n1*n0).sum(1)<.9999)
        raw[mv,:6]=np.round(np.clip((x1[mv]-LO)/SC,0,1)*65535).astype('<u2').view('u1').reshape(-1,6);raw[q,8:11]=np.round(m[q]*127).astype('i1').view('u1');r['p']=put(raw);gm+=1
    if wc.any():
        r['w']=put(b.W[s]);gw+=1
        if k==SKIN:r['x']=put(a.raw[s][:,:6]) # the skin is found by place, because its ears may have changed
    out.append(r)
if os.path.exists(H+'jatko.json'):
    J=json.load(open(H+'jatko.json'))
    for id_,j in J.items():
        r=next((o for o in out if o['id']==id_),None)
        if r is None:k=ID[id_];r=dict(id=id_,v=P[k]['v'],h=hashlib.sha1(a.raw[sl(k)].tobytes()).hexdigest());out.append(r)
        r['add']=dict(v=put(np.array(j['v'],'u1')),w=put(np.array(j['w'],'u1')),f=put(np.array(j['f'],'<u4')));r['mi']=j['mi']
open(H+'paketti/muutos.bin','wb').write(b''.join(B));json.dump(out,open(H+'paketti/muutos.json','w'));print('osia',len(out),'siirtynyt',gm,'painot',gw,'tavuja',pos)
