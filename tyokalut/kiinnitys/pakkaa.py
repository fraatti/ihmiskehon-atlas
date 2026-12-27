exec(open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/yht.py').read())
A=pickle.load(open(T+'alueet.pkl','rb')); vb=[];fb=[];h=[]
for a in A:
    u,inv=np.unique(a['f'],return_inverse=True); v=a['v'][u]+a['n'][u]*.15; f=inv.reshape(-1,3).astype(np.uint32)
    f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    h.append(dict(nv=len(v),nf=len(f),k=P[a['k']]['id'],r=a['ro'],m=[P[t]['id'] for t in a['tg']],z=a['z'],d=[round(a['D'][t][0],1) for t in a['tg']])); vb.append(v.astype(np.float32)); fb.append(f)
np.concatenate(vb).tofile(T+'pa.v'); np.concatenate(fb).tofile(T+'pa.f'); json.dump(h,open(T+'pa.json','w'))
