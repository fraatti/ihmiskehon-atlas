# geometry from the new pack, words from the published file
import json,sys
S='/tmp/claude-0/s/453578437598/scratchpad/';a=json.load(open(S+'varmuus/nainen_ennen_asento.json'));b=json.load(open(S+'as/ulos/uusi/data/nainen.json'));B={p['id']:p for p in b['parts']}
for p in a['parts']:
    for k in('v','f','f1','o','b','g','c','ke'):
        if k in B[p['id']]:p[k]=B[p['id']][k]
a['lo'],a['sc'],a['chunks']=b['lo'],b['sc'],b['chunks']
a['oikaisu']='Hänet kuvattiin makuulla, joten selkä ja pakarat painuivat litteiksi. Selkäpuolen muoto on oikaistu laskemalla, ja kuvattu muoto näkyy valinnalla ”Kuvattu makuulla”. Kuvattaessa käsivarret olivat kiinni kyljissä ja nilkat ojennettuina. Hartiat, käsivarret, jalat ja nilkat on käännetty nivelistään seisoma-asentoon. Luiden muotoa ja kokoa ei ole muutettu. Lihakset, suonet ja iho on taivutettu luiden mukana. Käsivarren ja kyljen sekä jalkojen välissä ihot olivat kiinni toisissaan, joten niissä kohdissa ihon pinta on arvioitu.'
ps=a.pop('parts');open(S+'site/data/nainen.json','w').write(json.dumps(a,ensure_ascii=False,separators=(',',':'))[:-1]+',"parts":[\n'+',\n'.join(json.dumps(p,ensure_ascii=False,separators=(',',':')) for p in ps)+'\n]}')
