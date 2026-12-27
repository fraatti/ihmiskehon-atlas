import json,sys,numpy as np,igl
S='/tmp/claude-0/s/453578437598/scratchpad/as/'
D=json.load(open(S+'syd2.json'));V=np.fromfile(S+'syd2.bin','<f4').reshape(-1,3).astype(float);F=np.fromfile(S+'syd2.idx','<u4').reshape(-1,3).astype(np.int64);P={n:(V[a:a+k],F[c:c+d]) for n,a,k,c,d in D}
w=P['wall of heart']
if __name__=='__main__':
  for n,(v,f) in P.items():
    u,i=np.unique(v.round(2),axis=0,return_inverse=True);g=i.ravel()[f];e=np.sort(np.concatenate([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]),1);q,c=np.unique(e,axis=0,return_counts=True);b=np.unique(q[c==1]);d=np.sqrt(igl.point_mesh_squared_distance(u,*w)[0]) if n!='wall of heart' else np.zeros(len(u))
    print(n,'pisteitä',len(u),'reunapisteitä',len(b),'reuna sydänseinästä mm',np.percentile(d[b],[0,25,50,75,100]).round(1) if len(b) else '-','z',u[:,2].min().round(1),u[:,2].max().round(1))
