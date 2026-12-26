// The female body: an atlas of its own (data/nainen.json + nainen.bin), built only from imaging of women. It takes the place of the male body in the same viewer,
// so search, exploded view, cuts, labels and links work alike. Only the chosen body is ever downloaded. The link tells which one: #nainen, #nainen-lantio, #nainen-osa-N-...
const KEY = 'atlas-keho', tok = {get() {try {const v = sessionStorage.getItem(KEY); sessionStorage.removeItem(KEY); return v;} catch {return null;}}, set(v) {try {sessionStorage.setItem(KEY, v);} catch {}}};
const PRE = /^#?nainen(?:-|$)/, want = tok.get();
export const on = PRE.test(location.hash) || !location.hash && want === 'nainen';
export const plain = h => h.replace(PRE, ''); // the link without the body
export const other = h => PRE.test(h) !== on;
export const full = h => on ? h ? 'nainen-' + h : 'nainen' : h;
export function change(body, h = '') { // the other body: load the page anew, so that only one body is in memory
  const f = body === 'nainen'; tok.set(body); try {history.replaceState(null, '', '#' + (f ? h ? 'nainen-' + h : 'nainen' : h));} catch {location.hash = f ? 'nainen' : h;}
  location.reload();
}
const pelvic = p => p.r === 'lantio' && !/(ascending|transverse|descending) colon/.test(p.en) && p.s !== 'skin' && p.s !== 'muscle';
export const VIEWS = {
  lantionelimet:['Lantion elimet', p => /uter(us|ine)|ovar|vagina|fallopian|cervix|vulva|clitor|labi(a|um) (maj|min)|urinary bladder|urethra|rectum/i.test(p.en) && p.s !== 'artery' && p.s !== 'vein'],
  rinnat:['Rinnat', p => /mammary|breast|nipple|areola|lactifer/i.test(p.en)],
};
export function views(V) { // the ready-made views, in the order of the male body, with the female ones after the whole body
  const o = {koko:V.koko, ...VIEWS, ...V, lantio:['Lantio', pelvic]}; for (const k in V) delete V[k]; Object.assign(V, o);
}
// colours and surfaces of parts that the male body does not have, matched on the English name before the common tables
export const OWN = [[/^(left|right) (ventricle|atrium)|interventricular|papillary/,'#8c362c','#642019'],[/renal cortex/,'#84453a','#643027'],[/renal pyramid/,'#6e2f2c','#4f1f20'],[/renal pelvis|ureter/,'#d9b79a','#bf9575'],[/uterus|cervix/,'#c4776e','#a45a55'],[/vagina/,'#cf8d88','#b0706d'],[/urethra/,'#d8a58c','#be8069'],
  [/ovar/,'#e6cdb4','#cfae90'],[/uterine tube|fallopian/,'#d08a80','#b36c65'],[/glandular|mammary|breast/,'#dcb48c','#c09367'],[/subcutaneous|fat/,'#e3c07c','#cda45c']];
export const SURF = [[/renal|uterus|cervix/,1,.16,.4],[/vagina|urethra|ureter/,4,.35,.7],[/ovar/,0,.4,.6],[/glandular|mammary|breast/,3,.4,.8]];
const two = []; // parts that come in two shapes: corrected and as scanned
export function keep(p, D, buf) {const at = i => p.b.slice(0, i).reduce((a, b) => a + b, p.o), get = i => {const r = new Uint8Array(p.v*16); D.decodeVertexBuffer(r, p.v, 16, buf.subarray(at(i), at(i) + p.b[i])); return r;}; two.push({p, now:get(0), raw:get(4)});}
export function start({P, VIEWS:V, SYS, core, apply, button, html}) { // called when all parts are in
  const $ = i => document.getElementById(i);
  if (two.length) { // she was scanned lying on her back: both shapes can be seen
    const g = html('div'), t = html('p'); g.id = 'asento'; g.className = 'chips'; g.setAttribute('role', 'group'); g.setAttribute('aria-label', 'Kehon muoto'); t.className = 'k'; t.textContent = 'Selkä painui kuvattaessa litteäksi. Oikaistu muoto on arvio.';
    for (const [k, n] of [['raw', 'Kuvattu makuulla'], ['now', 'Oikaistu']]) {const b = button(n, () => {for (const o of two) core.send(core.b.v, o.p.v0*16, o[k]); for (const x of g.children) x.setAttribute('aria-pressed', x === b); apply();}); b.setAttribute('aria-pressed', k === 'now'); g.append(b);}
    const at = $('t-rakenne').querySelector('#sys'); at.before(g, t);
  }
  for (const p of P) if (p.mo === 'mitoista') p.lab += ' (mallinnettu)'; // made from published measures: told next to the name everywhere
  for (const y of SYS) if (!P.some(p => y.s.includes(p.s))) y.b[0].closest('.sy').hidden = true; // systems that have no female data yet
  for (const b of [...$('views').children]) {const f = V[b.dataset.k]?.[1]; if (f && P.filter(f).length < 2) {b.remove(); delete V[b.dataset.k];}}
}
// conditions that have a female version: the English names in the data are matched with her own parts, and what she lacks is said in words
const LACK = [[/ovar/, 'munasarjat'], [/uterine tube/, 'munanjohtimet'], [/labi|vulva/, 'ulkosynnyttimet'], [/mammary/, 'rintarauhanen'], [/nipple/, 'nänni'], [/lymph/, 'imusolmukkeet'], [/thymus/, 'kateenkorva'], [/spleen/, 'perna'], [/liver/, 'maksa'], [/perineum/, 'väliliha']];
export function conditions(d, P) {
  const en = p => p.en.replace(/^(.*) \((left|right)\)$/, '$2 $1').replace(/mammary gland( tissue)?$/, 'mammary lobes').replace(' and mesosalpinx', ''), find = t => {const own = P.filter(p => en(p) === t); return own.length ? own : near(t);}; // her own names: 'ovary (left)' is 'left ovary'
  const near = t => /^uterus$/.test(t) ? P.filter(p => /^(body of uterus|cervix)/.test(p.en)) : P.filter(p => (/cervix/.test(t) ? /^cervix/ : /body|fundus/.test(t) ? /^body of uterus/ : /urethra/.test(t) ? /urethra/ : /rectum|anus/.test(t) ? /^rectum/ : /skin|mons/.test(t) ? /^skin$/ : new RegExp('^' + t.replace(/^(left|right) /, '((left|right) )?') + '$')).test(en(p)));
  const all = L => [...new Set((L || []).flatMap(find))], at = (p, k, r) => ({osa:p.id, p:[p.mid.x, -p.mid.z, p.mid.y], r, c:k === 'kasvain' ? '#7a1f6b' : '#d8402f', k, b:k === 'kasvain' ? 5 : 0, n:k === 'kasvain' ? 'Kasvain' : ''}), half = p => Math.max(...p.rbox.getSize(p.mid.clone()).toArray())*50;
  const L = d.sairaudet.filter(c => c.nainen).map(c => {
    const o = c.nainen, want = o.organs || o.show, skin = find('skin'), hot = all(o.hot || o.organs).filter(p => p.s !== 'skin'); let solid = all(want).filter(p => p.s !== 'skin'), ghost = all(o.ghost).filter(p => p.s !== 'skin');
    const no = [...new Set(want.filter(t => !find(t).length).map(t => LACK.find(([r]) => r.test(t))?.[1]).filter(Boolean))]; if (!solid.length) solid = skin; if (solid.length && solid !== skin && o.organs && solid.some(p => /cervix|vagina|urethra|rectum/.test(p.en))) ghost = all(['urinary bladder', 'rectum', 'uterus', 'vagina']).filter(p => !solid.includes(p));
    const marks = (o.kasvain ? find(o.kasvain) : hot).map(p => at(p, o.kasvain ? 'kasvain' : 'tulehdus', o.kasvain ? Math.min(14, half(p)*.7) : Math.min(45, half(p)*.8)));
    const sav = {}; if (o.kasvain) {const T = find(o.kasvain); for (const p of T) sav[p.id] = {peitto:.4}; solid = solid.filter(p => !T.includes(p)); ghost = [...new Set([...ghost, ...T])];} // the organ turns see-through so the tumour in it shows
    return {...c, show:solid.map(p => p.id), ghost:ghost.map(p => p.id), hot:hot.map(p => p.id), marks, cam:solid === skin ? [.3, -1, .05] : /mammary/.test(o.kasvain) ? [.5, -1, .05] : [1, -.35, .15], fit:0, pose:null, fys:null, sav, nimet:null, kuva:null, huom:null, naisella:[o.t, no.length ? `Mallista puuttuu vielä: ${no.join(', ')}. Miehen osia ei käytetä niiden paikalla.` : '', o.kasvain && marks.length ? 'Kasvaimen paikka ja koko ovat esimerkkejä.' : ''].filter(Boolean).join(' ')};
  });
  return {...d, sairaudet:L, kansa:null};
}
const OPEN = ['rakenne', 'vaivat'], WHY = {liike:'Liikkeet ja lihasten kuormitus on laskettu miehen lihas- ja luumallilla.', keho:'Elintoimintojen animaatiot on rakennettu miehen malliin.', kipu:'Kipukartta on merkitty miehen malliin.', visa:'Visa käyttää miehen mallia.'};
export function tabs(F, {button, html, names, select}) { // the other tabs need parts that only the male body has
  const $ = i => document.getElementById(i);
  const ask = k => {
    select(null); const n = $('note'); n.hidden = false; n.replaceChildren(); const h = html('h2'), p = html('p'), a = html('div'), x = button('×', () => {n.hidden = true; mark(F.tab);}, 'x'); x.setAttribute('aria-label', 'Sulje');
    h.textContent = names[k]; p.textContent = WHY[k] + ' Niitä ei näytetä naisen mallissa, koska mittaukset puuttuvat.'; a.className = 'act'; a.append(button('Vaihda miehen malliin', () => change('mies', k), 'p'), button('Pysy naisen mallissa', () => {n.hidden = true; mark(F.tab);}, 'q')); n.append(x, h, p, a); mark(k);
  };
  const mark = k => [...$('modes').children].forEach(b => b.setAttribute('aria-pressed', b.dataset.k === k));
  for (const b of $('modes').children) {const k = b.dataset.k, f = b.onclick; b.onclick = OPEN.includes(k) ? () => {$('note').hidden = true; mark(k); f();} : () => ask(k);}
  F.finds = F.finds.filter(o => o.l === 'Sairaus'); F.tabs = ['vaivat']; $('t-vaivat').before(Object.assign(html('p'), {className:'k vain', textContent:'Nämä sairaudet voi näyttää naisen mallissa. Muut sairaudet ja vammat löytyvät miehen mallista.'})); return ask;
}
export function panel({button, html}) { // the switch on top of the layers panel
  const g = html('div'); g.id = 'keho'; g.setAttribute('role', 'group'); g.setAttribute('aria-label', 'Keho');
  for (const [k, n] of [['mies', 'Mies'], ['nainen', 'Nainen']]) {const me = (k === 'nainen') === on, b = button(n, () => me || change(k, same())); b.setAttribute('aria-pressed', me); g.append(b);}
  const q = matchMedia('(max-width:1000px)'), put = () => q.matches ? document.body.append(g) : document.getElementById('t-rakenne').prepend(g); put(); q.addEventListener('change', put); // on phones the layers panel is closed, so the switch floats
}
const COMMON = ['paa','kallo','aivot','selkaranka','rintakeha','sydan','vatsa','lantio','kasivarsi','kasi','polvi','jalkatera','luuranko','verenkierto','hermosto']; // views that both bodies have
const same = () => {const h = plain(location.hash).replace(/^#/, ''); return COMMON.includes(h) ? h : '';};
let man = null;
export function compared(p, e, html) { // a part's shape against published measurements; works for either body, wherever the part record has `vertailu`
  const L = [p.vertailu || []].flat(); if (!L.length && !p.mo) return;
  const d = html('details'), s = html('summary'), put = (t, c, to = d) => {const x = html('p'); x.textContent = t; if (c) x.className = c; to.append(x); return x;}, val = v => v == null ? '' : typeof v === 'number' ? v.toLocaleString('fi', {maximumFractionDigits:2}) : Array.isArray(v) ? v.map(val).join('–') : String(v);
  d.className = 'vert'; s.textContent = 'Vertailu mitattuun'; d.append(s); if (!L.length) put('Vertailuarvoa ei löytynyt.', 'k');
  for (const o of L) {
    put(o.suure || 'Mitta', 'su'); if (val(o.malli_arvo)) put('Mallissa: ' + val(o.malli_arvo)); const ref = val(o.viite_arvo), span = val(o.viite_vaihtelu);
    put(ref || span ? 'Mitattu: ' + [ref, span && (ref ? `(${/^[\d−-]/.test(span) ? 'vaihtelu ' : ''}${span})` : span)].filter(Boolean).join(' ') + (o.ryhma ? `, ${val(o.ryhma)}` : '') : 'Vertailuarvoa ei löytynyt.'); if (o.tulos) put(val(o.tulos));
    for (const q of [o.src || []].flat()) {const t = typeof q === 'string' ? q : q.t || q.u || '', u = (typeof q === 'string' ? q : q.u || '').match(/https?:\/\/[^\s,;)]+/)?.[0] || (/\b10\.\d{4,}\/[^\s,;)]+/.exec(t) ? 'https://doi.org/' + /\b10\.\d{4,}\/[^\s,;)]+/.exec(t)[0] : ''), x = put('Lähde: ', 'k'); if (/^https:/.test(u)) {const a = html('a'); a.href = u; a.target = '_blank'; a.rel = 'noopener'; a.textContent = t.replace(u, '').trim().replace(/[,:;(]+$/, '') || u.replace('https://', ''); x.append(a);} else x.append(t);}
  }
  e.append(d);
}
const MADE = {kuvista:'Rajattu hänen omista kuvistaan.', rajapinnoista:'Mallinnettu hänen viereisten osiensa pintojen mukaan.', peilattu_itsesta:'Peilattu hänen toiselta puoleltaan.', mitoista:'Mallinnettu julkaistuista mitoista, ei hänen kuvistaan.'};
export function source(p, e, html) {if (p.mi) {const x = html('p'); x.className = 'k'; x.textContent = p.mi; e.append(x); for (const q of p.lah || []) {const u = /https:\/\/[^\s,;)]+/.exec(q)?.[0], y = html('p'); y.className = 'k'; y.textContent = 'Lähde: '; if (u) {const a = html('a'); a.href = u; a.target = '_blank'; a.rel = 'noopener'; a.textContent = u.replace('https://', '').replace(/\/$/, ''); y.append(a, q.replace(u, ''));} else y.append(q); e.append(y);}} else if (MADE[p.mo]) {const x = html('p'); x.className = 'k'; x.textContent = MADE[p.mo]; e.append(x);} if (p.mo === 'mitoista') {const h = e.querySelector('h2'), x = html('small'); x.className = 'tehty'; x.textContent = 'mallinnettu'; h.append(' ', x);} const t = man?.src?.[p.src]; if (!t) return; const x = html('p'); x.className = 'k'; x.textContent = 'Lähde: ' + t; e.append(x);}
export function about(m, html) { // the honest part: whose anatomy this is and what is missing
  man = m; const $ = i => document.getElementById(i), box = [...$('t-rakenne').querySelectorAll('details')].at(-1), s = box.querySelector('summary'); s.textContent = 'Mistä naisen malli on tehty'; box.replaceChildren(s); $('q').placeholder = 'Etsi osa'; $('q').setAttribute('aria-label', 'Etsi kehon osa');
  const p = t => {const e = html('p'); e.textContent = t; box.append(e); return e;}, h = t => {const e = html('h3'); e.textContent = t; box.append(e);}, list = L => {const u = html('ul'); u.className = 'lic'; for (const t of L) {const l = html('li'), [, a, url] = t.match(/^(.*?)\s*(https:\S+)?$/s); l.textContent = a; if (url) {const k = html('a'); k.href = url; k.textContent = url.replace('https://', ''); l.append(' ', k);} u.append(l);} box.append(u);};
  p(m.alku || 'Kaikki osat perustuvat naisten kuvantamis- ja leikeaineistoihin. Mitään ei ole venytetty miehen osista eikä veistetty mielikuvan mukaan.'); if (m.tarkkuus) p(m.tarkkuus); {const k = m.parts.filter(p => p.mo === 'mitoista').length; if (k) p(`Osista ${k} on mallinnettu julkaistuista mitoista, koska niitä ei saanut hänen kuvistaan. Niiden nimen perässä lukee ”mallinnettu”.`);} if (m.parts.some(p => p.alt)) p('Makuulla painunut selkäpuoli on oikaistu arvioimalla. Kuvattu muoto näkyy valinnalla ”Kuvattu makuulla”.'); p('Malli on opetuskäyttöön, ei diagnoosiin tai hoidon suunnitteluun.');
  if (m.puuttuu?.length) {h('Naiskehosta puuttuu vielä'); list(m.puuttuu.map(t => t[0].toUpperCase() + t.slice(1))); p('Näitä ei erottunut hänen kuvistaan luotettavasti, eikä oikeasta naisesta tehtyä avointa mallia löytynyt. Miehen osia ei käytetty paikkana.');}
  if (m.src?.length) {h('Osien alkuperä'); list([...new Set(m.src.filter(Boolean))]);}
  if (m.lic?.length) {h('Aineistot ja lisenssit'); list(m.lic);}
  p('Tämä muokattu malli jaetaan lisenssillä CC BY-SA 4.0.');
  const n = html('p'); n.className = 'puute'; n.textContent = [m.lyhyt, m.paa?.length ? 'Naiskehosta puuttuu vielä muun muassa ' + (m.paa.length > 1 ? m.paa.slice(0, -1).join(', ') + ' ja ' : '') + m.paa.at(-1) + '.' : ''].filter(Boolean).join(' '); if (n.textContent) {const b = html('button'); b.type = 'button'; b.textContent = 'Lue lisää'; b.onclick = () => {box.open = true; box.scrollIntoView({block:'start'});}; n.append(' ', b); $('t-rakenne').querySelector('#sys').before(n);}
}
