"""each muscle: atlas before | previous | now, two directions each: python katso.py prevdir out.png id,id"""
import sys;PR,OUT,IDS=sys.argv[1:4];sys.argv=['x','foot'];from siisti_apu import *;from PIL import Image,ImageDraw;import numba as nb
@nb.njit
def ras(P,sh,t,im,z):
    for k in range(len(t)):
        a,b,c=P[t[k,0]],P[t[k,1]],P[t[k,2]];d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if d==0: continue
        for y in range(max(0,int(min(a[1],b[1],c[1]))),min(im.shape[0]-1,int(max(a[1],b[1],c[1])))+1):
            for x in range(max(0,int(min(a[0],b[0],c[0]))),min(im.shape[1]-1,int(max(a[0],b[0],c[0])))+1):
                u=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/d;w=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/d
                if u<0 or w<0 or u+w>1: continue
                q=a[2]+u*(b[2]-a[2])+w*(c[2]-a[2])
                if q>z[y,x]: z[y,x]=q;im[y,x]=max(0.,(1-u-w)*sh[t[k,0]]+u*sh[t[k,1]]+w*sh[t[k,2]])
ids=IDS.split(',');Wd,Ht=330,300;o=Image.new('RGB',(6*Wd,len(ids)*Ht));dr=ImageDraw.Draw(o)
for r,i in enumerate(ids):
    a=mesh(B[i]);z=json.load(open(PR+'/%s.json'%i));b=(np.array(z['V']).reshape(-1,3),np.array(z['F']).reshape(-1,3));c=(V[i],F[i]);ct=c[0].mean(0);w=np.linalg.svd(c[0]-ct,full_matrices=False)[2];ax=[(w[0],w[1]),(w[0],w[2])];K=min((Wd-20)/max(np.ptp(q[0]@w[0]) for q in(a,b,c)),(Ht-20)/max(np.ptp(q[0]@w[1]) for q in(a,b,c)),14)
    for s,(v,t) in enumerate((a,b,c)):
        n=nor(v,t)
        for g,(x,y) in enumerate(ax):
            d=np.cross(x,y);l=d*.8+x*-.35+y*.5;l/=np.linalg.norm(l);P=np.stack([(v-ct)@x*K+Wd/2,Ht/2-(v-ct)@y*K,(v-ct)@d],1);im=np.full((Ht,Wd),.1);zb=np.full((Ht,Wd),-1e9);ras(P,.25+.7*np.clip(n@l,0,1),t,im,zb);o.paste(Image.fromarray((im*255).clip(0,255).astype(np.uint8)),((s*2+g)*Wd,r*Ht))
    dr.text((4,r*Ht+3),B[i]['n']+' '+i,fill='white')
o.save(OUT)
