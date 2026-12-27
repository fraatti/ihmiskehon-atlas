"""nopea.py <new dir>: quick comparison on 40 hard poses of the visible parts: skin, muscle, vessels, nerves, ligaments"""
import sys;from lib import *;from multiprocessing import Pool
o=load(sys.argv[1]);w0=load(H+'/d0').W;B,N=poses();r=np.random.default_rng(1);ids=[i for i,q in enumerate(N) if q[0] in('ojentajat','pystypunnerrus','nosto','jooga','kyykky','maastaveto','juoksu','potku','syotto','vapaaheitto','karrynpyora','selkauinti')][::3];B=B[ids]
def one(k):
    p=o.P[k];x=o.X[sl(o,k)];f=tri(o,k)
    if p['s'] not in('skin','muscle','lig','artery','vein','nervep','lymf'): return None
    e=edges(f);l0=np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1);q=l0>.4;e=e[q];l0=l0[q];R=[]
    for w in(w0[sl(o,k)],o.W[sl(o,k)]):
        m=np.ones(len(e));c=0;sh=0
        for b in B: y=pose(x,w,b);t=np.linalg.norm(y[e[:,0]]-y[e[:,1]],axis=1)/l0;m=np.maximum(m,t);c+=(t>2.5).sum();sh+=(t<.25).sum()
        R+=[(m>2.5).sum(),c,round(float(m.max()),1),sh]
    return R
if __name__=='__main__':
    os.environ['OPENBLAS_NUM_THREADS']='1'
    with Pool(4) as po: r=po.map(one,range(len(o.P)),chunksize=8)
    S={}
    for k,q in enumerate(r):
        if q: a=S.setdefault(o.P[k]['s'],np.zeros(6));a+=np.array(q)[[0,1,3,4,5,7]]
    print(len(B),'poses; system: ever>2.5 / edge-poses>2.5 / edge-poses<0.25 before | after')
    for s,a in S.items(): print('%-8s'%s,a[:3].astype(int),a[3:].astype(int))
    for z in sorted([(q[4],q[6],q[0],q[2],o.P[k]['en'] or o.P[k]['n'],o.P[k]['e']) for k,q in enumerate(r) if q],key=lambda z:-z[0])[:int(sys.argv[2]) if len(sys.argv)>2 else 25]: print('after',z[0],'x%.1f'%z[1],'before',z[2],'x%.1f'%z[3],*z[4:])
