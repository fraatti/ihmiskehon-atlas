import numpy as np,json,sys,os,trimesh
from multiprocessing import Pool
from scipy.spatial import cKDTree
from lm import *
import names
from base import split
rng=np.random.default_rng(1)
def obj(p):
    G={};cur=None;v=[];
    for l in open(p):
        if l[0]=='v' and l[1]==' ': v.append([float(x) for x in l.split()[1:4]])
        elif l[:2] in('o ','g '): cur=G.setdefault(l[2:].strip(),[])
        elif l[0]=='f':
            f=[int(x.split('/')[0])-1 for x in l.split()[1:]]
            if cur is None: cur=G.setdefault('p',[])
            for k in range(1,len(f)-1): cur.append((f[0],f[k],f[k+1]))
    v=np.array(v);o={}
    for k,f in G.items():
        u,inv=np.unique(np.array(f),return_inverse=True);o[k]=(v[u],inv.reshape(-1,3))
    return o
def vn(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);r=np.zeros_like(v)
    for k in range(3): np.add.at(r,f[:,k],n)
    return r/(np.linalg.norm(r,axis=1,keepdims=True)+1e-12)
def load(i):
    v,f=next(iter(obj(f'dec2/{i}.obj').values()));n0=vn(v,f)
    # transfer smooth normals from the full-resolution scan mesh
    h=np.fromfile(B+i+'.stl',dt,offset=84)['v'].astype(np.float64)
    q=np.round(h.reshape(-1,3)*200).astype(np.int64);key=(q[:,0]+2**20)*2**42+(q[:,1]+2**20)*2**21+q[:,2]
    _,ix,inv=np.unique(key,return_index=True,return_inverse=True);hv=h.reshape(-1,3)[ix];hf=inv.reshape(-1,3);hn=vn(hv,hf)
    d,j=cKDTree(hv).query(v,k=8);w=1/(d+.15);c=hn[j]
    w=w*(np.einsum('nkj,nj->nk',c,n0)>.2)
    n=(c*w[...,None]).sum(1);l=np.linalg.norm(n,axis=1,keepdims=True);n=np.where(l>1e-6,n/np.maximum(l,1e-9),n0)
    return i,v,f,n
S=rng.normal(size=(4000,3));S/=np.linalg.norm(S,axis=1,keepdims=True)
def ao(mi,v,n,N,far):
    out=np.zeros(len(v));m=len(v)
    for k in range(N):
        d=S[(np.arange(m)*7+k*131)%4000]+n*1.02;d/=np.linalg.norm(d,axis=1,keepdims=True)
        loc,ri,_=mi.intersects_location(v+n*.12+d*.05,d,multiple_hits=False)
        t=np.linalg.norm(loc-v[ri],axis=1);out[ri]+=np.clip(1-t/far,0,1)**.7
    return 1-out/N
from trimesh.ray.ray_pyembree import RayMeshIntersector as R
def aoself(a):
    i,v,f,n=a;s=np.ptp(v,axis=0).max()
    return ao(R(trimesh.Trimesh(v,f,process=False)),v,n,28,min(60,max(6,s*.5)))
def group(a):
    k,ps=a;V_=np.concatenate([p[1] for p in ps]);o=0;F=[]
    for p in ps: F.append(p[2]+o);o+=len(p[1])
    mi=R(trimesh.Trimesh(V_,np.concatenate(F),process=False))
    return {p[0]:ao(mi,p[1],p[3],28,45) for p in ps}
if __name__=='__main__':
    EN=dict(rows());meta=json.load(open('ext/meta.json'));con=json.load(open('contact.json'))
    with Pool(4) as pool:
        parts=pool.map(load,[i for i in EN if EN[i]!='set of pubic hairs'],chunksize=8)
        info={}
        for i,*_ in parts:
            b,s=split(EN[i]);info[i]=(*names.name(b),s,EN[i])
        E={}
        for k,(v,f) in obj('ext/ext.obj').items(): E.setdefault(k.split('__')[0],[]).append((v,f))
        for k,L in E.items():
            o=0;F=[]
            for v,f in L: F.append(f+o);o+=len(v)
            v=np.concatenate([x[0] for x in L]);f=np.concatenate(F)
            parts.append((k,v,f,vn(v,f)));info[k]=(meta[k][0],meta[k][1],meta[k][2],meta[k][3],meta[k][4],'*')
        s1=pool.map(aoself,parts,chunksize=8)
        fam={'bone':'b','cart':'b','tooth':'b','lig':'m','muscle':'m','nerve':'n','nervep':'x','skin':'s','sense':'e'}
        G={}
        for p in parts: G.setdefault(fam.get(info[p[0]][2],'o'),[]).append(p)
        s2={}
        for r in pool.map(group,sorted(G.items(),key=lambda a:-sum(len(p[1]) for p in a[1])),chunksize=1): s2.update(r)
    allv=np.concatenate([p[1] for p in parts]);lo=allv.min(0);sc=float(np.ptp(allv,axis=0).max())
    print('verts',len(allv),'tris',sum(len(p[2]) for p in parts),lo,sc)
    order=['bone','tooth','cart','lig','muscle','heart','artery','vein','nerve','nervep','sense','resp','digest','uro','endo','skin']
    ps=sorted(zip(parts,s1),key=lambda a:order.index(info[a[0][0]][2]))
    ids=[p[0][0] for p in ps];ix={k:n for n,k in enumerate(ids)}
    man=[];vb=open('raw.v','wb');fb=open('raw.i','wb')
    for (i,v,f,n),a in ps:
        q=np.zeros((len(v),12),np.uint8)
        q[:,:6]=np.round((v-lo)/sc*65535).astype('<u2').view(np.uint8).reshape(-1,6)
        q[:,6]=np.round(np.clip(a,0,1)*255);q[:,7]=np.round(np.clip(s2[i],0,1)*255)
        q[:,8:11]=np.round(n*127).astype(np.int8).view(np.uint8)
        vb.write(q.tobytes());fb.write(f.astype('<u4').tobytes())
        fi,la,sy,d,s,en=info[i]
        man.append(dict(id=i.replace('nsn',''),n=fi,l=la,s=sy,d=d,e=s,v=len(v),f=len(f)*3,c=[[ix[x[0]],*x[1:]] for x in con.get(i,[])],x=int(en=='*'),en='' if en=='*' else en.replace(', nsn','')))
    json.dump(dict(lo=lo.tolist(),sc=sc,parts=man),open('raw.json','w'),ensure_ascii=False)
