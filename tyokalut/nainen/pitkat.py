import pickle,json,numpy as np
P,info=pickle.load(open('parts.pkl','rb'))
def L(v,f): return np.linalg.norm(v[f]-v[np.roll(f,-1,1)],axis=2).max(1)
r=[]
for p in P:
    l=L(np.asarray(p[1]),p[2]); 
    if info[p[0]][2] not in('bone','skin','muscle'): r.append((l.max(),(l>60).sum(),p[0],*info[p[0]][:3:2]))
r.sort(reverse=True);print(*r[:22],sep='\n')
