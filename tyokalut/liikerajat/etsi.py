import time,sys,subprocess,json,urllib.parse as u
def q(term,n=25):
    
    def g(e):
        for k in range(5):
            time.sleep(.6)
            try:
                r=json.loads(subprocess.run(['curl','-s','-m','30','https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'+e],capture_output=True,text=True).stdout)
                if 'result' in r or 'esearchresult' in r: return r
            except Exception: pass
        return {}
    r=g(f'esearch.fcgi?db=pmc&retmode=json&sort=relevance&retmax={n}&term='+u.quote(term)).get('esearchresult',{})
    ids=r.get('idlist',[]);print('##',term,r.get('count'))
    if ids:
        s=g('esummary.fcgi?db=pmc&retmode=json&id='+','.join(ids))['result'] if ids else {}
        for i in ids: print(' PMC'+i,s[i]['pubdate'][:4],s[i]['title'][:130])
for t in sys.argv[1:]: q(t)
