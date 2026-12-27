# Ends of muscles, ligaments, tendons and vessels follow the bone (or the trunk) they are attached to.
import sys,time;import numpy as np,json,igl,scipy.sparse as sp,scipy.sparse.linalg as sl
import lib;from mus import *
from scipy.spatial import cKDTree
IDX={p['id']:i for i,p in enumerate(P)};T0=time.time()
W={}
def full(i):
    if i not in W:
        k=s(i);A=np.zeros((len(k),61));np.add.at(A,(np.arange(len(k))[:,None],k[:,:4]),k[:,4:]/255.);W[i]=A/A.sum(1,keepdims=True)
    return W[i]
def near(Q,b): # weight of part b at the point nearest to Q
    d,ti,c=pdist(Q,b);t=f(b)[ti];X=v(b)[t];w=1/(np.linalg.norm(X-c[:,None],axis=2)+.05);w/=w.sum(1,keepdims=True);return d,np.einsum('nk,nkj->nj',w,full(b)[t])
changed=set()
def solve(i,idx,target,l):
    """idx: welded vertices held, target their weights; the change fades with length l along the surface"""
    X,fx,_,_,_,ix,inv=weld(i);w0=full(i)[ix];D=np.zeros_like(w0)
    ff=fx[(fx[:,0]!=fx[:,1])&(fx[:,1]!=fx[:,2])&(fx[:,0]!=fx[:,2])];e=np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]);e=np.unique(np.sort(e,1),axis=0);n=len(X)
    a=igl.doublearea(X,ff)/6;m=np.bincount(ff.ravel(),np.repeat(a,3),n)+1e-4;L=np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1)+.05
    c=np.minimum(m[e[:,0]],m[e[:,1]])/L**2;G=sp.coo_matrix((np.r_[c,c],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();Lp=sp.diags(np.asarray(G.sum(1)).ravel())-G
    A=sp.diags(m)+l*l*Lp;hold=np.zeros(n,bool);hold[idx]=True;D[idx]=target-w0[idx];col=np.where(np.abs(D[idx]).max(0)>.004)[0]
    if not len(col):return
    fr=np.where(~hold)[0]
    if len(fr):
        lu=sl.splu(A[fr][:,fr].tocsc());D[np.ix_(fr,col)]=lu.solve(-(A[fr][:,idx]@D[np.ix_(idx,col)]))
    N=np.clip(w0+D,0,None);N/=N.sum(1,keepdims=True);W[i]=N[inv];changed.add(i)
def anchor(i,bones,l,thr=1.2,far=7,only=None):
    X=weld(i)[0];best=np.full(len(X),1e9);tg=np.zeros((len(X),61));lim=np.zeros(len(X))
    for b in dict.fromkeys(bones):
        d,w=near(X,b);dm=d.min()
        if dm>far:continue
        m=d<best;best[m]=d[m];tg[m]=w[m];lim[m]=max(thr,dm+.8)
    id=np.where((best<lim)&(only(X) if only else True))[0]
    if len(id):solve(i,id,tg[id],l)
def setall(i,fn): X=v(i);W[i]=fn(X);changed.add(i)
def one(g): 
    r=np.zeros(61);r[g]=1;return lambda X:np.tile(r,(len(X),1))
G_={g['n']:k for k,g in enumerate(json.load(open(lib.T+'sivu/data/luusto.json'))['groups'])}
size=lambda i:np.linalg.norm(np.ptp(v(i),axis=0))
bones=[i for i,p in enumerate(P) if p['s']=='bone'];cost=[i for i,p in enumerate(P) if p['s']=='cart']
# 1 mouth and larynx
z0=v(272)[:,2].min();z1=v(168)[:,2].max() if True else 0
stern=[max(v(i)[:,2].max() for i in(167,168,169))][0];print('rengasrusto ala',z0,'rintalasta ylä',stern)
def neckz(X,base=None):
    t=np.clip((X[:,2]-stern)/(z0-stern),0,1);t=t*t*(3-2*t);R=np.zeros((len(X),61));R[:,G_['neck']]=t;R[:,G_['chest']]=1-t;return R
for i,p in enumerate(P):
    n=p['n'];x=v(i)
    if n in('Alaleuan ien','Yläleuan ien') or p['s']=='tooth' or n.startswith(('Kielenalussylk','Leuanalussylk')):setall(i,one(G_['head']))
    elif n in('Rengasrusto ja kannurustot','Kurkunkansi','Kurkunpään siteet','Äänijänteet','Kilpirusto','Kieliluu'):setall(i,one(G_['neck']))
    elif n.startswith(('Henkitorvi','Kilpirauhanen','Lisäkilpirauh')) and p['s'] in('resp','endo'):
        o=full(i).copy();R=neckz(x);m=x[:,2]<stern-10;R[m]=o[m];W[i]=R;changed.add(i);print(n,x[:,2].min(),x[:,2].max())
    elif n=='Ruokatorvi':
        o=full(i).copy();R=neckz(x);k=np.clip((x[:,2]-(stern-25))/25,0,1)[:,None];W[i]=o*(1-k)+R*k;changed.add(i);print(n)
hy=147;md=146
for i,p in enumerate(P):
    if p['n']=='Kieli' or 'Kielen' in p['n'] and p['s'] in('digest','muscle'):anchor(i,[md,hy]+[k for k,q in enumerate(P) if q['s']=='tooth' and 'Alaleuan' in q['n']],300,1.5)
print('kaula',time.time()-T0,flush=True)
# 2 ligaments, capsules, membranes: between the bones they touch, evenly
for i,p in enumerate(P):
    if p['s']!='lig' or p['n']=='Valkoinen jännesauma':continue
    if 'nivelkierukka' in p['n']:setall(i,one(G_['shin'+side(i)]));continue
    X=v(i);nb=[b for b in bones+[c for c in cost if 'costal' in P[c]['en']] if (v(b).min(0)<X.max(0)+3).all() and (v(b).max(0)>X.min(0)-3).all()];nb=[b for b in nb if pdist(X[::max(1,len(X)//1500)],b)[0].min()<1.6]
    if p['n']=='Polvilumpion tukikalvot':nb=[b for b in nb if 'femur' not in P[b]['en']]
    if p['n']=='Polvilumpion jänne':nb=[b for b in nb if 'femur' not in P[b]['en']];
    anchor(i,nb,45 if size(i)>330 else 300,1.2,2)
print('siteet',time.time()-T0,flush=True)
# 3 muscles at their origins and insertions
for (i,sd),t in JO:
    if i is None:continue
    B_=[b for k in t.split(',') for b in B(k,sd)];anchor(i,B_,max(8,min(24,.16*size(i))))
print('lihakset',time.time()-T0,flush=True)
# 4 vessels and nerves: a branch follows its trunk at the join
def rad(i):
    a=igl.doublearea(v(i),f(i)).sum()/2;X=v(i)[f(i)];vol=abs(np.einsum('ij,ij->i',X[:,0],np.cross(X[:,1],X[:,2])).sum()/6);return 2*vol/a
for kinds in(('artery','heart'),('vein','heart'),('nerve','nervep')):
    L=[i for i,p in enumerate(P) if p['s'] in kinds];R={i:rad(i)+(9 if P[i]['s']=='heart' else 0) for i in L};L.sort(key=lambda i:-R[i]);bb={i:(v(i).min(0),v(i).max(0)) for i in L}
    for a,i in enumerate(L):
        if P[i]['s']=='heart':continue
        X=weld(i)[0];best=np.full(len(X),1e9);tg=np.zeros((len(X),61))
        for j in L[:a]:
            if (bb[j][0]>bb[i][1]+1).any() or (bb[j][1]<bb[i][0]-1).any():continue
            c=np.where((X>bb[j][0]-1).all(1)&(X<bb[j][1]+1).all(1))[0]
            if not len(c):continue
            d,w=near(X[c],j);m=(d<best[c])&(d<.8);best[c[m]]=d[m];tg[c[m]]=w[m]
        id=np.where(best<.8)[0]
        if len(id):solve(i,id,tg[id],30)
    print(kinds,time.time()-T0,flush=True)
# back to four weights of a byte each
NS=lib.SK.copy()
for i in changed:
    A=W[i];k=np.argsort(-A,1)[:,:4];w=np.take_along_axis(A,k,1);w/=w.sum(1,keepdims=True);q=np.floor(w*255).astype(int);r=255-q.sum(1);fr=np.argsort(-(w*255-q),1)
    for t in range(4):q[np.arange(len(q)),fr[:,t]]+=(r>t)
    k[q==0]=0;a,n,_,_=IX[i];NS[a:a+n]=np.c_[k,q].astype('u1')
NS.tofile('s2.bin');json.dump(sorted(int(i) for i in changed),open('muuttui.json','w'));print(len(changed),'osaa',time.time()-T0)
