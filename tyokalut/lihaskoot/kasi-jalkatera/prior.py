"""The drawn borders carried onto the atlas: one field per muscle, mm outside (+) or inside (-). python prior.py -> prior_foot.npy (half grid)"""
import sys;sys.argv=['x'];from atk import *;from rajat import *
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt as edt
from skimage.draw import polygon
R[80]['D4']=[(-34,5),(-30,8),(-26,2),(-29,-4)];R[80]['P3']=[(-29,-4),(-26,2),(-21,-6),(-22,-11),(-28,-8)]
q=.4;NX,NY=325,300;lv=sorted(R);F2=np.full((len(SH),len(lv),NY,NX),np.nan,np.float32) # x -65..65, y -60..60
for j,l in enumerate(lv):
    for n,p in R[l].items():
        z=np.zeros((NY,NX),bool);a=np.array(p,float);r,c=polygon((a[:,1]+60)/q,(a[:,0]+65)/q,z.shape);z[r,c]=1;F2[SH.index(n),j]=(edt(~z)-edt(z))*q
for i in range(len(SH)):
    have=[j for j in range(len(lv)) if np.isfinite(F2[i,j,0,0])]
    for j in range(len(lv)):
        if j not in have: b=min(have,key=lambda h:abs(h-j));F2[i,j]=F2[i,b]+(4.6 if j>b else 3.2)*abs(b-j)
a,L,ax,u,v=FA;n2=(np.array(G.n)+1)//2;g=np.stack(np.meshgrid(*[(np.arange(k)*2+1)*H+G.o[c] for c,k in enumerate(n2)],indexing='ij'),-1).reshape(-1,3)-a
s=g@ax/L*100;x=g@u;y=g@v;kl=sorted(K);T=[RBFInterpolator(np.array([p[1] for p in K[l]],float),np.array([p[0] for p in K[l]],float),kernel='thin_plate_spline',smoothing=6.) for l in kl]
use=np.where((s>-22)&(s<108)&(np.abs(x)<52)&(y>-30)&(y<42))[0];sc=np.clip(s[use],kl[0],kl[-1]);P=np.stack([x[use],y[use]],1);VH=np.zeros_like(P);wt=np.zeros(len(P))
for i,l in enumerate(kl):
    lo=kl[i-1] if i else l-1;hi=kl[i+1] if i+1<len(kl) else l+1;w=np.clip(np.minimum((sc-lo)/(l-lo),(hi-sc)/(hi-l)),0,1);k=w>0;VH[k]+=T[i](P[k])*w[k,None];wt[k]+=w[k]
VH/=wt[:,None];np.save('vhxy.npy',VH)
out=np.full((len(SH),)+tuple(n2),30.,np.float32);js=np.interp(s[use],lv,np.arange(len(lv)));end=np.maximum(np.maximum(lv[0]-s[use],s[use]-lv[-1]),0)*L/100
for i in range(len(SH)):
    f=map_coordinates(F2[i],[js,(VH[:,1]+60)/q-.5,(VH[:,0]+65)/q-.5],order=1,mode='nearest')+end*.35;z=out[i].ravel();z[use]=f;out[i]=z.reshape(n2)
np.save('prior_foot.npy',out);print(out.shape)
# picture: the borders on the atlas
lab=np.where(out.min(0)<0,out.argmin(0),-1).astype(np.int16);lab=np.repeat(np.repeat(np.repeat(lab,2,0),2,1),2,2)[:G.n[0],:G.n[1],:G.n[2]];c,lo,nm=code();C=cols(17);ims=[]
hard=c>1;lab[(c==2)|(c==0)]=-1
for l in lv[1:]: im=Image.fromarray(asec(c,lab,C,l,5,h=66));ImageDraw.Draw(im).text((3,3),'%d'%l,fill='white');ims.append(im)
o=Image.new('RGB',(ims[0].width*4,ims[0].height*4))
for k,i in enumerate(ims): o.paste(i,(k%4*i.width,k//4*i.height))
o.save('pk.png');print(o.size)
