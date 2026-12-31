import json,glob,os
P={p['id']:p for p in json.load(open('site0/data/osat.json'))['parts']}
SH='Muoto, paikka ja rajat viereisiin lihaksiin on sovitettu yhden miehen poikkileikkauskuviin (Visible Human). '
MIR=' Vasen puoli on oikean peilikuva.';LOW=' Lihas jäi tavoitetta pienemmäksi, koska luiden, jännekalvon ja ihon väliin ei mahdu enempää.'
VIIL=' Kantapään pää on ohennettu luuta vasten yleisen anatomisen tiedon mukaan.'
SMALL=('Peukalon lyhyt loitontaja','Pikkusormen vasta-asettaja','Kämmenenpuoleiset luuvälilihakset','Pikkuvarpaan loitontaja')
MRI=('Isovarpaan','Varpaiden lyhyt koukistaja','Pikkuvarpaan loitontaja','Nelikulmainen')
n=0
for f in glob.glob('osat/*.json'):
    i=os.path.basename(f)[:-5];p=P[i]
    if p['s']=='muscle':
        hand=any(q in p['n'] for q in('eukalo','ikkusorm','Käden','Kämmen'))
        k='Koko on arvio vainajilta mitattujen kokojen väliltä, koska eläviltä mitattuja kokoja ei löytynyt lihas kerrallaan.' if hand else 'Koko on sovitettu 17 nuoren miehen magneettikuvista mitattuun keskiarvoon.' if p['n'].startswith(MRI) else 'Koko on arvio vainajista ja yhden naisen magneettikuvista mitattujen kokojen väliltä.'
        t=SH+k+(LOW if p['n'] in SMALL else '')+(VIIL if p['n'].startswith('Nelikul') else '')+MIR;g='ty/ulos/%s.json'%i
    else:
        s='Kulkua on siirretty lihasten väliin yleisen anatomisen tiedon mukaan, joten siirretty kohta on mallinnettu.';m=p.get('mi') or '';t=m if 'Kulkua on siirretty lihasten' in m else (m+' '+s).strip();g=f
    z=json.load(open(g));z['t']={'mi':t};json.dump(z,open('ty/ulos/%s.json'%i,'w'));n+=1
    if n%9==0: print(p['n'],'|',t)
