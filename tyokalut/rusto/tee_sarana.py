from tee import *
def rg(a,b,n=11): return np.radians(np.linspace(a,b,n))
def hinge(head,cup,ax,p0,g,cos=.3):
    fc,d=facing(cup,head,g,cos); a,p,rm=axisfit(fc[::max(1,len(fc)//400)],head,ax,p0,np.radians([-25,-12,12,25] )); return fc,np.median(d),a,p,rm
def cup(m,other,gm,h,seed=None,cos=.25,it=3):
    def phi(V,N):
        d,c=near(V,other);u=(c-V)/np.maximum(d,1e-6)[:,None];return np.minimum(gm-d,(np.where(d<.5,1,(u*N).sum(1))-cos)*3)
    p,_=facing(m,other,gm-1,.5); return patch(m,lambda q:near(q,other)[0]<gm+3,phi,h,[p.mean(0)] if seed is None else seed,1,it)
def headp(m,fc,gm,a,p,angs,h,extra=None,it=3):
    B=lambda q:sweep(q,fc,a,p,angs)
    def phi(V,N):
        f=gm-B(V); return f if extra is None else np.minimum(f,extra(V,N))
    c=fc.mean(0); return patch(m,lambda q:B(q)<gm+3,phi,h,[near(c[None],m)[1][0]],1,it)
def flexsign(a,p,far,want):  # which turn sense moves the point far towards want
    return 1 if (rot(a,p,.2,far[None])[0]-far)@want>0 else -1
if __name__=='__main__':
  which=sys.argv[1]
  for s,e,x in sides():
    if which=='kyynar':
        hi,ui,ri=[en(s+' '+k) for k in('humerus','ulna','radius')];H_,U,R_=osa(hi),osa(ui),osa(ri); a0,p0=jt('ulna'+e,'eF'+e)
        fc,gm,a,p,rm=hinge(H_,U,a0,p0,5.5); sg=flexsign(a,p,U.vertices[U.vertices[:,2].argmin()],np.array([0,-1,0]))
        frr,dr=facing(R_,H_,7,.4)
        # humerus: swept by the ulna and by the radial head over 0-145 deg (the model stands at 11 deg of flexion)
        # the trochlea and the capitulum turn round the fitted axis: the surface is where the bone keeps its radius round that axis
        al=a*np.sign(a[0])*x; hv=np.array(H_.vertices); lg=np.linalg.svd(hv-hv.mean(0),full_matrices=False)[2][0]; lg*=np.sign(lg[2]); up=lg-lg@al*al; up/=np.linalg.norm(up); an=np.cross(al,up); an*=np.sign(-an[1])
        def cyl(V): w=V-p; X=w@al; u,v=w@up,w@an; return X,np.hypot(u,v),np.degrees(np.arctan2(v,u))%360,u,v
        q,fi=trimesh.sample.sample_surface(H_,300000,seed=0);q=np.array(q);X,r_,th,_,_=cyl(q); gx=np.arange(-20,9,1.); Rx=np.array([np.median(r_[(abs(X-g)<.8)&(th>60)&(th<240)&(r_<20)]) for g in gx])
        def phi(V,N):
            X,r_,th,u,v=cyl(V); rn=((N@up)*u+(N@an)*v)/np.maximum(r_,.1); arc=lambda lo,hi:np.minimum(((th-lo+90)%360-90),((hi-th+90)%360-90))*np.pi/180*9
            tr=np.minimum.reduce([X+17.5,8-X,1.3-abs(r_-np.interp(X,gx,Rx)),arc(28,296),(rn-.35)*8]); ca=np.minimum.reduce([X-6.5,26.8-X,arc(22,192),(rn-.5)*8,(15-r_)]); return np.maximum(tr,ca)
        V,F=patch(H_,lambda q:np.linalg.norm(np.cross(q-p,a),axis=1)<20,phi,1.6,[near((p+an*12)[None],H_)[1][0]],1,4)
        w=(V-p)@a*np.sign(a[0])*x  # + = lateral
        lo,hi_=w.min(),w.max(); tr=np.interp((w-lo)/(hi_-lo),[0,.25,.5,.62,.8,1],[.96,.96,1.15,1.27,1.08,1.08])
        # around the axis: thinner at the back
        n0=V-p;n0-=((n0@a)[:,None]*a);bk=n0[:,1]/np.linalg.norm(n0,axis=1); T=tr*np.interp(bk,[-1,0,.5,1],[.95,1.1,1.0,.75])
        add('humD'+e,hi,V,F,T,2,[ui,ri],.5); print(s,'hinge rms %.2f'%rm,'gap %.1f'%gm,'distal humerus %.1f'%area(V,F))
        V,F=cup(U,H_,gm+2.2,1.5); add('ulna'+e,ui,V,F,.95,2,[hi],.5); print('  ulna %.1f'%area(V,F))
        c2,_=near(np.array(R_.vertices),U); rh=np.array(R_.vertices)[R_.vertices[:,2]>R_.bounds[1,2]-12]
        V,F=cup(U,osa(ri),4.2,1.3,[near(rh.mean(0)[None],U)[1][0]]); print('  radial notch %.1f'%area(V,F)); add('ulnaR'+e,ui,V,F,.92,1.6,[ri],.55)
        top=R_.bounds[1,2]; hc=rh[rh[:,2]>top-6].mean(0); axr=np.array([hc[0]-rh[rh[:,2]<top-8][:,0].mean(),hc[1]-rh[rh[:,2]<top-8][:,1].mean(),8.]); sh=np.array(R_.vertices); sh=sh[(sh[:,2]<top-10)&(sh[:,2]>top-22)]; axr=hc-sh.mean(0); axr/=np.linalg.norm(axr)
        def phir(V,N): z=(V-hc)@axr; return np.minimum(z+4.5,(N@axr+.35)*6)
        V,F=patch(R_,lambda q:q[:,2]>top-16,phir,1.5,[near((hc+axr*9)[None],R_)[1][0]],1,3); q=V-hc;rad=np.linalg.norm(q-(q@axr)[:,None]*axr,axis=1);N=normals(V,F,1); side=N@axr<.5
        R0=np.percentile(rad,97); T=np.where(side,np.interp((V-hc)@axr,[-4.5,3],[.35,1.02]),np.interp(rad/R0,[0,.5,.75,.95],[.73,.77,.86,1.10])); print('  radial head %.1f'%area(V,F),'radius %.1f'%R0); add('radH'+e,ri,V,F,T,1.5,[hi,ui],.5)
        # wrist end of the radius
        ca=[osa(en(s+' '+k)) for k in('scaphoid','lunate')];cm=trimesh.util.concatenate(ca); rb=R_.bounds[0,2]
        V0=np.array(R_.vertices); 
        def phiw(V,N):
            d,c=near(V,cm);u=(c-V)/d[:,None]; return np.minimum(6.8-d,((u*N).sum(1)-.35)*5)
        V,F=patch(R_,lambda q:q[:,2]<rb+16,phiw,1.4,None,1,4); q=V[:,0]*x; mid=np.interp(0,[0,1],[0,1]); print('  distal radius %.1f'%area(V,F),np.ptp(V,0).round(1)); add('radD'+e,ri,V,F,np.interp((q-q.min())/np.ptp(q),[0,.3,.45,.6,1],[.6,.6,.8,.7,.7]),1.6,[en(s+' scaphoid'),en(s+' lunate'),en(s+' ulna')],.7)
    if which=='nilkka':
        ti,fi,ta=[en(s+' '+k) for k in('tibia','fibula','talus')];Ti,Fi,Ta=osa(ti),osa(fi),osa(ta); a0,p0=jt('foot'+e,'nF'+e)
        fc,gm,a,p,rm=hinge(Ta,Ti,a0,p0,4.5); ff,df=facing(Fi,Ta,5.5,.4); sg=flexsign(a,p,p+np.array([0,0,50.]),np.array([0,-1,0])) # leg leaning forwards = dorsiflexion
        ang=rg(-50*sg,20*sg,11)
        def phi(V,N): return np.maximum(gm+1.1-sweep(V,fc,a,p,ang),np.median(df)+.8-sweep(V,ff,a,p,ang))
        V,F=patch(Ta,lambda q:q[:,2]>Ta.bounds[0,2]+8,phi,1.5,[near(fc.mean(0)[None],Ta)[1][0]],1,4); N=normals(V,F,2); d,_=rim(V,F)
        up=N[:,2]; edge=np.exp(-((up-.75)/.22)**2); T=.95+.45*edge; T=T*1.1/np.average(T); add('tal'+e,ta,V,F,T,2,[ti,fi],.48); print(s,'hinge rms %.2f gap %.1f fibula gap %.1f'%(rm,gm,np.median(df)),'talus %.1f'%area(V,F))
        V,F=cup(Ti,Ta,gm+3.0,1.5,None,.1); add('tibD'+e,ti,V,F,1.16,2,[ta],.52); print('  tibia %.1f'%area(V,F))
        V,F=cup(Fi,Ta,np.median(df)+1.6,1.4); add('fibD'+e,fi,V,F,.85,1.8,[ta],.45); print('  fibula %.1f'%area(V,F))
    if which=='kasi':
        FN=['index finger','middle finger','ring finger','little finger'];O=['second','third','fourth','fifth']
        J=[(f'{s} {o} metacarpal bone',f'proximal phalanx of {s} {k}',f'd{i+2}a'+e,'mcp') for i,(o,k) in enumerate(zip(O,FN))]+[(f'proximal phalanx of {s} {k}',f'middle phalanx of {s} {k}',f'd{i+2}b'+e,'pip') for i,k in enumerate(FN)]+[(f'middle phalanx of {s} {k}',f'distal phalanx of {s} {k}',f'd{i+2}c'+e,'dip') for i,k in enumerate(FN)]+[(f'{s} first metacarpal bone',f'proximal phalanx of {s} thumb','d1b'+e,'mcp1'),(f'proximal phalanx of {s} thumb',f'distal phalanx of {s} thumb','d1c'+e,'ip1')]
        for hb,cb,g,k in J:
            hi,ci=en(hb),en(cb);H_,C=osa(hi),osa(ci);a0,p0=jt(g,'fF'+e); fc,gm,a,p,rm=hinge(H_,C,a0,p0,2.6)
            def lg(m): v=np.array(m.vertices);u,sv,vt=np.linalg.svd(v-v.mean(0),full_matrices=False);return vt[0]*np.sign(vt[0]@(C.centroid-H_.centroid))
            l1,l2=lg(H_),lg(C); far=C.vertices[np.argmax(np.array(C.vertices)@l2)]; pal=np.cross(a,l1)
            # flexion turns the finger to the palm: the palm lies on the side of the thumb tip/flexor side = front of the hanging hand
            sg=1 if rot(a,p,.3,far[None])[0]@np.array([-x*.75,-.0,.65])>far@np.array([-x*.75,0,.65]) else -1
            nowf=np.degrees(np.arctan2(np.cross(l1,l2)@a,l1@l2))*sg; lo,hi_={'mcp':(-20,90),'pip':(0,100),'dip':(0,70),'mcp1':(0,55),'ip1':(-15,80)}[k]
            V,F=headp(H_,fc,gm+.75,a,p,rg((lo-nowf)*sg,(hi_-nowf)*sg,10),1.3); V2,F2=cup(C,H_,gm+1.0,1.2)
            Th=Tc={'mcp':{'2':.75,'3':.55,'4':.55,'5':.5},'pip':dict.fromkeys('2345',.42),'dip':{'2':.4,'3':.35,'4':.45,'5':.4},'mcp1':{'1':.55},'ip1':{'1':.4}}[k][g[1]]
            if x>0: print(k,hb,'rms %.2f gap %.1f flexion now %.0f'%(rm,gm,nowf),'head %.2f cup %.2f'%(area(V,F),area(V2,F2)),'axis',a.round(2))
            add(f'{k}_h_{g}',hi,V,F,Th,.8,[ci],.52);add(f'{k}_c_{g}',ci,V2,F2,Tc,.8,[hi],.48)
        hi,ci=en(f'{s} first metacarpal bone'),en(f'{s} trapezium');M_,T_=osa(hi),osa(ci)
        for nm,i,A_,B_,oi,t in(('cmcM',hi,M_,T_,ci,.7),('cmcT',ci,T_,M_,hi,.8)):
            V,F=cup(A_,B_,3.6,1.3); add(nm+e,i,V,F,t,1.,[oi],.5); print(nm,'%.2f'%area(V,F))
  LAY=[l for l in LAY if 'V' in l]; pickle.dump(LAY,open(H+f't/L_{which}.pkl','wb'))
