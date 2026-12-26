from mh import *; from r import *
print(len(V0),FB.max(),sorted(set(G0))[:5],len(set(G0)))
r={'asian':1/3,'caucasian':1/3,'african':1/3}
y=model('young',r);o=model('old',r)
for n,v in(('y',y),('o',o)):
    b=v[:FB.max()+1];print(n,b.min(0).round(),b.max(0).round())
def c(v): b=v[:FB.max()+1];return [0,(b[:,1].min()+b[:,1].max())/2,(b[:,2].min()+b[:,2].max())/2]
save([[render(v[:FB.max()+1],FB,a,c(v),1900,350,700) for a in(0,90)] for v in(y,o)],'m_body.png')
def hc(v): b=v[:FB.max()+1];z=b[:,2].max();s=b[b[:,2]>z-200];return [0,s[:,1].mean(),z-140]
save([[render(v[:FB.max()+1],FB,a,hc(v),320,450,450) for a in(0,45,90)] for v in(y,o)],'m_head.png')
