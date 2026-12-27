// Fine structure for the computed X-ray (kuvaus.js): the net of trabeculae in spongy bone and the vessels of the lungs. Both are worked out here from general radiological knowledge, not copied from a picture, and neither changes how much a tissue weakens the rays on average.
import * as T from 'three';

const rnd = s => () => {s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0)/4294967296;};
export const TILE = 22; // mm across one repeat of the net, some 1.4 mm from strand to strand

/* a small block that repeats without a seam: thin bright plates between dark marrow spaces. The mean is taken away in the shader, so a bone stays as dense as it was; from far away the smaller copies of the block fade to the mean by themselves */
export function net(N = 48) {
  const R = rnd(11), grid = c => {const g = Float32Array.from({length:c*c*c}, () => R()*2 - 1), at = Array.from({length:N}, (_, x) => {const s = x*c/N, i = Math.floor(s), t = s - i; return [i%c, (i + 1)%c, t*t*(3 - 2*t)];}), o = new Float32Array(N*N*N); let i = 0;
    for (const [z0, z1, w] of at) for (const [y0, y1, v] of at) {const a = c*(y0 + c*z0), b = c*(y1 + c*z0), d = c*(y0 + c*z1), e = c*(y1 + c*z1); for (const [x0, x1, u] of at) {const l = x => (g[a + x]*(1 - v) + g[b + x]*v)*(1 - w) + (g[d + x]*(1 - v) + g[e + x]*v)*w; o[i++] = l(x0)*(1 - u) + l(x1)*u;}} return o;};
  const a = grid(16), b = grid(8), d = new Uint8Array(N*N*N); let sum = 0; for (let i = 0; i < d.length; i++) {const u = a[i], v = b[i], k = Math.exp(-u*u*22)*(.75 + .5*v); d[i] = Math.round(Math.min(1, Math.max(0, k))*255); sum += d[i];}
  const t = new T.Data3DTexture(d, N, N, N); t.format = T.RedFormat; t.wrapS = t.wrapT = t.wrapR = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.unpackAlignment = 1; t.needsUpdate = true; return {t, mean:sum/d.length/255};
}

/* Which points are inside the lobes: rays along z through a grid of G mm, one bit of parity for each lobe. L: [{x: places in mm, ix}] -> {at(i) -> lobe or -1, …} */
export function fill(L, G = 5) {
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const {x} of L) for (let i = 0; i < x.length; i++) {const k = i%3; if (x[i] < lo[k]) lo[k] = x[i]; if (x[i] > hi[k]) hi[k] = x[i];}
  const n = lo.map((v, k) => Math.ceil((hi[k] - v)/G) + 1), of = new Int8Array(n[0]*n[1]*n[2]).fill(-1);
  L.forEach(({x, ix}, l) => {const hit = Array.from({length:n[0]*n[1]}, () => []); for (let i = 0; i < ix.length; i += 3) {const [a, b, c] = [ix[i]*3, ix[i+1]*3, ix[i+2]*3], D = (x[b] - x[a])*(x[c+1] - x[a+1]) - (x[c] - x[a])*(x[b+1] - x[a+1]); if (!D) continue;
      const r = k => [Math.ceil((Math.min(x[a+k], x[b+k], x[c+k]) - lo[k])/G - .5), Math.floor((Math.max(x[a+k], x[b+k], x[c+k]) - lo[k])/G - .5)], [i0, i1] = r(0), [j0, j1] = r(1);
      for (let j = j0; j <= j1; j++) for (let k = i0; k <= i1; k++) {const X = lo[0] + (k + .5)*G - x[a], Y = lo[1] + (j + .5)*G - x[a+1], u = (X*(x[c+1] - x[a+1]) - Y*(x[c] - x[a]))/D, v = (Y*(x[b] - x[a]) - X*(x[b+1] - x[a+1]))/D; if (u >= 0 && v >= 0 && u + v <= 1) hit[j*n[0] + k].push(x[a+2] + u*(x[b+2] - x[a+2]) + v*(x[c+2] - x[a+2]));}}
    hit.forEach((z, q) => {z.sort((a, b) => a - b); for (let i = 0; i + 1 < z.length; i += 2) for (let k = Math.ceil((z[i] - lo[2])/G - .5); k <= Math.floor((z[i+1] - lo[2])/G - .5); k++) of[k*n[0]*n[1] + q] = l;});});
  const cells = []; for (let i = 0; i < of.length; i++) if (of[i] >= 0) cells.push(i); return {of, cells, volume:cells.length*G**3, place:i => {const q = i%(n[0]*n[1]); return [lo[0] + (q%n[0] + .5)*G, lo[1] + ((q/n[0] | 0) + .5)*G, lo[2] + ((i/(n[0]*n[1]) | 0) + .5)*G];}};
}

/* A tree from the hilum to points spread evenly in the lung. Each point joins where both the new branch and the way back to the hilum stay short (Cuntz ym. 2010), and a branch is as thick as those it feeds (Murray): wide at the hilum, thin and faint towards the edge */
export function tree(V, hilum, count, seed, leaf = .52) {
  const R = rnd(seed), pts = Array.from({length:count}, () => {const i = V.cells[R()*V.cells.length | 0], p = V.place(i).map(v => v + (R() - .5)*4); return {p, l:V.of[i], h:Math.hypot(...p.map((v, k) => v - hilum[k]))};}).sort((a, b) => a.h - b.h), N = [{p:hilum, l:pts[0].l, up:-1, way:0}];
  for (const q of pts) {let best = 0, c = 1e9, dd = 0; for (let j = 0; j < N.length; j++) {const o = N[j].p, d = Math.sqrt((o[0] - q.p[0])**2 + (o[1] - q.p[1])**2 + (o[2] - q.p[2])**2), s = d*1.4 + N[j].way*.4; if (s < c) {c = s; best = j; dd = d;}} if (dd > 1) N.push({p:q.p, l:q.l, up:best, way:N[best].way + dd});}
  const sum = new Float64Array(N.length), kids = new Uint16Array(N.length); for (let i = N.length - 1; i > 0; i--) {if (!kids[i]) sum[i] = leaf**2.7; sum[N[i].up] += sum[i]; kids[N[i].up]++;} N.forEach((n, i) => {n.r = sum[i]**(1/2.7);}); return N;
}

/* the tree as thin tubes: places, outward normals and radii. The middle of a branch bows so that it leaves its parent smoothly */
export function tubes(N, sides = 4) {
  const x = [], nn = [], r = [], own = [], ix = [], sub = (a, b) => a.map((v, k) => v - b[k]), len = a => Math.hypot(...a) || 1, cross = (a, b) => [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]]; let volume = 0;
  for (let i = 1; i < N.length; i++) {const n = N[i], u = N[n.up], d = sub(n.p, u.p), L = len(d), w = d.map(v => v/L), g = u.up >= 0 ? sub(u.p, N[u.up].p) : d, gl = len(g), mid = u.p.map((v, k) => (v + n.p[k])/2 + (g[k]/gl - w[k])*L*.14), r0 = Math.min(u.r, n.r*1.12), A = cross(w, Math.abs(w[2]) < .8 ? [0, 0, 1] : [1, 0, 0]), al = len(A), a = A.map(v => v/al), b = cross(w, a), base = r.length; volume += Math.PI*(r0 + n.r)**2/4*L;
    [[u.p, r0], [mid, (r0 + n.r)/2], [n.p, n.r]].forEach(([c, R]) => {for (let s = 0; s < sides; s++) {const t = s/sides*2*Math.PI, q = a.map((v, k) => v*Math.cos(t) + b[k]*Math.sin(t)); for (let k = 0; k < 3; k++) {x.push(c[k] + q[k]*R*1.15); nn.push(q[k]);} r.push(R); own.push(i);}});
    for (let k = 0; k < 2; k++) for (let s = 0; s < sides; s++) {const p = base + k*sides + s, q = base + k*sides + (s + 1)%sides; ix.push(p, q, p + sides, q, q + sides, p + sides);}}
  return {x, n:nn, r, own, ix, volume};
}

/* the vessels of one lung as a mesh in the same form as the parts, so that they breathe and move with it. L: the lobes, D: attenuation of blood less that of lung, 1/cm. Returns the mesh and how much thinner the lung itself has to be for the same mean */
export function vessels(core, L, hilum, seed, D, mat) {
  const g = core.c, get = (b, at, a) => {g.bindBuffer(g.COPY_READ_BUFFER, b); g.getBufferSubData(g.COPY_READ_BUFFER, at, a); g.bindBuffer(g.COPY_READ_BUFFER, null); return a;}, k = core.sc/65535;
  const M = L.map(p => {const u = new Uint16Array(get(core.b.v, p.v0*16, new Uint8Array(p.v*16)).buffer), sk = get(core.b.s, p.v0*8, new Uint8Array(p.v*8)), ix = get(core.b.ix, p.i1*4, new Uint32Array(p.f1)).map(i => i - p.v0), x = new Float32Array(p.v*3); for (let i = 0; i < x.length; i++) x[i] = u[(i/3 | 0)*8 + i%3]*k + core.lo[i%3]; return {p, x, sk, ix};});
  const V = fill(M); if (V.volume < 3e5) return null; const N = tree(V, hilum, 1100, seed), t = tubes(N), n = t.r.length, pa = new Float32Array(n*4), nt = new Uint8Array(n*4), bi = new Uint8Array(n*4), bw = new Uint8Array(n*4), pid = new Uint16Array(n);
  for (const q of N) {const m = M[q.l]; let best = 0, c = 1e9; for (let i = 0; i < m.x.length; i += 24) {const d = (m.x[i] - q.p[0])**2 + (m.x[i+1] - q.p[1])**2 + (m.x[i+2] - q.p[2])**2; if (d < c) {c = d; best = i/3;}} q.sk = m.sk.subarray(best*8, best*8 + 8); q.k = m.p.k;}
  for (let i = 0; i < n; i++) {const q = N[t.own[i]], u = i%12 < 4 ? N[q.up] : q; for (let j = 0; j < 3; j++) {pa[i*4 + j] = (t.x[i*3 + j] - core.lo[j])/k; nt[i*4 + j] = Math.round(t.n[i*3 + j]*127) & 255;} pa[i*4 + 3] = 65535; bi.set(u.sk.subarray(0, 4), i*4); bw.set(u.sk.subarray(4), i*4); pid[i] = u.k;}
  const G = new T.BufferGeometry(); for (const [s, a] of [['pa', pa], ['nt', nt], ['fb', new Uint8Array(n*4)], ['bi', bi], ['bw', bw]]) G.setAttribute(s, new T.BufferAttribute(a, 4)); G.setAttribute('pid', new T.BufferAttribute(pid, 1)); G.setAttribute('rv', new T.BufferAttribute(new Float32Array(t.r), 1)); G.setIndex(t.ix); G.boundingSphere = new T.Sphere(new T.Vector3(0, 8, 0), 50);
  const m = new T.Mesh(G, mat); m.frustumCulled = m.matrixAutoUpdate = false; m.visible = false; return {m, less:D*t.volume/V.volume, share:t.volume/V.volume, root:N[0].r};
}
