# keeps the list of edits: each edit made on uusi/ is recorded in muutokset.json
import json,os
V=os.environ.get('VAR','C') # C: hip and hamstrings as strong as in the source model; A: every leg joint fitted to measured torque
F='muutokset.json' if V=='C' else 'muutokset_A.json';P=json.load(open(F)) if os.path.exists(F) else {'js':[]}
def e(k,a,b,f='liike.js'):
    P['js']=[x for x in P['js'] if x['k']!=k]+[dict(f=f,k=k,a=a,b=b)]
def save(): json.dump(P,open(F,'w'),ensure_ascii=False,indent=1)
