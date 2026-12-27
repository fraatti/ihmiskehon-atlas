from mittaa import *
from scipy.spatial import cKDTree
out={}
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
for sd in ('left','right'):
    A=E[f'{sd} extensor hallucis longus'][0];Bn=E[f'distal phalanx of {sd} big toe'][0];X=v(A).copy();b=v(Bn)
    tip=X[X[:,1]<X[:,1].min()+2].mean(0)
    # base of the distal phalanx, on top: the hind 5 mm of the bone, highest point near its middle
    h=b[b[:,1]>b[:,1].max()-6];m=np.median(h[:,0]);h=h[np.abs(h[:,0]-m)<2.5];t=h[h[:,2].argmax()]+[0,-1.5,.6]
    D=t-tip;w=sm(48,0,np.linalg.norm(X-tip,axis=1))*(X[:,1]<tip[1]+48);Y=X+D*w[:,None]
    pr=E[f'proximal phalanx of {sd} big toe'][0]
    for _ in range(4): # stay on the bones
        for bn in (pr,Bn,E.get(f'{sd} first metatarsal bone',[pr])[0]):
            q,c=d(Y,bn);W=np.abs(igl.fast_winding_number(np.asfortranarray(v(bn)),np.asfortranarray(f(bn)),np.asfortranarray(Y)))>.5
            bad=W&(w>.02)&(q>.8);Y[bad]+=[0,0,.7]
    q,_=d(Y,Bn);print(sd,'siirto',D.round(1),'etäisyys nyt',q.min().round(2),'sisällä tyvijäsenessä',sum(np.abs(igl.fast_winding_number(np.asfortranarray(v(pr)),np.asfortranarray(f(pr)),np.asfortranarray(Y)))>.5))
    out[A]=Y
sk=ID['FMA7163']
for n in ['FMA19235','FMA19236']:
    i=ID[n];X=v(i).copy();Y=X.copy()
    for k in range(8): # one smooth push per place that is outside
        w=np.abs(igl.fast_winding_number(np.asfortranarray(v(sk)),np.asfortranarray(f(sk)),np.asfortranarray(Y)))<.5
        if not w.any():break
        q,c=d(Y,sk);a=np.where(w,q,0).argmax();u=c[a]-Y[a];u/=np.linalg.norm(u);r=np.linalg.norm(Y-Y[a],axis=1);print(k,w.sum(),q[a].round(1),Y[a].round(0),u.round(2));Y+=u*((q[a]+1.5)*sm(32,3,r))[:,None]
    w=np.abs(igl.fast_winding_number(np.asfortranarray(v(sk)),np.asfortranarray(f(sk)),np.asfortranarray(Y)))<.5;print(n,'ulkona',w.sum(),'suurin siirto',np.linalg.norm(Y-X,axis=1).max().round(1),'reuna',np.linalg.norm((Y-X)[f(i)[:,0]]-(Y-X)[f(i)[:,1]],axis=1).max().round(1));out[i]=Y
json.dump({int(k):y.round(3).tolist() for k,y in out.items()},open('uudet.json','w'))
