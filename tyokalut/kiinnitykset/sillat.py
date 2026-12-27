# Loose pieces of nerves and vessels are joined to their trunk with short tubes; scraps without a likely join are removed.
import sys,json;import lib;from lib import *
from scipy.sparse.csgraph import dijkstra
raw=np.fromfile('raw.bin','u1').reshape(-1,16) # 16-byte vertices as packed
LO=np.array(M['lo']);SC=M['sc'];NEW={};LOG=[];DROP={}
def tube_info(W,idx,g,src): # end: centre, outward direction, radius
    d=dijkstra(g,False,src,limit=9);loc=np.where(np.isfinite(d))[0];a=loc[d[loc]<1.6];c=W[a].mean(0) if len(a)>2 else W[src]
    far=loc[(d[loc]>4)&(d[loc]<8)];c2=W[far].mean(0) if len(far) else c
    r=np.linalg.norm(W[a]-c,axis=1).mean() if len(a)>2 else .4
    band=loc[(d[loc]>1.5)&(d[loc]<4)]
    t=c-c2;n=np.linalg.norm(t);t=t/n if n>1e-3 else np.zeros(3)
    if len(band)>3 and n>1e-3:q=W[band]-c2;r=np.median(np.linalg.norm(q-np.outer(q@t,t),axis=1))
    return c,t,float(np.clip(r,.25,2.2))
def comps(ids):
    C=[]
    for i in ids:
        W,fx,g,n,l,ix,inv=weld(i);fl=l[fx[:,0]]
        for c in range(n):
            v_=np.where(l==c)[0]
            if len(v_)<4:continue
            d=dijkstra(g,False,v_[0]);a=v_[np.argmax(np.where(np.isfinite(d[v_]),d[v_],-1))];d=dijkstra(g,False,a);b=v_[np.argmax(np.where(np.isfinite(d[v_]),d[v_],-1))]
            C.append(dict(i=i,c=c,v=v_,W=W[v_],ix=ix[v_],len=float(d[b]),ends=[tube_info(W,None,g,a)+(ix[a],),tube_info(W,None,g,b)+(ix[b],)]))
    return C
def join(ids,roots,lim,lab,touch=1.2):
    C=comps(ids);n=len(C);X=np.concatenate([c['W'] for c in C]);o=np.repeat(np.arange(n),[len(c['W']) for c in C]);IXv=np.concatenate([c['ix'] for c in C]);t=cKDTree(X)
    pr=t.query_pairs(touch,output_type='ndarray');a,b=o[pr[:,0]],o[pr[:,1]];m=a!=b
    k,L=connected_components(sp.coo_matrix((np.ones(m.sum()),(a[m],b[m])),shape=(n,n)),False)
    root=np.zeros(k,bool)
    for q,c in enumerate(C):
        if c['i'] in roots:root[L[q]]=True
    done=root[L].copy();clen=np.bincount(L,[c['len'] for c in C]);print(lab,'kappaleita',n,'ryppäitä',k,'irti',int((~root).sum()))
    cand={}
    ends=[(q,e) for q in range(n) for e in range(2)];EP=np.array([C[q]['ends'][e][0] for q,e in ends]);ED=np.array([C[q]['ends'][e][1] for q,e in ends])
    # all possible joins: from an end to another cluster's surface
    J=[]
    nb=t.query_ball_point(EP,lim)
    for z,(q,e) in enumerate(ends):
        s_=np.array(nb[z]);s_=s_[L[o[s_]]!=L[q]] if len(s_) else s_
        if not len(s_):continue
        d=X[s_]-EP[z];D=np.linalg.norm(d,axis=1)+1e-6;cs=(d@ED[z])/D;cost=(D+3)*(1+.9*(1-cs));same=np.array([C[x]['i']==C[q]['i'] for x in o[s_]]);cost*=np.where(same,1,1.5)
        for cl in np.unique(L[o[s_]]):
            w=np.where(L[o[s_]]==cl)[0];w=w[cost[w].argmin()];J.append((cost[w],D[w],q,e,s_[w]))
    J.sort(key=lambda x:x[0]);par=np.arange(k)
    # grow from the trunk outwards, the cheapest join first (Prim)
    import heapq;inn=root.copy();adj={}
    for j in J:adj.setdefault(L[j[2]],[]).append(j);adj.setdefault(L[o[j[4]]],[]).append(j)
    H=[(j[0],id(j),j) for r in np.where(root)[0] for j in adj.get(r,[])];heapq.heapify(H);nb_=0
    while H:
        cst,_,j=heapq.heappop(H);A,B=L[j[2]],L[o[j[4]]]
        if inn[A] and inn[B]:continue
        nw=B if inn[A] else A
        if j[1]>lim or j[1]>6+1.0*clen[nw] or cst>lim*2.2:continue
        inn[nw]=True;q=j[2];c,tg,r,vx=C[q]['ends'][j[3]];T_=o[j[4]]
        LOG.append((lab,round(j[1],1),nm(C[q]['i']),nm(C[T_]['i'])));mk(C[q],j[3],X[j[4]],C[T_],IXv[j[4]]);nb_+=1
        for x in adj.get(nw,[]):heapq.heappush(H,(x[0],id(x),x))
    out=[q for q in range(n) if not inn[L[q]]];print('  siltoja',nb_,'jäi irti',len(out),'pituus',round(sum(C[q]['len'] for q in out)),'/',round(sum(c['len'] for c in C)),'mm')
    for q in out:DROP.setdefault(C[q]['i'],[]).append(C[q]['ix'].tolist());LOG.append((lab,'poisto',nm(C[q]['i']),round(C[q]['len']),C[q]['W'].mean(0).round().tolist()))
def mk(c,e,P2,T_,tv): # tube from the end of c to point P2 on T_
    p,tg,r,vx=c['ends'][e];i=c['i'];a0=IX[i][0];b0=IX[T_['i']][0];near_=np.linalg.norm(T_['W']-P2,axis=1)<4;cen=T_['W'][near_].mean(0) if near_.sum()>3 else P2;cen=P2+(cen-P2)*min(1,1.2/(np.linalg.norm(cen-P2)+1e-6));D=np.linalg.norm(cen-p)
    s0=p-tg*min(1.5,c['len']*.2);n=max(3,int(D/2)+2);u=np.linspace(0,1,n)[:,None];m0=tg*D*.9;m1=(cen-p)*.8
    Q=(2*u**3-3*u**2+1)*s0+(u**3-2*u**2+u)*m0+(-2*u**3+3*u**2)*cen+(u**3-u**2)*m1;Tn=np.gradient(Q,axis=0);Tn/=np.linalg.norm(Tn,axis=1)[:,None]+1e-9
    N0=np.cross(Tn[0],[.3,.5,.8]);N0/=np.linalg.norm(N0);k=8;rr=np.linspace(r*.96,r*1.05,n);V_=[];No=[]
    for z in range(n):
        N0=N0-Tn[z]*(N0@Tn[z]);N0/=np.linalg.norm(N0)+1e-9;B_=np.cross(Tn[z],N0);an=np.arange(k)*2*np.pi/k;dr=np.outer(np.cos(an),N0)+np.outer(np.sin(an),B_);V_.append(Q[z]+dr*rr[z]);No.append(dr)
    V_=np.vstack(V_);No=np.vstack(No);F_=[]
    for z in range(n-1):
        for y in range(k):a_,b_=z*k+y,z*k+(y+1)%k;F_+=[[a_,b_,a_+k],[b_,b_+k,a_+k]]
    for y in range(1,k-1):F_+=[[0,y+1,y],[(n-1)*k,(n-1)*k+y,(n-1)*k+y+1]]
    ra=raw[a0+vx];rb=raw[b0+tv];R=np.repeat(ra[None],len(V_),0).copy();U=np.repeat(np.linspace(0,1,n),k)
    R[:,:6]=np.round(np.clip((V_-LO)/SC,0,1)*65535).astype('<u2').view('u1').reshape(-1,6)
    fa,fb=int(ra[6:8].copy().view('<u2')[0]),int(rb[6:8].copy().view('<u2')[0]);R[:,6]=ra[6];R[:,7]=np.round(ra[7]*(1-U)+rb[7]*U) if P[i]['s']==P[T_['i']]['s'] else ra[7]
    R[:,8:11]=np.round(No*127).astype('i1').view('u1');R[:,12:15]=np.round(np.repeat(Tn,k,0)*127).astype('i1').view('u1')
    wa=np.zeros(61);np.add.at(wa,SK[a0+vx,:4],SK[a0+vx,4:]/255);wb=np.zeros(61);np.add.at(wb,SK[b0+tv,:4],SK[b0+tv,4:]/255);A=wa*(1-U[:,None])+wb*U[:,None];kk=np.argsort(-A,1)[:,:4];w=np.take_along_axis(A,kk,1);w/=w.sum(1,keepdims=True);qv=np.floor(w*255).astype(int);qv[:,0]+=255-qv.sum(1);kk[qv==0]=0
    X_=NEW.setdefault(i,[[],[],[],0]);X_[2].append(np.array(F_)+X_[3]);X_[0].append(R);X_[1].append(np.c_[kk,qv].astype('u1'));X_[3]+=len(R)
sy=lambda *s:[i for i,p in enumerate(P) if p['s'] in s and i<len(IX)]
idn={p['id']:i for i,p in enumerate(P)}
head=[i for i in sy('nerve') if not i in(1005,1006,1016)]
nv=sy('nervep')
cord=1096
join(nv+[cord]+[i for i in head if P[i]['n'] in('Ydinjatke','Aivosilta','Keskiaivot') or 'ydin' in P[i]['n'].lower()],[cord,1100,1101,1102],36,'hermot')
join(sy('artery'),[867],20,'valtimot',1.0)
join(sy('vein')+[803],[983],20,'laskimot',1.0)
json.dump(dict(new={int(i):dict(v=np.vstack(x[0]).ravel().tolist(),w=np.vstack(x[1]).ravel().tolist(),f=np.vstack(x[2]).ravel().tolist()) for i,x in NEW.items()},drop={int(i):sorted(int(a) for q in x for a in q) for i,x in DROP.items()}),open('sillat.json','w'))
json.dump(LOG,open('sillat_log.json','w'),ensure_ascii=False)
for l in sorted([l for l in LOG if l[1]!='poisto'],key=lambda l:-l[1])[:14]:print(l)
