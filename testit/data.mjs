// Quick checks before the site goes out: scripts parse, data opens, parts point to real places.
import fs from 'node:fs'; import path from 'node:path'; import {execFileSync} from 'node:child_process';
const S = path.join(import.meta.dirname, '..', 'site'), D = path.join(S, 'data'), bad = [], ok = (c, m) => {if (!c) bad.push(m);};
for (const f of fs.readdirSync(S).filter(f => f.endsWith('.js'))) try {execFileSync(process.execPath, ['--input-type=module', '--check'], {input:fs.readFileSync(path.join(S, f)), stdio:['pipe', 'pipe', 'pipe']});} catch (e) {bad.push(`${f}: ${String(e.stderr).split('\n').slice(0, 5).join(' ')}`);}
const J = {}; for (const f of fs.readdirSync(D).filter(f => f.endsWith('.json'))) try {J[f] = JSON.parse(fs.readFileSync(path.join(D, f)));} catch (e) {bad.push(`${f}: ${e.message}`);}
const m = J['osat.json'], ids = new Set(m?.parts.map(p => p.id)); ok(m?.parts.length >= 1346, 'osat.json: osia puuttuu'); ok(ids.size === m?.parts.length, 'osat.json: sama tunnus kahdesti');
for (const p of m?.parts || []) {ok(p.n && p.l !== undefined, `${p.id}: nimi puuttuu`); ok(p.b?.every(n => n >= 0) && p.o >= 0 && m.chunks[p.g], `${p.id}: paikka aineistossa puuttuu`); ok(!p.c || p.c.every(c => (Array.isArray(c) ? c[0] : c) < m.parts.length), `${p.id}: kosketus osaan, jota ei ole`);}
for (const [f, k] of [['liikkeet.json', 'klipit'], ['sairaudet.json', 'sairaudet'], ['vammat.json', 'vammat']]) {const L = J[f]?.[k] || []; ok(L.length > 20, `${f}: tyhjä`); ok(new Set(L.map(x => x.id)).size === L.length, `${f}: sama tunnus kahdesti`);}
// bone weights: every point must hang on real bones with a sum of 255, or the part bursts into shards when the body moves
{const {gunzipSync} = await import('node:zlib'), {MeshoptDecoder:M} = await import('../site/meshopt-varalla.js'); await M.ready;
  const B = m.chunks.map(c => gunzipSync(Buffer.from(JSON.parse(fs.readFileSync(path.join(S, c.f.replace(/\.bin$/, '.muoto.json')), 'utf8')).data, 'base64')));
  m.chunks.forEach((c, i) => ok(B[i].length === c.n, `${c.f}: koko ei täsmää luetteloon`));
  for (const p of m.parts) try {const w = new Uint8Array(p.v*8); M.decodeVertexBuffer(w, p.v, 8, B[p.g].subarray(p.o + p.b[0], p.o + p.b[0] + p.b[1])); let e = 0; for (let i = 0; i < w.length; i += 8) {if (w[i + 4] + w[i + 5] + w[i + 6] + w[i + 7] !== 255) e++; for (let k = 0; k < 4; k++) if (w[i + 4 + k] && w[i + k] > 74) e++;} ok(!e, `${p.id} ${p.n}: rikkinäisiä luusidontoja ${e}`);} catch (e) {ok(false, `${p.id}: ${e.message}`);}}
const html = fs.readFileSync(path.join(S, 'index.html'), 'utf8'); for (const [, h] of html.matchAll(/(?:src|href)="([\w./-]+\.(?:js|css))"/g)) if (!h.startsWith('http')) ok(fs.existsSync(path.join(S, h)), `index.html: ${h} puuttuu`);
if (bad.length) {console.error(bad.slice(0, 40).join('\n')); process.exit(1);} console.log(`Kunnossa: ${ids.size} osaa, ${Object.keys(J).length} datatiedostoa`);
