from tila import *;import time
z=np.load('mh/kentat.npz');g=Grid(z['O'],z['h'],z['F'].shape[:3]);AF=g.at(z['F'],SK);AR=g.at(z['R'],SK);ALm=g.at(z['L'],SK)[:,0];AFn=np.linalg.norm(AF,axis=1);AM=g.at(z['MS'],SK);AV=g.at(z['VS'],SK)
fn=np.cross(SK[SF[:,1]]-SK[SF[:,0]],SK[SF[:,2]]-SK[SF[:,0]]);vf=np.load('mh/vis.npz')['c']>4;ar=np.zeros(len(SK));a_=np.linalg.norm(fn,axis=1)/6*vf[SF].all(1)
for k in range(3): np.add.at(ar,SF[:,k],a_)
nn=np.load('mh/vis.npz')['n'];fd=(AF*nn).sum(1);AREA=ar.sum();aj=np.array([(ar*AR[:,j]**2*fd).sum()/(ar*AR[:,j]).sum() for j in range(8)]);wj=np.array([(ar*AR[:,j]).sum()/AREA for j in range(8)])
b0=meas(SK)
trk=(SL['front'][0]+SL['back'][0])/2;SJ=np.array([trk*1.35,trk,(SL['butt'][0]+SL['front'][0])/2,SL['thigh'][0],.55*SL['thigh'][0],SL['arm'][0],SL['fore'][0],SL['neck'][0]])   # belly more than the chest
SJ/= (SJ*wj).sum()
KV=1.32*.76 # litres of tissue per litre, see below
VU=.42
_vt=np.load('mh/vtab.npy')
def vgain(dV): return float(np.interp(dV,_vt[:,1],_vt[:,0])) if dV>_vt[0,1] else max(-3.5,dV/_vt[0,1]*_vt[0,0])
BMc=[23.1,27.3,32.0,36.9,42.4]
def vsd(F): return float(np.interp(F,FMIB,[1.3,1.7,1.8,2.1,2.2]))*min(1,F/FMIB[0])

T5=dict(vyotaro='waist',lantio='hip',reisi='thigh',pohje='calf',olkavarsi='arm');SDm={k:RG[v][2]*HT*10 for k,v in T5.items()}
pb=pred(FB,LB,AGE)
# the model is one man: his own small difference from the average man is kept, and only the change follows the regression
def target(F,L):
    p=pred(F,L,AGE);o={k:b0[k]+(float(p[v][0])-float(pb[v][0]))*HT*10 for k,v in T5.items()};o['kaula']=b0['kaula']+4.86*HT/1.75*(float(p['bmi'][0])-float(pb['bmi'][0]));return o,p
def state(F,L,dv=0.,vg=vgain):
    V=max(.25,vat178(F)+dv*vsd(F))*K3;V0=vat178(FB)*K3;m=musc(L);dV=V-V0;v=vg(dV);dS=((F-FB)*HT**2-dV*.76)*1.32;dT=dS*1e6/AREA*SJ;return V,m,v,dS,dT
AMd=g.at(z['M'],SK);AVd=g.at(z['V'],SK);AFu=AF/np.maximum(AFn,1e-6)[:,None]*np.clip(AFn/2,0,1)[:,None]
def shape(gv,m,v): # the skin may come nearer to the muscle than at rest only by the limit
    d=AF*(AR@gv)[:,None]+m*AM+v*AV;s=((d-m*AMd-v*AVd)*AFu).sum(1);return SK+d+AFu*np.maximum(0,-ALm-s)[:,None]
_rg=np.argmax(AR,1);LO=-np.array([1.2*np.percentile(ALm[vf&(_rg==j)&(AFn>1)],60)/aj[j] for j in range(8)])
RG8=np.array([6,1.2,6,6,6,6,1.2,4.])  # mm: how far a region may leave the thickness expected from its fat; regions without a measured girth hardly at all
def solve(F,L,dv=0.,vg=vgain,it=5,verb=0):
    V,m,v,dS,dT=state(F,L,dv,vg=vg);t,p=target(F,L);x=dT/aj;ks=list(t);lo=LO;x=np.maximum(x,lo)
    for i in range(it):
        c0=meas(shape(x,m,v));J=np.zeros((len(ks),8));e=.03 if it-i>0 else .03
        for j in range(8):
            y=x.copy();q=e if x[j]>=0 else -e;y[j]+=q;c=meas(shape(y,m,v));J[:,j]=[(c[k]-c0[k])/q for k in ks]
        ws=np.array([1/(.12*SDm[k]) if k in SDm else 1/5. for k in ks]);r=np.array([t[k]-c0[k] for k in ks]);A=np.vstack([J*ws[:,None],np.diag(aj/RG8)]);b=np.r_[r*ws,(dT-x*aj)/RG8]
        d=lsq_linear(A,b,bounds=(np.maximum(lo-x,-.4)-1e-6,np.full(8,.4))).x;x=x+d
        if np.abs(d*aj).max()<.3: break
    return x,m,v,V,t,meas(shape(x,m,v)),dT,dS
if __name__=='__main__':
    print('LO',LO.round(2),(LO*aj).round(1));print('area m2',AREA/1e6,'aj',aj.round(1),'share',wj.round(2),'SJ',SJ.round(2));vol=lambda X:(X[SF[:,0]]*np.cross(X[SF[:,1]],X[SF[:,2]])).sum()/6e6
    for n,(F,L) in dict(normaali=(4.5,19.17),lihava=(11.2,22),vahva=(3.2,25.9)).items():
        s=time.time();x,m,v,V,t,c,dT,dS=solve(F,L);print(n,'%.0fs'%(time.time()-s),'m %.2f VAT %.1f'%(m,V),'gain',x.round(2),'\n  dT expected',dT.round(1),'got',(x*aj).round(1),'\n ',{k:'%d→%d (tavoite %d)'%(b0[k],c[k],t.get(k,0)) for k in c})
        dl=((L-LB)*HT**2/1.06);dm=(F-FB)*HT**2/.9;print('  volume change l %.1f, from masses %.1f'%(vol(shape(x,m,v))-vol(SK),dl+dm))
