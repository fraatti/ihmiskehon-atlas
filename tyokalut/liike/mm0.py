import numpy as np
S='/tmp/claude-0/s/453578437598/scratchpad/ext_src/mm/mm/mm-fit/'
B=[(0,1),(1,2),(2,3),(0,4),(4,5),(5,6),(0,7),(7,8),(8,9),(9,10),(8,11),(11,12),(12,13),(8,14),(14,15),(15,16)]
for w in('w01','w05'):
    a=np.load(S+f'{w}/{w}_pose_3d.npy'); print(w,a.shape,a[0,:3,0],a[0,-1,0],a.dtype); P=a[:,:,1:].transpose(1,2,0)
    print('bones',{b:(round(float(np.median(np.linalg.norm(P[:,b[0]]-P[:,b[1]],axis=1)))),round(float(np.std(np.linalg.norm(P[:,b[0]]-P[:,b[1]],axis=1))))) for b in B}); print('root',P[::20000,0].round())
    fr=a[0,:,0]; 
    for l in open(S+f'{w}/{w}_labels.csv'):
        s,e,r,n=l.strip().split(','); 
        if n in('squats','pushups','dumbbell_rows','situps'):
            i=np.searchsorted(fr,int(s)); print(n,'start pose hip-rel',(P[i]-P[i,0]).round()[[1,4,3,6,8,10,13,16]].tolist()); 
