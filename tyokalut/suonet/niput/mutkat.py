# mutkat.py <dirs>: kinks of the courses: turn of the centre line over 8 mm steps
import sys;from verkko import *;from saannot import *
KS=[k for k,p in enumerate(P) if p['s'] in('artery','vein','nervep') and liikkuu(k) and p['id'] not in NIKAMA]
for dn in sys.argv[1:]:
    X=D(dn).X;T=[];O=[]
    for k in KS:
        x,w,c,r,e=tube(k,X);G=graph([k],X);C,E=G['C'],G['E'];n=len(C);A=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tolil().rows
        for i in range(n):
            if len(A[i])!=2:continue
            a,b=A[i];q=[z for z in A[a] if z!=i];s=[z for z in A[b] if z!=i];a=q[0] if len(q)==1 else a;b=s[0] if len(s)==1 else b;u,v=C[i]-C[a],C[b]-C[i];nu,nv=np.linalg.norm(u),np.linalg.norm(v)
            if min(nu,nv)<3:continue
            T.append(np.degrees(np.arccos(np.clip(u@v/nu/nv,-1,1))));O.append(k)
    T=np.array(T);O=np.array(O);print(dn,'taite p50 %.0f p95 %.0f p99 %.0f; yli 45 astetta %.2f %%, yli 70 %.2f %%'%(*np.percentile(T,[50,95,99]),(T>45).mean()*100,(T>70).mean()*100),[(P[k]['id'],P[k]['n'],int(((T>45)&(O==k)).sum())) for k in sorted(set(O),key=lambda k:-((T>45)&(O==k)).sum())[:8]],flush=True)
