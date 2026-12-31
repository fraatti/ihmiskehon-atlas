"""Vessels and nerves move out of the grown muscles to the nearest border between them; the muscles stay. python suoni.py hand|foot -> osat/<id>.json (both sides, same corners as before)"""
import re;from kasvu import *
from scipy.spatial import cKDTree
import os
lab=np.load('jako_%s.npz'%reg)['lab'];U=units();N=lab.shape;LO=json.load(open(W+'/lo.json'));RAW=np.fromfile(W+'/raw',np.uint8).reshape(-1,16);WG=np.fromfile(W+'/w',np.uint8).reshape(-1,8)
off=np.array([float(q) for q in re.search(r'peilikuvan ero mm \S+ \[([^\]]*)\]',open('o_%s.txt'%reg).read()).group(1).split()]);MIR=np.array([-1.,1,1])
ours={i for i,u in enumerate(U)}
lab=lab.copy();lab[np.isin(lab,list(ours))]=-1
import glob
from ker import _vox
nm={};[nm.setdefault(u[0],i) for i,u in enumerate(U)]
for f in glob.glob('osat/*.json'):
    z=json.load(open(f));b=[m for m in M if m['id']==z['id']][0]
    if b['s']!='muscle' or b['e']!='R' or b['n'] not in nm: continue
    v=np.array(z['V']).reshape(-1,3);t=np.array(z['F']).reshape(-1,3).astype(np.int64);s_=_vox(v,t,G.o,G.h,G.n)
    if s_.any(): lab[s_&(lab<0)]=nm[b['n']];print(b['n'],int(s_.sum()))
old=np.full(N,-1,np.int16)
for i,u in enumerate(U): old[u[5]]=nm[u[0]]
def field(L): # how deep in its own muscle, and where the nearest place outside it is
    D=np.zeros(N,np.float32);V=np.zeros(N+(3,),np.float32)
    for i in np.unique(L[L>=0]):
        z=L==i;b=tuple(slice(max(0,q.min()-2),q.max()+3) for q in np.where(z));y=z[b];d,ix=edt(y,return_indices=True);k=np.where(y);D[b][k]=d[k]*H;V[b][k]=np.stack([(ix[c][k]-k[c])*H for c in range(3)],1)
    return D,V
ins=inside(G);bone=np.zeros(N,np.int16)-1
for m in ins:
    if m['s'] in('bone','cart'): bone[G.vox(m)]=0
Dn,Vn=field(lab);Do,_=field(old);Db,Vb=field(bone)
TB=[m for m in M if m['s'] in('artery','vein','nervep')];rep=[];SK=np.load('seinat_%s.npz'%reg)['depth'].astype(np.float32);SG_=np.stack(np.gradient(gaussian_filter(SK,1.5),H),-1)
for e in 'RL':
    P=[];own=[]
    for j,m in enumerate(TB):
        if m['e']!=e: continue
        v,tr=mesh(m);ed=np.unique(np.sort(np.concatenate([tr[:,[0,1]],tr[:,[1,2]],tr[:,[2,0]]]),1),axis=0);ln=np.linalg.norm(v[ed[:,0]]-v[ed[:,1]],axis=1);ex=[v[ed[ln>1.2*r,0]]*(1-r_/(r+1))+v[ed[ln>1.2*r,1]]*(r_/(r+1)) for r in(1,2,4) for r_ in range(1,r+1)];nv=len(v);v=np.concatenate([v]+ex);v=v if e=='R' else (v+off)*MIR
        if ((v>G.o+1)&(v<G.o+G.n*H-1)).all(1).any(): P.append(v);own.append(np.where(np.arange(len(v))<nv,j,-1-j))
    P=np.concatenate(P);own=np.concatenate(own);ty=np.array([{'artery':0,'vein':1,'nervep':2}[m['s']] for m in TB])[np.where(own<0,-1-own,own)];_,c=np.unique(np.c_[np.floor(P/1.2).astype(int),ty],axis=0,return_inverse=True);c=c.ravel();n=np.bincount(c);A0=np.stack([np.bincount(c,P[:,i])/n for i in range(3)],1)
    ing=((A0>G.o+1)&(A0<G.o+G.n*H-1)).all(1);keep=np.where(ing)[0];A0=A0[keep];cty=(np.bincount(c,ty)/n).round()[keep];edge=np.min(np.minimum(A0-G.o,G.o+G.n*H-A0),1);FAR=np.array([1000.,0,0]);A9=A0+cty[:,None]*FAR;tree=cKDTree(A9);Dq,Iq=tree.query(A9,k=60,distance_upper_bound=9.);Iq=np.where(np.isfinite(Dq),Iq,len(A0));Dq=np.minimum(Dq,99)
    at=lambda p: tuple(np.clip(np.floor((p-G.o)/H).astype(int),0,np.array(N)-1).T)
    q0=at(A0);same=old[q0];d0=Do[q0];b0=Db[q0];k0=np.minimum(SK[q0],4.5);A=A0.copy();g=lambda s:np.exp(-Dq**2/(2*s*s))*(Iq<len(A0))
    W4=g(2.6);W5=g(1.8);W1=g(1.1);z3=np.zeros((1,3));L0=np.zeros(len(A0))
    for it in range(110):
        q=at(A);d=Dn[q];l=lab[q];allow=np.where(l==same,np.maximum(d0,.5),.5);need=np.maximum(d-allow,0);v=Vn[q]*(need/np.maximum(d,.1))[:,None];nb_=np.maximum(Db[q]-np.maximum(b0,.3),0);v=np.where((nb_>0)[:,None],Vb[q]*(nb_/np.maximum(Db[q],.1))[:,None],v);sn=np.maximum(k0-SK[q],0);v=np.where((sn>.1)[:,None],SG_[q]*sn[:,None],v);k=(need>0)|(nb_>0)|(sn>.1);w=(W4 if it<60 else W5)*np.r_[np.where(k,(np.linalg.norm(v,axis=1)+.3)**1.6,.02),0][Iq];u=(np.r_[v,z3][Iq]*w[...,None]).sum(1)/w.sum(1)[:,None]
        dU=(A-A0)*.985+.9*u;dU[edge<4]*=.5
        q9=np.linalg.norm(dU,axis=1);dU*=np.where(q9>6.5,6.5/np.maximum(q9,1e-6),1)[:,None]
        A=A0+(np.r_[dU,z3][Iq]*W1[...,None]).sum(1)/W1.sum(1)[:,None]
        if it==109: q=at(A);k=Dn[q]>1.45+np.where(lab[q]==same,np.maximum(d0-1.,0),0);rep.append((A[k],A[k]+Vn[q][k]*1.15));
        if it==109: print(e,it,'solmuja yli 1,5 mm',int((need>.6).sum()),'suurin %.1f'%need.max(),'siirto %.1f'%np.linalg.norm(A-A0,axis=1).max())
    dA=A-A0;t=np.linalg.norm(dA,axis=1);dA*=np.clip((t-.08)/.2,0,1)[:,None];d,i=tree.query(P+ty[:,None]*FAR,k=8,distance_upper_bound=6.);i=np.where(np.isfinite(d),i,len(A0));w=np.exp(-np.minimum(d,99)**2/(2*1.3**2))*(i<len(A0));sw=w.sum(1);dP=(np.r_[dA,z3][i]*w[...,None]).sum(1)/np.maximum(sw,1e-3)[:,None]
    for j in np.unique(own[own>=0]):
        k=own==j;m=TB[j];mv=dP[k]*(0. if m['n']=='Keskihermo' else 1)
        if np.linalg.norm(mv,axis=1).max()<.15: continue
        a=slice(m['v0'],m['v0']+m['v']);o,tr=mesh(m);x=o+(mv if e=='R' else mv*MIR);raw=RAW[a].copy();u16=np.round((x-LO['lo'])/LO['sc']*65535).clip(0,65535).astype('<u2');mvd=np.linalg.norm(mv,axis=1)>.02;b=raw[:,:6].copy();b[mvd]=np.ascontiguousarray(u16).view(np.uint8).reshape(-1,6)[mvd];raw[:,:6]=b
        _,cc=np.unique(o.round(3),axis=0,return_inverse=True);cc=cc.ravel()
        def nr(y): nn=np.cross(y[tr[:,1]]-y[tr[:,0]],y[tr[:,2]]-y[tr[:,0]]);S=np.zeros((cc.max()+1,3));[np.add.at(S,cc[tr[:,r]],nn) for r in range(3)];return (S/np.maximum(np.linalg.norm(S,axis=1),1e-9)[:,None])[cc]
        nn=raw[:,8:11].copy().view(np.int8)/127.+nr(x)-nr(o);nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-6)[:,None];r8=raw[:,8:11].copy();r8[mvd]=np.round(nn*127).astype(np.int8).view(np.uint8)[mvd];raw[:,8:11]=r8
        json.dump(dict(id=m['id'],V=x.round(3).ravel().tolist(),raw=raw.ravel().tolist(),W=WG[a].ravel().tolist(),F=tr.ravel().tolist(),virhe=[0,.45],t={},c=[]),open('osat/%s.json'%m['id'],'w'));print('  ',m['n'],m['e'],'enintään %.1f mm, %d/%d pistettä'%(np.linalg.norm(mv,axis=1).max(),mvd.sum(),len(mvd)))
    np.savez('uurre_%s.npz'%reg,a=np.concatenate([r[0] for r in rep]),b=np.concatenate([r[1] for r in rep]))
