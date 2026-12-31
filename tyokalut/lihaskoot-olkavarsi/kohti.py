"""After suorista.py: where the unfolded surface has left its place too far, a small patch goes back towards the wanted surface. python3 kohti.py <work folder> <from> <wanted> <to> <folder of the test outputs> [share]
The places come from the outputs of testit/kerros.mjs (one part in another) and testit/muoto.mjs (a muscle off its bone). A patch that would fold the surface is made smaller or left out. SIVUSTO=<site>: measured with the accuracy of the file."""
import json, os, re, sys, numpy as np; from scipy.spatial import cKDTree as KD
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mitta import weld, folds, sharp
W, A, G, B, O = sys.argv[1:6]; SHARE = float(sys.argv[6]) if len(sys.argv) > 6 else .8; M = {m['id']: m for m in json.load(open(W + '/osat.json'))}; rd = lambda f: np.fromfile(W + '/' + f).reshape(-1, 3); X0, X, Y = rd('x'), rd(A), rd(G); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int); cut = lambda i: slice(M[i]['v0'], M[i]['v0'] + M[i]['v'])
s = json.load(open(os.environ['SIVUSTO'] + '/data/osat.json')); g, lo = s['sc']/65535, np.array(s['lo']); grid = lambda x: np.round((x - lo)/g)*g + lo
LIM = json.load(open(os.environ['TASO'])); job = []
for l in open(O + '/kerros.txt'):
    if m := re.match(r'\s+(\w+)\|(\w+): osa toisen.*kohdassa (-?\d+), (-?\d+), (-?\d+)', l): job += [(i, np.array(m.groups()[2:], float)) for i in m.groups()[:2] if i in M and M[i]['s'] == 'muscle']
for l in open(O + '/muoto.txt'):
    if m := re.match(r'\s+(\w+)\|\w\|([\w+]+)\|\d+: lihas irti', l): job += [(i, m[1]) for i in m[2].split('+') if i in M]
for i, at in job:
    x, y = X[cut(i)].copy(), Y[cut(i)]
    if np.abs(x - y).max() < .02: continue
    d = KD(X0[cut(at)]).query(y)[0] - 2 if isinstance(at, str) else np.linalg.norm(y - at, axis=1); ft = T[M[i]['f0']:M[i]['f0'] + M[i]['f']]; i1, _, f = weld(X0[cut(i)], ft); score = lambda z: (folds(grid(z)[i1], f)[0], sharp(grid(z)[i1], f)[0]); L = LIM.get(i, {}); a, b = max(score(x)[0], L.get('taite', 0) + 4), max(score(x)[1], L['repeama'] + 9 if 'repeama' in L else 57)
    for share, wide in ((SHARE, 8), (SHARE, 5), (SHARE*.6, 8), (SHARE*.6, 5), (SHARE*.35, 6)):
        z = x + (y - x)*share*np.exp(-(np.maximum(d, 0)/wide)**2)[:, None]; q = score(z)
        if q[0] <= a and q[1] <= b: X[cut(i)] = z; print('%-34s %s %s osuus %.2f leveys %d, siirto %.2f mm, läpi %d särmä %.0f' % (M[i]['n'], M[i]['e'], at, share, wide, np.linalg.norm(z - x, axis=1).max(), *q)); break
    else: print('EI', M[i]['n'], M[i]['e'], at, q)
X.tofile(W + '/' + B)
