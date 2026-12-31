"""The last touches from what the test testit/kerros.mjs (and puolet.mjs) found: python3 korjaa.py <work folder> <output of the test> [file of the new places, x1]
At each place the muscle of the goals moves its surface in by what was too much, on both sides of the body alike; a vessel or nerve in a muscle that is not ours goes back towards where it was."""
import json, os, re, sys
import numpy as np
from scipy.spatial import cKDTree
W, OUT = sys.argv[1:3]; FORCE = float(os.environ.get('VOIMA', 1.15)); F = sys.argv[3] if len(sys.argv) > 3 else 'x1'; M = {m['id']: m for m in json.load(open(W + '/osat.json'))}; X0 = np.fromfile(W + '/x').reshape(-1, 3); X = np.fromfile(W + '/' + F).reshape(-1, 3); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int)
GOAL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tavoite-%s.json' % os.environ.get('ALUE', 'selka')))); REST = GOAL['paikallaan']; free = lambda m: m['liikkuu'] and m['s'] != 'skin' and not any(q in m['n'] for q in REST); TUBE = {'artery', 'vein', 'nervep', 'lymf'}
twin = {}; [twin.setdefault(m['n'], []).append(m) for m in M.values() if m['s'] == 'muscle']; twin = {a['id']: b for v in twin.values() if len(v) == 2 for a, b in (v, v[::-1])}; MIR = np.array([-1., 1., 1.]); cut = lambda m: slice(m['v0'], m['v0'] + m['v'])
def inwards(m, p, mm, wide):
    x = X[cut(m)]; g = np.exp(-(np.linalg.norm(x - p, axis=1)/wide)**2)[:, None]; t = T[m['f0']:m['f0'] + m['f']]; c = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); c *= np.sign(np.einsum('ij,ij', x[t[:, 0]] - x.mean(0), c)); _, inv = np.unique(np.round(X0[cut(m)], 3), axis=0, return_inverse=True); inv = inv.reshape(-1); n = np.zeros((inv.max() + 1, 3)); [np.add.at(n, inv[t[:, i]], c) for i in range(3)]; n = n[inv]
    k = np.exp(-(np.linalg.norm(x - p, axis=1)/4)**2); mean = (n*k[:, None]).sum(0) # only the face that is near: the far face of a thin muscle looks the other way
    near = cKDTree(x).query(p)[1]; side = n[near] if np.linalg.norm(n[near]) else mean; ok = np.clip(n@side/np.maximum(np.linalg.norm(n, axis=1)*np.linalg.norm(side), 1e-9)*2, 0, 1)[:, None]; X[cut(m)] = x - n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]*g*mm*ok
def even(a, b, was, z=None): # the smaller side grows and the larger one shrinks, near the height z or everywhere
    for m, sign in ((a, -1), (b, 1)):
        x = X[cut(m)]; t = T[m['f0']:m['f0'] + m['f']]; c = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); c *= np.sign(np.einsum('ij,ij', x[t[:, 0]] - x.mean(0), c)); _, inv = np.unique(np.round(X0[cut(m)], 3), axis=0, return_inverse=True); inv = inv.reshape(-1); n = np.zeros((inv.max() + 1, 3)); [np.add.at(n, inv[t[:, i]], c) for i in range(3)]; n = n[inv]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        f = np.linalg.norm(c, axis=1)/2; w = np.clip(np.linalg.norm((X - X0)[cut(m)], axis=1)/.8, 0, 1); h = 1.
        if z is not None: q = np.abs(x[t].mean(1)[:, 2] - z) < 5; ring = f[q].sum()/10; g = np.exp(-((x[:, 2] - z)/9)**2)
        else: ring = f.sum(); g = 1.
        X[cut(m)] = x + n*(np.clip(sign*was/2/max(ring, 1), -.5, .5)*w*g)[:, None]
seen = 0
for line in open(OUT, encoding='utf8'):
    q = re.match(r'\s+(\w+)\|(\w+): osa toisen osan sisällä ([\d.]+) mm, (?:hyväksytty|raja) ([\d.]+)(.*)kohdassa (-?\d+), (-?\d+), (-?\d+)', line)
    h = re.match(r'\s+(\w+)\|(\w+): puolten (poikkipinnan ero|kokoero).*: vasen ([\d,]+) ja oikea ([\d,]+) cm³(?:; kohdassa z (\d+) mm poikkipinta (\d+) ja (\d+))?', line)
    if h and h[1] in M and h[2] in M and free(M[h[1]]) and M[h[1]]['s'] == 'muscle':
        a, b = sorted((M[h[1]], M[h[2]]), key=lambda m: m['e']); seen += 1 # L, R
        if h[3] == 'kokoero': even(a, b, (float(h[4].replace(',', '.')) - float(h[5].replace(',', '.')))*1000)
        elif h[6]: even(a, b, float(h[7]) - float(h[8]), float(h[6]))
        continue
    if not q: # a line of suonet.mjs
        q = re.match(r'\s+(\w+) [^|]*\| (\w+) [^:]*: suoni tai hermo toisen osan sisällä ([\d.]+) mm, (?:hyväksytty|raja) ([\d.]+)(.*)kohdassa (-?\d+), (-?\d+), (-?\d+)', line)
        if q and 'vara 0.5' in line: q = [q[0], q[1], q[2], str(float(q[3]) - .3), *(q[i] for i in range(4, 9))]
    if not q or q[1] not in M or q[2] not in M: continue
    a, b = M[q[1]], M[q[2]]; more = float(q[3]) - float(q[4]) - (0 if 'raja' in line.split('mm,')[1][:6] else .15) + .12; p = np.array([float(q[i]) for i in (6, 7, 8)]); own = [m for m in (a, b) if m['s'] == 'muscle' and free(m)]; seen += 1
    if len(own) == 1 and 'bone' in (a['s'], b['s']): # at a bone, where it was right before, the muscle goes back
        for m, z in ((own[0], p), (twin.get(own[0]['id']), p*MIR)):
            if m: g = np.exp(-(np.linalg.norm(X[cut(m)] - z, axis=1)/7)**2)[:, None]; X[cut(m)] += (X0[cut(m)] - X[cut(m)])*.6*g
    elif own:
        for m in (a, b): # the vessel gives way too
            if m['s'] in TUBE and free(m) and len(own) == 1: h = own[0]; x = X[cut(h)]; c0 = np.cross(x[T[h['f0']:h['f0'] + h['f']][:, 1]] - x[T[h['f0']:h['f0'] + h['f']][:, 0]], x[T[h['f0']:h['f0'] + h['f']][:, 2]] - x[T[h['f0']:h['f0'] + h['f']][:, 0]]); mid = x[T[h['f0']:h['f0'] + h['f']]].mean(1); k = np.argmin(np.linalg.norm(mid - p, axis=1)); c0 = c0[k]*np.sign(np.einsum('ij,ij', mid - x.mean(0), c0)); c0 /= np.linalg.norm(c0) + 1e-9; X[cut(m)] += c0*more*.6*np.exp(-(np.linalg.norm(X[cut(m)] - p, axis=1)/14)**2)[:, None]
        for m in own: inwards(m, p, min(more/len(own)*FORCE, 2.5), 7.); inwards(twin[m['id']], p*MIR, min(more/len(own)*FORCE, 2.5), 7.) if m['id'] in twin else None
    else:
        for m in (a, b):
            if m['s'] in TUBE and free(m): g = np.exp(-(np.linalg.norm(X[cut(m)] - p, axis=1)/14)**2)[:, None]; X[cut(m)] += (X0[cut(m)] - X[cut(m)])*.7*g
X.tofile(W + '/' + F); print('kohtia', seen)
