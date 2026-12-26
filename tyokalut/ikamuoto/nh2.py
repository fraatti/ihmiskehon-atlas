import csv
D='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/dl_nh/'
B=[(20,29),(25,34),(40,49),(60,69),(70,79),(80,99)]
A={b:{} for b in B}
for y,s in(('2013-2014','2013'),('2015-2016','2015')):
    d={int(float(r['SEQN'])):r for r in csv.DictReader(open(D+f'NHANES_{s}_DEMO.csv'))}
    for r in csv.DictReader(open(D+f'NHANES_{y}_body_measures.csv')):
        p=d.get(int(float(r['SEQN'])))
        if not p or float(p['RIAGENDR'])!=1: continue
        a=float(p['RIDAGEYR']);w=float(p.get('WTMEC2YR') or p.get('WTMEC') or 0)
        for b in B:
            if b[0]<=a<=b[1]:
                for k in('BMXWT','BMXHT','BMXWAIST','BMXARMC','BMDAVSAD'):
                    x=float(r[k] or 0) if k in r else 0
                    if x>0 and w>0: s=A[b].setdefault(k,[0,0,0]);s[0]+=w*x;s[1]+=w;s[2]+=1
for b in B: print(b,{k:(round(s[0]/s[1],2),s[2]) for k,s in A[b].items()})
