import numpy as np,json,igl,re
S='/tmp/claude-0/s/453578437598/scratchpad/';P=json.load(open(S+'site/data/osat.json'))['parts'];IX=json.load(open('ix.json'));V=np.fromfile('v.bin','<f4').reshape(-1,3).astype(float);F=np.fromfile('f.bin','<u4').reshape(-1,3).astype(np.int64)
v=lambda i:V[IX[i][0]:IX[i][0]+IX[i][1]];f=lambda i:F[IX[i][2]:IX[i][2]+IX[i][3]]
def d(Q,i):
    r=igl.point_mesh_squared_distance(np.asfortranarray(Q),np.asfortranarray(v(i)),np.asfortranarray(f(i)));return np.sqrt(r[0]),r[2]
ID={p['id']:i for i,p in enumerate(P)};E={}
for i,p in enumerate(P):E.setdefault(p['en'],[]).append(i)
if __name__=='__main__':
    for a,b in [('left extensor hallucis longus','distal phalanx of left big toe'),('right extensor hallucis longus','distal phalanx of right big toe'),('left flexor hallucis longus','distal phalanx of left big toe'),('acromial part of left deltoid','left humerus'),('acromial part of right deltoid','right humerus'),('clavicular part of left deltoid','left humerus'),('spinal part of left deltoid','left humerus')]:
        A,B=E[a][0],E.get(b,[None])[0]
        if B is None:print('ei',b);continue
        q,c=d(v(A),B);k=q.argmin();print(a,'->',b,'etäisyys',q.min().round(1),'kohta',v(A)[k].round(0),c[k].round(0),'alin z',v(A)[:,2].min().round(0))
    sk=ID['FMA7163']
    for n in ['FMA19235','FMA19236']:
        w=igl.fast_winding_number(np.asfortranarray(v(sk)),np.asfortranarray(f(sk)),np.asfortranarray(v(ID[n])));q,_=d(v(ID[n]),sk);o=np.abs(w)<.5;print(n,'ulkona',o.sum(),'/',len(o),'max',q[o].max().round(1) if o.any() else 0)
