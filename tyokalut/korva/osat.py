import trimesh,numpy as np,igl,pickle,json;from scipy import ndimage as nd;from skimage.measure import marching_cubes
S='/tmp/claude-0/s/453578437598/scratchpad/korva/';side,best,B=pickle.load(open(S+'sovitus.pkl','rb'));Q,T=best[0][3],best[0][4]
Z=np.load(S+'eteinen.npz');sd,o,h=Z['sd'],Z['o'],float(Z['h']);I=sd<0;core=sd<-1.05;l,k=nd.label(core);core=l==np.bincount(l.ravel())[1:].argmax()+1;V=I&(nd.distance_transform_edt(~core)*h<1.3)
rest,k=nd.label(I&~V);s=np.bincount(rest.ravel());big=[i for i in np.argsort(-s) if i and s[i]*h**3>1.];print('osia',[(i,round(s[i]*h**3,1),((np.argwhere(rest==i).mean(0)*h+o-(o+0))@B.T).round(1).tolist()) for i in big])
P={i:(np.argwhere(rest==i)*h+o)@B.T for i in big};coch=max(P,key=lambda i:P[i][:,1].mean());lab=np.zeros(I.shape,int);lab[V]=1;lab[rest==coch]=2;can=[i for i in big if i!=coch]
def plane(p):c=p.mean(0);u,s,v=np.linalg.svd(p[::7]-c,full_matrices=False);return c,v[2],s[2]/np.sqrt(len(p[::7]))
names={}
for i in can:
    c,n,e=plane(P[i]);print('kaari',i,'normaali sis/eteen/ylös',n.round(2),'paksuus',e.round(2),'keski',c.round(1),len(P[i]))
pickle.dump((P,coch,can,rest,V,I),open(S+'jako.pkl','wb'))
cm=trimesh.load(S+'m/ETA/Scala_Vestibuli.ply').centroid;W3=lambda ijk:(ijk*h+o-cm)@B.T
V=I&(nd.distance_transform_edt(~core)*h<1.75);rest,k=nd.label(I&~V);s=np.bincount(rest.ravel());big=[i for i in np.argsort(-s) if i and s[i]*h**3>.5];C={i:np.argwhere(rest==i) for i in big};mean={i:W3(C[i]).mean(0) for i in big};print({int(i):(round(s[i]*h**3,1),mean[i].round(1).tolist()) for i in big});coch=max(big,key=lambda i:mean[i][1])
ijk=np.concatenate([C[i] for i in big if i!=coch]);p=W3(ijk);init=[((1,-3,5.5),(.5,.85,0)),((-3.5,-2.5,.8),(0,0,1)),((-2.5,-6.5,-4),(.7,-.7,0))];pl=[(np.array(c,float),np.array(n,float)/np.linalg.norm(n),3.) for c,n in init]
for it in range(40):
    D=np.stack([((p-c)@n)**2+.5*(np.linalg.norm(p-c,axis=1)-r)**2 for c,n,r in pl],1);a=D.argmin(1);pl=[]
    for q in range(3):
        x=p[a==q];c0=x.mean(0);u,s_,v=np.linalg.svd(x[::5]-c0,full_matrices=False);n=v[2];e=np.stack([(x-c0)@v[0],(x-c0)@v[1]],1);A=np.c_[2*e,np.ones(len(e))];sol=np.linalg.lstsq(A,(e**2).sum(1),rcond=None)[0];c=c0+sol[0]*v[0]+sol[1]*v[1];pl.append((c,n,np.sqrt(max(sol[2]+sol[0]**2+sol[1]**2,.1))))
for (c,n,r),q,nm in zip(pl,range(3),('etummainen','sivuttainen','takimmainen')):print(nm,'keskus',c.round(1),'normaali',n.round(2),'säde mm',round(float(r),2),'tilavuus',round((a==q).sum()*h**3,1))
n=[x[1] for x in pl];print('tasojen kulmat',[round(np.degrees(np.arccos(abs(n[i]@n[j])))) for i,j in((0,1),(0,2),(1,2))])
lab=np.full(I.shape,-1,np.int8);lab[I]=0;lab[tuple(C[coch].T)]=1;lab[tuple(ijk.T)]=a+2
# clean specks: majority vote
F=np.stack([nd.gaussian_filter((lab==k).astype(np.float32),2.) for k in range(5)]);lb=F.argmax(0)
Y={}
for k,nm in enumerate(('eteinen','eteiskaytava','etummainen','sivuttainen','takimmainen')):
    own=F[k];oth=np.max(np.delete(F,k,0),0);f=np.maximum(sd,(oth-own)*1.2);ve,fa,_,_=marching_cubes(np.pad(f,1,constant_values=1),0,spacing=(h,)*3);m=trimesh.Trimesh(ve+o-h,fa[:,::-1],process=True);c=max(m.split(only_watertight=False),key=lambda x:len(x.faces));c.fix_normals();Y[nm]=c;print(nm,len(c.faces),c.is_watertight,round(c.volume,1))
pickle.dump({k:(np.asarray(m.vertices),np.asarray(m.faces)) for k,m in Y.items()},open(S+'sisakorva.pkl','wb'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;from mpl_toolkits.mplot3d.art3d import Poly3DCollection
fig=plt.figure(figsize=(20,10));O=[(Y[k].vertices,Y[k].faces,c) for k,c in(('eteinen','#dd8'),('eteiskaytava','#48c'),('etummainen','#c55'),('sivuttainen','#5b5'),('takimmainen','#a5c'))]
for f,c in(('Scala_Tympani','#e90'),('Malleus','#eee'),('Incus','#cba'),('Stapes','#f8f'),('Tympanic_Drum','#999')):m=trimesh.load(S+f'm/ETA/{f}.ply');O.append((m.vertices,m.faces,c))
for i,(el,az) in enumerate(((5,-90),(5,-20))):
    ax=fig.add_subplot(1,2,i+1,projection='3d')
    for ve,fa,c in O:
        x=ve@Q.T+T;t=x[fa];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;ax.add_collection3d(Poly3DCollection(t,facecolors=np.array(matplotlib.colors.to_rgb(c))*(.45+.55*np.clip(nn@np.array([.4,-.6,.6]),0,1))[:,None]))
    c=T+Q@cm;ax.set_xlim(c[0]-9,c[0]+9);ax.set_ylim(c[1]-9,c[1]+9);ax.set_zlim(c[2]-9,c[2]+9);ax.set_box_aspect((1,1,1));ax.view_init(el,az)
plt.tight_layout();plt.savefig(S+'jako.png',dpi=60)
