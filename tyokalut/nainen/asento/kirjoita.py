# 6: the whole female body in the standing pose -> data/nainen.{v,i,alt,json}
from taivuta import *;import sys,json,trimesh,igl,scipy.sparse as sp,time,re
sys.path.insert(0,S+'kat/nainen/skriptit');from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
t0=time.time();src=open(S+'kat/nainen/skriptit/nainen_koosta.py').read();i=src.index('def fn(v,f)');j=src.index('def clean(v,f)');rng=np.random.default_rng(3);SPH=rng.normal(size=(4000,3));SPH/=np.linalg.norm(SPH,axis=1)[:,None];ns={'np':np,'S':SPH};exec(src[i:j],ns);vn,ao=ns['vn'],ns['ao']
D=pickle.load(open(S+'as/koottu.pkl','rb'));Q,own=D['Q'],D['own'];z0=np.array([0,0,D['z0']]);A=S+'kat/nainen/data/';m=json.load(open(A+'nainen.json'));lo0=np.array(m['lo']);sc0=m['sc'];RV=np.fromfile(A+'nainen.v',np.uint8).reshape(-1,16);RI=np.fromfile(A+'nainen.i','<u4');RA=np.fromfile(A+'nainen.alt',np.uint8).reshape(-1,16)
pos=lambda r:r[:,:6].copy().view('<u2')*sc0/65535+lo0;nor=lambda r:r[:,8:11].copy().view(np.int8)/127.
own={n:('hand'+k[-1] if re.match(r'(f\d[pmd]|mc1)[RL]',k) else k) for n,k in own.items()}
FIX=lambda p:p['s'] in('heart','resp','digest','uro','endo','nerve','fatv','tooth','sense') or p['s']=='cart' and re.search('disc|costal',p['en']) or p['s']=='bone' and p['en'] not in own
G=D['G'];hand={f'hand{s}':[k+s for k in('mc1',)+tuple(f'f{i}{c}' for i in range(5) for c in 'pmd')] for s in'RL'}
def ring(F,n): e=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0);W=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();return sp.diags(1/np.maximum(1,np.asarray(W.sum(1)).ravel()))@W
def soft(n,F,k):
    L=ring(F,len(n))
    for _ in range(k):n=.5*n+.5*(L@n);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    return n
out=[];vo=io=ao_=0;P=[]
for p in m['parts']:
    r=RV[vo:vo+p['v']];f=RI[io:io+p['f']].reshape(-1,3).astype(np.int64);vo+=p['v'];io+=p['f'];a=None
    if p.get('alt'):a=RA[ao_:ao_+p['v']];ao_+=p['v']
    P.append([p,r,f,a])
C={}
def wt(p,v,f):
    if p['en'] in own:
        k=own[p['en']];k=k if k in N else 'hand'+k[-1];w=np.zeros((len(v),len(N)),np.float32);w[:,N.index(k)]=1;return w
    if FIX(p):w=np.zeros((len(v),len(N)),np.float32);w[:,0]=1;return w
    side_=None;w=weights(v);L=ring(f,len(v)).astype(np.float32)
    for _ in range(12):w=.5*w+.5*(L@w)
    return w/w.sum(1,keepdims=True)
new=[None]*len(P);alts=[None]*len(P)
for k in sorted(range(len(P)),key=lambda k:P[k][0]['s'] in('skin','fat')):
    p,r,f,a=P[k]
    v=pos(r);n=nor(r);A1,A2=r[:,6],r[:,7]
    if p['s'] in('skin','fat'):
        key='iho' if p['s']=='skin' else 'rasva';rest=D[key+'0'];y,f2=D[key];f2=f2.astype(np.int64);w=weights(rest);L=ring(f2,len(rest)).astype(np.float32)
        for _ in range(150 if key=='iho' else 60):w=.4*w+.6*(L@w)
        w/=w.sum(1,keepdims=True);_,fi,cp=igl.point_mesh_squared_distance(rest,v,f);b=trimesh.triangles.points_to_barycentric(v[f[fi]],cp);b=np.clip(np.nan_to_num(b,nan=1/3),0,1);b/=b.sum(1,keepdims=True);dl=((pos(a)-v)[f[fi]]*b[:,:,None]).sum(1)
        for _ in range(6):dl=.5*dl+.5*(L@dl)
        if key=='iho': # the skin is lifted where a bone or a muscle would come through it
            IN=np.concatenate([x[0] for x,q in zip(new,P) if x is not None and q[0]['s'] not in('fat','fatv')])
            for it in range(6):
                sd,fi2=igl.signed_distance(IN,y,f2,sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[:2];b=sd>-.7;need=np.zeros(len(y));
                for c in range(3):np.maximum.at(need,f2[fi2[b],c],sd[b]+1.)
                g=need.copy()
                for _ in range(14):g=np.maximum(L@g,need*.9)
                for _ in range(4):g=.5*g+.5*(L@g)
                y=y+soft(vn(y,f2),f2,8)*np.minimum(g,3)[:,None];print('nosto',it,int(b.sum()),round(float(sd.max()),1),flush=True)
        _,dr=bend(rest,w,Q,dl);nn=soft(vn(y,f2),f2,3);ya=y+dr;na=soft(vn(ya,f2),f2,3);mi=RM(trimesh.Trimesh(y,f2,process=False));s1=ao(mi,y,nn,28,60);s2=ao(mi,y,nn,28,45);L=ring(f2,len(y))
        for _ in range(3):s1=.5*s1+.5*(L@s1);s2=.5*s2+.5*(L@s2)
        new[k]=((y,f2,nn,np.round(s1*255).clip(0,255).astype(np.uint8),np.round(s2*255).clip(0,255).astype(np.uint8)));alts[k]=(ya,na);print(p['id'],len(y),'ao',round(float(s1.mean()),2),round(float((A1/255).mean()),2),round(time.time()-t0),flush=True);continue
    w=wt(p,v,f)
    if p['en'] in own and own[p['en']] not in N:g=G[own[p['en']]];y,nn=ap(g,v),n@g[:3,:3].T
    elif w[:,0].min()>.9999:y,nn=v,n
    else:y,nn=bend(v,w,Q,n);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    y=y-z0;new[k]=((y,f,nn,A1,A2))
    if a is not None:va=pos(a);_,dr=bend(v,w,Q,va-v);_,na=bend(v,w,Q,nor(a));alts[k]=(y+dr,na/(np.linalg.norm(na,axis=1)[:,None]+1e-9))
    # contact points and centres move with the nearest point of the part
    t=cKDTree(v);mv=y-v
    for c in p['c']:_,j=t.query(c[1:4]);c[1:4]=[int(round(x)) for x in np.array(c[1:4])+mv[j]]
    if p.get('ke'):_,j=t.query(p['ke'][:3]);p['ke'][:3]=[round(float(x),1) for x in np.array(p['ke'][:3])+mv[j]]
al=np.concatenate([x[0] for x in new]+[a[0] for a in alts if a]);lo=al.min(0);sc=float(np.ptp(al,axis=0).max());O=S+'as/ulos/data/';__import__('os').makedirs(O,exist_ok=True);fv,fi_,fa=open(O+'nainen.v','wb'),open(O+'nainen.i','wb'),open(O+'nainen.alt','wb')
for (p,*_),(y,f,n,a1,a2),a in zip(P,new,alts):
    q=np.zeros((len(y),16),np.uint8);q[:,:6]=np.round((y-lo)/sc*65535).astype('<u2').view(np.uint8).reshape(-1,6);q[:,6]=a1;q[:,7]=a2;q[:,8:11]=np.round(n*127).astype(np.int8).view(np.uint8);fv.write(q.tobytes());fi_.write(f.astype('<u4').tobytes());p['v']=len(y);p['f']=len(f)*3
    if a:q=q.copy();q[:,:6]=np.round((a[0]-lo)/sc*65535).astype('<u2').view(np.uint8).reshape(-1,6);q[:,8:11]=np.round(a[1]*127).astype(np.int8).view(np.uint8);fa.write(q.tobytes())
m['lo']=lo.tolist();m['sc']=sc;json.dump(m,open(O+'nainen.json','w'),ensure_ascii=False)
pickle.dump([(x[0],x[1]) for x in new],open(S+'as/uudet.pkl','wb'));print(round(time.time()-t0),'s')
