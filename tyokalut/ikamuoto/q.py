import sys,json,urllib.request,urllib.parse
for q in sys.argv[1:]:
    u='https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=12&query='+urllib.parse.quote(q)
    r=json.load(urllib.request.urlopen(u,timeout=25));print('##',q,r['hitCount'])
    for x in r['resultList']['result']: print(x.get('pmid'),x.get('pmcid'),x.get('isOpenAccess'),x.get('pubYear'),x.get('title')[:130],'|',x.get('journalTitle'))
