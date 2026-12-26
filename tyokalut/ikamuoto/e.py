from mh import *; from r import *
from matplotlib import pyplot as plt
r={'asian':1/3,'caucasian':1/3,'african':1/3}
y=model('young',r)[:13380]
z0=y[:,2].max();print(z0)
fig,ax=plt.subplots(1,2,figsize=(20,12))
q=FB[(y[FB][:,:,2]>z0-260).all(1)]
n=np.cross(y[q[:,1]]-y[q[:,0]],y[q[:,2]]-y[q[:,0]])
fr=q[(n[:,1]<0)&(y[q].mean(1)[:,1]<y[:,1].max()-100)]
ax[0].triplot(y[:,0],y[:,2],fr,lw=.5);ax[1].triplot(y[:,1],y[:,2],q[(y[q].mean(1)[:,0]>0)&(n[:,0]>0)],lw=.5)
for a,xl in zip(ax,((-90,90),(-220,0))): a.set_aspect('equal');a.set_xlim(*xl);a.set_ylim(z0-240,z0-60);a.grid(alpha=.4);a.set_yticks(np.arange(round(z0-240,-1),z0-60,10));a.set_xticks(range(xl[0],xl[1]+1,10))
plt.tight_layout();plt.savefig('e.png',dpi=75)
mid=np.where((abs(y[:,0])<.5)&(y[:,2]>z0-260)&(y[:,1]<y[:,1].max()-120))[0]
for i in mid[np.argsort(-y[mid,2])]: print(i,y[i].round(1)[1:],end=' ')
