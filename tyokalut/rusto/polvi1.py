from polvi import *
import pickle
out={}
B={'fem':(L('FMB'),[L('FMC')]),'tib':(L('TBB'),[L('TBC-L'),L('TBC-M')]),'pat':(L('PTB'),[L('PTC')])}
for k,(b,c) in B.items():
    t,raw=cartmap(b,c);a=igl.doublearea(np.array(b.vertices),np.array(b.faces,np.int64))/2;ft=t[b.faces].mean(1)
    on=ft>.3;print(k,'area on bone cm2 %.1f'%(a[on].sum()/100),'mean %.2f p99 %.2f'%((a*ft)[on].sum()/a[on].sum(),np.percentile(t[t>.3],99)))
    out[k]=(np.array(b.vertices),np.array(b.faces),t,raw)
pickle.dump(out,open('t/luovuttaja.pkl','wb'))
