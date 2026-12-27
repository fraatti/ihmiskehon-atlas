# polut.py <in> <out>: short breaks of paths closed by small smooth moves of the existing ends
import sys,shutil,os;import p1;from lib import *;IN,OUT=sys.argv[1:3];p1.d=D(IN);p1.X=p1.d.X
import cl;cl.d=p1.d;cl.X=p1.X;from cl import *;X=p1.X;X0=X.copy()
sst=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1))
def geo(k,src): # geodesic distance along part k from the point src
    x=X0[sl(k)];f=tri(k);_,w=np.unique(np.round(x*50).astype(int),axis=0,return_inverse=True);w=w.ravel();e=np.vstack([w[f][:,[0,1]],w[f][:,[1,2]],w[f][:,[2,0]]]);W=np.zeros((w.max()+1,3));W[w]=x;e=e[e[:,0]!=e[:,1]]
    g=sp.coo_matrix((np.linalg.norm(W[e[:,0]]-W[e[:,1]],axis=1)+1e-6,(e[:,0],e[:,1])),shape=(len(W),)*2).tocsr();return dijkstra(g,False,np.linalg.norm(W-src,axis=1).argmin())[w]
def smline(C,n=3):
    C=np.array(C)
    for _ in range(n):C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
    return C
def onto(k,comp_,src,ref,rcomp,rsrc,a0,a1,rad):
    """the end of tube k (from src, first a0 mm) is laid on the centre line of ref; between a0 and a1 the move fades out"""
    L=cl.center(k,comp_,3.,src)[0];C=smline([l[0] for l in L]);R=cl.center(ref,rcomp,3.,rsrc)[0];Q=smline([l[0] for l in R]);x=X0[sl(k)];g=geo(k,src)
    s=(np.arange(len(C))+.5)*3;c=np.stack([np.interp(g,s,C[:,i]) for i in range(3)],1);sq=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    # the end lies a0 mm inside the other tube: distance g from the end corresponds to a0-g along ref
    j=np.clip(a0-g,0,sq[-1]);q=np.stack([np.interp(j,sq,Q[:,i]) for i in range(3)],1);a0=(np.linalg.norm(C-Q[0],axis=1).argmin()+.5)*3;j=np.clip(a0-g,0,sq[-1]);q=np.stack([np.interp(j,sq,Q[:,i]) for i in range(3)],1);ca=np.array([np.interp(a0,s,C[:,i]) for i in range(3)]);q=np.where((g>a0)[:,None],c+Q[0]-ca,q);w=1-sst((g-a0)/a1);sc=1-(1-rad)*w;new=q+(x-c)*sc[:,None];u=(new-x);u0=q[g.argmin()]*0
    y=x+u*w[:,None];X[sl(k)]=y;return np.linalg.norm(y-x,axis=1).max()
def gapline(a,b,lab): z=near(X[sl(a)],X[sl(b)],tri(b))[0];print('  ',lab,nm(a),'-',nm(b),'lähin %.1f'%z.min())
for s,e in (('L',1),('R',-1)):
    a=ID['Zbcb25' if e>0 else 'Z4f646'];b=ID['Zbeeae' if e>0 else 'Z4d3cd'];end=X0[sl(a)][np.argmin(X0[sl(a)]@np.array([0,1.,1.]))];top=np.array([44.5*e,-128,840.])
    A0=np.array([l[0] for l in cl.center(a,None,3.,end)[0]]);B0=smline([l[0] for l in cl.center(b,0,3.,top)[0]])
    off=lambda:max(np.linalg.norm(np.array([l[0] for l in cl.center(a,None,3.,end)[0]])[:6][:,None]-B0[None],axis=2).min(1))
    d0_=off();m=onto(a,None,end,b,0,top,20.,30.,.92);p1.X[:]=X;C=np.array([l[0] for l in cl.center(a,None,3.,X[sl(a)][np.argmin(np.linalg.norm(X0[sl(a)]-end,axis=1))])[0]]);print(s,'lonkkavaltimon pään keskilinja reisivaltimosta %.1f -> %.1f mm, siirto enint %.1f'%(d0_,np.linalg.norm(C[:6][:,None]-B0[None],axis=2).min(1).max(),m))
def pull(k,ks,idx,fade,gap,maxd,mask=None,thr=None): # the tip (vertices idx) goes to the nearest surface of ks; fades with distance from the tip
    x=X[sl(k)];V=np.concatenate([X[sl(b)] for b in ks]);F_=np.concatenate([tri(b)+o for b,o in zip(ks,np.cumsum([0]+[P[b]['v'] for b in ks]))]);z,i,c=near(x[idx],V,F_);j=z.argmin();u=(c[j]-x[idx][j]);u*=max(0,1-gap/max(z[j],1e-6));t=idx[j];g=geo(k,X0[sl(k)][t]);w=1-sst(g/fade);X[sl(k)]=x+u*w[:,None];return z[j],np.linalg.norm(u)
for s,ves,te in (('R',('Z4139b','Z50af3'),'FMA7211'),('L',('Zb2ef8','Za3790'),'FMA7212')):
    for v in ves:
        k=ID[v];x=X[sl(k)];i=np.flatnonzero(x[:,2]<696);r=pull(k,[ID[te]],i,22.,-.3,6);gapline(k,ID[te],'%s kivekseen %.1f, siirto %.1f'%(s,*r))
# tendons of the pes anserinus: below the medial collateral ligament they lie on the tibia
def onbone(k,b,z0,z1): # gap to the bone per level, closed below z0, untouched above z1
    x=X[sl(k)];z,i,c=near(x,X[sl(b)],tri(b));h=np.arange(x[:,2].min(),z1+8,4.);g=np.array([z[np.abs(x[:,2]-t)<5].min() for t in h]);dr=np.array([(c-x)[np.abs(x[:,2]-t)<5][z[np.abs(x[:,2]-t)<5].argmin()] for t in h]);dr/=np.linalg.norm(dr,axis=1,keepdims=True).clip(1e-6)
    for _ in range(4):g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4;dr[1:-1]=(dr[:-2]+2*dr[1:-1]+dr[2:])/4
    G=np.interp(x[:,2],h,g);R=np.stack([np.interp(x[:,2],h,dr[:,i]) for i in range(3)],1);w=1-sst((x[:,2]-z0)/(z1-z0));u=R*(np.maximum(G-.1,0)*w)[:,None]*(x[:,1]<0)[:,None];X[sl(k)]=x+u;z2=near(X[sl(k)],X[sl(b)],tri(b))[0];lo=x[:,2]<x[:,2].min()+10;print('  ',nm(k),'kärki sääriluusta %.1f -> %.1f mm, siirto enint %.1f'%(z[lo].min(),z2[lo].min(),np.linalg.norm(u,axis=1).max()))
for ids,b in ((('FMA22354','FMA22358','FMA43883'),82),(('FMA22355','FMA22359','FMA43884'),83)):
    def ov(XX):
        r=[]
        for i in ids:
            for j in ids:
                if i<j:q=XX[sl(ID[i])];m=q[:,2]<400;r.append(round(float((np.abs(wn(q[m],XX[sl(ID[j])],tri(ID[j])))>.5).mean()*100),1))
        return r
    o0=ov(X);[onbone(ID[i],b,345.,372.) for i in ids];print('   jänteet toistensa sisällä %',o0,'->',ov(X),' luun sisällä %',[round(float((np.abs(wn(X[sl(ID[i])][X[sl(ID[i])][:,2]<400],X[sl(b)],tri(b)))>.5).mean()*100),1) for i in ids])
os.makedirs(H+OUT,exist_ok=True);np.save(H+OUT+'/x.npy',X);[shutil.copy(H+IN+'/'+f,H+OUT) for f in('a.v','a.w')]
u=np.linalg.norm(X-X0,axis=1);print('muuttuneet',[(nm(k),round(float(u[sl(k)].max()),1)) for k in range(len(P)) if u[sl(k)].max()>.05])
