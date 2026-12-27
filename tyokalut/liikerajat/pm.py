import sys,subprocess,json,time,re,html,urllib.parse as u
def c(e):
    time.sleep(.5);return subprocess.run(['curl','-s','-m','30','https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'+e],capture_output=True,text=True).stdout
n=int(sys.argv[1])
for t in sys.argv[2:]:
    try: ids=json.loads(c(f'esearch.fcgi?db=pubmed&retmode=json&sort=relevance&retmax={n}&term='+u.quote(t)))['esearchresult']['idlist']
    except Exception as e: print('ERR',t);continue
    x=c('efetch.fcgi?db=pubmed&rettype=abstract&retmode=xml&id='+','.join(ids)) if ids else ''
    print('##',t)
    for a in re.findall(r'<PubmedArticle>.*?</PubmedArticle>',x,flags=re.S):
        g=lambda r:html.unescape(re.sub(r'<[^>]+>','',' '.join(re.findall(r,a,flags=re.S))))
        ab=g(r'<AbstractText.*?</AbstractText>')
        print('-',g(r'<PMID Version="1">\d+</PMID>').split()[0],g(r'<PubDate>.*?</PubDate>')[:20].split()[:1],g(r'<ArticleTitle>.*?</ArticleTitle>')[:120],'pmc' if 'IdType="pmc"' in a else '')
        s=[q for q in re.split(r'(?<=[.;]) ',ab) if re.search(r'\d.*(°|degree|±|men\b|male)|(±|°)',q)]
        print('   ',' '.join(s)[:1100])
