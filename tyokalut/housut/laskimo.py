"""The basilic vein of the upper arm lies in the groove beside the trunk: below the armpit it belongs to the arm alone. laskimo.py <from dir> <to dir>  (a.w of two parts)"""
from lib import *;import sys;from teepainot import near3,sst,top4
s,t=sys.argv[1:];o=load(s);w=o.W.copy();T=[i for i in range(NG) if i<11 or i in(35,36)]
for id,side in(('Z495f8','L'),('Zba89b','R')):
    k=o.k[id];q=sl(o,k);x=o.X[q].astype(float);W=dense(w[q]).astype(float);print(o.P[k]['n'],x.min(0).round(),x.max(0).round());c=(1-sst(1246,1268,x[:,2]))[:,None];e=W[:,T].sum(1,keepdims=True)*c;W[:,T]*=1-c;W[:,GI['hum'+side]]+=e[:,0];m=x[:,2]>1120;W[m]=top4(near3(x,9.)(W))[m];w[q]=enc(W)
w.tofile(t+'/a.w' if not os.path.islink(t+'/a.w') else (os.unlink(t+'/a.w') or t+'/a.w'))
