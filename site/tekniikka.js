// Common technique faults: how far each joint leaves the correct movement, frame by frame. A faulty movement is an ordinary clip made of the correct one and the differences in data/virheet.json (tenths of a degree, root in the clip's own units).
export function faulty(c, v) {
  const k = [...new Set([...c.k, ...v.k])], n = c.k.length, m = v.k.length, q = [], r = c.r.map((x, i) => x + v.r[i]), a = k.map(x => c.k.indexOf(x)), b = k.map(x => v.k.indexOf(x));
  for (let f = 0; f < c.f; f++) k.forEach((x, i) => q.push((a[i] < 0 ? v.pohja?.[x] || 0 : c.q[f*n + a[i]]) + (b[i] < 0 ? 0 : v.q[f*m + b[i]])));
  return {...c, k, q, r, virhe:v};
}
