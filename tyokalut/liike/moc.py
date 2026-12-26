import numpy as np
S='/tmp/claude-0/s/453578437598/scratchpad/'; B=S+'sis/liike/bvh/'
C=np.array([[1,0,0],[0,0,-1],[0,1,0.]]) # bvh -> model axes
def rx(a): c,s,o,l=np.cos(a),np.sin(a),0*a,0*a+1; return np.stack([l,o,o,o,c,-s,o,s,c],-1).reshape(a.shape+(3,3))
def ry(a): c,s,o,l=np.cos(a),np.sin(a),0*a,0*a+1; return np.stack([c,o,s,o,l,o,-s,o,c],-1).reshape(a.shape+(3,3))
def rz(a): c,s,o,l=np.cos(a),np.sin(a),0*a,0*a+1; return np.stack([c,-s,o,s,c,o,o,o,l],-1).reshape(a.shape+(3,3))
class Bvh:
    def __init__(s,name):
        L=open(B+name+'.bvh').read().split('\n'); s.n=[];s.p=[];s.o=[];s.ch=[]; st=[]; i=0
        while not L[i].startswith('MOTION'):
            w=L[i].split(); i+=1
            if not w: continue
            if w[0] in('ROOT','JOINT','End'):
                s.n.append(w[1] if w[0]!='End' else s.n[st[-1]]+'_end'); s.p.append(st[-1] if st else -1); s.ch.append(0); st.append(len(s.n)-1)
            elif w[0]=='OFFSET': s.o.append([float(x) for x in w[1:]])
            elif w[0]=='CHANNELS': s.ch[-1]=int(w[1]); assert w[-3:]==['Zrotation','Yrotation','Xrotation'],w
            elif w[0]=='}': st.pop()
        s.o=np.array(s.o); s.ft=float(L[i+2].split()[2]); s.d=np.array([[float(x) for x in l.split()] for l in L[i+3:] if l.strip()]); s.ix={n:k for k,n in enumerate(s.n)}
    def fk(s,a=0,b=None):
        d=s.d[a:b]; R=[];P=[];c=0
        for k in range(len(s.n)):
            n=s.ch[k]
            if n==0: r=np.broadcast_to(np.eye(3),(len(d),3,3)); t=None
            else:
                e=np.radians(d[:,c+n-3:c+n]); r=rz(e[:,0])@ry(e[:,1])@rx(e[:,2]); t=d[:,c:c+3] if n==6 else None; c+=n
            if s.p[k]<0: R.append(r);P.append(t+s.o[k])
            else: R.append(R[s.p[k]]@r); P.append(P[s.p[k]]+(R[s.p[k]]@s.o[k]))
        R=np.stack(R,1);P=np.stack(P,1); return C@R@C.T, P@C.T   # model axes
    def leg(s): return sum(np.linalg.norm(s.o[s.ix[k]]) for k in('LeftLeg','LeftFoot','RightLeg','RightFoot'))/2
SEG=[('Hips','LeftUpLeg'),('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot'),('LeftFoot','LeftToeBase'),('LeftToeBase','LeftToeBase_end'),('Hips','RightUpLeg'),('RightUpLeg','RightLeg'),('RightLeg','RightFoot'),('RightFoot','RightToeBase'),('RightToeBase','RightToeBase_end'),('Hips','Spine1'),('Spine1','Neck1'),('Neck1','Head'),('Head','Head_end'),('Spine1','LeftArm'),('LeftArm','LeftForeArm'),('LeftForeArm','LeftHand'),('LeftHand','LeftHandIndex1_end'),('Spine1','RightArm'),('RightArm','RightForeArm'),('RightForeArm','RightHand'),('RightHand','RightHandIndex1_end')]
