# Runs every BodyParts3D mesh through Sculta (load -> decimate) in parallel.
import names
from base import *
EN=dict(rows())
import subprocess,os,sys,json,time
from concurrent.futures import ThreadPoolExecutor
S='/home/user/sculta/target/release/sculta';B='bp/assets/BodyParts3D_data/stl'
os.makedirs('dec2',exist_ok=True)
env=dict(os.environ,SCULTA_MAX_FACES='4000000',SCULTA_MAX_IMPORT_BYTES=str(400<<20))
inv=[l.split('|') for l in open('inv.txt',encoding='utf8')]
def tgt(n,name): 
    b,_=split(EN[name]);sy=names.name(b)[2]
    k={'skin':60,'bone':19,'tooth':12,'cart':12,'lig':8,'muscle':12.5,'heart':34,'artery':20,'vein':20,'nerve':23,'sense':34,'resp':24,'digest':26,'uro':16,'endo':18}[sy]
    if b=='set of head hairs': k=110
    if b=='set of eyebrows': k=25
    if b in('cerebellum','liver','wall of heart','colon','hip bone','skin','mandible','maxilla','sacrum','scapula','bronchus','pulmonary artery','pulmonary vein'): k*=1.5
    return int(min(n,max(260,k*n**.5)))
def one(r):
    i,n=r[0],int(r[2]);o=f'dec2/{i}.obj'
    if i=='FMA70754' or os.path.exists(o): return
    s=f'units("mm")\np = load("{B}/{i}.stl") | decimate(faces={tgt(n,i)})\n'
    t=time.time()
    try:
        p=subprocess.run([S,'eval','--no-strict','--out',o,'-'],input=s,text=True,capture_output=True,env=env,timeout=400)
        return (i,n,round(time.time()-t,1),'' if os.path.exists(o) else (p.stderr+p.stdout)[-300:])
    except subprocess.TimeoutExpired: return (i,n,400,'timeout')
if __name__=='__main__':
    print('target',sum(tgt(int(r[2]),r[0]) for r in inv if r[0]!='FMA70754'))
    inv.sort(key=lambda r:int(r[2]))
    with ThreadPoolExecutor(4) as ex:
        res=[x for x in ex.map(one,inv) if x]
    print(len(res),'slowest',sorted(res,key=lambda x:-x[2])[:8]);print('FAIL',[x for x in res if x[3]])
