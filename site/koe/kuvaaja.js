// Small line chart: dots are measured values, the line only joins them. One y axis, a crosshair readout and a table for screen readers.
const NS = 'http://www.w3.org/2000/svg', C = ['#3b8fd9', '#d9822b'];
export function plot({title, series, x, y, max, now}) { // series [{n, p:[[x,y]..]}], x/y: value -> text
  const W = 280, H = 132, L = Math.max(24, ...[0, max ?? niceTop(Math.max(...series.flatMap(o => o.p.map(p => p[1]))))].map(v => String(y(v)).length*6.6 + 9)), B = 20, T0 = 8, R = 8, box = document.createElement('figure'), s = document.createElementNS(NS, 'svg'), all = series.flatMap(o => o.p), x0 = Math.min(...all.map(p => p[0])), x1 = Math.max(...all.map(p => p[0])), y1 = max ?? niceTop(Math.max(...all.map(p => p[1])));
  const X = v => L + (v-x0)/(x1-x0 || 1)*(W-L-R), Y = v => H-B - v/y1*(H-B-T0), add = (t, a, txt) => {const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); if (txt !== undefined) e.textContent = txt; s.append(e); return e;};
  s.setAttribute('viewBox', `0 0 ${W} ${H}`); s.setAttribute('role', 'img'); s.setAttribute('aria-label', title); box.className = 'plot';
  for (const v of [0, y1/2, y1]) {add('line', {x1:L, x2:W-R, y1:Y(v), y2:Y(v), class:'grid'}); add('text', {x:L-6, y:Y(v)+4, 'text-anchor':'end'}, y(v));}
  for (const [v, a] of [[x0, 'start'], [x1, 'end']]) add('text', {x:X(v), y:H-4, 'text-anchor':a}, x(v));
  series.forEach((o, i) => {add('polyline', {points:o.p.map(p => X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1)).join(' '), fill:'none', stroke:C[i], 'stroke-width':2, 'stroke-linejoin':'round'}); for (const p of o.p) add('circle', {cx:X(p[0]), cy:Y(p[1]), r:4, fill:C[i], stroke:'#0b2b2d', 'stroke-width':2});});
  const line = add('line', {y1:T0, y2:H-B, class:'now', x1:-9, x2:-9}), cap = document.createElement('figcaption'), rest = () => {cap.textContent = series.length > 1 ? '' : 'Pisteet on mitattu, viiva yhdistää ne.'; if (series.length > 1) series.forEach((o, i) => {const k = document.createElement('span'); k.className = 'key'; k.style.setProperty('--c', C[i]); k.textContent = o.n; cap.append(k);});};
  const at = v => {const q = X(Math.max(x0, Math.min(x1, v))); line.setAttribute('x1', q); line.setAttribute('x2', q);}; if (now !== undefined) at(now); rest();
  s.addEventListener('pointermove', e => {const r = s.getBoundingClientRect(), v = (e.clientX - r.left)/r.width*W; cap.textContent = series.map(o => {const p = o.p.reduce((a, b) => Math.abs(X(b[0]) - v) < Math.abs(X(a[0]) - v) ? b : a); return `${series.length > 1 ? o.n + ': ' : ''}${x(p[0])}, ${y(p[1])}`;}).join(' · ');}); s.addEventListener('pointerleave', rest);
  const t = document.createElement('table'); t.className = 'sr'; for (const o of series) for (const p of o.p) {const r = t.insertRow(); r.insertCell().textContent = o.n || title; r.insertCell().textContent = x(p[0]); r.insertCell().textContent = y(p[1]);}
  box.append(s, cap, t); box.at = at; return box;
}
const niceTop = v => {const e = 10**Math.floor(Math.log10(v || 1)); return [1, 2, 2.5, 5, 10].map(k => k*e).find(k => k >= v*1.02) || v;};
