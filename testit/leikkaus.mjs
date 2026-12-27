// The data of the cut face (data/leikkaus.muoto.json, made by tee_data.sh) must belong to the shapes that are on the site now: the lids close every open shell,
// the hollows of the hollow organs are closed and have a volume, every part has a drawing round, and index.html marks the file.
// node testit/leikkaus.mjs [--sivusto kansio] [--taulu]
import {json, text, bytes, parts, has} from './apu.mjs';
const t0 = performance.now(), {P, bad} = await parts(), b = bytes('leikkaus'), hl = b.readUInt32LE(0), h = JSON.parse(b.subarray(4, 4 + hl)), at = 4 + hl, by = new Map(P.map(p => [p.id, p]));
const ix = new Uint32Array(b.buffer.slice(b.byteOffset + at, b.byteOffset + at + h.nk*4)), bits = b.subarray(at + h.nk*4, at + h.nk*4 + (h.nb || 0)), old = new Set(), say = p => `${p.id} ${p.n}${p.e ? ' ' + p.e : ''}`;
const weld = p => {if (p.wd) return p.wd; const m = new Map(), w = p.wd = new Uint32Array(p.v); for (let i = 0; i < p.v; i++) {const k = (p.u[i*8]*65536 + p.u[i*8+1])*65536 + p.u[i*8+2]; let j = m.get(k); if (j === undefined) m.set(k, j = m.size); w[i] = j;} return w;};
function open(p, lists) { // edges that are not used equally often in both directions
  const w = weld(p), n = p.v, E = []; for (const L of lists) for (let i = 0; i < L.length; i += 3) {const a = w[L[i]], c = w[L[i+1]], d = w[L[i+2]]; if (a === c || c === d || a === d) continue; for (const [x, y] of [[a, c], [c, d], [d, a]]) E.push(x < y ? (x*n + y)*2 : (y*n + x)*2 + 1);}
  const s = Float64Array.from(E).sort(); let o = 0; for (let i = 0; i < s.length;) {const k = Math.floor(s[i]/2); let c = 0; while (i < s.length && Math.floor(s[i]/2) === k) c += s[i++]%2 ? -1 : 1; o += Math.abs(c);} return o;
}
const vol = (p, lists) => {const x = p.x; let v = 0; for (const L of lists) for (let i = 0; i < L.length; i += 3) {const [a, c, d] = [L[i]*3, L[i+1]*3, L[i+2]*3]; v += x[a]*(x[c+1]*x[d+2] - x[c+2]*x[d+1]) + x[a+1]*(x[c+2]*x[d] - x[c]*x[d+2]) + x[a+2]*(x[c]*x[d+1] - x[c+1]*x[d]);} return -v/6000;};
const fits = (id, v, f) => {const p = by.get(id); if (p && p.x && p.v === v && p.f === f) return p; old.add(p ? say(p) : id + ' (osaa ei ole)');}, lid = new Map(h.kannet.map(k => [k[0], k]));
for (const [id, v, f] of h.kannet) fits(id, v, f);
for (const p of P) {if (!p.x) continue; if (h.kerros[p.id] === undefined) old.add(say(p) + ' (kierros puuttuu)'); const k = lid.get(p.id), use = k && k[1] === p.v && k[2] === p.f; for (const [L, s, n] of [[p.tri, 3, 4], [p.tri1, 5, 6]]) if (open(p, use ? [L, ix.subarray(k[s], k[s] + k[n])] : [L])) old.add(say(p));}
const table = []; for (const [id, v, f, a, n, c, m, s] of h.ontelot || []) {
  const p = fits(id, v, f); if (!p) continue; const inn = i => bits[s + (i >> 3)] >> (i & 7) & 1, pick = L => {const o = []; for (let i = 0; i < L.length; i += 3) if (inn(L[i]) && inn(L[i+1]) && inn(L[i+2])) o.push(L[i], L[i+1], L[i+2]); return o;};
  const A = [pick(p.tri), ix.subarray(a, a + n)], B = [pick(p.tri1), ix.subarray(c, c + m)], ml = vol(p, A); table.push([p.n, +ml.toFixed(1), +vol(p, B).toFixed(1)]); if (open(p, A) || open(p, B) || !(ml > .05)) old.add(say(p) + ' (ontelo)');
}
for (const [id, min] of [['FMA7148', 100], ['FMA7206', 20], ['FMA7207', 80], ['FMA7208', 80], ['FMA14543', 80], ['FMA14544', 10], ['FMA15900', 30], ['FMA7394', 5], ['FMA7409', 10]]) {const p = by.get(id), r = p && table[(h.ontelot || []).filter(o => by.has(o[0])).findIndex(o => o[0] === id)]; if (p && !(r?.[1] >= min)) bad.push(`${say(p)}: ontelo puuttuu leikkauspinnasta (${r?.[1] ?? 0} ml, vähintään ${min})`);}
if (old.size) bad.push(`leikkauksen aineisto on vanhentunut, aja tee_data.sh. Osia ${old.size}: ${[...old].slice(0, 12).join(', ')}`);
if (!/"leikkaus\.muoto\.json"/.test(text('index.html').match(/var LEIMAT = \{.*?\}/)?.[0] || '')) bad.push('index.html: leima puuttuu tiedostolta leikkaus.muoto.json (leima.py)');
if (has('--taulu')) for (const r of table) console.log(`${r[0]}: ontelo ${r[1]} ml, karkea malli ${r[2]} ml`);
if (bad.length) {console.log('VIAT:\n  ' + bad.join('\n  ')); process.exit(1);} console.log(`Kunnossa: ${lid.size} kannellista osaa, ${table.length} onttoa elintä, ${((performance.now() - t0)/1000).toFixed(1)} s`);
