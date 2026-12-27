import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/as')
from lib import *
def fill(v,f,o,h,n): # inside of a closed surface: crossings of vertical lines
    q=(v-o)/h;t=q[f];a=t[:,:,:2];lo=np.ceil(a.min(1)).astype(int);hi=np.floor(a.max(1)).astype(int);T=np.zeros((n[0],n[1],n[2]+1),np.uint8);w=hi-lo+1;ok=(w>0).all(1);t,lo,w=t[ok],lo[ok],w[ok]
    e1=t[:,1]-t[:,0];e2=t[:,2]-t[:,0];D=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];K=w.max(0)
    for i in range(K[0]):
        for j in range(K[1]):
            m=(w[:,0]>i)&(w[:,1]>j)&(abs(D)>1e-12)
            if not m.any():continue
            x=lo[m,0]+i;y=lo[m,1]+j;px=x-t[m,0,0];py=y-t[m,0,1];s=(px*e2[m,1]-py*e2[m,0])/D[m];r=(py*e1[m,0]-px*e1[m,1])/D[m];k=(s>=0)&(r>=0)&(s+r<=1);z=t[m,0,2]+s*e1[m,2]+r*e2[m,2];x,y,z=x[k],y[k],np.clip(np.ceil(z[k]),0,n[2]).astype(int);g=(x>=0)&(y>=0)&(x<n[0])&(y<n[1]);np.add.at(T,(x[g],y[g],z[g]),1)
    return (np.cumsum(T,2,dtype=np.uint8)[:,:,:-1]&1).astype(bool)
def grid(v,h,pad=6):
    o=v.min(0)-pad*h+np.array([.0137,.0291,.0173])*h;return o,tuple(np.ceil((v.max(0)+pad*h-o)/h).astype(int))
