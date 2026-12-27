"""piirto.py out.png mode(l|i|b) dirs(d0,d1) clip@frame@az,el,dist@group[,dx,dy,dz] ...  quick ray-cast pictures; rows = dirs"""
import sys,zlib;from lib import *;from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI;import trimesh
from PIL import Image,ImageDraw
B,N=poses();out,mode,dirs=sys.argv[1:4];S=sys.argv[4:];R=int(os.environ.get('R','620'));import re;HL=os.environ.get('HL','^$');O={d:load(d) for d in dirs.split(',')};G0=GN
COL=dict(muscle=(150,70,66),bone=(225,215,185),cart=(190,205,215),lig=(215,205,180),artery=(220,40,40),vein=(50,80,220),nervep=(230,200,60),skin=(222,178,150),tooth=(240,240,240),uro=(200,150,120),lymf=(120,170,80),digest=(190,140,110))
hid=set(json.load(open(H+'/../site0/data/piilossa.json')))
def shot(o,sp):
    c,fr,cam,tg=sp.split('@');fr=int(fr);i=min([a for a,q in enumerate(N) if q[0]==c],key=lambda a:(abs(N[a][1]-fr),N[a][2]!=('skin' if mode=='i' else 'muscle')));P=B[i];az,el,d=map(float,cam.split(','));t=tg.split(',');g=GI[t[0]];off=np.array([float(v) for v in t[1:]] or [0,0,0]);J=[q['j'][0]['p'] if q['j'] else [0,0,1250] for q in G];c0=pose(np.array([J[g]],np.float32),np.eye(NG,dtype=np.float32)[[g]],P)[0]+off
    V=[];F=[];K=[];n=0;st=[];AO=[]
    for k,p in enumerate(o.P):
        if mode=='i' and p['id']!='FMA7163' or mode!='i' and (p['s']=='skin' or p['s'] not in COL or p['id'] in hid and p['s'] not in('bone','muscle')) or mode=='b' and p['s'] not in('bone','muscle'): continue
        x=o.X[sl(o,k)];f=tri(o,k);y=pose(x,o.W[sl(o,k)],P);V.append(y);AO.append(o.V[sl(o,k)][:,6:8].min(1) if p['s'] in('muscle','bone') else np.full(len(x),255));F.append(f+n);n+=len(x);K.append(np.full(len(f),k));q=np.zeros(len(f))
        for a,b in((0,1),(1,2),(2,0)): l0=np.linalg.norm(x[f[:,a]]-x[f[:,b]],axis=1);q=np.maximum(q,np.where(l0>.4,np.linalg.norm(y[f[:,a]]-y[f[:,b]],axis=1)/np.maximum(l0,.4),0))
        st.append(q)
    V=np.concatenate(V);AO=np.concatenate(AO)/255.;F=np.concatenate(F);K=np.concatenate(K);st=np.concatenate(st);m=trimesh.Trimesh(V,F,process=False);a,e=np.radians([az,el]);w=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);eye=c0+w*d*100;r=np.cross([0,0,1],w);r/=np.linalg.norm(r);u=np.cross(w,r);T=.27
    gx,gy=np.meshgrid(np.linspace(-1,1,R),np.linspace(1,-1,R));D=(-w+T*gx[...,None]*r+T*gy[...,None]*u).reshape(-1,3);D/=np.linalg.norm(D,axis=1,keepdims=True);h=RMI(m).intersects_first(np.tile(eye,(len(D),1)),D);im=np.zeros((R*R,3));im[:]=(16,40,42);q=h>=0;t=h[q];fn=np.cross(V[F[t,1]]-V[F[t,0]],V[F[t,2]]-V[F[t,0]]);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9
    ks=K[t];cl=np.array([np.array(COL[p['s']])*(1 if p['s']!='muscle' else .8+.4*(zlib.crc32(p['id'].encode())%100)/100) if p['s'] in COL else (255,0,255) for p in o.P]);cl[[bool(re.search(HL,p['en'] or p['n'])) for p in o.P]]=(20,20,255);cl=cl[ks];lt=np.abs(fn@(w+.35*u+.3*r)/1.1);c=cl*(.25+.8*lt[:,None])*np.clip(.04+1.6*AO[F[t]].mean(1),0,1)[:,None]
    if not os.environ.get('PLAIN'): z=st[t]>2.5;c[z]=c[z]*.5+np.array([0,255,120])*.5
    im[q]=c;im=Image.fromarray(np.clip(im,0,255).astype(np.uint8).reshape(R,R,3));ImageDraw.Draw(im).text((5,5),sp+' f%d'%N[i][1],fill='white');return im
W=Image.new('RGB',(len(S)*(R+4),len(O)*(R+4)))
for a,s in enumerate(S):
    for b,o in enumerate(O.values()): W.paste(shot(o,s),(a*(R+4),b*(R+4)))
W.save(out)
