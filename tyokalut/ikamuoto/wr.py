import numpy as np
def tang(v,n):
    v=v-(v*n).sum(1)[:,None]*n;l=np.linalg.norm(v,axis=1,keepdims=True);return v/np.maximum(l,1e-6)*(l>1e-4)
def fields(d):
    from mh import FB; from r import vn
    import json
    H='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/'
    rg={g['n']:np.array(g['j'][0]['p'] if g['j'] else [0,0,0.]) for g in json.load(open(H+'../rig.json'))['groups']}
    Y,yb,W,B,vis=(d[k] for k in('Y','yb','W','B','vis'));n=vn(Y,FB);N=len(Y);x,y,z=Y.T;s=np.where(x>=0,1.,-1.);ax_=abs(x)
    G=lambda v,r:np.exp(-(v/r)**2)
    P={k:Y[i] for k,i in dict(en=7796,ex=6812,al=11753,ch=7129,sn=343,prn=294,pg=5162,gn=780,gl=234,ls=455,li=496,st=520,na=133).items()}
    fr=np.clip(-n[:,1]*1.6+.1,0,1);S=np.stack([ax_,y,z],1);X=np.array([1.,0,0]);Z=np.array([0,0,1.])
    wt=np.full(N,.08);acc=np.zeros((N,3));tot=np.zeros(N)
    # limb / trunk default: transverse to the segment axis (relaxed skin tension lines)
    a=np.zeros((N,3))
    seg=lambda p,q:(rg[p]-rg[q])/np.linalg.norm(rg[p]-rg[q])
    for j,b in enumerate(B):
        sd='L' if b.endswith('.L') else 'R';k=b.split('.')[0]
        if k.startswith('upperarm'): v=seg('hum'+sd,'ulna'+sd)
        elif k.startswith('lowerarm'): v=seg('ulna'+sd,'hand'+sd)
        elif k.startswith('finger1'): v=seg('d1a'+sd,'d1c'+sd)
        elif k.startswith(('wrist','metacarpal','finger')): v=seg('hand'+sd,'d3b'+sd)
        elif k.startswith('upperleg'): v=seg('thigh'+sd,'shin'+sd)
        elif k.startswith('lowerleg'): v=seg('shin'+sd,'foot'+sd)
        elif k.startswith(('foot','toe')): v=np.array([0,1.,0])
        else: v=Z
        a+=W[:,j:j+1]*v
    base=tang(np.cross(a,n),n);base*=np.where((base@X)<0,-1,1)[:,None]
    def add(w,v,p=1.):
        nonlocal wt
        wt=np.maximum(wt,w*p);acc[:]+=(w**2)[:,None]*tang(np.broadcast_to(v,(N,3)).astype(float),n);tot[:]+=w**2
    head=np.clip((z-1420)/6,0,1);hl=1600
    # forehead: horizontal, across frontalis
    add(head*fr*np.clip((z-P['gl'][2]-1)/8,0,1)*np.clip((hl+6-z)/12,0,1)*np.clip((64-ax_)/16,0,1),X)
    # glabella: vertical (corrugator)
    add(head*G(ax_-7,7)*G(z-P['gl'][2]+3,11)*fr,Z,.9)
    # crow's feet: radial from the outer canthus
    r_=S-P['ex'];rr=np.linalg.norm(r_,axis=1);v=r_*np.c_[s,np.ones(N),np.ones(N)]
    add(head*np.clip((r_[:,0]+1)/4,0,1)*np.exp(-np.maximum(rr-6,0)/17)*np.clip(1.15-abs(r_[:,2])/28,0,1)*(vis>3),v)
    # lids
    ec=(P['en']+P['ex'])/2;e=(S-ec)/[14.,30,13.];q=np.linalg.norm(e[:,[0,2]],axis=1);add(head*G(q-1.25,.42)*fr*np.where(z<ec[2],1,.75),np.c_[(S-ec)[:,2]*s/169,np.zeros(N),-(S-ec)[:,0]/196],.8)
    # nasolabial fold: polyline alar -> beside mouth -> below corner
    def poly(L):
        L=np.array(L);bd=np.full(N,1e9);bv=np.zeros((N,3));pr=S[:,[0,2]]
        for p,q_ in zip(L[:-1],L[1:]):
            u=q_-p;t=np.clip(((pr-p)@u)/(u@u),0,1);dd=np.linalg.norm(pr-p-t[:,None]*u,axis=1);k=dd<bd;bd[k]=dd[k];bv[k]=np.array([u[0],0,u[1]])
        return bd,bv*np.c_[s,s*0+1,s*0+1]
    al,ch=P['al'][[0,2]],P['ch'][[0,2]]
    bd,bv=poly([al+[2,5],al+[9,-6],(al+ch)/2+[10,-2],ch+[8,2],ch+[9,-9]]);add(head*G(bd,6)*fr,bv)
    # perioral radial lines (orbicularis oris) and marionette lines
    m=S-(P['ls']+P['li'])/2;q=np.sqrt((m[:,0]/30)**2+(m[:,2]/17)**2);add(head*G(q-.95,.33)*fr*(ax_<ch[0]+7),np.c_[m[:,0]*s*.35,0*s,m[:,2]],.75)
    bd,bv=poly([ch+[2,-2],ch+[6,-22]]);add(head*G(bd,5)*fr,bv,.8)
    # cheek, chin, jowl
    ck=head*G((ax_-52)/1.,18)*G(z-(ec[2]+P['ch'][2])/2+6,32);add(ck,np.c_[s*.45,0*s,-np.ones(N)],.5)
    add(head*G(ax_,18)*G(z-P['pg'][2]+2,11)*fr,X,.45)
    # neck: transverse folds; nape rhomboid pattern; platysma
    nk=np.clip((z-1372)/16,0,1)*np.clip(((1428+np.clip((y+165)/90,0,1)*55)-z)/10,0,1)*np.clip((75-ax_)/12,0,1);add(nk*np.where(n[:,1]<.2,1,.75),np.cross(Z,n)*np.where(np.cross(Z,n)@X<0,-1,1)[:,None],.8)
    # hands, elbows, knees etc.
    hb=W[:,[j for j,b in enumerate(B) if b.startswith(('wrist','metacarpal','finger'))]].sum(1);dors=np.clip(n[:,1]*1.6+.3,0,1)
    add(hb*dors,base,.85)
    for g,p in(('ulna',1.),):
        for sd in'LR':
            c=rg[g+sd]+np.array([0,22,0]);add(np.clip(1.25-np.linalg.norm(Y-c,axis=1)/52,0,1)*np.clip(n[:,1]*1.5+.2,0,1),base,p)
    for sd in'LR':
        c=rg['shin'+sd]+np.array([0,-50,18]);add(np.clip(1.2-np.linalg.norm((Y-c)*[1,1,.8],axis=1)/62,0,1)*np.clip(-n[:,1]*1.5,0,1),base,.6)
        c=rg['hum'+sd]*np.array([.86,1,1])+np.array([0,-25,-45]);add(G(np.linalg.norm(Y-c,axis=1),38),base,.45)
        c=(rg['hum'+sd]+rg['ulna'+sd])/2;add(G(np.linalg.norm(Y-c,axis=1),95)*(ax_<abs(c[0])+45),base,.35)
        c=rg['foot'+sd];add(G(np.linalg.norm(Y-c,axis=1),50),base,.35)
        c=rg['thigh'+sd]*np.array([1,1,1.])+np.array([0,0,-60]);add(G(np.linalg.norm(Y-c,axis=1),110)*(ax_<95),base,.3)
    add(np.clip((1000-z)/90,0,1)*np.clip((z-840)/40,0,1)*np.clip(-n[:,1],0,1)*(ax_<150),X,.35)
    add(np.clip(n[:,1],0,1)*G(z-815,28)*(ax_<130),base,.5)
    k=np.clip(tot/.15,0,1)[:,None];dr=acc/np.maximum(tot,1e-9)[:,None]*k+base*(1-k);dr=tang(dr,n);bad=np.linalg.norm(dr,axis=1)<.5;dr[bad]=base[bad]
    return np.clip(wt,0,1),dr
def norwood(V,hair,skin):
    """0 = lost first, 1 = never. A function of the direction from the skull centre, so scalp and hair agree (Hamilton-Norwood order)."""
    from scipy.spatial import cKDTree
    c=np.array([0,-88,1555.]);u=V-c;u=u/np.linalg.norm(u,axis=1,keepdims=True)
    D=lambda p:np.degrees(np.arccos(np.clip(u@(np.array(p,float)/np.linalg.norm(p)),-1,1)))
    ax=np.stack([abs(u[:,0]),u[:,1],u[:,2]],1);Da=lambda p:np.degrees(np.arccos(np.clip(ax@(np.array(p,float)/np.linalg.norm(p)),-1,1)))
    temple=.03+.0125*np.maximum(Da([.50,-.62,.60])-4,0)      # frontotemporal corner first (II-III)
    vertex=.20+.0105*np.maximum(D([.05,.62,.78])-5,0)        # crown (III vertex-IV)
    front=.50+.006*np.maximum(D([0,-.78,.62])-6,0)           # frontal forelock last of the top (V-VI)
    k=.05;f=-k*np.log(np.exp(-temple/k)+np.exp(-vertex/k)+np.exp(-front/k)+np.exp(-.74/k))
    f=np.clip(f,0,.8)
    # permanent horseshoe: elevation limit by azimuth (front of ear .. nape)
    az=np.degrees(np.arctan2(abs(u[:,0]),-u[:,1]))   # 0 front, 90 ear, 180 back
    el=np.degrees(np.arcsin(np.clip(u[:,2],-1,1)));lim=np.interp(az,[0,55,75,100,140,180],[-5,8,17,20,20,16])
    t=np.clip((lim+8-el)/14,0,1);t=t*t*(3-2*t);f=f*(1-t)+t
    if skin:
        q=cKDTree(hair).query(V)[0];f=np.where((V[:,2]>1440)&(q<13),f,1.)
    return np.clip(f,0,1)
