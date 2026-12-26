"""painot.py <site without the new parts>: skin weights of the new parts -> painot.npz.
Tubes: the rule of verkko/weights.py, one weight per ring, evened out along the course, so that a tube bends and never shears flat.
Nodes: one weight per node; of the plausible ones the one that stays best clear of bone and under the skin in four real movement poses (asennot.mjs)."""
import sys,os,json,shutil,importlib.util
from luku import *;from sisa import *
from scipy.ndimage import gaussian_filter1d as gf
H=os.path.dirname(os.path.abspath(__file__));SITE=os.path.abspath(sys.argv[1]);a=lue(SITE,H+'/tyo');W=H+'/tyo/w';VK=H+'/../../verkko'
Z=np.load(H+'/muodot.npz');TI=json.load(open(H+'/tiedot.json'));G={i:(Z[i+'.v'].astype(float),Z[i+'.f'].astype(np.int64),Z[i+'.c']) for i in TI};lo,sc=a.lo,a.sc
bones=[p for p in a.P if p['s'] in('bone','cart','tooth')]
def q16(v): q=np.zeros((len(v),16),np.uint8);q[:,:6]=np.round((v-lo)/sc*65535).astype('<u2').view(np.uint8).reshape(-1,6);return q
rec=[dict(id=p['id'],n=p['n'],s=p['s'],e=p['e'],en=p['en'],v=p['v'],f=p['f'],c=[]) for p in bones]+[dict(id=i,n=TI[i]['n'],s=TI[i]['s'],e=TI[i]['e'],en='',v=len(G[i][0]),f=G[i][1].size,c=[]) for i in G]
os.makedirs(W,exist_ok=True);json.dump(dict(lo=lo.tolist(),sc=sc,parts=rec),open(W+'/raw.json','w'));shutil.copy(SITE+'/data/luusto.json',W+'/rig.json')
np.concatenate([a.raw[p['id']] for p in bones]+[q16(G[i][0]) for i in G]).tofile(W+'/raw.v');np.concatenate([a.D[p['id']][1].ravel() for p in bones]+[G[i][1].ravel() for i in G]).astype('<u4').tofile(W+'/raw.i')
os.chdir(W);sp=importlib.util.spec_from_file_location('weights_',VK+'/weights.py');wt=importlib.util.module_from_spec(sp);sp.loader.exec_module(wt);os.chdir(H)
GN=[g['n'] for g in json.load(open(W+'/rig.json'))['groups']];NG=len(GN);PO=[np.array(g).reshape(-1,3,4) for g in json.load(open(H+'/tyo/asennot.json')).values()]
full=lambda w:(lambda D:[np.add.at(D,(np.arange(len(w)),w[:,k]),w[:,4+k]/255.) for k in range(4)] and D)(np.zeros((len(w),NG)))
def posed(v,D,P): x=np.c_[v,np.ones(len(v))];return np.einsum('ng,gij,nj->ni',D,P,x)
hard=[i for i,p in a.I.items() if p['s']=='bone'];OB=[]
for P in PO:
    X={i:(posed(a.D[i][0],full(a.w[i]),P),a.D[i][1]) for i in hard+['FMA7163']};OB.append((comptri(X,hard),comptri(X,['FMA7163'])))
near=[i for i,p in a.I.items() if p['s'] in('artery','vein','muscle')];NT=cKDTree(np.concatenate([a.D[i][0] for i in near]));NW=np.concatenate([a.w[i] for i in near]);SW={}
for k,i in enumerate(G):
    v=G[i][0]
    if i.startswith('imu_'):
        C=v.reshape(-1,62,3);c=C.mean(1);d,j=NT.query(c,k=24);D=np.zeros((len(c),NG));g=1/(d+2)**2
        for b in range(24):
            for q in range(4): np.add.at(D,(np.arange(len(c)),NW[j[:,b],q]),g[:,b]*NW[j[:,b],4+q])
        D/=D.sum(1,keepdims=True);out=D.copy();chg=0;s0=s1=0
        for n in range(len(c)):
            w=D[n];cand=[w,w**2/(w**2).sum()]+[np.eye(NG)[q] for q in np.flatnonzero(w>.12)]
            if len(cand)==2 or w.max()>.97: continue
            x=C[n];ax=np.linalg.norm(x[0]-x[61])/2;u=(x[0]-x[61])/ax/2;r=np.linalg.norm(np.cross(x-c[n],u),axis=1).max();pt=c[n]+u*np.array([-1,0,1])[:,None]*(ax-r);S=[]
            Q=[[posed(pt,np.repeat(w[None],3,0),P) for P in PO] for w in cand];tot=np.zeros(len(cand))
            for m,(B,K) in enumerate(OB):
                A=np.concatenate([q[m] for q in Q]);l,h=A.min(0),A.max(0);d1=Este(near_(B,l,h,20),l,h,1.,m=20).d(A)[0];es=Este(near_(K,l,h,20),l,h,1.,m=20);d2=-es.d(A)[0] if es.t is not None else np.full(len(A),99.)
                tot+=(np.clip(r+.3-d1,0,8)+np.clip(r+.5-d2,0,8)).reshape(-1,3).sum(1)
            tot+=np.r_[0,.5,np.full(len(cand)-2,1.5)];b=tot.argmin();s0+=tot[0];s1+=tot[b];out[n]=cand[b];chg+=b>0
        SW[i]=np.repeat(wt.enc(out),62,axis=0);print(i,len(c),'changed',chg,'misfit %.0f -> %.0f'%(s0,s1),flush=True);continue
    if i=='ductus_thoracicus': D=np.zeros((len(v),NG),np.float32);z=v[:,2];up=z>1250;wt.zchain(z,wt.ZN,D,up);wt.zchain(z,wt.ZL,D,~up)
    else: D=full(wt.one(len(bones)+k))
    if not i.startswith('tarsus'):
        n0={'sciatic':12,'saphenous':8}.get(i[:-2],10);f=G[i][1];e=np.concatenate([f[:,[0,1]],f[:,[1,2]]]);l=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(v),)*2),directed=False)[1];main=None
        for c in range(l.max()+1):
            ix=np.flatnonzero(l==c);n=n0 if (len(ix)-2)%n0==0 and c==0 else 8;m=(len(ix)-2)//n;R=ix[:m*n].reshape(m,n);p=v[R].mean(1);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];Y=D[R].mean(1);sg={'radial':22,'sciatic':20,'axillary':12}.get(i[:-2],10)
            K=np.exp(-((s[:,None]-s[None])/sg)**2/2)*np.gradient(s);K/=K.sum(1,keepdims=True);Y=K@Y
            if main is None: main=(p,Y)
            else: # a branch starts with the weight of the trunk it leaves
                dd,j=cKDTree(main[0]).query(p[0]);b=np.exp(-s/12)[:,None];Y=Y*(1-b)+main[1][j]*b
            D[R]=Y[:,None];D[ix[m*n]]=Y[0];D[ix[m*n+1]]=Y[-1]
    SW[i]=wt.enc(D)
np.savez_compressed(H+'/painot.npz',ryhmat=np.array(GN),**SW)
