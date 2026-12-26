import csv,json
D='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/dl_nh/'
B=[(20,29),(25,34),(30,39),(40,49),(50,59),(60,69),(70,79),(80,99)]
A={b:{} for b in B}
for y,s in(('2017-2020','2017'),('2021-2023','2021')):
    d={int(float(r['SEQN'])):r for r in csv.DictReader(open(D+f'NHANES_{s}_DEMO.csv'))}
    for r in csv.DictReader(open(D+f'NHANES_{y}_body_measures.csv')):
        p=d.get(int(float(r['SEQN'])))
        if not p or float(p['RIAGENDR'])!=1: continue
        a=float(p['RIDAGEYR'] or -1);w=float(p.get('WTMEC2YR') or p.get('WTMECPRP') or 0)
        for b in B:
            if b[0]<=a<=b[1]:
                for k in('BMXWT','BMXHT','BMXWAIST','BMXHIP','BMXARMC'):
                    x=float(r.get(k) or 0)
                    if x>0 and w>0: q=A[b].setdefault(k,[0,0,0]);q[0]+=w*x;q[1]+=w;q[2]+=1
o={}
for b in B: o['%d-%d'%b]={k:(round(s[0]/s[1],2),s[2]) for k,s in A[b].items()};print(b,o['%d-%d'%b])
json.dump(o,open(D+'../nhanes_men_2017_2023.json','w'))
