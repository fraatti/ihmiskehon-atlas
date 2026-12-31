// Parts whose triangles are new (leikkaa_reuna.py, uusi_pinta.py), as part files for sukuelimet/asenna.mjs, on top of those of kirjoita.mjs: node korvaa.mjs <site> <work folder> <folder of id.json>
// A new point takes the bones and the marks of the nearest old point and a normal of its own; the contacts stay.
import fs from 'node:fs'; import path from 'node:path';
const [,, SITE, W, IN] = process.argv; process.argv.push('--sivusto', SITE); const {parts} = await import('../../../testit/apu.mjs');
const {P} = await parts(), m = JSON.parse(fs.readFileSync(path.join(SITE, 'data/osat.json')));
const goal = new URL(`tavoite-${process.env.ALUE}.json`, import.meta.url), AREA = fs.existsSync(goal) ? JSON.parse(fs.readFileSync(goal)).aluetieto || {} : {};
/* the bones of a point are an even mix of those of the old points round it, so that the new surface bends without steps */
const blend = (p, x, w, at) => {const near = []; for (let k = 0; k < p.v; k++) {const d = (p.x[k*3] - x[0])**2 + (p.x[k*3+1] - x[1])**2 + (p.x[k*3+2] - x[2])**2; if (near.length < 12 || d < near[11][0]) {near.push([d, k]); near.sort((a, b) => a[0] - b[0]); near.length = Math.min(near.length, 12);}}
  const s = Math.max(near[3][0], 9), sum = new Map(); for (const [d, k] of near) {const g = Math.exp(-d/s); for (let j = 0; j < 4; j++) if (p.w[k*8+4+j]) sum.set(p.w[k*8+j], (sum.get(p.w[k*8+j]) || 0) + g*p.w[k*8+4+j]);}
  const top = [...sum].sort((a, b) => b[1] - a[1]).slice(0, 4), t = top.reduce((a, q) => a + q[1], 0); let left = 255; top.forEach(([b, v], j) => {w[at+j] = b; w[at+4+j] = Math.round(v/t*255); left -= w[at+4+j];}); w[at+4] += left;};
for (const f of fs.readdirSync(IN).filter(f => f.endsWith('.json'))) {
  const id = path.basename(f, '.json'), z = JSON.parse(fs.readFileSync(path.join(IN, f))), p = P.find(p => p.id === id), n = z.P.length/3, V = z.P, F = z.F, N = new Float64Array(n*3), old = new Uint8Array(p.u.buffer.slice(p.u.byteOffset, p.u.byteOffset + p.v*16)), raw = new Uint8Array(n*16), w = new Uint8Array(n*8), u = new Uint16Array(raw.buffer);
  for (let t = 0; t < F.length; t += 3) {const [i, j, k] = [F[t]*3, F[t+1]*3, F[t+2]*3], e = [0, 1, 2].map(c => V[j+c] - V[i+c]), g = [0, 1, 2].map(c => V[k+c] - V[i+c]), q = [e[1]*g[2] - e[2]*g[1], e[2]*g[0] - e[0]*g[2], e[0]*g[1] - e[1]*g[0]]; for (const s of [i, j, k]) for (let c = 0; c < 3; c++) N[s+c] += q[c];}
  for (let i = 0; i < n; i++) {const o = z.near[i]; raw.set(old.subarray(o*16, o*16 + 16), i*16); blend(p, V.slice(i*3, i*3 + 3), w, i*8); const l = Math.hypot(N[i*3], N[i*3+1], N[i*3+2]) || 1; for (let c = 0; c < 3; c++) {u[i*8+c] = Math.max(0, Math.min(65535, Math.round((V[i*3+c] - m.lo[c])/m.sc*65535))); raw[i*16+8+c] = Math.round(N[i*3+c]/l*127) & 255;}}
  const q = m.parts.find(q => q.id === id); console.log(q.n, q.e, 'kolmioita', q.f/3, '->', F.length/3, 'kevyt', q.f1/3);
  fs.writeFileSync(path.join(W, 'osat', id + '.json'), JSON.stringify({id, V, raw:[...raw], W:[...w], F, virhe:[0, z.virhe ?? .9], t:AREA[id] ? {r:AREA[id]} : {}, c:q.c.map(([k, ...c]) => [m.parts[k].id, ...c])}));
}
