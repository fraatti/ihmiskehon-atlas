# hand and forearm patches of Havelková ym. (CC BY 4.0) carried to our right arm -> siirtoB.pkl
s=open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/siirto.py').read(); exec(s.split("if __name__=='__main__'")[0])
import glob
Z={}
for f in glob.glob(U+'kasi/muscle_paths_*/**/*_mesh.stl',recursive=True):
    n=os.path.basename(f)[:-9]
    if n[-2:] in('_O','_I'):
        m=trimesh.load(f); u=1 if np.abs(m.vertices).max()>5 else 1000; Z[n]=(np.asarray(m.vertices)*u,np.asarray(m.faces),m.area*u*u)
c_=lambda n:np.mean([Z[x][0].mean(0) for x in n],0)
def seg(name,L,corr,take,mirror=None,noicp=False):
    ks=[one(n) for n in L]; vs=[];fs=[];o=0
    for k in ks: v,f=mesh(k); vs.append(v);fs.append(f+o);o+=len(v)
    bone=trimesh.Trimesh(np.concatenate(vs),np.concatenate(fs),process=False); src=[];dst=[];lab=[]
    for pn,(mn,ro,bn) in corr:
        c=cur(mn,ro,one(bn)) if isinstance(mn,str) else np.array(mn)
        if c is None: print('  puuttuu',mn,bn); continue
        src.append(c_(pn)); dst.append(c); lab.append(pn[0])
    src=np.array(src);dst=np.array(dst); best=None
    allp=[n for pn,_ in corr for n in pn]+[t[0] for t in take]; q=np.concatenate([Z[n][0][::max(1,len(Z[n][0])//60)] for n in dict.fromkeys(allp)])
    d=np.asarray(trimesh.sample.sample_surface(bone,30000,seed=1)[0]); t=cKDTree(d)
    for mir in ((False,True) if mirror is None else (mirror,)):
        A,b=simil(src,dst,mir); e0=np.linalg.norm(src@A.T+b-dst,axis=1)
        for it in range(0 if noicp else 60):
            x=q@A.T+b; e,i=t.query(x); w=e<=np.quantile(e,.92); r=max(1,int(w.sum()/len(src)/3)); A,b=simil(np.r_[q[w],np.repeat(src,r,0)],np.r_[d[i[w]],np.repeat(dst,r,0)],mir)
        e=t.query(q@A.T+b)[0]; e1=np.linalg.norm(src@A.T+b-dst,axis=1); s=np.median(e)+np.median(e1)
        print(name,'peili',mir,'alku',e0.round(0),'jälkeen',dict(zip(lab,e1.round(1))),'luusta mediaani',np.median(e).round(1),'p95',np.quantile(e,.95).round(1),'mittakaava',np.cbrt(abs(np.linalg.det(A))).round(2))
        if best is None or s<best[0]: best=(s,A,b)
    _,A,b=best; r=[]
    for pn,mn,ro,bn in take:
        k=one(bn); v=Z[pn][0]@A.T+b; f=Z[pn][1]; f=f if np.linalg.det(A)>0 else f[:,::-1]; dd=dist(v,k)[0]; mu=[i for i in NAMES[mn] if P[i]['e']=='R'][0]; dm=dist(v,mu)[0]
        print('  ',mn,ro,bn,'ala',round(Z[pn][2]),'mm2 luusta',np.median(dd).round(1),dd.max().round(1),'omasta lihaksesta',np.median(dm).round(1),v.mean(0).round(0)); r.append((mn,ro,'R',k,v,f))
    return r
F_=['Etusormen','Keskisormen','Nimettömän','Pikkusormen']; out=[]
H='Olkaluu'
out+=seg('olkaluu',[H],[(['deltoideus_acromial_I','deltoideus_clavicular_I','deltoideus_scapular_I'],('Hartialihas, olkalisäkeosa','k',H)),(['supraspinatus_I'],('Ylempi lapalihas','k',H)),(['infraspinatus_I'],('Alempi lapalihas','k',H)),(['subscapularis_I'],('Lavanaluslihas','k',H)),(['brachioradialis_O'],('Olka-värttinäluulihas','a',H)),(['extensor_carpi_radialis_longus_O'],('Ranteen pitkä värttinäluunpuoleinen ojentaja','a',H)),(['triceps_brachii_lateral_head_O'],('Kolmipäinen olkalihas, ulompi pää','a',H)),(['flexor_carpi_radialis_O','palmaris_longus_O'],('Ranteen värttinäluunpuoleinen koukistaja','a',H)),(['extensor_digitorum_2_O'],('Sormien ojentaja','a',H))],[('coracobrachialis_I','Korppilisäke-olkaluulihas','k',H)])
KY='Kyynärluu'
out+=seg('kyynärluu',[KY],[(['triceps_brachii_long_head_I','triceps_brachii_lateral_head_I','triceps_brachii_medial_head_I'],('Kolmipäinen olkalihas, pitkä pää','k',KY)),(['extensor_pollicis_longus_O'],('Peukalon pitkä ojentaja','a',KY)),(['extensor_indicis_O'],('Etusormen ojentaja','a',KY)),(['pronator_quadratus_I'],('Nelikulmainen sisäänkiertäjä','a',KY))],[(f'flexor_digitorum_profundus_{i}_O','Sormien syvä koukistaja','a',KY) for i in(2,3,4,5)]+[('pronator_teres_ulna_I','Liereä sisäänkiertäjä, kyynärluupää','a',KY)])
W=[f'{i}. kämmenluu' for i in range(1,6)]+['Iso monikulmaluu','Pieni monikulmaluu','Iso ranneluu','Hakaluu','Herneluu','Veneluu (ranne)']
out+=seg('ranne',W,[(['extensor_carpi_radialis_brevis_I'],('Ranteen lyhyt värttinäluunpuoleinen ojentaja','k','3. kämmenluu')),(['extensor_carpi_radialis_longus_I'],('Ranteen pitkä värttinäluunpuoleinen ojentaja','k','2. kämmenluu')),(['flexor_carpi_ulnaris_I'],('Ranteen kyynärluunpuoleinen koukistaja, olkaluupää','k','Herneluu')),(['abductor_pollicis_longus_I'],('Peukalon pitkä loitontaja','k','1. kämmenluu'))],[('extensor_carpi_ulnaris_I','Ranteen kyynärluunpuoleinen ojentaja, olkaluupää','k','5. kämmenluu'),('extensor_carpi_ulnaris_I','Ranteen kyynärluunpuoleinen ojentaja, kyynärluupää','k','5. kämmenluu'),('flexor_carpi_radialis_I','Ranteen värttinäluunpuoleinen koukistaja','k','2. kämmenluu')])
PK='Pikkusormen tyvijäsen'
out+=seg('kämmen',W+[f+' tyvijäsen' for f in F_]+['Peukalon tyvijäsen'],[(['abductor_digiti_minimi_I'],('Pikkusormen loitontaja','a','Herneluu')),(['flexor_digiti_minimi_brevis_I'],('Pikkusormen lyhyt koukistaja','a','Hakaluu')),(['opponens_digiti_minimi_I'],('Pikkusormen vasta-asettaja','a','Hakaluu')),(['adductor_pollicis_caput_obliquum_O'],('Peukalon lähentäjä, vino pää','a','Iso ranneluu')),(['abductor_digiti_minimi_O'],('Pikkusormen loitontaja','k',PK)),(['flexor_digiti_minimi_brevis_O'],('Pikkusormen lyhyt koukistaja','k',PK)),(['adductor_pollicis_caput_transversum_I','adductor_pollicis_caput_obliquum_I'],('Peukalon lähentäjä, vino pää','k','Peukalon tyvijäsen'))],
 [('opponens_digiti_minimi_O','Pikkusormen vasta-asettaja','k','5. kämmenluu'),('adductor_pollicis_caput_transversum_O','Peukalon lähentäjä, poikittainen pää','a','3. kämmenluu'),('interosseus_palmaris_i_I','Kämmenenpuoleiset luuvälilihakset','a','5. kämmenluu'),('interosseus_palmaris_ii_I','Kämmenenpuoleiset luuvälilihakset','a','4. kämmenluu'),('interosseus_palmaris_iii_O','Kämmenenpuoleiset luuvälilihakset','a','2. kämmenluu'),('interosseus_palmaris_i_O','Kämmenenpuoleiset luuvälilihakset','k',PK),('interosseus_palmaris_ii_O','Kämmenenpuoleiset luuvälilihakset','k','Nimettömän tyvijäsen'),('interosseus_palmaris_iii_I','Kämmenenpuoleiset luuvälilihakset','k','Etusormen tyvijäsen'),
 ('opponens_pollicis_O','Peukalon vasta-asettaja','a','Iso monikulmaluu'),('opponens_pollicis_I','Peukalon vasta-asettaja','k','1. kämmenluu'),('abductor_pollicis_brevis_O','Peukalon lyhyt loitontaja','a','Veneluu (ranne)'),('abductor_pollicis_brevis_I','Peukalon lyhyt loitontaja','k','Peukalon tyvijäsen'),('flexor_pollicis_brevis_caput_profundum_I','Peukalon lyhyt koukistaja, syvä pää','a','Iso ranneluu'),('flexor_pollicis_brevis_caput_profundum_O','Peukalon lyhyt koukistaja, syvä pää','k','Peukalon tyvijäsen'),('flexor_pollicis_brevis_caput_superficiale_I','Peukalon lyhyt koukistaja, pinnallinen pää','a','Iso monikulmaluu'),('flexor_pollicis_brevis_caput_superficiale_O','Peukalon lyhyt koukistaja, pinnallinen pää','k','Peukalon tyvijäsen')])
D='Käden selänpuoleiset luuvälilihakset'; D_='interossei_dorsales_'
out+=seg('luuvälit',W[:5]+[f+' tyvijäsen' for f in F_],[([D_+a],(D,'a',b)) for a,b in [('I_index_finger_I','2. kämmenluu'),('II_index_finger_I','2. kämmenluu'),('II_middle_finger_I','3. kämmenluu'),('III_middle_finger_I','3. kämmenluu'),('III_ring_finger_I','4. kämmenluu'),('IV_ring_finger_I','4. kämmenluu'),('IV_little_finger_I','5. kämmenluu')]],
 [(D_+'I_index_finger_O',D,'k','Etusormen tyvijäsen'),(D_+'II_index_finger_O',D,'k','Keskisormen tyvijäsen'),(D_+'III_middle_finger_O',D,'k','Keskisormen tyvijäsen'),(D_+'IV_little_finger_O',D,'k','Nimettömän tyvijäsen')])
pickle.dump(out,open(T+'siirtoB.pkl','wb'))
