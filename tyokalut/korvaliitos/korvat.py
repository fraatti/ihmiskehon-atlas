"""3: the ears after iho.py: the separate auricles and Korvat (FMA52780), which lies under the skin, meet the new skin without folds.
python3 korvat.py <opened old site> <opened new site> <out folder>   both opened with ../sukuelimet/pura.mjs --kaikki; the old one is the site before the skin round the ears was reshaped (3c9c0f2~1), the new one has the folded ears. Writes for ../sukuelimet/asenna.mjs.
The first way (each point pushed under the nearest skin on its own) sent neighbours apart, and behind the top of the ear the surface folded through itself. The outer side came out even and stays as it is. The side towards the head starts again from the old shape: its points move together, held by the outer side and kept under the skin. A result that crosses itself is not written."""
import json, os, sys, numpy as np, igl, trimesh, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
KORVAT, IHO = ('korvalehti_L', 'korvalehti_R', 'FMA52780'), 'FMA7163'
JAYKKYYS, KIERROKSET, SYVYYS = .05, 14, .15 # stiffness of the movement, rounds, how deep under the skin (mm)
KUOPPA, SADE = [72.8, -90.8, 1536.7], 14 # floor of the triangular fossa, and how far along the surface from it still is the outer side (mm)

class Keho:
    def __init__(s, d):
        m = json.load(open(d + '/osat.json')); s.lo, s.sc, s.P = np.array(m['lo']), m['sc'], {p['id']:p for p in m['osat']}
        s.b = [np.fromfile(f'{d}/{k}.bin', t).reshape(-1, n) for k, t, n in (('v', 'u1', 16), ('w', 'u1', 8), ('i', '<u4', 3), ('j', '<u4', 3))]
    def osa(s, id): p = s.P[id]; return [b[a:a + n].copy() for b, a, n in zip(s.b, p['a'], (p['v'], p['v'], p['f'], p['f1']))]
    def mm(s, raw): return raw[:, :6].copy().view('<u2')/65535*s.sc + s.lo
    def pakkaa(s, raw, v): raw[:, :6] = np.clip(np.round((v - s.lo)/s.sc*65535), 0, 65535).astype('<u2').view('u1').reshape(-1, 6)

def yksikko(n): return n/(np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def normaalit(v, f):
    n = np.zeros_like(v); c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for j in range(3): np.add.at(n, f[:, j], c)
    return yksikko(n)
def hitsaa(v, f): # points in the same place are one
    _, i, iv = np.unique(np.round(v, 3), axis=0, return_index=True, return_inverse=True); iv = iv.ravel(); g = iv[f]; return v[i], g[(g[:, 0] != g[:, 1])&(g[:, 1] != g[:, 2])&(g[:, 0] != g[:, 2])], iv
def leikkaa(v, f): # pairs of triangles of one surface that cross each other
    alku = np.unique(np.round(v, 3), axis=0, return_index=True)[1]; w, g, _ = hitsaa(v, f); t = w[g]; lo, hi = t.min(1), t.max(1); p = cKDTree((lo + hi)/2).query_pairs(np.linalg.norm(hi - lo, axis=1).max(), output_type='ndarray')
    p = p[((lo[p[:, 0]] <= hi[p[:, 1]])&(lo[p[:, 1]] <= hi[p[:, 0]])).all(1)]; p = p[~(g[p[:, 0]][:, :, None] == g[p[:, 1]][:, None]).any((1, 2))]; x = np.zeros(len(p), bool)
    for a, b in ((t[p[:, 0]], t[p[:, 1]]), (t[p[:, 1]], t[p[:, 0]])):
        e1, e2 = b[:, 1] - b[:, 0], b[:, 2] - b[:, 0]
        for i in range(3):
            d = a[:, (i + 1)%3] - a[:, i]; h = np.cross(d, e2); q = (e1*h).sum(1); q = np.where(abs(q) < 1e-12, np.inf, q); s = a[:, i] - b[:, 0]; c = np.cross(s, e1)
            u, z, r = (s*h).sum(1)/q, (d*c).sum(1)/q, (e2*c).sum(1)/q; x |= (u > 1e-6)&(z > 1e-6)&(u + z < 1 - 1e-6)&(r > 1e-6)&(r < 1 - 1e-6)
    return np.unique(alku[g[p[x]].ravel()]), int(x.sum()) # their points, and how many
def ihoon(p, v, f, n): # + outside the skin, its normal, triangle, place in it, distance
    d2, t, c = igl.point_mesh_squared_distance(p, v, f)[:3]; b = trimesh.triangles.points_to_barycentric(v[f[t]], c); m = yksikko((n[f[t]]*b[:, :, None]).sum(1)); return ((p - c)*m).sum(1), m, t, b, np.sqrt(d2)

def sovita(p, nyt, f, x, y, F): # p: the old shape of the part, nyt: the folded one, f: its triangles; x -> y: the skin before and after
    F = F[((np.abs(np.abs(x[:, 0]) - 72) < 45)&(np.abs(x[:, 1] + 90) < 55)&(np.abs(x[:, 2] - 1518) < 70))[F].all(1)]; F = F[(igl.doublearea(x, F) > 1e-3)&(igl.doublearea(y, F) > 1e-3)]; nx, ny = normaalit(x, F), normaalit(y, F)
    w, g, iv = hitsaa(p, f); n = len(w); s0 = np.zeros((n, 3)); s0[iv] = nyt - p; nw = normaalit(w, g); puoli = np.sign(w[:, 0]); ala = np.bincount(g.ravel(), np.repeat(igl.doublearea(w, g)/6, 3), n); med = np.median(ala)
    e = np.unique(np.sort(np.vstack([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]), 1), axis=0); l = np.linalg.norm(w[e[:, 0]] - w[e[:, 1]], axis=1); M = sp.coo_matrix((l, e.T), (n, n)).tocsr(); matka = lambda i, r: np.isfinite(dijkstra(M, directed=False, indices=i, min_only=True, limit=r)) # along the surface
    A = sp.coo_matrix((1/np.maximum(l, .15), e.T), (n, n)); A = (A + A.T).tocsr(); L = sp.diags(np.asarray(A.sum(1)).ravel()) - A; Q = (JAYKKYYS/med*(L@sp.diags(1/np.maximum(ala/med, .2))@L) + .3*L).tocsr()
    pohja = [int(np.argmin(np.linalg.norm(w - np.array(KUOPPA)*[a, 1, 1], axis=1))) for a in np.unique(puoli)]; ulko = (nw[:, 0]*puoli > .2) | matka(pohja, SADE)&(nw[:, 2] < .4)
    vapaa = ~ulko&(cKDTree(w[np.linalg.norm(s0, axis=1) > .03]).query(w)[0] < 4);raja = np.maximum(ihoon(w, x, F, nx)[0] + .02, -SYVYYS) # what was outside the skin already may stay as far out
    for kerta in range(6):
        i, k = np.flatnonzero(vapaa), np.flatnonzero(~vapaa); s = s0.copy(); K = sp.block_diag([Q[i][:, i] + 1e-4*sp.eye(len(i))]*3).tocsr(); r = (-Q[i][:, k]@s[k]).T.ravel(); s[i] = sl.spsolve(K.tocsc(), r).reshape(3, -1).T; kova = np.zeros(len(i))
        for _ in range(KIERROKSET): # what comes out of the new skin is drawn in along its normal, and the neighbours come with it
            o, m, _, _, d = ihoon(w[i] + s[i], y, F, ny); ulkona = (o > raja[i])&(d < 6); kova = np.where(ulkona, np.minimum(kova + 1.5, 12), kova*.6); tavoite = (m*s[i]).sum(1) - (o - raja[i] + .04)
            R = sp.hstack([sp.diags(m[:, j]) for j in range(3)]).tocsr(); s[i] += .7*(sl.spsolve((K + R.T@sp.diags(kova)@R).tocsc(), r + R.T@(kova*tavoite)).reshape(3, -1).T - s[i])
        risti, maara = leikkaa(w + s, g); print('  kierros', kerta, 'vapaita', len(i), 'leikkauksia', maara)
        if not maara: break
        vapaa |= matka(risti, 1.5) # a fold left at the edge of the outer side: a little of that side goes along
    return p + s[iv], lambda v: ihoon(v, y, F, ny)[0]

if __name__ == '__main__':
    A, B = Keho(sys.argv[1]), Keho(sys.argv[2]); OUT = sys.argv[3]; os.makedirs(OUT, exist_ok=True); assert np.allclose(A.lo, B.lo) and A.sc == B.sc
    def kirjoita(id, raw):
        now, w, f, j = B.osa(id); old = A.osa(id); assert all(np.array_equal(a, b) for a, b in zip(old[1:], (w, f, j))) and np.array_equal(old[0][:, 11:], now[:, 11:]), id + ': muukin kuin paikat on muuttunut'
        v = B.mm(raw); k = leikkaa(v, f)[1], leikkaa(v, j)[1]; print(id, 'leikkaa itseään (tarkka, kevyt)', k, 'ennen korjausta', (leikkaa(B.mm(now), f)[1], leikkaa(B.mm(now), j)[1])); assert k[0] == 0, 'pinta leikkaa itseään'
        json.dump(dict(id=id, V=v.round(4).ravel().tolist(), raw=raw.ravel().tolist(), W=w.ravel().tolist(), F=f.ravel().tolist(), F1=j.ravel().tolist(), jarj=1, virhe=[0, 0], t={}), open(f'{OUT}/{id}.json', 'w'))
    x, F, y = A.mm(A.osa(IHO)[0]), A.osa(IHO)[2].astype(np.int64), B.mm(B.osa(IHO)[0]); assert np.array_equal(F, B.osa(IHO)[2])
    for id in KORVAT:
        raw, _, f, _ = A.osa(id); f = f.astype(np.int64); p = A.mm(raw); q, ulkona = sovita(p, B.mm(B.osa(id)[0]), f, x, y, F); k = np.linalg.norm(q - p, axis=1) > .03; uusi = raw.copy(); B.pakkaa(uusi, q); raw[k, :6] = uusi[k, :6]
        w, g, iv = hitsaa(p, f); w1 = w.copy(); w1[iv] = B.mm(raw); dn = (normaalit(w1, g) - normaalit(w, g))[iv]; m = np.linalg.norm(dn, axis=1) > .02; raw[m, 8:11] = np.round(yksikko(raw[m, 8:11].view('i1')/127. + dn[m])*127).astype('i1').view('u1') # the old normals plus the change
        o, o0 = ulkona(B.mm(raw)), ulkona(B.mm(B.osa(id)[0])); print(id, 'ihon ulkopuolella yli .1 mm', (o > .1).sum(), 'ennen korjausta', (o0 > .1).sum()); kirjoita(id, raw)
