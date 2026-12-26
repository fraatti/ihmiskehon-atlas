# collects every mesh of the atlas: BodyParts3D v3 (dec2) + warped anatomo-models (add.pkl) + the few schematic tubes still needed
import pickle,json,re,zlib
from bake import *
DROPSC=re.compile('_a_[LR]$|_v_[LR]$|brach_plex|(femoral|fibular|intercostal|median|radial|sciatic|tibial|ulnar)_n_')
KEEP3=re.compile('coronary|interseptal|septal branch|interventricular|marginal|circumflex branch|cardiac vein|posterior veins of left')
if __name__=='__main__':
    EN=dict(rows());meta=json.load(open('ext/meta.json'));info={}
    use=[]
    for i,en in EN.items():
        if en=='set of pubic hairs': continue
        b,s=split(en);n=names.name(b)
        if n[2] in('artery','vein') and not KEEP3.search(en): continue
        if b=='eyeball': continue
        use.append(i);info[i]=(*n,s,en)
    with Pool(4) as po: parts=po.map(load,use,chunksize=8)
    E={}
    for k,(v,f) in obj('ext/ext.obj').items(): E.setdefault(k.split('__')[0],[]).append((v,f))
    for k,L in E.items():
        if DROPSC.search(k): continue
        o=0;F=[]
        for v,f in L: F.append(f+o);o+=len(v)
        v=np.concatenate([x[0] for x in L]);f=np.concatenate(F);parts.append((k,v,f,vn(v,f)));info[k]=(*meta[k][:5],'*')
    for (fi,la,sy,de,sd),v,f in pickle.load(open('add.pkl','rb')):
        if fi in('Sepelvaltimot','Sydämen laskimot','Kyynärvarren luuvälikalvo','Säären luuvälikalvo'): continue
        k='Z%05x'%(zlib.crc32((fi+sy+sd).encode())&0xfffff);assert k not in info
        parts.append((k,v,f,vn(v,f)));info[k]=(fi,la,sy,de,sd,'+')
    pickle.dump((parts,info),open('parts.pkl','wb'));print(len(parts),sum(len(p[2]) for p in parts))
