# measured attachment patches of two CC BY 4.0 datasets carried to our bones -> siirto*.pkl [(muscle, role, side, part index, vertices in our mm, faces)]
exec(open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/myo.py').read().split("if __name__")[0])
U=T+'ulk/'; _,LA=load_areas(T+'uusi/data/kiinnitykset.muoto.json')
def one(n,e='R'): return [i for i in NAMES[n] if P[i]['e'] in(e,'')][0]
def cur(n,ro,bone):
    v=[a['v'].mean(0) for a in LA if a['bone']==P[bone]['id'] and a['r']==ro and any(P[ID[m]]['n']==n for m in a['m'])]; return np.mean(v,0) if v else None
def simil(X,Y,mir): # least-squares similarity X->Y, optionally mirrored
    a,b=X.mean(0),Y.mean(0); H=(Y-b).T@(X-a); u,s,vt=np.linalg.svd(H); d=np.sign(np.linalg.det(u@vt)); D=np.diag([1,1,(-d if mir else d)]); A=u@D@vt*((s*np.diag(D)).sum()/((X-a)**2).sum()); return A,b-A@a
def refine(q,dst,A,b,aff=True,n=80):
    d=np.asarray(trimesh.sample.sample_surface(dst,12000,seed=1)[0]); t=cKDTree(d); mir=np.linalg.det(A)<0
    for it in range(n):
        x=q@A.T+b; e,i=t.query(x); w=e<=np.quantile(e,.9); X,Y=q[w],d[i[w]]
        if aff and it>n*.6: B=np.linalg.lstsq(np.c_[X,np.ones(len(X))],Y,rcond=None)[0]; A=B[:3].T; b=B[3]
        else: A,b=simil(X,Y,mir)
    x=q@A.T+b; e=t.query(x)[0]; bk=cKDTree(x).query(d[::4])[0]; return A,b,np.median(e),np.quantile(e,.95),np.quantile(bk,.95)
def m_(k): return trimesh.Trimesh(*mesh(k),process=False)
if __name__=='__main__':
    A_=U+'apina/36-Homo-sapiens/'; tri=lambda f: trimesh.load(A_+f+'.obj',process=False,force='mesh'); out=[]
    H={n:tri('Humerus_'+n) for n in('TerMaj','SupraInfraTerMin','subscap')}; ref=np.asarray(H['TerMaj'].vertices); pats={'TeresMajor_Humerus':('Iso liereälihas','TerMaj'),'Supraspin_Humerus':('Ylempi lapalihas','SupraInfraTerMin'),'Infraspin_Humerus':('Alempi lapalihas','SupraInfraTerMin'),'TeresMin_Humerus':('Pieni liereälihas','SupraInfraTerMin'),'Subscapularis_humerus':('Lavanaluslihas','subscap')}
    Q={};RG={}
    for f,(n,h) in pats.items():
        g=tri(f); w=RG.get(h)
        if w is None: w=RG[h]=(np.eye(3),np.zeros(3)) if h=='TerMaj' else icp(H[h],H['TerMaj'])[:2]; q_=np.asarray(H[h].vertices[::97])@w[0].T+w[1]; print(h,'sama luu, ero',np.median(cKDTree(ref[::5]).query(q_)[0]).round(2),np.linalg.svd(w[0])[1].round(3))
        R_,t_=w; Q[f]=(n,np.asarray(g.vertices)@R_.T+t_,np.asarray(g.faces))
    k=one('Olkaluu'); q=np.asarray(trimesh.sample.sample_surface(H['TerMaj'],3000,seed=1)[0]); far=lambda X,c:X[np.argmax(np.linalg.norm(X-c,axis=1))]
    src=[];dst=[]
    for f,(n,v,_) in Q.items():
        c=cur(n,'k',k)
        if c is not None: src.append(v.mean(0)); dst.append(c)
    v0=mesh(k)[0]; o1=np.mean(src,0); o2=np.mean(dst,0); src+= [q[np.linalg.norm(q-o1,axis=1)>np.quantile(np.linalg.norm(q-o1,axis=1),.9)].mean(0)]; dst+=[v0[np.linalg.norm(v0-o2,axis=1)>np.quantile(np.linalg.norm(v0-o2,axis=1),.9)].mean(0)]
    A,b=simil(np.array(src),np.array(dst),False); m=m_(k); x=q@A.T+b; zc=1180 # upper half only: the twist of the shaft differs between people
    f=m.faces[(m.vertices[m.faces][:,:,2]>zc-20).all(1)]; A,b,*r=refine(q[x[:,2]>zc+15],trimesh.Trimesh(m.vertices,f,process=True),A,b); print('olkaluun yläosa',np.round(r[:2],2))
    for f,(n,v,fc) in Q.items():
        x=v@A.T+b; c=cur(n,'k',k); print(n,x.mean(0).round(0),'ero nykyiseen',None if c is None else np.linalg.norm(x.mean(0)-c).round(1)); out.append((n,'k','R',k,x,fc))
    pickle.dump(out,open(T+'siirtoA.pkl','wb'))
