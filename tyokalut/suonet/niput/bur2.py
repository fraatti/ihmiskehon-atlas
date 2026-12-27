# bur2.py <dir>: same measure as kriitikko2/bur.py: whole cross section inside a bone or a muscle -> bur_<dir>.pkl
import sys,pickle;from lib import *;from saannot import *
dn=sys.argv[1];X=D(dn).X;SR=[k for k,p in enumerate(P) if p['s'] in('artery','vein','nervep') or p['id'] in('FMA15571','FMA15572','spinal_cord')];Q=np.vstack([X[sl(k)] for k in SR]);own=np.concatenate([np.full(P[k]['v'],k) for k in SR]);off=dict(zip(SR,np.cumsum([0]+[P[k]['v'] for k in SR])));T={};res=[];TR=np.load(H+'runko.npy')
for j in[k for k,p in enumerate(P) if p['s'] in('bone','cart','muscle') and not(p['id']=='x')]:
    v=X[sl(j)];idx=np.flatnonzero(((Q>v.min(0))&(Q<v.max(0))).all(1))
    if not len(idx):continue
    idx=idx[wn(Q[idx],v,tri(j))**2>.25];ins=np.zeros(len(Q),bool);ins[idx]=1
    for i in np.unique(own[idx]):
        if i not in T:T[i]=cKDTree(X[sl(i)])
        li=ins[off[i]:off[i]+P[i]['v']]&(TR[sl(i)] if P[j]['s']=='muscle' else True);lj=ins[off[i]:off[i]+P[i]['v']];x=X[sl(i)];ii=np.flatnonzero(li);b=np.array([lj[n].all() for n in T[i].query_ball_point(x[ii],4.)])
        if b.sum()<3:continue
        B=x[ii][b];z=near(B,v,tri(j))[0];res.append((float(np.linalg.norm(B.max(0)-B.min(0))),int(b.sum()),float(z.max()),int(i),j,B[z.argmax()].round().astype(int).tolist()))
pickle.dump(res,open('bur_%s.pkl'%dn,'wb'))
def sm(r,n):
    b=[t for t in r if P[t[4]]['s']!='muscle'];m=[t for t in r if P[t[4]]['s']=='muscle' and not saa_lapi(t[3],t[4])]
    for l,q in(('luu/rusto',b),('lihas, jota ei lävistä',m)):
        f=[t for t in q if t[0]>=30];print(n,l,'(rungot)' if 'lihas' in l else '','pareja',len(q),'>=30 mm:',len(f),'osia',len({t[3] for t in f}),'pituus yht %d mm'%sum(t[0] for t in q),'>=5 mm syvällä',sum(t[2]>=5 for t in q),'pisteitä',sum(t[1] for t in q))
if __name__=='__main__':
    sm(res,dn);sm([t for t in res if liikkuu(t[3])],dn+' liikkuvat')
