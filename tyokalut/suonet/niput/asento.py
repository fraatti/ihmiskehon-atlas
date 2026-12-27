# asento.py <dir> <out> [step of clips] [sub]: how far parts come through the posed skin
import sys,time;from lib import *;d=D(sys.argv[1]);X,W=d.X,d.W;st=int(sys.argv[3]) if len(sys.argv)>3 else 4;sub=int(sys.argv[4]) if len(sys.argv)>4 else 3
SD=np.load(H+'d0/sd.npy');OPEN={'sense','tooth','skin','nerve'}
def skipz(k): p=P[k];return p['s'] in OPEN or 'Silm' in p['n'] or 'silm' in p['n'].lower() or p['id'] in('FMA59815',)
ok=np.array([not skipz(k) for k in range(len(P))]);q=np.flatnonzero(ok[OW]&(SD>-45));q=q[::sub];ow=OW[q];xs,ws,fs=X[sl(SKIN)],W[sl(SKIN)],tri(SKIN)
C,N=clips(st);S=syn();G=[('syn '+k,g) for k,g in S.items()]+[(f'{n[0]}|{n[1]}|{n[2]}',g) for n,g in zip(N,C)]
print(len(q),'pistettä',len(G),'asentoa',flush=True);mx=np.full(len(q),-1.,'f4');wh=np.zeros(len(q),int);tab=[];t0=time.time();hit=np.zeros((len(G),len(P)),'f4');cnt=np.zeros((len(G),len(P)),int)
for a,(n,g) in enumerate(G):
    s=pose(xs,ws,g);y=pose(X[q],W[q],g);o=np.flatnonzero(np.abs(wn(y,s,fs))<.5);r=near(y[o],s,fs)[0]
    m=r>mx[o];mx[o[m]]=r[m];wh[o[m]]=a;np.maximum.at(hit[a],ow[o],r);np.add.at(cnt[a],ow[o[r>1]],1)
    if a==2:print('s/asento',(time.time()-t0)/3,flush=True)
np.savez_compressed(H+sys.argv[2],q=q,mx=mx,wh=wh,hit=hit,cnt=cnt,names=np.array([n for n,_ in G]))
def yht(sel,lab):
    A=[k for k in range(len(P)) if ok[k] and sel(P[k])];c=cnt[:,A].sum(1);i=np.isin(ow,A);print(f"{lab:22s} pisteitä {i.sum()}, >1 mm läpi keskim. {c.mean()/i.sum()*100:.3f} %, pahin asento {c.max()/i.sum()*100:.2f} % ({G[c.argmax()][0]}), jossain asennossa {np.mean(mx[i]>1)*100:.2f} %, suurin {hit[:,A].max():.1f} mm")
for l,f_ in (('lihakset',lambda p:p['s']=='muscle'),('luut ja rustot',lambda p:p['s'] in('bone','cart')),('siteet',lambda p:p['s']=='lig'),('verisuonet',lambda p:p['s'] in('artery','vein')),('hermot',lambda p:p['s']=='nervep'),('muut',lambda p:p['s'] in('uro','lymf','digest','resp','heart','endo'))):yht(f_,l)
