"""housukuva.py out.png clip@frame@az,el,dist@group[,dx,dy,dz] ... shorts (dark blue) on the skin; skin under them is left out as in the shader"""
import sys;from lib import *;import trimesh;from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI;from PIL import Image,ImageDraw
B,N=poses();o=load(H+'/'+os.environ.get('D','d8'));k=o.k['FMA7163'];x=o.X[sl(o,k)];w=o.W[sl(o,k)];f=tri(o,k);h=np.load(H+'/housut.npz');J=[q['j'][0]['p'] if q['j'] else [0,0,1250] for q in G];R=int(os.environ.get('R',620))
ARM=[i for i,n in enumerate(GN) if n[:3] in('hum','uln','rad','han','cla','sca') or n[0]=='d' and n[1:2].isdigit()];arm=dense(w)[:,ARM].sum(1)>.5
lev=x[:,2]-14/(1)*0;HI=float(os.environ.get('HI',940));LO=float(os.environ.get('LO',625));hide=(x[:,2]<HI)&(x[:,2]>LO)&~arm;f=f[~hide[f].all(1)] if not os.environ.get('ALL') else f;S=sys.argv[2:];im=Image.new('RGB',(len(S)*(R+4),R))
for a,sp in enumerate(S):
    c,fr,cam,tg=sp.split('@');i=min([i for i,q in enumerate(N) if q[0]==c],key=lambda a:(abs(N[a][1]-int(fr)),N[a][2]!='skin'));P=B[i];az,el,d=map(float,cam.split(','));t=tg.split(',');g=GI[t[0]];c0=pose(np.array([J[g]],np.float32),np.eye(NG,dtype=np.float32)[[g]],P)[0]+np.array([float(v) for v in t[1:]] or [0,0,0])
    y=np.r_[pose(x,w,P),pose(h['r'].astype(np.float32),h['w'],P)];q=np.r_[f,h['q']+len(x)];cl=np.r_[np.tile((222,178,150),(len(f),1)),np.tile((70,85,130),(len(h['q']),1))]
    a1,e=np.radians([az,el]);v=np.array([np.sin(a1)*np.cos(e),-np.cos(a1)*np.cos(e),np.sin(e)]);eye=c0+v*d*100;r=np.cross([0,0,1],v);r/=np.linalg.norm(r);u=np.cross(v,r);gx,gy=np.meshgrid(np.linspace(-1,1,R),np.linspace(1,-1,R));D=(-v+.27*gx[...,None]*r+.27*gy[...,None]*u).reshape(-1,3);D/=np.linalg.norm(D,axis=1,keepdims=True)
    t=RMI(trimesh.Trimesh(y,q,process=False)).intersects_first(np.tile(eye,(len(D),1)),D);z=t>=0;t=t[z];fn=np.cross(y[q[t,1]]-y[q[t,0]],y[q[t,2]]-y[q[t,0]]);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9;I=np.zeros((R*R,3));I[:]=(16,40,42);I[z]=cl[t]*(.25+.8*np.abs(fn@(v+.35*u+.3*r)/1.1))[:,None];J2=Image.fromarray(I.clip(0,255).astype(np.uint8).reshape(R,R,3));ImageDraw.Draw(J2).text((5,5),sp,fill='white');im.paste(J2,(a*(R+4),0))
im.save(sys.argv[1])
