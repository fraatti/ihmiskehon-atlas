# nyky.py: solid obstacles of the present site: bones, cartilages, joint cartilage and menisci -> (vertices, triangles, part names)
from lib import *
def esteet():
    b=json.load(open(H+'uusi/osat.json'))['parts'];v=np.fromfile(H+'uusi/a.v','u1').reshape(-1,16);x=v[:,:6].copy().view('<u2').astype(float)/65535*SC+LO;f=np.fromfile(H+'uusi/a.i','<u4').reshape(-1,3).astype(np.int64);vo=np.cumsum([0]+[p['v'] for p in b]);fo=np.cumsum([0]+[p['f']//3 for p in b]);V=[];F_=[];N=[];n=0
    for k,p in enumerate(b):
        if p['s'] in('bone','cart') or p['id'].startswith('nivelrusto') or 'kierukka' in p['n'].lower():
            V.append(x[vo[k]:vo[k+1]]);F_.append(f[fo[k]:fo[k+1]]+n);n+=p['v'];N.append((p['id'],p['s'],p['n'],V[-1],f[fo[k]:fo[k+1]]))
    return np.vstack(V),np.vstack(F_),N
if __name__=='__main__':
    import sys;from saannot import *
    v,f,N=esteet();print(len(N),'estettä',sum(n[0].startswith('nivelrusto') for n in N),'nivelrustoa')
    for dn in sys.argv[1:]:
        X=D(dn).X;KS=[k for k,p in enumerate(P) if p['s'] in('artery','vein','nervep') and liikkuu(k) and p['id'] not in NIKAMA];i=np.concatenate([np.arange(VO[k],VO[k+1]) for k in KS]);r=[];tot=0
        for id_,s,n,ov,of in N:
            m=((X[i]>ov.min(0))&(X[i]<ov.max(0))).all(1)
            if not m.any():continue
            z=sd(X[i[m]],ov,of)[0];c=(z<-.5).sum();tot+=c
            if c:r.append((int(c),round(float(-z.min()),1),n,nm(int(np.bincount(OW[i[m]][z<-.5]).argmax()))))
        print(dn,'seinäpisteitä luussa tai rustossa yli 0,5 mm:',tot,'/',len(i),sorted(r)[::-1][:14])
