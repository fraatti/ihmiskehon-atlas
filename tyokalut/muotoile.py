# site/data/*.bin -> data/*.muoto.json (gzip + base64 in JSON); the .bin files are left out of the published copy
import base64, glob, gzip, json, os, sys
D = sys.argv[1]; total = 0
for f in sorted(glob.glob(D + '/*.bin')):
    b = open(f, 'rb').read(); g = gzip.compress(b, 9, mtime=0); assert gzip.decompress(g) == b
    o = json.dumps({'selite': 'Kehon muodot, ks. muoto.js', 'koodaus': 'gzip+base64', 'tavut': len(b), 'data': base64.b64encode(g).decode()}, separators=(',', ':'))
    open(f[:-4] + '.muoto.json', 'w').write(o); os.remove(f); total += len(o); print(os.path.basename(f), len(b), len(o))
print(total)
