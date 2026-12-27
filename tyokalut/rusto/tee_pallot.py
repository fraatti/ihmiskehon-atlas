from tee import *
CC=json.load(open(H+'t/pallot.json')) if False else {}
for s,e,x in sides():
    fi,hi=en(s+' femur'),en(s+' hip bone');f,h=osa(fi),osa(hi)
    c,r,_,_=robust(f,np.array([x*78.,-88,822]),24.); c2,r2,_,_=robust(h,c,r+2,-1)
    lig=osa(335 if x>0 else 334).vertices; fov=lig[np.linalg.norm(lig-c,axis=1)<r+1.2].mean(0); u=np.array([-x*.995,0,-.1])
    ax=np.array([-x*.72,-.15,.62]);ax/=np.linalg.norm(ax)   # neck axis, about 126 deg neck-shaft angle
    def phi(V,N):
        d=np.linalg.norm(V-c,axis=1);a=1.-abs(d-r); hole=((V-c)/d[:,None])@(np.array([10*x,-18,-17])/26.7)>.90; a=np.where(hole,np.maximum(a,.5),a); g=np.degrees(np.arccos(np.clip(((V-c)/d[:,None])@u,-1,1)))*np.pi/180*r-6.5
        return np.minimum(np.minimum(a,np.where(hole,.5,((N*(V-c)).sum(1)/d-.8)*5)),g*.4) # a shallow hollow by the neck belongs to the head
    V,F=patch(f,lambda p:np.linalg.norm(p-c,axis=1)<r+5,phi,1.9,[c+ax*r*.2+np.array([0,0,r])]); 
    v=(V-c)/r; T=1.75*(.72+.42*sm((v@np.array([0,-.35,.94])+.6)/1.4)); add('femH'+e,fi,V,F,T*1.7/T.mean(),3,[hi],.54); print(s,'fovea',fov.round(),'head %.1f'%area(V,F),'sphere share %.2f'%(area(V,F)*100/(4*np.pi*r*r)))
    def phi2(V,N):
        w=V-c2;d=np.linalg.norm(w,axis=1);q=(d-r2); return np.minimum(1.-q,((-(N*w).sum(1)/d)-.55)*4)
    V,F=patch(h,lambda p:(np.linalg.norm(p-c2,axis=1)<r2+7),phi2,1.9,[c2+np.array([x*2,4,r2])],it=6)
    v=(V-c2)/r2; T=1.*(.8+.45*sm((v@np.array([x*.5,-.35,.8])+.4)/1.4)); add('acet'+e,hi,V,F,T*1.4/T.mean(),3,[fi],.46); print('   acetabulum %.1f'%area(V,F))
    ui,si=en(s+' humerus'),en(s+' scapula');hu,sc=osa(ui),osa(si);c,r,_,_=robust(hu,np.array([x*155.,-75,1322]),24.);c2,r2,_,_=robust(sc,c,r+2,-1)
    HA=np.array([-x*.74,.0,.67]);HA/=np.linalg.norm(HA)
    def phi(V,N): d=np.linalg.norm(V-c,axis=1);return np.minimum(np.minimum(1.-abs(d-r),((N*(V-c)).sum(1)/d-.8)*5),(83-np.degrees(np.arccos(np.clip((V-c)@HA/d,-1,1))))*np.pi/180*r*.4)
    p,_=facing(hu,sc,6)
    V,F=patch(hu,lambda p:np.linalg.norm(p-c,axis=1)<r+4,phi,1.9,[p.mean(0)]); pole=(V.mean(0)-c);pole/=np.linalg.norm(pole);g=np.degrees(np.arccos(np.clip((V-c)@pole/r,-1,1))); print('   humeral head %.1f'%area(V,F),'pole',pole.round(2),'max angle %.0f'%np.percentile(g,98))
    LB=osa(304 if x>0 else 303); T=1.77-(1.77-1.42)*sm(g/75); add('humH'+e,ui,V,F,T*1.74/T.mean(),3,[si],.43)
    def phi2(V,N):
        w=V-c2;d=np.linalg.norm(w,axis=1);return np.minimum(np.minimum(1.9-abs(d-r2),((-(N*w).sum(1)/d)-.8)*5),np.full(len(V),9.))
    V,F=patch(sc,lambda p:abs(np.linalg.norm(p-c2,axis=1)-r2)<4,phi2,1.5,[c2+(V.mean(0)*0+osa(304 if x>0 else 303).vertices.mean(0)-c2)]); zc=(V[:,2]-(V[:,2].max()+V[:,2].min())/2)/np.ptp(V[:,2])*2
    T=np.interp(abs(zc),[0,.5,.95],[1.69,1.93,2.57]); add('glen'+e,si,V,F,T*2.31/T.mean(),1.2,[ui],.57); print('   glenoid %.1f'%area(V,F),np.ptp(V,0).round(1))
pickle.dump(LAY,open(H+'t/L_pallot.pkl','wb'))
