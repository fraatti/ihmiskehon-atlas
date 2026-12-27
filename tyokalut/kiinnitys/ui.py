p='/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/uusi/kiinnitys.js'; s=open(p).read()
def r(a,b):
    global s
    if b in s: return
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
r("L.push({bone:a[0], k:a[1], m:a[2], P, I});","L.push({bone:a[0], k:a[1], m:a[2], q:a[5] || 0, P, I}); /* q: 0 Z-Anatomy, 1 another dataset, 2 modelled */")
r("#include <common>\\nvarying vec3 vKi;')","#include <common>\\nvarying vec3 vKi; attribute float mal; varying float vMal;')")
r("vKi = (modelMatrix*vec4(transformed, 1.)).xyz;","vKi = (modelMatrix*vec4(transformed, 1.)).xyz; vMal = mal;")
r("varying vec3 vKi; uniform vec4 uPl;')","varying vec3 vKi; varying float vMal; uniform vec4 uPl;')")
r("if (dot(vKi, uPl.xyz) > uPl.w) discard;');","if (dot(vKi, uPl.xyz) > uPl.w) discard;').replace('#include <color_fragment>', '#include <color_fragment>\\nif (vMal > .5) {float h = dot(vKi, vec3(22., 26., 19.)), f = fwidth(h), g = abs(fract(h) - .5); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.9, .84, .74), .62*mix(smoothstep(.25 - f, .25 + f, g), .5, clamp(f*1.6 - .4, 0., 1.)));}'); // modelled areas are striped")
r("C = new Float32Array(n), I = []","C = new Float32Array(n), Q = new Float32Array(n/3), I = []")
r("P.set(a.P, o);","P.set(a.P, o); if (a.q === 2) Q.fill(1, o/3, (o + a.P.length)/3);")
r("g.setAttribute('color', new T.BufferAttribute(C, 3));","g.setAttribute('color', new T.BufferAttribute(C, 3)); g.setAttribute('mal', new T.BufferAttribute(Q, 1));")
r("if (p.s === 'bone') {const L = Z.filter","if (p.s !== 'muscle') {const L = Z.filter")
r("/muscle|bone|nerve|artery/.test(p.s)","/muscle|bone|cart|nerve|artery/.test(p.s)")
r("} else if (p.s === 'bone') {\n","} else if (p.s === 'bone' || p.s === 'cart') {\n      if (p.s === 'cart' && !N.b[p.id]) {d.remove(); return;}\n")
r("on?.kind === 'alue' && on.p.s === 'bone'","on?.kind === 'alue' && on.p.s !== 'muscle'")
i=s.index("{d.append(legend()); const miss"); j=s.index("Ihmisillä on eroja.'));}",i)+len("Ihmisillä on eroja.'));}")
s=s[:i]+"{d.append(legend(on.L)); [...N.e[p.id]].forEach((c, i) => {const w = ['Lähtökohta', 'Kiinnityskohta'][i]; if (c === 'e') d.append(el('p', 'k', `${w} ei ole suoraan luussa: ${low(N.t[p.n][i ? 'k' : 'a'])}.`)); if (c === '-') d.append(el('p', 'k', `${w} puuttuu, koska mallin lihas ei ulotu oikeaan luuhun asti.`));}); notes(on.L, d);}\n      if (!a && N.e[p.id] === 'ee') d.append(el('p', 'k', 'Tämä lihas ei kiinnity suoraan luuhun, joten luissa ei ole kiinnitysalueita.'));"+s[j:]
r("d.append(legend(), el('p', 'k', 'Napauta aluetta, niin lihas avautuu.'));","d.append(legend(on.L), el('p', 'k', 'Napauta aluetta, niin lihas avautuu.')); notes(on.L, d);")
i=s.index("  function legend() {"); j=s.index("\n",i)
s=s[:i]+"""  function legend(L) {const l = el('p', 'selite'); for (const [c, t, ok] of [['al', 'lähtökohta', L.some(a => a.k === 'a')], ['kn', 'kiinnityskohta', L.some(a => a.k !== 'a')], ['ma', 'mallinnettu', L.some(a => a.q === 2)]]) if (ok) {const s = el('span'); s.append(el('i', c), t); l.append(s);} return l;}
  function notes(L, d) {if (L.some(a => a.q === 2)) d.append(el('p', 'k', 'Viivoitettu alue on mallinnettu. Se on kohta, jossa tämän mallin lihas koskettaa luuta.')); if (L.some(a => a.q !== 2)) d.append(el('p', 'k', `${L.some(a => a.q === 2) ? 'Yhtenäinen alue' : 'Alue'} tulee anatomian aineistosta ja on sovitettu tämän kehon luuhun.`)); d.append(el('p', 'k', 'Ihmisillä on eroja.'));}"""+s[j:]
open(p,'w').write(s)
p=p.replace('.js','.css'); c=open(p).read(); i=c.index('#info .selite{'); j=c.index('\n',i)
c=c[:i]+"#info .selite{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:15px}#info .selite span{display:inline-flex;align-items:center;gap:6px}#info .selite i{width:14px;height:14px;border-radius:4px}#info .selite .al{background:#e0483a}#info .selite .kn{background:#3f86e8}#info .selite .ma{background:repeating-linear-gradient(135deg,#8d8a86 0 3px,#e6d9c2 3px 6px)}"+c[j:]
open(p,'w').write(c)
