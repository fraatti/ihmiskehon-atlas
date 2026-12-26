import pickle,sys,re,json
from bake import *
import bake
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components,dijkstra
def comps(n,f):
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]]]);return connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(n,n)),directed=False)
def graph(v,f,extra=None):
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);w=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)+1e-3
    if extra is not None and len(extra[0]): e=np.concatenate([e,extra[0]]);w=np.concatenate([w,extra[1]])
    e=np.concatenate([e,e[:,::-1]]);return coo_matrix((np.r_[w,w],e.T),shape=(len(v),)*2).tocsr().minimum(1e9) if False else _min(e,np.r_[w,w],len(v))
def _min(e,w,n):
    k=e[:,0].astype(np.int64)*n+e[:,1];o=np.lexsort((w,k));k=k[o];u=np.r_[True,k[1:]!=k[:-1]];e=e[o][u];return coo_matrix((w[o][u],e.T),shape=(n,n)).tocsr()
def flow(vs,fs,seed): # surface distance (mm) from the seed points over loosely touching tubes
    o=np.cumsum([0]+[len(v) for v in vs]);v=np.concatenate(vs);f=np.concatenate([a+b for a,b in zip(fs,o)]);n,l=comps(len(v),f);t=cKDTree(v)
    d,j=t.query(v,k=24,distance_upper_bound=3.5,workers=4);a=np.repeat(np.arange(len(v)),24);j=j.ravel();d=d.ravel();ok=j<len(v);a,j,d=a[ok],j[ok],d[ok];m=l[a]!=l[j]
    D=np.full(len(v),np.inf);ex=[np.stack([a[m],j[m]],1),d[m]*2+.01]
    s=t.query(np.atleast_2d(seed),k=6)[1].ravel()
    for it in range(400):
        G=graph(v,f,ex) if it==0 else G
        if it==0: D=dijkstra(G,indices=s,min_only=True)
        bad=~np.isfinite(D)
        if not bad.any(): break
        # attach the closest stray component, then spread the distance inside its connected set
        good=np.flatnonzero(~bad);bi=np.flatnonzero(bad);dd,jj=cKDTree(v[good]).query(v[bi]);
        if it==0: _,L=connected_components(G,directed=False)
        ids=np.unique(L[bi]);
        for c in ids:
            q=L[bi]==c;k=np.argmin(dd[q]);src=bi[q][k];idx=np.flatnonzero(L==c);sub=G[idx][:,idx];r=dijkstra(sub,indices=np.searchsorted(idx,src));D[idx]=np.where(np.isfinite(r),r,0)+D[good[jj[q][k]]]+2*dd[q][k]
    D-=D.min();return np.split(D,o[1:-1])
def chain(P,start,end): # order the separate loops of the small bowel into one plausible path
    S=[]
    for v,f in P:
        n,l=comps(len(v),f)
        for c in range(n):
            ix=np.flatnonzero(l==c)
            if len(ix)<30: continue
            mp=np.full(len(v),-1);mp[ix]=np.arange(len(ix));g=graph(v[ix],mp[f[np.isin(f[:,0],ix)]]);a=np.argmax(dijkstra(g,indices=0));d=dijkstra(g,indices=a);S.append((ix,v[ix][a],v[ix][np.argmax(d)],d))
    return S
if __name__=='__main__':
    parts,info=pickle.load(open('parts.pkl','rb'));B={p[0]:p for p in parts};EI={x[5].replace(', nsn',''):k for k,x in info.items() if x[5] not in '*+'}
    st=sys.argv[1]
    if st=='ao':
        with Pool(4) as pool:
            s1=pool.map(aoself,parts,chunksize=8)
            fam={'bone':'b','cart':'b','tooth':'b','lig':'m','muscle':'m','nerve':'n','nervep':'x','skin':'s','sense':'e'};G={}
            for p in parts: G.setdefault(fam.get(info[p[0]][2],'o'),[]).append(p)
            s2={}
            for r in pool.map(group,sorted(G.items(),key=lambda a:-sum(len(p[1]) for p in a[1])),chunksize=1): s2.update(r)
        pickle.dump(({p[0]:a for p,a in zip(parts,s1)},s2),open('ao.pkl','wb'))
    if st=='flow':
        F={};rng_={}
        def run(name,ks,seed):
            r=flow([B[k][1] for k in ks],[B[k][2] for k in ks],seed)
            for k,x in zip(ks,r): F[k]=np.clip(x*10,0,65535)
            m=max(x.max() for x in r);rng_[name]=float(m);print(name,len(ks),round(m))
        sy=lambda s:[k for k in B if info[k][2]==s];valve=np.array([[8,-125,1262.]])
        pulm=lambda k:bool(re.search('[Kk]euhko(valtimo|laskimo)',info[k][0]))
        A=sy('artery');V_=sy('vein')
        aa=B[next(k for k in A if info[k][0]=='Nouseva aorta')][1];z0=aa[aa[:,2]<aa[:,2].min()+3].mean(0);print('aortic root',z0)
        run('artery',[k for k in A if not pulm(k)],z0)
        pt=B[next(k for k in A if info[k][0]=='Keuhkovaltimorunko')][1];run('pulmA',[k for k in A if pulm(k)],pt[pt[:,2]<pt[:,2].min()+3].mean(0))
        hw=B[EI['wall of heart']][1];hc=hw.mean(0);print('heart',hw.min(0),hw.max(0))
        port=[k for k in V_ if re.search('Porttila|Pernala|suolilieve|Mahalaukun',info[k][0])];Pv=[k for k in V_ if pulm(k)]
        run('portal',port,np.concatenate([B[k][1] for k in port])[[np.argmax(np.concatenate([B[k][1] for k in port])[:,2])]])
        run('pulmV',Pv,hc+[0,25,15]);run('vein',[k for k in V_ if k not in port and k not in Pv],np.array([hc+[-30,5,10]]))
        N=sy('nervep');cord=B['spinal_cord'][1]
        run('nerve',N+['spinal_cord'] if 'spinal_cord' not in N else N,cord[cord[:,2].argsort()[-5:]].mean(0))
        run('air',[k for k in B if info[k][5] in('trachea','bronchus')],B[EI['trachea']][1][B[EI['trachea']][1][:,2].argmax()])
        run('ureter',[k for k in B if 'ureter' in info[k][5]],np.array([B[EI['right kidney']][1].mean(0),B[EI['left kidney']][1].mean(0)]))
        # gut: one coordinate 0..65535 from throat to rectum
        seg=dict(esophagus=(0,.10),stomach=(.10,.22),duodenum=(.22,.28),jejunum=(.28,.46),ileum=(.46,.64),colon=(.64,.94),rectum=(.94,1));cl={}
        path=[]
        def cline(v,d,n): # centre line = mean of iso-distance rings
            q=np.linspace(0,d.max(),n+1);i=np.clip(np.digitize(d,q)-1,0,n-1);return np.stack([v[i==k].mean(0) if (i==k).any() else [np.nan]*3 for k in range(n)])
        prev=None
        for nme,(a,b) in seg.items():
            k=EI[nme];v,f=B[k][1],B[k][2]
            if nme in('esophagus','stomach','duodenum','colon','rectum'):
                top=v[v[:,2].argmax()]
                if nme=='colon': il=B[EI['ileum']][1];cae=v[(v[:,0]<-25)&(v[:,2]<v[v[:,0]<-25][:,2].min()+6)];s=cae.mean(0)
                elif nme=='rectum': s=top
                elif nme=='esophagus': s=top
                elif nme=='duodenum': J=B[EI['jejunum']][1];q=v[cKDTree(v).query(J)[1][cKDTree(v).query(J)[0].argmin()]];d=flow([v],[f],q)[0];s=v[d.argmax()] # the bulb is the end away from the jejunum
                else: s=v[cKDTree(v).query(prev)[1]]
                d=flow([v],[f],s)[0]
                if nme=='stomach': # blend the distances from both ends, so the coordinate runs from the cardia to the pylorus
                    D2=B[EI['duodenum']][1];h=D2[D2[:,2]>np.percentile(D2[:,2],85)];p=v[cKDTree(h).query(v)[0].argmin()];e=flow([v],[f],p)[0];d=d/(d+e+1e-6);print('pylorus',p.round());d=d*300
                cl[nme]=cline(v,d,{'esophagus':24,'stomach':16,'duodenum':24,'colon':90,'rectum':12}[nme]);prev=cl[nme][-1];F[k]=(a+(b-a)*d/d.max())*65535
                if nme=='duodenum': dend=prev
        S=[(n,*x) for n in('jejunum','ileum') for x in chain([(B[EI[n]][1],B[EI[n]][2])],0,0)];caec=cl['colon'][3]
        for nme in('jejunum','ileum'):
            Q=[x for x in S if x[0]==nme];cur=dend if nme=='jejunum' else cur;k=EI[nme];o=np.zeros(len(B[k][1]));tot=sum(x[4].max() for x in Q);acc=0;a,b=seg[nme];L=[]
            tgt=caec if nme=='ileum' else B[EI['ileum']][1].mean(0)
            while Q:
                c=[(np.linalg.norm(p-cur)-.12*np.linalg.norm(p-tgt),i,r) for i,x in enumerate(Q) for r,p in((0,x[2]),(1,x[3]))]
                _,i,r=min(c);x=Q.pop(i);d=x[4] if not r else x[4].max()-x[4];o[x[1]]=acc+d;L.append(cline(B[k][1][x[1]],d,max(2,int(d.max()/9))));acc+=d.max();cur=x[3] if not r else x[2]
            F[k]=(a+(b-a)*o/max(tot,1))*65535;cl[nme]=np.concatenate(L);print(nme,'length',round(tot))
        app=EI['appendix'];F[app]=np.full(len(B[app][1]),.645*65535);t=cKDTree(B[EI['colon']][1])
        for k in B:
            if 'taenia' in info[k][5]: F[k]=F[EI['colon']][t.query(B[k][1])[1]]
        out={}
        for nme,(a,b) in seg.items(): q=cl[nme][~np.isnan(cl[nme][:,0])];out[nme]=dict(a=a,b=b,p=q.round(1).tolist());print(nme,q[0].round(),q[-1].round(),len(q))
        json.dump(out,open('gut.json','w'));pickle.dump((F,rng_),open('flow.pkl','wb'))
    if st=='write':
        s1,s2=pickle.load(open('ao.pkl','rb'));F,rg=pickle.load(open('flow.pkl','rb'));fib=pickle.load(open('fib.pkl','rb'));con=json.load(open('contact.json'))
        import os;from jako import split,extend;AG=dict(np.load('ikamuoto/ika2.npz')) if os.path.exists('ikamuoto/ika2.npz') else None;AS=max(np.abs(AG[k]).max() for k in AG if k[:5]=='disp_') if AG is not None else 0
        allv=np.concatenate([p[1] for p in parts]);lo=allv.min(0);sc=float(np.ptp(allv,axis=0).max())
        order=['bone','tooth','cart','lig','muscle','heart','artery','vein','nerve','nervep','sense','resp','digest','uro','endo','skin']
        ps=sorted(parts,key=lambda a:order.index(info[a[0]][2]));ix={p[0]:n for n,p in enumerate(ps)};man=[];vb=open('raw.v','wb');fb=open('raw.i','wb');nf=0
        for i,v,f,n in ps:
            sy=info[i][2]
            if sy not in('bone','tooth','cart','sense','heart'):
                v,f,n,par=split(v,f,n,14 if sy in('muscle','skin','lig','digest','resp','uro') else 9)
                if par:
                    s1[i]=extend(s1[i],par);s2[i]=extend(s2[i],par)
                    if i in F: F[i]=extend(F[i],par)
                    if AG is not None:
                        for a_ in('disp_','wr_','wdir_','norw_'):
                            if a_+i in AG: AG[a_+i]=extend(AG[a_+i],par)
            if 'iliotibial' in info[i][5]: v=v+np.asarray(n)*1.3 # lies over the muscles, never level with them
            q=np.zeros((len(v),16),np.uint8);q[:,:6]=np.round((v-lo)/sc*65535).astype('<u2').view(np.uint8).reshape(-1,6)
            q[:,6]=np.round(np.clip(s1[i],0,1)*255);q[:,7]=np.round(np.clip(s2[i],0,1)*255);q[:,8:11]=np.round(n*127).astype(np.int8).view(np.uint8)
            fi,la,sy,d,s,en=info[i];e=en.replace(', nsn','');fl=0
            if sy=='muscle' and e in fib:
                P,D,T=fib[e];dd,j=cKDTree(P).query(v,k=6);w=1/(dd+.5)**2;d0=D[j];d0=d0*np.sign(np.einsum('nkj,nj->nk',d0,d0[:,0]))[...,None];m=(d0*w[...,None]).sum(1);m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-9
                q[:,11]=np.round((T[j]*w).sum(1)/w.sum(1)*255);q[:,12:15]=np.round(m*127).astype(np.int8).view(np.uint8);fl=2;nf+=1
            elif sy=='skin' and AG is not None and 'disp_'+i in AG:
                dv=AG['disp_'+i];w=AG['wr_'+i];wd=AG['wdir_'+i];nr=AG['norw_'+i];q[:,12:15]=np.round(np.clip(dv/AS,-1,1)*127).astype(np.int8).view(np.uint8);q[:,11]=np.round(np.clip(w,0,1)*255);fl=3
                if 'hair' in e or 'eyebrow' in e: q[:,15]=np.round(np.clip(nr,0,1)*255)
                else: q[:,15]=255 # skin never thins out like hair
            elif i in F: q[:,12:14]=np.clip(F[i],0,65535).astype('<u2').reshape(-1,1).view(np.uint8);fl=1
            vb.write(q.tobytes());fb.write(f.astype('<u4').tobytes())
            man.append(dict(id=i.replace('nsn',''),n=fi,l=la,s=sy,d=d,e=s,v=len(v),f=len(f)*3,c=[[ix[x[0]],*x[1:]] for x in con.get(i,[]) if x[0] in ix],x=int(en=='*'),a=int(en=='+'),k=fl,en='' if en in '*+' else e))
        rg['ika']=float(AS)/127;json.dump(dict(lo=lo.tolist(),sc=sc,parts=man,flow=rg),open('raw.json','w'),ensure_ascii=False);print(len(man),'parts; fibre data for',nf,'muscles')
