import sys,pickle; from fit import *; from ajo import *
from moc import Bvh,SEG
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
def stick(q,R,t):
    o=fk(q[:,:len(DOFS)],R,t); L=[]
    for s in'LR':
        c='#d22' if s=='R' else '#15c'; P=lambda g,p:pt(o,g+s,JP[p][s])
        a=[pt(o,'thigh'+s,JP['hip'][s]),P('shin','knee'),P('foot','ankle'),pt(o,'foot'+s,SOLE[s][1:].mean(0))]; 
        fo=[pt(o,'foot'+s,p) for p in(JP['ankle'][s],SOLE[s][0],SOLE[s][1:].mean(0))]
        # toes
        ti=q[:,len(DOFS)+(s=='R')]; b=SOLE[s][1:].mean(0); tp=b+np.stack([0*ti,-60*np.cos(ti),60*np.sin(ti)],-1); Rf,tt=o[IX['foot'+s]]; tip=np.einsum('fij,fj->fi',Rf,tp)+tt
        L+=[(a,c),(fo+[tip],c),([pt(o,'hum'+s,JP['sho'][s]),P('ulna','elb'),P('hand','wri'),pt(o,'hand'+s,HP[s][1])],c),([P('hand','wri'),pt(o,'hand'+s,JP['ix'][s])],'#e90'),([pt(o,'thigh'+s,JP['hip'][s]),pt(o,'pelvis',[0,-87,925])],'#333'),([pt(o,'neck',[0,-62,1392]),pt(o,'hum'+s,JP['sho'][s])],'#333')]
    L.append(([pt(o,'L5',[0,-87,925]),pt(o,'L3',[0,-98,980]),pt(o,'L1',[0,-89,1045]),pt(o,'neck',[0,-62,1392]),pt(o,'head',[0,-76,1474]),pt(o,'head',[0,-80,1640]),pt(o,'head',[0,-180,1560])],'#333')); return L
if __name__=='__main__':
    out=sys.argv[1];ids=sys.argv[2:];K=10; fig,ax=plt.subplots(len(ids)*2,K,figsize=(20,4.0*len(ids)))
    for n,i in enumerate(ids):
        r=pickle.load(open(f'ulos/{i}.pkl','rb')); f=np.linspace(0,len(r['R'])-1,K).astype(int); L=stick(r['Q'],r['R'],r['t']); hc=r['t']+r['R']@HIPC; tk=r['cfg']['take']; src=None
        if tk[:3] not in('mot','mm:','kir'): b=Bvh(tk); _,P=b.fk(1); P=P*LEG/b.leg(); src=interp(P,120,r['ts'])@r['Z'].T; h=(src[:,b.ix['LeftUpLeg']]+src[:,b.ix['RightUpLeg']])/2; src=src-h[:,None]+hc[:,None]
        for k,j in enumerate(f):
            for v,(u,sg) in enumerate(((1,-1),(0,1))):
                x=ax[n*2+v,k]; oo=hc[j]
                if src is not None:
                    for p_,q_ in SEG: x.plot([sg*(src[j,b.ix[p_],u]-oo[u]),sg*(src[j,b.ix[q_],u]-oo[u])],[src[j,b.ix[p_],2],src[j,b.ix[q_],2]],c='#bbb',lw=4,solid_capstyle='round')
                for l,c in L: x.plot([sg*(p[j,u]-oo[u]) for p in l],[p[j,2] for p in l],c=c,lw=1.5)
                x.axhline(0,c='#888',lw=.6); x.set_aspect('equal'); x.set_xlim(-950,950); z0=min(-60,oo[2]-900) if not r['cfg'].get('steps') else -60; x.set_ylim(-60,2150) ; x.axis('off')
                if v==0: x.set_title(f'{i} {j}' if k==0 else j,fontsize=8)
    plt.subplots_adjust(0,0,1,.985,0,0); plt.savefig(out,dpi=70)
