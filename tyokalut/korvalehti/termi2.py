import sys,re,time,requests,html
S=requests.Session();C={}
def hae(n):
    if n in C:return C[n]
    t=S.get(f'https://www.terveyskirjasto.fi/ltt{n:05d}',timeout=25).text;time.sleep(.2);ti=html.unescape(re.search(r'<title[^>]*>(.*?)</title>',t,re.S).group(1)).strip().replace(' - Terveyskirjasto','')
    t=re.sub(r'(?s)<(script|style).*?</\1>','',t);t=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t)));m=re.search(r'sähköpostitse (.*?) Lääketieteen sanasto Tämä',t);C[n]=(ti,m.group(1) if m else '');return C[n]
k=lambda s:s.lower().replace('å','z{').replace('ä','z|').replace('ö','z}')
for w in ['antitragus','helix','anteheliks','korvalehti','korvannipukka','tragus','lobulus','heliks','concha','simpukka','auricula','nipukka']:
    a,b=1,3850
    while b-a>1:
        m=(a+b)//2
        if k(hae(m)[0])<=k(w):a=m
        else:b=m
    print('==',w,[(n,*hae(n)) for n in range(a-1,b+2)],flush=True)
