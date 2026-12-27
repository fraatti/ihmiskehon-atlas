// The shapes of the body are kept as JSON (data/*.muoto.json), so that everyone with the link gets them: {"selite", "koodaus":"gzip+base64", "tavut", "data"}.
// This opens such a file as a stream of its original bytes, so that parts can be shown while the rest is still arriving.
const T = new Int16Array(256).fill(-1); [...'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'].forEach((c, i) => {T[c.charCodeAt(0)] = i;});
const KEY = [...'"data":"'].map(c => c.charCodeAt(0));
function base64() { // the text of the file -> the bytes it stands for
  let at = 0, acc = 0, n = 0, end = false;
  return new TransformStream({transform(b, out) {
    let i = 0; while (at < KEY.length && i < b.length) {const c = b[i++]; at = c === KEY[at] ? at + 1 : c === KEY[0] ? 1 : 0;}
    if (at < KEY.length || end) return; const o = new Uint8Array(((b.length - i)*3 >> 2) + 3); let k = 0;
    for (; i < b.length; i++) {const v = T[b[i]]; if (v < 0) {end = true; break;} acc = acc << 6 | v; n += 6; if (n >= 8) {n -= 8; o[k++] = acc >> n; acc &= (1 << n) - 1;}} // "=" or the closing quote
    if (k) out.enqueue(o.subarray(0, k));
  }});
}
const STORE = 'atlas-muodot';
export async function keep(urls) { // when the body is ready and nothing else is going on: the files are kept for the next visit, and the ones out of date are thrown away
  if (!globalThis.caches || !globalThis.LEIMAT || navigator.connection?.saveData) return; const c = await caches.open(STORE), want = urls.map(u => u.replace(/\.bin$/, '.muoto.json')).map(f => [f, LEIMAT[f.split('/').pop()]]).filter(a => a[1]).map(a => new URL(a[0] + '?v=' + a[1], document.baseURI).href);
  for (const k of await c.keys()) if (!want.includes(k.url)) await c.delete(k);
  for (const u of want) if (!await c.match(u)) {const r = await fetch(u, {cache:'force-cache'}); if (r.ok) await c.put(u, r);}
  localStorage.setItem('atlas-tallessa', LEIMAT['alku.muoto.json']); // index.html: the first shapes need no early fetch any more
}
export async function shape(url) {
  const f = url.replace(/\.bin$/, '.muoto.json'), v = globalThis.LEIMAT?.[f.split('/').pop()], u = v ? f + '?v=' + v : f; // the mark changes only when the file does, so that a file already here is not fetched again
  let r = v && globalThis.caches ? await caches.match(u, {cacheName:STORE}).catch(() => null) : null; r ||= await fetch(u).catch(e => {if (v) return fetch(f); throw e;}); if (!r.ok && v) r = await fetch(f); if (!r.ok) throw Error(url + ' ' + r.status);
  const s = r.body || new Response(await r.arrayBuffer()).body; return s.pipeThrough(base64()).pipeThrough(new DecompressionStream('gzip'));
}
export const whole = async url => new Response(await shape(url)).arrayBuffer();
