import re
from base import *
O='first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth'.split()
T={};sysm=None
for l in open('fi.txt',encoding='utf8'):
    l=l.rstrip('\n')
    if l.startswith('#'): sysm=l[1:];continue
    k,f,la,d=l.split('|');T[k]=(f,la,sysm,d)
FI={'thumb':'Peukalon','index finger':'Etusormen','middle finger':'Keskisormen','ring finger':'Nimettömän','little finger':'Pikkusormen','big toe':'Isovarpaan','second toe':'2. varpaan','third toe':'3. varpaan','fourth toe':'4. varpaan','little toe':'Pikkuvarpaan'}
LA=dict(zip(FI,['digiti I manus','digiti II manus','digiti III manus','digiti IV manus','digiti V manus','digiti I pedis','digiti II pedis','digiti III pedis','digiti IV pedis','digiti V pedis']))
R='I II III IV V VI VII VIII IX X XI XII'.split()
def name(b):
    if b in T: return T[b]
    m=re.match(r'(proximal|middle|distal) phalanx of (.*)',b)
    if m:
        p,x=m.groups();return (FI[x]+' '+{'proximal':'tyvijäsen','middle':'keskijäsen','distal':'kärkijäsen'}[p],'Phalanx '+{'proximal':'proximalis','middle':'media','distal':'distalis'}[p]+' '+LA[x],'bone','')
    m=re.match(r'(intervertebral disk of )?(\w+) (cervical|thoracic|lumbar) vertebra',b)
    V={'cervical':('kaulanikama','cervicalis','C'),'thoracic':('rintanikama','thoracica','T'),'lumbar':('lannenikama','lumbalis','L')}
    if b=='intervertebral disk of axis': return ('Välilevy C2–C3','Discus intervertebralis','cart','Joustava iskunvaimennin nikamien välissä.')
    if m:
        n=O.index(m[2])+1;f,l,c=V[m[3]]
        if m[1]:
            nx=f'{c}{n+1}'
            if c=='C' and n==7: nx='T1'
            if c=='T' and n==12: nx='L1'
            if c=='L' and n==5: nx='S1'
            return (f'Välilevy {c}{n}–{nx}','Discus intervertebralis','cart','Joustava iskunvaimennin nikamien välissä.')
        return (f'{n}. {f} ({c}{n})',f'Vertebra {l} {R[n-1]}','bone','')
    m=re.match(r'(\w+) (rib|costal cartilage|metacarpal bone|metatarsal bone|lumbrical of foot|plantar interosseous of foot)$',b)
    if m:
        n=O.index(m[1])+1
        f,l,s,d={'rib':('kylkiluu','Costa','bone','Suojaa rintaontelon elimiä ja liikkuu hengittäessä.'),'costal cartilage':('kylkirusto','Cartilago costalis','cart','Tekee rintakehästä joustavan.'),'metacarpal bone':('kämmenluu','Os metacarpale','bone',''),'metatarsal bone':('jalkapöydänluu','Os metatarsale','bone',''),'lumbrical of foot':('jalan käämilihas','M. lumbricalis pedis','muscle','Koukistaa varpaan tyviniveltä.'),'plantar interosseous of foot':('jalkapohjan luuvälilihas','M. interosseus plantaris','muscle','Lähentää varvasta.')}[m[2]]
        return (f'{n}. {f}',f'{l} {R[n-1]}',s,d)
    if b=='costal cartilage': return ('Alemmat kylkirustot','Cartilagines costales','cart','Muodostavat kylkikaaren.')
    m=re.match(r'(upper|lower) (.*) secondary (.*) tooth',b)
    if m:
        u,q,k=[*m.groups()]
    else:
        m=re.match(r'(upper|lower) ()secondary (.*) tooth',b)
        u,q,k=m.groups()
    j={'upper':'Yläleuan','lower':'Alaleuan'}[u];jl={'upper':'superior','lower':'inferior'}[u]
    f={('central','incisor'):('keskimmäinen etuhammas','Dens incisivus medialis'),('lateral','incisor'):('sivuetuhammas','Dens incisivus lateralis'),('','canine'):('kulmahammas','Dens caninus'),('first','premolar'):('1. välihammas','Dens premolaris I'),('second','premolar'):('2. välihammas','Dens premolaris II'),('first','molar'):('1. poskihammas','Dens molaris I'),('second','molar'):('2. poskihammas','Dens molaris II')}[(q,k)]
    return (f'{j} {f[0]}',f'{f[1]} {jl}','tooth','')
if __name__=='__main__':
    from collections import Counter
    c=Counter();miss=[]
    for i,en in rows():
        b,s=split(en)
        try: c[name(b)[2]]+=1
        except Exception as e: miss.append((i,en))
    print(c,miss)
