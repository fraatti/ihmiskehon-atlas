// The moved points of siirto.py as part files for sukuelimet/asenna.mjs: node kirjoita.mjs <site> <work folder>. The order of the points and the triangles stay; a stored normal turns as much as the surface did.
import fs from 'node:fs'; import path from 'node:path';
const [,, SITE, W] = process.argv; process.argv.push('--sivusto', SITE); const {parts} = await import('../../../testit/apu.mjs');
const {P} = await parts(), num = new Map(P.map(p => [p.id, p])), M = JSON.parse(fs.readFileSync(path.join(W, 'osat.json'))), m = JSON.parse(fs.readFileSync(path.join(SITE, 'data/osat.json'))), D = f => new Float64Array(new Uint8Array(fs.readFileSync(path.join(W, f))).buffer), X0 = D('x'), X1 = D('x1'), OUT = path.join(W, 'osat'); let n = 0;
const goal = new URL(`tavoite-${process.env.ALUE}.json`, import.meta.url), AREA = fs.existsSync(goal) ? JSON.parse(fs.readFileSync(goal)).aluetieto || {} : {}; // the region of a part whose light and true shapes give different ones, see testit/data.mjs
/* the places where two parts touch move with the nearest points of the two surfaces */
const at = new Map(M.map(q => [q.id, q])), shift = (id, c) => {const q = at.get(id); if (!q) return [0, 0, 0]; let best = 1e9, k = 0; for (let i = q.v0*3; i < (q.v0 + q.v)*3; i += 3) {const d = (X0[i] - c[0])**2 + (X0[i+1] - c[1])**2 + (X0[i+2] - c[2])**2; if (d < best) {best = d; k = i;}} return [0, 1, 2].map(j => X1[k+j] - X0[k+j]);};
const touch = id => m.parts.find(p => p.id === id).c.map(([k, ...c]) => {const o = m.parts[k].id; if (c.length < 3) return [o, ...c]; const a = shift(id, c), b = shift(o, c); return [o, ...c.map((v, j) => Math.round(v + (a[j] + b[j])/2))];});
fs.rmSync(OUT, {recursive:true, force:true}); fs.mkdirSync(OUT, {recursive:true});
for (const q of M) {
  if (!q.liikkuu) continue; const p = num.get(q.id), a = X0.subarray(q.v0*3, (q.v0 + q.v)*3), b = X1.subarray(q.v0*3, (q.v0 + q.v)*3), raw = new Uint8Array(p.u.buffer.slice(p.u.byteOffset, p.u.byteOffset + p.v*16)), u = new Uint16Array(raw.buffer), old = u.slice();
  for (let i = 0; i < p.v; i++) if (Math.hypot(b[i*3] - a[i*3], b[i*3+1] - a[i*3+1], b[i*3+2] - a[i*3+2]) > .005) for (let c = 0; c < 3; c++) u[i*8+c] = Math.max(0, Math.min(65535, Math.round((b[i*3+c] - m.lo[c])/m.sc*65535)));
  /* W/varjo/<part>.json = the two stored shades of its points, if they are given */
  const S = path.join(W, 'varjo', q.id + '.json'), shade = fs.existsSync(S) && JSON.parse(fs.readFileSync(S)); if (shade) for (let i = 0; i < p.v; i++) {raw[i*16+6] = shade[0][i]; raw[i*16+7] = shade[1][i];}
  if (!shade && u.every((v, i) => v === old[i])) continue;
  const id = new Map(), at = new Uint32Array(p.v); for (let i = 0; i < p.v; i++) {const k = (old[i*8]*65536 + old[i*8+1])*65536 + old[i*8+2]; if (!id.has(k)) id.set(k, id.size); at[i] = id.get(k);}
  const nor = X => {const N = new Float64Array(id.size*3); for (let t = 0; t < p.tri.length; t += 3) {const [i, j, k] = [p.tri[t]*3, p.tri[t+1]*3, p.tri[t+2]*3], e = [0, 1, 2].map(c => X[j+c] - X[i+c]), g = [0, 1, 2].map(c => X[k+c] - X[i+c]), f = [e[1]*g[2] - e[2]*g[1], e[2]*g[0] - e[0]*g[2], e[0]*g[1] - e[1]*g[0]]; for (let s = 0; s < 3; s++) for (let c = 0; c < 3; c++) N[at[p.tri[t+s]]*3 + c] += f[c];} for (let i = 0; i < id.size; i++) {const l = Math.hypot(N[i*3], N[i*3+1], N[i*3+2]) || 1; for (let c = 0; c < 3; c++) N[i*3+c] /= l;} return N;}, n0 = nor(a), n1 = nor(b);
  for (let i = 0; i < p.v; i++) {const d = [0, 1, 2].map(c => n1[at[i]*3+c] - n0[at[i]*3+c]); if (Math.max(...d.map(Math.abs)) < .01) continue; const g = d.map((v, c) => (raw[i*16+8+c] << 24 >> 24)/127 + v), l = Math.hypot(...g) || 1; g.forEach((v, c) => {raw[i*16+8+c] = Math.round(v/l*127) & 255;});}
  fs.writeFileSync(path.join(OUT, q.id + '.json'), JSON.stringify({id:q.id, V:[...b], raw:[...raw], W:[...p.w], F:[...p.tri], F1:[...p.tri1], jarj:1, virhe:[0, 0], t:AREA[q.id] ? {r:AREA[q.id]} : {}, c:touch(q.id)})); n++;
}
console.log(n, 'osaa siirtyi');
