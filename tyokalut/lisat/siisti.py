# siisti.py: moves the new tubes and nodes to free places in the present atlas (bone, vessels, muscles, organs, skin)
import sys,pickle,re,time
from luku import *
from sisa import *
from leikkaus import *
from scipy.ndimage import gaussian_filter1d as gf
a=lue('site','tyo');O,C,ST=pickle.load(open('../src/loppu.pkl','rb'));REC={x['id']:x for x in json.load(open('../ulos/osat.json'))}
s_=lambda f:[i for i,p in a.I.items() if f(i,p)]
bone=s_(lambda i,p:p['s'] in('bone','tooth','cart'));mus=s_(lambda i,p:p['s']=='muscle');ves=s_(lambda i,p:p['s'] in('artery','vein'));org=s_(lambda i,p:p['s'] in('resp','digest','uro','endo','heart','nerve') and not re.search('sylki|Sylki|rihelma|vatsapaid|Vatsapaid',p['n']))
CT={}
def ct(k,ids):
    if k not in CT: CT[k]=comptri(a.D,ids)
    return CT[k]
skin=['FMA7163']
NR={'sciatic':12,'saphenous':8}
EXC={'sga':r'^Sisempi lonkkavaltimo','iga':r'^Sisempi lonkkavaltimo','ipa':r'^Sisempi lonkkavaltimo','ejv':r'^Solislaskimo','ductus':r'^Solislaskimo|^Sisempi kaulalaskimo','oba':'^$'}
def tubes(v,f,n0):
    l=kompo(v,f);e=np.concatenate([f[:,[0,1]],f[:,[1,2]]]);_,l=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(v),)*2),directed=False)
    for c in range(l.max()+1):
        ix=np.flatnonzero(l==c);k=n0 if (len(ix)-2)%n0==0 and c==0 else 8;assert (len(ix)-2)%k==0,(len(ix),k);yield ix,k
def frame_(p):
    t=np.gradient(p,axis=0);return t/(np.linalg.norm(t,axis=1,keepdims=True)+1e-9)
def turn(v,t0,t1): # smallest rotation taking t0 to t1
    x=np.cross(t0,t1);c=t0@t1;return v*c+np.cross(x,v)+np.outer(v@x,x)/(1+c)
def tubefix(id):
    k0=id.split('_')[0];v,f=O[id];v=v.astype(float).copy();f=f.astype(int);n0=NR.get(k0,10);lo,hi=v.min(0)-25,v.max(0)+25;ex=EXC.get(k0)
    L=[(Este(ct('b',bone),lo,hi),1.6,1.,.5),(Este(ct('s',skin),lo,hi),0,1.2,0),(Este([c for c in ct('v',ves) if not(ex and re.search(ex,a.I[c[0]]['n']))],lo,hi),1.,1.,.25),(Este(ct('o',org),lo,hi),.8,1.,.2),(Este([c for c in ct('m',mus)],lo,hi),.7,0.,.1)]
    main=None;info=[]
    for ix,n in tubes(v,f,n0):
        m=(len(ix)-2)//n;R=v[ix[:m*n]].reshape(m,n,3);p0=R.mean(1);r=np.linalg.norm(R-p0[:,None],axis=2);rm=r.mean(1);p=p0.copy()
        if main is not None:
            d=np.linalg.norm(main[0]-p0[0],axis=1);j=d.argmin();w=np.clip(1-np.arange(m)/max(2,m*.7),0,1)[:,None];p=p+(main[1][j]-main[0][j])*w
        if k0=='sciatic': # the branches that belong to this body show where its trunk runs: the course is drawn to them
            S=id[-1];i_=NERVE['sciatic'][S=='R'];P=[e for _,e,_ in stumps(*a.D[i_],CUT['sciatic'][S=='R'])]+[(np.array([(1 if S=='L' else -1)*x,y,z])) for x,y,z in((82,-46,779),)]
            z=p[:,2];w=np.zeros(m);D_=np.zeros((m,3))
            for e in P:
                j=np.argmin(abs(z-e[2]));g=np.exp(-((z-e[2])/22.)**2);w+=g;D_+=g[:,None]*((e-p[j])*[1,1,0])
            w2=np.clip(w,0,1)[:,None];p=p+D_/(w[:,None]+1e-6)*w2*.85;p=p+(gf(p,3,axis=0,mode='nearest')-p)*np.clip(np.minimum(np.arange(m),np.arange(m)[::-1])/4,0,1)[:,None];print(id,'stumps',len(P),'moved',np.linalg.norm(p-p0,axis=1).max().round(1))
        hold=np.clip(np.minimum(np.arange(m),np.arange(m)[::-1] if k0 not in('ejv',) else np.arange(m)[::-1])/3.,0,1)[:,None]
        st=p.copy();best=(9e9,p)
        for it in range(90):
            mv=np.zeros_like(p);bad=0
            for E,w,kr,g0 in L:
                d,g=E.d(p)
                if w==0: d=-d;g=-g;nd=np.clip(rm*kr+1.5-d,0,3);w=1.5 # stay below the skin
                else: nd=np.clip(rm*kr+g0-d,0,3)
                bad+=(nd*w).sum();mv+=w*nd[:,None]*g
            if bad<best[0]: best=(bad,p.copy())
            if bad<.1: break
            p=p+gf(mv,1.,axis=0,mode='nearest')*.45*hold;p[1:-1]+=.10*(p[:-2]+p[2:]-2*p[1:-1])*hold[1:-1]
        p=best[1];q=gf(p,1.0,axis=0,mode='nearest');p=p+(q-p)*hold*.7
        for it in range(60): # last: nothing touches bone, vessels or the skin
            mv=np.zeros_like(p);bad=0
            for z,(E,w,kr,g0) in enumerate(L[:3]):
                d,g=E.d(p)
                if w==0: d,g=-d,-g;nd=np.clip(rm+1.2-d,0,2)
                else: nd=np.clip(rm*1.2+(.6 if z==0 else .3)-d,0,2)
                bad+=nd.sum();mv+=nd[:,None]*g*(1.4 if z==0 else 1)
            if bad<.02: break
            p=p+gf(mv,.6,axis=0,mode='nearest')*.6*hold
        t0,t1=frame_(p0),frame_(p)
        for i in range(m): v[ix[i*n:(i+1)*n]]=p[i]+turn(R[i]-p0[i],t0[i],t1[i])
        v[ix[m*n]]+=p[0]-p0[0];v[ix[m*n+1]]+=p[-1]-p0[-1]
        if main is None: main=(p0,p)
        info.append((m,round(float(np.linalg.norm(p-p0,axis=1).max()),1),round(best[0],1)))
    return v,f,main[1],info
def nodes(id):
    if 0: pass
    v,f=O[id];V=v.astype(float).reshape(-1,62,3);lo,hi=v.min(0)-20,v.max(0)+20;N_=[near_(ct(k,i),lo,hi) for k,i in(('b',bone),('v',ves),('m',mus),('o',org),('s',skin))]
    g=np.arange(-14,14.1,2.);G=np.stack(np.meshgrid(g,g,g),-1).reshape(-1,3);G=G[np.linalg.norm(G,axis=1)<14.5];G=G[np.argsort(np.linalg.norm(G,axis=1))];out=[];cs=[];rs=[];mv=[];sc=[];drop=0
    for X in V:
        c=X.mean(0);X=X-c;ax=X[0]-X[61];ll=np.linalg.norm(ax);u=ax/ll;ss=np.linalg.norm(np.cross(X,u),axis=1).max()*2;done=None;E=[Este(k,c-13,c+13,1.2,m=9) for k in N_]
        for scale in(1,.85,.7):
            for a0,b0 in((0,33),(33,250),(250,800),(800,len(G))): # near places first
                Q=c+G[a0:b0]; # the ellipsoid is tested by three spheres along its axis
                h=max(0,(ll-ss)/2)*scale;rr=ss/2*scale;cl=np.full(len(Q),9.)
                for z in(2,1,3,0,4):
                    if E[z].t is None: continue
                    w=np.flatnonzero(cl>0.05)
                    if not len(w): break
                    q=np.concatenate([Q[w]-u*h,Q[w],Q[w]+u*h]);d=E[z].d(q)[0]
                    if z==4: d=-d-1.5
                    cl[w]=np.minimum(cl[w],d.reshape(3,-1).min(0)-rr*(.92 if z==2 else 1.))
                for c2,r2 in zip(cs,rs): cl=np.minimum(cl,np.linalg.norm(Q-c2,axis=1)-r2-(ss+ll)/4*scale)
                w=np.flatnonzero(cl>0.05)
                if len(w): done=(Q[w[0]],scale);break
            if done: break
        if not done: drop+=1;continue
        cs.append(done[0]);rs.append((ss+ll)/4*done[1]);mv.append(np.linalg.norm(done[0]-c));sc.append((ss*done[1],ll*done[1]));out.append(X*done[1]+done[0])
    n=len(out);F=np.concatenate([f[:120].astype(int)+62*k for k in range(n)]);sc=np.array(sc)
    return np.concatenate(out),F,np.array(cs),dict(n=n,pois=drop,lyh=round(float(sc[:,0].mean()),1),pit=round(float(sc[:,1].mean()),1),siirto=round(float(np.median(mv)),1),smax=round(float(max(mv)),1))
if __name__=='__main__':
    al=[ct('b',bone),ct('v',ves),ct('m',mus),ct('o',org)];t0=time.time()
    for id in REC:
        if not re.match(sys.argv[1],id): continue
        if id.startswith('tarsus'):
            v,f=O[id];v=v.astype(float);e=Este(ct('s',skin),v.min(0)-9,v.max(0)+9);
            for _ in range(20): d,g=e.d(v);nd=np.clip(d+.5,0,1);v=v-g*nd[:,None]*.6
            C2=v;inf=None
        elif id.startswith('imu_'):
            try: v,f,C2,inf=nodes(id)
            except ValueError as e: print(id,'ERR',e);continue
        else: v,f,C2,inf=tubefix(id)
        pickle.dump((v,f.astype(int),C2,inf),open('osat/'+id+'.pkl','wb'))
        lo,hi=v.min(0),v.max(0);r=[{a.I[i]['n'][:22]+a.I[i]['e']:c for i,c in sorted(inside(v,near_(k,lo,hi,5))[1].items(),key=lambda q:-q[1])[:4]} for k in al];sk=int((~inside(v,ct('s',skin))[0]).sum());print(id,len(v),inf,'|',*r,'| outside skin',sk,round(time.time()-t0),flush=True)
