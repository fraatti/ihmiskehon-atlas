# valitse.py <out>: per part the better of the refitted and the earlier weights, both under the new skin weights
from lib import *;import shutil,os,sys
o=np.load(H+'as_t4.npz');n=np.load(H+'as_w4.npz');q=o['q'];ow=OW[q];f=lambda z:np.array([np.bincount(ow,np.maximum(z['mx'],0)**2,len(P)),z['hit'].max(0),z['cnt'].sum(0)])
A,B=f(o),f(n);W=D('w4').W.copy();W0=D('g4').W;r=[]
for k,p in enumerate(P):
    if k==SKIN or (W[sl(k)]==W0[sl(k)]).all():continue
    if B[0,k]>A[0,k]*1.05+2 or B[1,k]>A[1,k]+1.5:r.append((nm(k),A[:,k].round(1).tolist(),B[:,k].round(1).tolist()));W[sl(k)]=W0[sl(k)]
print(len(r),r[:25]);os.makedirs(H+sys.argv[1],exist_ok=True)
for g in('a.v','x.npy'):shutil.copy(H+'w4/'+g,H+sys.argv[1])
W.tofile(H+sys.argv[1]+'/a.w')
