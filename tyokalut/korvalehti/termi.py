import sys,re,time,requests,html
S=requests.Session();ids=sorted(set(re.findall(r'ltt\d{5}',open('art.xml').read())));print(len(ids),ids[0],ids[-1])
def hae(i):
    t=S.get('https://www.terveyskirjasto.fi/'+i,timeout=25).text;time.sleep(.4);ti=html.unescape(re.search(r'<title[^>]*>(.*?)</title>',t,re.S).group(1)).strip()
    return ti,t
for i in [ids[int(k*(len(ids)-1)/12)] for k in range(13)]:print(i,hae(i)[0])
t=hae(ids[1000])[1];t=re.sub(r'(?s)<(script|style).*?</\1>','',t);print(re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t)))[:1500])
