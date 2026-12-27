import pickle,json,os
H=os.path.dirname(os.path.abspath(__file__))+'/'
rep,L=pickle.load(open(H+'t/valmis.pkl','rb'))
json.dump([[q.item() if hasattr(q,'item') else q for q in r] for r in rep],open(H+'t/rep.json','w'))
