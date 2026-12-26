# Structures BodyParts3D lacks, modelled in Sculta-Pipe from bone landmarks. Schematic.
from lm import *
import subprocess,os
from scipy.interpolate import PchipInterpolator
from base import split
import names
out=[];meta={}   # Sculta lines ; id -> name,latin,system,desc,side
def tube(pid,pts,r,end=.7,k=0,segs=None,n=10):
    segs=segs or min(120,max(16,len(pts)*9))
    p='['+','.join('(%.1f,%.1f,%.1f)'%tuple(q) for q in pts)+']'
    out.append(f'{pid}__{k} = sweep(circle2d({r}, segs={n}), nurbs({p}, degree={min(3,len(pts)-1)}, segs={segs}), scale_end={end}, cap="round")')
mir=lambda P:[(-x,y,z) for x,y,z in P]
def both(pid,fi,la,sy,d,paths,r,end=.7,sub=.7,**k):
    for s,f in (('L',lambda P:P),('R',mir)):
        meta[f'{pid}_{s}']=(fi,la,sy,d,s)
        for i,P in enumerate(paths): tube(f'{pid}_{s}',f(P),r if i==0 else r*sub,end,i,**k)
def off(P,dx,dy): return [(x+dx,y+dy,z) for x,y,z in P]
# outermost muscle surface, for superficial veins
M=np.concatenate([V(en)[::3] for i,en in rows() if en!='set of pubic hairs' and names.name(split(en)[0])[2] in('muscle','lig') and split(en)[1]!='R'])
def surf(ax,ang,z,pad=2.5):
    a=np.radians(ang);d=np.array([np.cos(a),np.sin(a)]);m=M[abs(M[:,2]-z)<5][:,:2]-ax
    m=m[np.hypot(*m.T)<120];t=m@d;q=abs(m@np.array([-d[1],d[0]]))<4;r=(t[q].max() if q.any() else 20)+pad
    return (ax[0]+d[0]*r,ax[1]+d[1]*r,z)
def axis(en,zs):
    v=V(en);o=[]
    for z in zs:
        s=sec(v,np.clip(z,v[:,2].min()+6,v[:,2].max()-6),6);o.append(((s[0]+s[2])/2,(s[1]+s[3])/2))
    return o
# --- arm
br=[(85,-97,1346),(118,-93,1335),(150,-88,1305),(172,-85,1265),(181,-78,1200),(190,-79,1121),(205,-86,1062)]
both('ax_brach_a','Kainalo- ja olkavarsivaltimo','A. axillaris et a. brachialis','artery','Yläraajan päävaltimo; verenpaine mitataan yleensä siitä.',[br],3.2)
both('radial_a','Värttinävaltimo','A. radialis','artery','Ranteen syke tunnustellaan tästä.',[[(205,-86,1062),(224,-94,1033),(240,-100,985),(252,-104,931),(262,-114,877),(269,-126,832),(275,-128,808)]],1.9)
both('ulnar_a','Kyynärvaltimo ja kämmenkaari','A. ulnaris et arcus palmaris superficialis','artery','Verisuonittaa kämmenen ja sormet.',[[(205,-86,1062),(212,-93,1030),(216,-99,985),(221,-104,939),(227,-114,881),(234,-127,825),(238,-137,803),(242,-146,778),(254,-150,768),(268,-147,774),(278,-141,788)],[(243,-146,776),(240,-148,755),(235,-148,738)],[(252,-150,768),(250,-150,750),(249,-148,732)],[(262,-149,770),(266,-150,750),(268,-148,732)]],1.9,.6)
both('brach_v','Kainalo- ja olkavarsilaskimo','V. axillaris et vv. brachiales','vein','Tuo verta yläraajasta.',[off([(92,-104,1343)]+br[1:],-6,5)],3.2)
z=[830,880,930,980,1030];z2=[1080,1130,1190,1250]
cep=[surf(a,-25,q) for a,q in zip(axis('left radius',z),z)]+[surf(a,-80,q) for a,q in zip(axis('left humerus',z2),z2)]
both('cephalic_v','Pinnallinen värttinälaskimo','V. cephalica','vein','Ihonalainen laskimo käsivarren ulkosivulla.',[cep+[(150,-128,1318),(122,-112,1335),(100,-104,1343)]],1.9,1.2)
bas=[surf(a,170,q) for a,q in zip(axis('left ulna',z),z)]+[surf(a,190,q) for a,q in zip(axis('left humerus',z2[:2]),z2[:2])]
both('basilic_v','Pinnallinen kyynärlaskimo','V. basilica','vein','Ihonalainen laskimo käsivarren sisäsivulla.',[bas+[(177,-73,1190),(170,-78,1255)]],1.9,1.2)
both('median_n','Keskihermo','N. medianus','nervep','Puristuu rannekanavaoireyhtymässä; hermottaa peukalon ja kolme seuraavaa sormea.',[[(150,-83,1303),(174,-88,1262),(184,-83,1200),(194,-83,1121),(210,-88,1062),(224,-98,1000),(236,-107,935),(247,-117,872),(256,-131,818),(262,-143,790),(264,-148,768)],[(262,-144,785),(268,-149,765),(270,-148,738)],[(262,-144,785),(259,-149,760),(257,-148,735)],[(262,-144,788),(278,-148,778),(292,-150,768)]],2.1,.6)
both('ulnar_n','Kyynärhermo','N. ulnaris','nervep','"Kiukkusuoni": kulkee kyynärpään sisäsivulla heti ihon alla.',[[(150,-80,1303),(172,-77,1262),(182,-66,1190),(189,-55,1110),(186,-46,1055),(200,-70,1020),(216,-96,960),(223,-110,890),(230,-126,826),(234,-141,800),(236,-146,770),(236,-147,742)]],2,.6)
both('radial_n','Värttinähermo','N. radialis','nervep','Ojentaa rannetta; vaurio aiheuttaa roikkuvan ranteen.',[[(150,-76,1303),(170,-64,1275),(186,-48,1235),(208,-47,1190),(222,-58,1140),(232,-80,1085),(238,-93,1040),(250,-93,980),(264,-99,900),(277,-112,832)]],2.1,.55)
hub=(98,-88,1346);cc=[(6,-76,1428),(6,-73,1412),(6,-67,1397),(6,-61,1382),(6,-57,1368)]
both('brach_plex','Hartiapunos','Plexus brachialis','nervep','Hermojuuret C5–T1 punoutuvat käsivarren hermoiksi.',[[c,(26,c[1]-4,c[2]-3),(60,-80-2*i,1382-6*i),(98,-90+3*i,1348-4*i),(128,-86+2*i,1326-2*i),(150,-83+2*i,1303)] for i,c in enumerate(cc)],2.4,.9,sub=1)
# --- leg
fa=[(49,-153,828),(55,-147,790),(62,-141,740),(68,-129,680),(72,-112,620),(75,-94,560),(79,-72,510),(84,-58,460),(83,-44,420),(82,-42,385),(81,-45,362)]
both('fem_a','Reisi- ja polvitaivevaltimo','A. femoralis et a. poplitea','artery','Alaraajan päävaltimo; syke tuntuu nivusessa.',[fa],4,.7)
both('prof_fem_a','Syvä reisivaltimo','A. profunda femoris','artery','Verisuonittaa reiden lihakset.',[[(55,-147,788),(70,-128,745),(84,-100,690),(84,-80,620),(84,-70,550)]],2.4,.5)
both('ant_tib_a','Etummainen säärivaltimo','A. tibialis anterior et a. dorsalis pedis','artery','Jatkuu jalkaterän selkään.',[[(81,-45,362),(94,-56,347),(99,-74,320),(95,-79,240),(89,-83,150),(80,-90,95),(77,-104,68),(77,-125,55),(76,-146,42)]],2,.6)
both('post_tib_a','Takimmainen säärivaltimo','A. tibialis posterior','artery','Syke tuntuu sisäkehräksen takana.',[[(81,-45,362),(77,-45,300),(71,-43,220),(63,-40,140),(55,-38,95),(51,-46,62),(58,-64,28),(72,-100,18),(84,-132,14)]],2.1,.6)
both('fib_a','Pohjevaltimo','A. fibularis','artery','',[[(80,-45,345),(96,-45,290),(102,-43,200),(100,-40,100),(98,-36,62)]],1.7,.5)
both('fem_v','Reisi- ja polvitaivelaskimo','V. femoralis et v. poplitea','vein','Alaraajan syvä päälaskimo; tyypillinen laskimotukoksen paikka.',[off([(47,-148,828)]+fa[1:-1],-8,6)],4.2,.7)
z=[75,130,190,250,310,370,430];zf=[490,560,630,700,750]
gs=[surf(a,195,q) for a,q in zip(axis('left tibia',z[:-1]),z[:-1])]+[surf(a,195,q) for a,q in zip(axis('left femur',zf),zf)]
both('great_saph_v','Iso ihonalainen alaraajan laskimo','V. saphena magna','vein','Kehon pisin laskimo; käytetään sydämen ohitusleikkauksissa.',[[(66,-140,50)]+gs+[(47,-150,792)]],1.9,1.5)
ss=[surf(a,85,q) for a,q in zip(axis('left tibia',z[:5]),z[:5])]
both('small_saph_v','Pieni ihonalainen alaraajan laskimo','V. saphena parva','vein','Kulkee pohkeen takana.',[[(100,-45,50)]+ss+[(84,-32,365),(78,-45,410)]],1.7,1.3)
sc=[(28,-55,868),(44,-50,848),(64,-43,824),(86,-37,790),(93,-41,740),(95,-49,650),(91,-51,560),(87,-48,480)]
both('sciatic_n','Iskiashermo','N. ischiadicus','nervep','Kehon paksuin hermo; muodostuu juurista L4–S3.',[sc,[(18,-52,905),(36,-60,878),(55,-49,838),(70,-41,815)],[(16,-34,850),(36,-42,838),(60,-41,822),(76,-39,806)]],5,.7)
both('tibial_n','Säärihermo','N. tibialis','nervep','Hermottaa pohkeen ja jalkapohjan.',[[(87,-48,480),(85,-40,430),(83,-36,385),(79,-42,300),(72,-39,200),(63,-34,110),(54,-38,68),(62,-62,26),(76,-100,20),(82,-135,16)]],2.9,.5)
both('fibular_n','Yhteinen pohjehermo','N. fibularis communis','nervep','Kiertää pohjeluun kaulan; puristuu siinä helposti.',[[(88,-48,480),(100,-42,430),(119,-42,398),(128,-58,372),(120,-76,340),(109,-81,260),(101,-85,160),(90,-94,95),(84,-118,62),(83,-145,44)]],2.3,.5)
both('femoral_n','Reisihermo','N. femoralis','nervep','Hermottaa nelipäisen reisilihaksen.',[[(12,-72,1000),(40,-72,985),(58,-82,935),(63,-104,880),(62,-137,835),(67,-144,795),(76,-139,740),(80,-126,660),(78,-112,600)],[(12,-70,970),(42,-74,955),(60,-90,912)]],2.6,.45)
both('vagus_n','Kiertäjähermo','N. vagus','nervep','Rauhoittaa sydäntä ja ohjaa ruoansulatusta.',[[(8,-84,1492),(24,-86,1470),(24,-96,1420),(22,-96,1350),(16,-84,1290),(9,-90,1210),(7,-112,1110),(9,-130,1085)]],1.5,.6)
both('int_carotid_a','Sisempi päänvaltimo','A. carotis interna','artery','Vie verta aivoihin.',[[(19,-108,1384),(26,-98,1410),(27,-90,1445),(26,-88,1480),(20,-98,1500),(14,-106,1520)]],2.4,.8)
both('ext_carotid_a','Ulompi päänvaltimo','A. carotis externa','artery','Verisuonittaa kasvot ja päänahan.',[[(19,-108,1384),(33,-107,1415),(46,-95,1450),(62,-88,1490),(72,-92,1530),(74,-98,1560)]],2.1,.45)
# --- cord
can=[(-.5,-69,1480),(-.5,-79,1458),(-.5,-75,1436),(-.5,-76,1422),(-.5,-72,1405),(-.5,-66,1390),(-.5,-61,1378),(-.5,-54,1361),(-.5,-46,1342),(-.5,-40,1322),(-.5,-37,1300),(-.5,-35,1275),(-.5,-36,1250),(-.5,-39,1220),(-.5,-44,1190),(-.5,-50,1160),(-.5,-56,1132),(-.5,-61,1102),(-.5,-66,1070)]
meta['spinal_cord']=('Selkäydin','Medulla spinalis','nerve','Välittää viestit aivojen ja kehon välillä; päättyy ylimpien lannenikamien tasolle.','')
tube('spinal_cord',can,5.2,.75,segs=110,n=16)
meta['cauda']=('Ratsuhäntä','Cauda equina','nervep','Selkäytimen alapuolella jatkuva hermojuurten kimppu.','')
for k,(a,b) in enumerate([(-3,-2),(3,-2),(-1.2,2),(1.8,2.5),(0,-3.5),(-3.5,1),(3.6,1)]):
    tube('cauda',[(a*.4,-65+b*.4,1074),(a,-71+b,1040),(a,-73+b,1005),(a,-70+b,970),(a*1.3,-62+b,935),(a*2,-46+b,900),(a*2.4,-28+b,870)],1.1,.6,k,n=7)
lv=can[1:]+[(-.5,-71,1040),(-.5,-73,1005),(-.5,-70,970),(-.5,-62,940)]
both('spinal_n','Selkäydinhermojen juuret','Nn. spinales','nervep','31 hermoparia, jotka lähtevät nikamien välistä.',[[(3,y,q+3),(13,y-2,q-1),(24,y-3,q-6),(33,y-3,q-11)] for _,y,q in lv],1.7,.7,sub=1,segs=12,n=8)
# intercostal nerves follow the lower inner rib edge
O='first second third fourth fifth sixth seventh eighth ninth tenth eleventh'.split()
for s,sd in(('L','left'),('R','right')):
    meta['intercostal_n_'+s]=('Kylkivälihermot','Nn. intercostales','nervep','Kulkevat kylkiluiden alareunaa pitkin.',s)
    for k,o in enumerate(O):
        v=V(f'{sd} {o} rib');sg=1 if s=='L' else -1
        a=np.degrees(np.arctan2(v[:,0]*sg,v[:,1]+95));P=[]
        for q in np.linspace(a.min()+6,a.max()-6,12):
            m=v[abs(a-q)<4]
            if len(m)<3: continue
            low=m[m[:,2]<m[:,2].min()+3].mean(0);P.append((low[0]*.985,-95+(low[1]+95)*.985,low[2]-1.5))
        if len(P)>4: tube('intercostal_n_'+s,P,1.1,.7,k,n=7)
# thyroid
t=V('thyroid cartilage');c=t.mean(0);print('thyroid cart',t.min(0),t.max(0));tr=V('trachea');s=sec(tr,1372,4);print('trachea',tr.max(0),s)

meta['thyroid']=('Kilpirauhanen','Glandula thyroidea','endo','Säätelee aineenvaihdunnan nopeutta.','')
out+=['thyroid__0 = union([sphere(1, segs=32, rings=20) | scale(7.5,9,21) | rot(0,8,0) | move(15,-103,1391), sphere(1, segs=32, rings=20) | scale(7.5,9,21) | rot(0,-8,0) | move(-16,-103,1391), sphere(1, segs=32, rings=20) | scale(13,3.8,7) | move(-.5,-112,1379)]) | subsurf(1)']
os.makedirs('ext',exist_ok=True)
import json
json.dump(meta,open('ext/meta.json','w'),ensure_ascii=False)
src='units("mm")\n'+'\n'.join(out);open('ext/hermot-ja-suonet.sculta','w').write(src)
p=subprocess.run(['/home/user/sculta/target/release/sculta','eval','--no-strict','--scene','--out','ext/ext.obj','--render','ext/ext.png','--size','1400','--view','quad','ext/hermot-ja-suonet.sculta'],capture_output=True,text=True)
print(len(out),'tubes',p.returncode,(p.stdout+p.stderr)[:300],(p.stdout+p.stderr)[-500:])
