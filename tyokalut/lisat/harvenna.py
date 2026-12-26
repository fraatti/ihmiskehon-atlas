# harvenna.py: pelvic groups down to the counts of Chen et al. 2020 (30 male cadavers): external + obturator 12.7 / 13.2, common + internal + presacral 9.7 / 9.5. The node closest to another one goes first.
import pickle,numpy as np
for id,k in(('imu_lantio_ulko_L',13),('imu_lantio_ulko_R',13),('imu_lantio_sisa_L',10),('imu_lantio_sisa_R',10)):
    v,f,c,inf=pickle.load(open(f'osat0/{id}.pkl','rb'));V=v.reshape(-1,62,3);C=V.mean(1);K=list(range(len(V)))
    while len(K)>k:
        D=np.linalg.norm(C[K][:,None]-C[K][None],axis=2)+np.eye(len(K))*1e9;s=np.sort(D,1);a=np.unravel_index(D.argmin(),D.shape);K.pop(min(a,key=lambda q:s[q,1]))
    V=V[K];ax=np.linalg.norm(V[:,0]-V[:,61],axis=1);u=(V[:,0]-V[:,61])/ax[:,None];ly=[2*np.linalg.norm(np.cross(x-x.mean(0),w),axis=1).max() for x,w in zip(V,u)]
    print(id,len(C),'->',len(K),'size before',inf['lyh'],inf['pit'],'now',np.mean(ly).round(2),ax.mean().round(2));inf={**inf,'n':len(K),'pit':round(float(ax.mean()),1)}
    pickle.dump((V.reshape(-1,3),np.concatenate([f[:120]+62*i for i in range(len(K))]),C[K] if len(c)==len(C) else c,inf),open(f'osat/{id}.pkl','wb'))
