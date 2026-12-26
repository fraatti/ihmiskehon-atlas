from lm import *
for en in ['proximal phalanx of left index finger','proximal phalanx of left middle finger','proximal phalanx of left little finger','middle phalanx of left middle finger','middle phalanx of left index finger','middle phalanx of left little finger','right humerus','right femur','right third metacarpal bone']:
    v=V(en);a,b=v.min(0),v.max(0);print(en,a.round(),b.round(),'top',v[v[:,2]>b[2]-5].mean(0).round())
v=V('left femur');m=v[(v[:,2]>800)&(v[:,0]<100)];print('head',m.min(0),m.max(0));v=V('left humerus');m=v[(v[:,2]>1310)&(v[:,0]<165)];print(m.min(0),m.max(0))
