from moc import *
import glob,os
pit=lambda v:np.degrees(np.arctan2(-v[...,1],v[...,2])) # fwd lean of an up vector
for t in '124_01 124_05 124_06 06_02 10_02 118_01 118_15 16_03 144_17 144_30 13_29 22_16 79_93 26_10 13_35 49_06 05_14 111_38 07_01 126_10 126_01 125_03'.split():
    b=Bvh(t);R,P=b.fk();P=P*766/b.leg();ix=b.ix
    v=np.abs(np.diff(P[1:],axis=0)).max((1,2)); w=np.convolve(v,np.ones(20)/20,'same'); up=P[2:,ix['Head'],2]>1300
    k=np.argmin(np.where(up,w,1e9))+1
    H=P[k,0,:2]*0; Rz=R[k,0]@[0,-1,0]; h=np.arctan2(Rz[0],-Rz[1]); U=rz(np.array(-h)); r=U@R[k]; p=P[k]@U.T
    d=lambda a,c:(lambda x:x/np.linalg.norm(x))(p[ix[c]]-p[ix[a]])
    f=[np.degrees(np.arctan2(d(s+'Foot',s+'ToeBase')[2],np.hypot(*d(s+'Foot',s+'ToeBase')[:2]))) for s in('Left','Right')]
    print(t,k,'hips',pit(r[0]@[0,0,1]).round(),'sp1',pit(r[ix['Spine1']]@[0,0,1]).round(),'head',pit(r[ix['Head']]@[0,0,1]).round(),'trunkvec',pit(d('LowerBack','Neck')).round(),'thigh',[-pit(-d(s+'UpLeg',s+'Leg')).round() for s in('Left','Right')],'shin',[-pit(-d(s+'Leg',s+'Foot')).round() for s in('Left','Right')],'footp',np.round(f),'z ank',p[ix['LeftFoot'],2].round(),p[ix['RightFoot'],2].round(),'toe',p[ix['LeftToeBase'],2].round(),p[ix['RightToeBase'],2].round(), 'UL', pit(-d('LeftArm','LeftForeArm')).round())
