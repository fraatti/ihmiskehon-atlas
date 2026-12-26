# splits over-long triangle edges of soft parts (straight vessels and nerves are drawn with a few long triangles) so that they can bend at the joints
import numpy as np
def split(v,f,n,L):
    v=np.asarray(v,float);n=np.asarray(n,float);f=np.asarray(f,np.int64);T0=len(f)
    par=[]
    # vertices on seams are doubled: work on edges by index; a doubled edge has the same length, so both sides split alike
    for it in range(8):
        e=np.sort(np.stack([f,np.roll(f,-1,1)],2),2);l=np.linalg.norm(v[e[...,0]]-v[e[...,1]],axis=2);m=l>L
        if not m.any(): break
        key=e[...,0]*len(v)+e[...,1];u,inv=np.unique(key[m],return_inverse=True);a,b=u//len(v),u%len(v);par.append((a,b));mid=np.full(f.shape,-1);mid[m]=len(v)+inv
        nn=n[a]+n[b];nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;v=np.r_[v,(v[a]+v[b])/2];n=np.r_[n,nn]
        c=m.sum(1);out=[f[c==0]]
        for k in range(3):
            q=np.roll(f,-k,1);w=np.roll(mid,-k,1);mm=np.roll(m,-k,1)
            s=(c==1)&mm[:,0];A,B,C,M=q[s,0],q[s,1],q[s,2],w[s,0];out+=[np.c_[A,M,C],np.c_[M,B,C]]
            s=(c==2)&~mm[:,2];A,B,C,M,N=q[s,0],q[s,1],q[s,2],w[s,0],w[s,1];d=np.linalg.norm(v[A]-v[N],axis=1)<np.linalg.norm(v[M]-v[C],axis=1)
            out+=[np.c_[M,B,N],np.where(d[:,None],np.c_[A,M,N],np.c_[M,N,C]),np.where(d[:,None],np.c_[A,N,C],np.c_[A,M,C])]
        s=c==3;A,B,C=f[s].T;M,N,O=mid[s].T;out+=[np.c_[A,M,O],np.c_[M,B,N],np.c_[O,N,C],np.c_[M,N,O]];f=np.concatenate(out)
    return v,f,n,par
def extend(x,par): # carries a per-vertex value to the new vertices
    x=np.asarray(x)
    for a,b in par: x=np.concatenate([x,((x[a].astype(float)+x[b])/2).astype(x.dtype)])
    return x
