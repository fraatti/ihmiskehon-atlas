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
export async function shape(url) {
  const r = await fetch(url.replace(/\.bin$/, '.muoto.json')); if (!r.ok) throw Error(url + ' ' + r.status);
  const s = r.body || new Response(await r.arrayBuffer()).body; return s.pipeThrough(base64()).pipeThrough(new DecompressionStream('gzip'));
}
export const whole = async url => new Response(await shape(url)).arrayBuffer();
