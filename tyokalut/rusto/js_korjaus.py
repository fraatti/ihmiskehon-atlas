# small changes to atlas.js: look of the joint cartilage, and the cartilage of the knee in the knee view
import sys
f=sys.argv[1]+'/atlas.js';s=open(f).read()
def r(a,b):
    global s
    if b in s: return
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("const OWN = [","const OWN = [[/articular cartilage/,'#dfeaee','#c9d9e0'],")
r("const SURF = [","const SURF = [[/articular cartilage/,8,.10,.9],")
r("? .22 : L.r, cc = hair || /^Värik/.test(p.n) ? 0 : L.cc,","? .22 : /articular cartilage/.test(p.en) ? .2 : L.r, cc = hair || /^Värik/.test(p.n) ? 0 : /articular cartilage/.test(p.en) ? .85 : L.cc,")
r("/^(Eturisti|Takaristi|Polv|Sisempi nivelk|Ulompi nivelk)/.test(p.n)]","(/^(Eturisti|Takaristi|Polv|Sisempi nivelk|Ulompi nivelk)/.test(p.n) || /cartilage of (femoral condyles|medial tibial|lateral tibial)/.test(p.en))]")
open(f,'w').write(s)
