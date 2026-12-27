exec(open('ranne2.py').read().split('def bones')[0])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as pl
from mpl_toolkits.mplot3d.art3d import Poly3DCollection as PC
R=json.load(open(H+'t/ranne_nimet.json'))['Z230d6']; i=next(i for i,p in enumerate(P) if p['id']=='Z230d6'); v,fa=raw(i); v=np.array(v,float)
B=[next(i for i,p in enumerate(P) if p['e']=='R' and p['s']=='bone' and p['n']==n) for n in('Värttinäluu','Kyynärluu','Puolikuuluu','Kolmioluu')]
G={z[0]:z[1] for z in Z}
sets=[('piece39',v,fa[R[39]['faces']]),('piece43',v,fa[R[43]['faces']]),('disc',v,fa[next(r for r in R if 'disc' in r['z'])['faces']])]+[(k,G[k+'.r'].vertices,G[k+'.r'].faces) for k in('Ulnolunate ligament','Palmar radio-ulnar ligament','Dorsal radio-ulnar ligament')]
fig=pl.figure(figsize=(18,12))
for n,(k,V,F) in enumerate(sets):
  for m,(el,az) in enumerate(((5,-90),(5,90))):
    if m==1 and n not in(1,5): continue
    a=fig.add_subplot(2,4,n+1 if m==0 else (7 if n==1 else 8),projection='3d'); a.view_init(el,az)
    for b,c in zip(B,('#ddd','#bbd','#dbb','#bdb')):
        o=osa(b); T=np.array(o.vertices)[o.faces]; T=T[T[:,:,2].min(1)>800]; T=T[T[:,:,2].max(1)<850][::3]; a.add_collection3d(PC(T,color=c,alpha=.25))
    a.add_collection3d(PC(np.array(V)[F],color='r',alpha=.8)); a.set_xlim(-275,-225);a.set_ylim(-140,-90);a.set_zlim(800,850); a.set_title(k+' '+str(az))
pl.tight_layout(); pl.savefig('../shots/rusto_r.png',dpi=60)
