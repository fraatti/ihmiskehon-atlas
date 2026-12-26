// Everything that moves or explains: poses, measured movements, body functions, conditions, the pain map and the quiz.
import {Body, DOF, MID, MAP, M} from './liike.js';
import {MARKS} from './ydin.js';
import {plot} from './kuvaaja.js';

const D = Math.PI/180, NF = [], fi = (v, d = 0) => (NF[d] ||= new Intl.NumberFormat('fi', {maximumFractionDigits:d, minimumFractionDigits:0})).format(v), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), smooth = (a, b, x) => {const t = clamp((x-a)/(b-a), 0, 1); return t*t*(3-2*t);};
const zup = v => [v[0], v[2], -v[1]]; // atlas millimetres -> viewer axes

export async function start(A) {
  const {T, core, U, cam, ctl, canvas:_, html, button, small, calm} = A, $ = i => document.getElementById(i), P = A.P, byId = new Map(P.map(p => [p.id, p]));
  const get = f => fetch(`data/${f}.json`).then(r => r.ok ? r.json() : null).catch(() => null);
  const [clips, dis, inj, phys, pain, mt, food, ageD, skinD] = await Promise.all(['liikkeet', 'sairaudet', 'vammat', 'fysiologia', 'kipu', 'lihastiedot', 'ruoansulatus', 'ika', 'iho'].map(get));
  const el = (t, c, x) => {const e = html(t); if (c) e.className = c; if (x !== undefined) e.textContent = x; return e;};
  const outer = p => p.s === 'skin' || p.s === 'sense' && /^(Kovakalvo|Sarveiskalvo|Värikalvo|Mykiö)/.test(p.n); // skin, hair and the eyes between the lids
  const F = {realId:s => s && [...(clips?.klipit || []), ...(inj?.vammat || []), ...(dis?.sairaudet || []), ...(skinD?.taudit || [])].map(c => c.id).find(i => i.replace(/_/g, '-') === s) || s, setAge:a => {agePlay = 0; ageFn(a);}, playing:false, noFloor:false, tick, click, busy:() => !!drag, card, ghosts:new Set(), see:null, tab:'rakenne', go};

  /* ---------- body and muscle worker ---------- */
  const rig0 = structuredClone(A.rig), mus0 = structuredClone(A.mus), body = new Body(A.rig, A.mus), gone = new Float32Array(1);
  const units = P.map(p => {if (p.s !== 'muscle' && !/calcaneal/.test(p.en)) return null; const en = p.en?.replace(/\b(left|right) /, ''), m = en && MAP.find(([r]) => r.test(en)); if (!m) return null; const names = m[1].split(' '), hit = u => u.s === p.e && names.some(n => n.endsWith('*') ? u.b.startsWith(n.slice(0, -1)) : u.b === n), L = []; body.unit.forEach((u, i) => {if (hit(u)) L.push(i);}); return L.length ? L : null;});
  let worker = null, busy = false, again = null, last = null, shown = P.map(() => [0, 0]);
  try {worker = new Worker(new URL('./laskuri.js', import.meta.url), {type:'module'}); worker.postMessage({rig:rig0, mus:mus0}); worker.onmessage = e => {busy = false; result(e.data); if (again) {const a = again; again = null; ask(a);}}; worker.onerror = () => {worker = null; busy = false;};} catch {worker = null;}
  const ask = m => {if (!worker) {const b = body; const r0 = b.root, q0 = {...b.q}; Object.assign(b, {load:m.load, at:m.at, stand:m.stand, on:m.on}); const pl = b.plant; b.plant = () => {}; b.solve(m.near); b.plant = pl; b.root = r0; b.q = q0; result({u:b.unit.map(u => [u.a, u.force, u.ratio, u.L, u.pas]), res:b.res, joint:b.joint, com:b.com, out:b.out, feet:b.feet, total:b.total}); return;}
    if (busy) {again = m; return;} busy = true; worker.postMessage(m);};
  let want = null; const relax = () => {want = null; last = null;};
  function result(r) {
    if (!posed || demo?.age) return; last = r; want = P.map((p, k) => {const L = units[k]; if (!L) return null; let f = 0, a = 0, q = 0, N = 0; for (const i of L) {const u = body.unit[i], x = r.u[i]; f += u.F; a += x[0]*u.F; q += x[2]*u.F; N += x[1];} return {a:a/f, r:q/f, N, max:f};}); A.wake(); if (F.tab === 'liike') meters();
  }

  /* ---------- pose ---------- */
  let posed = false, manual = {}, side = 'B', heat = false, clip = null, t = 0, speed = 1, load = 0, at = 'hand', dirtyPose = false, solveAt = 0, demo = null, cond = null, sev = 1;
  const bar = gym();
  function show(G) {core.bones(G); posed = true; bar.place(G); A.layout?.(); shade(G);}
  function shade(G) {const g = A.ground, P0 = G ? M.pt(G[0], [0,-60,900]) : [0,-60,900]; g.m.value.set(P0[0]*.01, -P0[1]*.01); [['footL', [88,-95,20]], ['footR', [-88,-95,20]], ['handL', [257,-157,748]], ['handR', [-257,-157,748]]].forEach(([n, p], i) => {const q = G ? M.pt(G[body.ix[n]], p) : p; g.c.value[i].set(q[0]*.01, -q[1]*.01, clamp(1 - (q[2]-20)/160, 0, 1));});}
  function rest() {posed = false; shade(); Object.assign(body.q, body.rest); body.root = M.id(); core.bones(body.g.map(() => M.id())); core.posed = false; relax(); bar.hide(); for (const p of P) if (shown[p.k][0] || shown[p.k][1]) {shown[p.k] = [0, 0]; core.set1(p, 5, 1, -1); core.set1(p, 5, 2, 0);} heat = false; F.noFloor = false; A.wake(1);}
  function posePlain() {
    Object.assign(body.q, body.rest); for (const k in manual) body.set(k, manual[k]); body.load = load; body.at = at; grab(body.q); body.stand = true; body.balance = true; body.plant(); show(body.fk(body.q)); A.wake(1);
    const near = null; ask({q:{...body.q}, root:body.root, load, at, stand:true, on:body.on, near});
  }
  /* hands on the load: fingers close; with a bar on the back the arms take the one posture, solved from the joint limits, where both hands wrap the bar and the elbows point down */
  const GRIP = {y:32, z:1388}, HOLD = {aE:28, aP:-63, aR:-80, eF:132, pS:1, wF:-45, wD:25};
  function grab(q) {if (!(load > 0)) return; const back = at === 'back'; for (const s of back || at === 'hand' ? 'RL' : at.slice(-1)) {q['fF'+s] = back ? .82 : .88; if (back) for (const k in HOLD) q[k+s] = HOLD[k]*D;}}
  const frameAt = (c, x) => {const n = c.k.length, N = c.f; if (c.loop) x = ((x%N) + N)%N; x = clamp(x, 0, N-1); const i = Math.floor(x), j = c.loop ? (i+1)%N : Math.min(N-1, i+1), w = x-i, q = {...body.rest}; for (let k = 0; k < n; k++) q[c.k[k]] = (c.q[i*n+k]*(1-w) + c.q[j*n+k]*w)*D/10;
    const r = [0,1,2,3,4,5].map(k => c.r[i*6+k]*(1-w) + c.r[j*6+k]*w), th = Math.hypot(r[0], r[1], r[2])/1000, R = th < 1e-6 ? M.id() : M.rot([r[0]/th/1000, r[1]/th/1000, r[2]/th/1000], th, [0,0,0]); R[3] = r[3]; R[7] = r[4]; R[11] = r[5]; return {q, root:R};};
  function poseClip(solve) {
    const x = t*clip.fps0, s = frameAt(clip, x); grab(s.q); Object.assign(body.q, s.q); body.root = s.root; show(body.fk(body.q));
    if (clip.free) follow();
    if (solve && !clip.noForce) {const h = 3, vs = Math.max(speed, .05), nb = frameAt(clip, x-h), na = frameAt(clip, x+h); grab(nb.q); grab(na.q); ask({q:s.q, root:s.root, load, at:clip.id === 'maastaveto' ? 'bar' : at, stand:!clip.vesi, near:{before:nb, after:na, h:h/clip.fps0/vs, on:clip.vesi || clip.maassa ? [] : undefined}});}
  }
  // the camera walks along when the recorded person moves through the room
  let pel = null; function follow() {const G = body.fk(body.q)[0], p = new T.Vector3(...zup(M.pt(G, [0, -60, 930]))).multiplyScalar(.01); p.y = 0; if (pel) {const d = p.clone().sub(pel); if (d.length() < 6) {cam.position.add(d); ctl.target.add(d);}} pel = p;}
  function swell(dt) { // glide towards the latest muscle solution
    let any = false; const k = calm ? 1 : 1 - Math.exp(-dt*14);
    for (const p of P) {const s = shown[p.k], w = want?.[p.k], a = w ? w.a : 0, b = w ? clamp(Math.sqrt(1/clamp(w.r, .45, 1.9)) - 1, -.28, .42)*(/latissimus|trapezius|rhomboid|serratus|oblique|abdominis|intercostal|iliocostalis|longissimus|multifidus|spinalis|lumborum/.test(p.en) ? .15 : .75) : 0; if (!units[p.k]) continue; if (Math.abs(a - s[0]) > .004 || Math.abs(b - s[1]) > .002) {s[0] += (a - s[0])*k; s[1] += (b - s[1])*k; core.set1(p, 5, 1, w ? s[0] : -1); core.set1(p, 5, 2, s[1]); any = true;} else if (w) core.set1(p, 5, 1, s[0]);}
    return any;
  }
  function gym() { // barbell and dumbbells
    const g = new T.Group(), steel = new T.MeshStandardMaterial({color:'#cfd6d6', metalness:.95, roughness:.22}), iron = new T.MeshStandardMaterial({color:'#15191b', metalness:.4, roughness:.5}), cyl = (r, l, m) => {const c = new T.Mesh(new T.CylinderGeometry(r, r, l, 40), m); c.castShadow = c.receiveShadow = true; return c;};
    const long = new T.Group(); long.add(cyl(.14, 21, steel)); for (const s of [-1, 1]) for (const [r, w, y] of [[2.25, .45, 7.3], [1.6, .35, 7.75]]) {const c = cyl(r, w, iron); c.position.y = s*y; long.add(c);}
    const db = [0, 1].map(() => {const d = new T.Group(); d.add(cyl(.15, 1.7, steel)); for (const s of [-1, 1]) {const c = cyl(.62, .75, iron); c.position.y = s*1.05; d.add(c);} return d;}); g.add(long, ...db); g.visible = false; A.scene.add(g);
    const up = new T.Vector3(0,1,0), w = (G, i, p) => new T.Vector3(...zup(M.pt(G[i], p))).multiplyScalar(.01), kn = s => {const J = d => body.g[body.ix[d+'a'+s]].j[0].p; return {a:J('d2'), b:J('d5')};}, K = {L:kn('L'), R:kn('R')};
    const grip = (G, s) => {const i = body.ix['hand'+s], a = w(G, i, K[s].a), b = w(G, i, K[s].b), wr = w(G, i, [246*(s === 'L' ? 1 : -1), -115, 815]), c = a.clone().add(b).multiplyScalar(.5), ax = a.clone().sub(b).normalize(), f = c.clone().sub(wr).normalize(), pn = new T.Vector3().crossVectors(f, ax).multiplyScalar(s === 'L' ? 1 : -1).normalize(); return {p:c.addScaledVector(f, -.10).addScaledVector(pn, .21), ax};};
    const put = (o, p, ax) => {o.position.copy(p); o.quaternion.setFromUnitVectors(up, ax);};
    return {g, hide() {g.visible = false;}, place(G) {
      g.visible = load > 0 && !!posed; if (!g.visible) return; const back = at === 'back', two = back || at === 'hand' && (clip?.id === 'maastaveto' || !clip && load >= 20); long.visible = two; const L = back ? null : grip(G, 'L'), R = back ? null : grip(G, 'R');
      if (back) {const c = body.ix.chest; put(long, w(G, c, [0, GRIP.y, GRIP.z]), w(G, c, [100,40,1392]).sub(w(G, c, [-100,40,1392])).normalize());} else if (two) put(long, L.p.clone().add(R.p).multiplyScalar(.5), L.p.clone().sub(R.p).normalize());
      db[0].visible = !two && at !== 'handR'; db[1].visible = !two && at !== 'handL'; if (!two) {put(db[0], L.p, L.ax); put(db[1], R.p, R.ax);} }};
  }

  /* ---------- body functions ---------- */
  const vital = {hr:66, rr:14, depth:0, blood:0, af:false, pump:1, air:0, lungL:0, lungR:0, reflux:0, nerve:0, gut:0, pwv:7000, real:1}; let since = 9, prev = 9, next = 0, br = 0, gutT = 0;
  const base = {...vital};
  function hearts(dt) {
    since += dt; prev += dt; if (since >= next) {prev = since; since = 0; next = 60/vital.hr*(vital.af ? .55 + Math.random()*1.0 : 1);}
    const RR = next, sys = smooth(.05, .26, since)*(1 - smooth(.30, .46, since)), atr = vital.af ? .18 + .12*Math.sin(performance.now()*.055) : smooth(RR-.17, RR-.09, since)*(1 - smooth(RR-.05, RR, since));
    U.uHb.value.set(atr*vital.blood, sys*vital.pump*vital.blood, 0, 0); U.uTau.value.set(since, prev, vital.pwv, vital.blood*vital.pump); const v = since < .4 ? Math.max(0, Math.sin((since-.07)/.3*Math.PI)) : 0;
    U.uFlow.value.x += (60 + 620*v)*dt*vital.pump; U.uFlow.value.y += 130*dt*vital.pump; U.uFx.value.x = vital.blood;
  }
  /* Digestion follows measured gastric emptying. Every parcel is one quantile of the meal: it leaves the stomach when the measured share left in the
     stomach falls below that quantile. Between two measured points the course is drawn straight; status() says which moments were measured. */
  let meal = null, mealD = null, chart = null; const kul = food?.kulku || {}, mv = (k, d) => kul[k]?.v ?? d;
  const mans = x => x?.miehet?.v ?? x?.v ?? x, known = o => o.mahassa?.length > 1 || o.t50 > 0;
  const curve = o => {let p = o.mahassa?.length > 1 ? o.mahassa.map(a => a.slice()) : [[0, 1]]; if (o.t50 && !p.some((a, i) => i && Math.abs(a[1]-.5) < .04)) {const i = p.findIndex(a => a[1] < .5); if (i < 0) p.push([o.t50, .5]); else if (o.t50 > p[i-1][0] && o.t50 < p[i][0]) p.splice(i, 0, [o.t50, .5]);} if (o.lag && o.lag < p[1][0]) p.splice(1, 0, [o.lag, 1]);
    const e = p[p.length-1]; if (e[1] > .02) {let i = p.length-2; while (i > 0 && p[i][1] - e[1] < .02) i--; const a = p[i], sl = (a[1]-e[1])/(e[0]-a[0]) || .005; p.push([e[0] + e[1]/sl, 0]);} return p;};
  const leaves = (p, left) => {for (let i = 1; i < p.length; i++) if (p[i][1] <= left) {const [a, b] = p[i-1], [c, d] = p[i]; return a + (c-a)*(b-left)/Math.max(b-d, 1e-6);} return p[p.length-1][0];}, leftAt = (p, t) => {for (let i = 1; i < p.length; i++) if (t <= p[i][0]) {const [a, b] = p[i-1], [c, d] = p[i]; return b + (d-b)*(t-a)/Math.max(c-a, 1e-6);} return 0;};
  const liquid = o => /nest|juoma|vesi/i.test(o.id + o.n);
  function eat(m) {
    const r = i => {const x = Math.sin(i*127.1 + 3.7)*43758.5453; return x - Math.floor(x);}; mealD = m || {osat:[{id:'kaikki', n:'Ateria', t50:120}]}; meal = []; const n = Math.round(360/mealD.osat.length);
    mealD.osat.forEach((o, k) => {const c = o.c = curve(o), w = liquid(o); for (let i = 0; i < n; i++) meal.push({w, e:r(i+k*77)*.12, s:leaves(c, 1-(i+.5)/n), b:mealD.ohutsuoli?.min ?? mv('ohutsuoli_min', 240), c:mv('paksusuoli_min', 1500), j:r(i+1700)});});
    mealD.last = Math.max(...mealD.osat.map(o => o.mahassa?.length ? o.mahassa[o.mahassa.length-1][0] : o.t50 || 0)); mealD.empty = Math.max(...meal.map(p => p.s)); const b = meal[0].b, c = meal[0].c; mealD.end = mealD.empty + b + c; mealD.pace = [[0, 0], [.07, .3], [.45, mealD.empty], [.68, mealD.empty + b], [.95, mealD.end], [1, mealD.end + .25]];
  }
  const SEG = {eso:[0,.10], sto:[.10,.22], sb:[.22,.64], col:[.64,.94], rec:[.94,1]};
  function gutAt(m, wall) { // m: minutes since the meal went down
    const N = 512, d = new Float32Array(N), wd = new Float32Array(N), age = new Float32Array(N), put = (u, w, a, l) => {const x = clamp(u, 0, .9999)*N, i = x|0; d[i] += w; if (l) wd[i] += w; age[i] = Math.max(age[i], a);}, sl = vital.stomach || 1, sg = vital.bowel || 1, k0 = 360/Math.max(1, meal?.length || 1), out = demo && mealD ? clamp((m - mealD.end)/.25, 0, 1) : 0;
    for (const p of meal || []) {const es = (p.w ? mv('ruokatorvi_neste_s', 8) : mv('ruokatorvi_kiintea_s', 9))/60, sT = p.s/sl + es, sb = p.b/sg, co = p.c/sg, t = m - p.e; let u, w = 1, a = 0;
      if (t < 0) continue; if (t < es) u = .10*t/es; else if (t < sT) {const g = Math.pow((t-es)/Math.max(sT-es, .01), 1.6); u = SEG.sto[0] + .012 + .102*(g*.8 + p.j*.2*(1-g)); w = .5; a = .1;} else if (t < sT + sb) {const g = (t-sT)/sb; u = SEG.sb[0] + .42*g; w = (p.w ? 1.2 : 1.1)*(1 - (p.w ? .9 : .72)*g); a = .15 + .4*g;} else {if (p.w) continue; const g = (t-sT-sb)/co; if (g < 1) {u = SEG.col[0] + .30*Math.pow(g, .85); w = .8; a = .6 + .4*g;} else {u = .945 + .05*p.j + out*.07; w = u > 1 ? 0 : .5; a = 1;}} if (w > 0) put(u, w*k0, a, p.w);}
    const o = core.gd, sm = (arr, r) => {const q = new Float32Array(N); for (let i = 0; i < N; i++) {let s = 0, n = 0; for (let j = -r; j <= r; j++) {const k = i+j; if (k < 0 || k >= N) continue; const w = 1 - Math.abs(j)/(r+1); s += arr[k]*w; n += w;} q[i] = s/n;} return q;}, q = sm(d, 5), qw = sm(wd, 5); let am = 0;
    for (let i = 0; i < N; i++) {const u = i/N; if (age[i]) am = age[i]; else age[i] = am; let c = q[i]*(u < .1 ? .035 : u < .22 ? .055 : u < .64 ? .16 : .24)*4, k = 0;
      if (u < .1) k = Math.exp(-Math.pow((u - ((wall*.012)%.13))/.007, 2)); else if (u < .22) {const f = (u-.1)/.12; k = Math.pow(Math.max(0, Math.sin((f*2.1 - wall*.05)*6.283)), 6)*smooth(.35, .8, f);} else if (u < .64) k = Math.pow(Math.max(0, Math.sin((u*95 - wall*.19)*6.283)), 5)*.7; else k = Math.pow(Math.max(0, Math.sin(u*150)), 4)*.55;
      let wet = q[i] > 1e-4 ? qw[i]/q[i] : 0; if (vital.reflux && u < .1) {const b = Math.max(0, Math.sin(wall*.45))*vital.reflux, w = 1 - smooth(b*.75, b*.75 + .12, 1 - u/.1); c = Math.max(c, w*b*1.1); age[i] = .32; wet = 0;}
      o[i*4] = clamp(c, 0, 1)*255; o[i*4+1] = clamp(k, 0, 1)*255; o[i*4+2] = age[i]*255; o[i*4+3] = 255*(1-wet);}
    core.tg.needsUpdate = true; U.uFx.value.y = vital.gut; stool(out);
  }
  const interp = (P, x) => {for (let i = 1; i < P.length; i++) if (x <= P[i][0]) {const [a, b] = P[i-1], [c, d] = P[i]; return b + (d-b)*(x-a)/(c-a);} return P[P.length-1][1];};
  function status(m) {
    chart?.at(m); if (m < .3) return `${fi(m*60)} s, nieleminen`; const L = clock(m/60); if (m <= mealD.empty) {const nr = t => t && Math.abs(t-m) < Math.max(1.5, m*.04), near = mealD.osat.some(o => (o.mahassa || []).some(p => nr(p[0]))), half = mealD.osat.some(o => nr(o.t50)); return `${L} · mahassa ${mealD.osat.map(o => (mealD.osat.length > 1 ? o.n.toLowerCase() + ' ' : '') + fi(leftAt(o.c, m)*100) + ' %').join(', ')}${near ? ' (mitattu)' : half ? ' (puoliintumisaika tutkimuksesta)' : ''}`;}
    return m < mealD.empty + meal[0].b ? `${L} · ohutsuolessa` : m < mealD.end ? `${L} · paksusuolessa` : `${L} · ulostaminen`;
  }
  // the stool leaves through the anal canal and fades below the pelvic floor
  const poo = new T.Mesh(new T.CapsuleGeometry(.15, 1.15, 12, 24), new T.MeshPhysicalMaterial({color:'#5b3a1f', roughness:.72, clearcoat:.15, transparent:true})); poo.visible = false; poo.castShadow = true; A.scene.add(poo);
  {const p = poo.geometry.attributes.position; for (let i = 0; i < p.count; i++) {const y = p.getY(i), a = Math.atan2(p.getZ(i), p.getX(i)), k = 1 + .10*Math.sin(y*11 + Math.sin(a*2)*1.3) + .05*Math.sin(y*27 + a*3); p.setX(i, p.getX(i)*k + .05*Math.sin(y*2.2)); p.setZ(i, p.getZ(i)*k);} poo.geometry.computeVertexNormals();}
  function stool(k) {poo.visible = k > .02 && !!demo?.gut; if (!poo.visible) return; poo.position.set(0, 7.75 - k*1.75, .35); poo.scale.set(1, .35 + .65*Math.min(1, k*1.6), 1); poo.material.opacity = 1 - smooth(.8, 1, k);}
  const clock = h => h < 1/60 ? `${fi(h*3600)} s` : h < 1 ? `${fi(h*60)} min` : (m => `${Math.floor(m/60)} h ${m%60} min`)(Math.round(h*60));

  /* Urine: the bladder fills along the measured cumulative output after a drink and empties at the measured voids */
  let drink = null, voids = []; const uri = food?.virtsa || {}, bladder = P.find(p => p.en === 'urinary bladder');
  const jet = new T.Mesh(new T.TubeGeometry(new T.QuadraticBezierCurve3(new T.Vector3(0, 6.99, 1.8), new T.Vector3(0, 6.5, 2.5), new T.Vector3(0, 4.4, 2.8)), 40, .022, 8), new T.MeshPhysicalMaterial({color:'#f0d667', roughness:.08, transmission:0, transparent:true, opacity:.75, clearcoat:1})); jet.visible = false; A.scene.add(jet);
  function pour(d) {drink = d; voids = [[0, 0]]; const one = mans(uri.kertamaara_ml) || 305; for (const [t, ml] of d.kertyma) {const [t0, m0] = voids[voids.length-1], n = Math.max(1, Math.round((ml-m0)/one)); for (let i = 1; i <= n; i++) voids.push([t0 + (t-t0)*i/n, m0 + (ml-m0)*i/n]);}}
  function urine(m) {const K = voids; let ml = 0, flow = false; for (let i = 1; i < K.length; i++) if (m <= K[i][0]) {const g = (m - K[i-1][0])/(K[i][0] - K[i-1][0]); flow = g > .88; ml = (K[i][1] - K[i-1][1])*(flow ? .88*(1 - (g-.88)/.12) : g); break;}
    const V = mans(uri.rakko_kapasiteetti_ml) || 500; core.set1(bladder, 5, 2, clamp(Math.cbrt((ml + 60)/(V*.6)) - .55, -.2, .75)); jet.visible = flow && ml > 2; return `${clock(m/60)} · ${flow ? 'virtsaaminen' : `rakossa ${fi(ml)} ml`} · yhteensä ${fi(interp(K, m))} ml`;}
  function reset() {document.body.classList.remove('ends'); endOn = false; Object.assign(vital, base, {stomach:1, bowel:1}); poo.visible = jet.visible = false; if (block) block.group.visible = false; F.block = null; U.uAge.value.set(0,0,0,0); U.uAge2.value.x = U.uAge2.value.z = 0; agePlay = 0; chart = null; if (bladder) core.set1(bladder, 5, 2, 0); U.uFx.value.set(0,0,0,0); U.uAir.value.set(0,0,0,0); U.uBr.value = 0; U.uHb.value.set(0,0,0,0); U.uTau.value.set(9,9,7000,0); U.uSev.value = 0; for (const p of P) if (p.lm) {p.lm = 0; core.set1(p, 5, 3, 0);} U.uMk.value.forEach(v => v.set(0,0,0,1)); U.uMc.value.forEach(v => v.set(0,0,0,0)); F.ghosts.clear(); F.see = null;}
  function marks(L, hot) {L.slice(0, MARKS).forEach((m, i) => {const [x, y, z] = zup(m.p); U.uMk.value[i].set(x, y, z, m.r); const c = new T.Color(m.c); U.uMc.value[i].set(c.r, c.g, c.b, m.b || 0);}); for (const p of hot) {p.lm = 1; core.set1(p, 5, 3, 1);} U.uSev.value = sev; A.wake(1);}

  const has = r => p => r.test(p.en) || r.test(p.n), sys = (...s) => P.filter(p => s.includes(p.s)), find = r => P.filter(has(r));
  const MEALS = [...(food?.ateriat || []), ...(food?.yhdistelmat || [])].filter(m => m.osat.every(known)), DRINKS = (uri.juomat || []).filter(d => d.kertyma?.length && (d.juotu_ml || d.juotu_vetta_ml)); let mealId = 'riisi_muna', drinkId = 'vesi';
  const DEMO = {
    ruoansulatus:{n:'Ruoansulatus', gut:1, d:75, see:() => ({solid:find(/gallbladder|pancreas|^Sappitie/), ghost:[...sys('digest').filter(p => !/^liver$|gallbl|pancrea|gingiva|labial/.test(p.en)), ...find(/^liver$|hip bone|sacrum/), ...find(/^skin$/)], fit:sys('digest').filter(p => /stomach|colon|rectum|esophagus/.test(p.en))}), dir:[.18,.06,1], on() {vital.gut = 1; eat(MEALS.find(m => m.id === mealId) || MEALS[0]);}, tick(x) {const m = interp(mealD.pace, x); gutAt(m, wall); return status(m);}},
    sydan:{n:'Sydän ja verenkierto', see:() => ({solid:sys('heart', 'artery', 'vein'), ghost:find(/^skin$|lung$/)}), dir:[.2,.05,1], on() {vital.blood = 1;}, rate:1, unit:'hr', info:() => `${fi(vital.hr)} lyöntiä/min`},
    lyonti:{n:'Sydän läheltä', see:() => ({solid:P.filter(p => p.s === 'heart' || /coronary|cardiac|veins of left ventricle/.test(p.en)), ghost:find(/^(Nouseva aorta|Aortan kaari|Keuhkovaltimorunko|Yläonttolaskimo)/)}), dir:[.35,.1,1], on() {vital.blood = 1;}, unit:'hr', info:() => `${fi(vital.hr)} lyöntiä/min`},
    hengitys:{n:'Hengitys', see:() => ({solid:find(/diaphragm|trachea|bronchus|rib$|costal cart|sternum|manubrium|xiphoid|thoracic vertebra$/), ghost:find(/lung$|^skin$/)}), dir:[.45,.02,1], on() {vital.depth = 1;}, unit:'rr', info:() => `${fi(vital.rr)} hengitystä/min`},
    hermo:{n:'Hermosignaali', see:() => ({solid:sys('nerve', 'nervep'), ghost:find(/^skin$/)}), dir:[.3,.05,1], on() {vital.nerve = 1; for (const p of sys('nervep')) {p.lm = 1; core.set1(p, 5, 3, 1);}}, info:() => 'hidastettu noin 1/100'},
    virtsa:{n:'Virtsa', d:50, see:() => ({solid:[...find(/kidney$|ureter$|urinary bladder|^urethra|adrenal/), ...find(/^(Munuais|Vatsa-aorta|Alaontto)/)], ghost:find(/^skin$|lumbar vertebra$|hip bone|sacrum/)}), dir:[.35,.05,1], on() {vital.blood = 1; if (DRINKS.length) pour(DRINKS.find(d => d.id === drinkId) || DRINKS[0]);}, tick:DRINKS.length ? x => urine(x*drink.kertyma[drink.kertyma.length-1][0]) : null, info:() => 'veri suodattuu munuaisissa'},
  };

  /* ---------- playback ---------- */
  let wall = 0, x01 = 0, ageFn = null;
  function tick(dt, now) {
    let act = 0; const run = F.playing; // 1: the picture changes, 2: shapes move, so the shadows do too
    if (run) wall += dt*speed;
    if (clip && run) {t += dt*speed; const T_ = clip.f/clip.fps0; if (t >= T_) t = clip.loop ? t%T_ : 0; const s = now - solveAt > 90; if (s) solveAt = now; poseClip(s); act = 2; $('scrub').value = t/T_; pct($('scrub'));}
    if (dirtyPose) {dirtyPose = false; posePlain(); act = 2;}
    if (posed || want) act = swell(dt) ? 2 : act;
    if (agePlay && demo?.age && !drag) {if (age < 85) {setAge(Math.min(85, age + dt*6)); act = 2;} else agePlay = 0;}
    if (F.block && F.block.set({}, dt)) {act = 2; A.gl.shadowMap.needsUpdate = true;}
    const h = heat && posed ? 1 : 0; if (Math.abs(U.uHeat.value - h) > .01) {U.uHeat.value += (h - U.uHeat.value)*(calm ? 1 : Math.min(1, dt*6)); if (Math.abs(U.uHeat.value - h) <= .01) U.uHeat.value = h; act ||= 1;}
    if (run && !clip) {
      if (vital.blood) hearts(Math.min(dt*speed, .1));
      if (vital.depth) {br += dt*speed*vital.rr/60; const f = br%1; U.uBr.value = (f < .4 ? .5 - .5*Math.cos(f/.4*Math.PI) : .5 + .5*Math.cos((f-.4)/.6*Math.PI))*vital.depth*(vital.lungL || vital.lungR ? .7 : 1);}
      if (vital.nerve) {U.uFlow.value.z += dt*speed*620; U.uFx.value.z = vital.nerve;}
      if (demo?.tick) {x01 += dt*speed/demo.d; if (x01 > 1) x01 = 0; ends(); $('scrub').value = x01; pct($('scrub')); $('now').textContent = demo.tick(x01);} else if (demo?.info) $('now').textContent = demo.info();
      if (cond && vital.gut) gutAt(100, wall);
      act = vital.blood || vital.depth || demo?.tick || vital.gut ? 2 : vital.nerve ? 1 : 0;
    }
    return act;
  }
  const pct = e => e.style.setProperty('--p', (e.value - e.min)/(e.max - e.min)*100 + '%');
  function play(v) {F.playing = v; $('play').textContent = v ? 'Tauko' : 'Toista'; $('play').setAttribute('aria-pressed', v); A.wake();}
  function transport(o) { // which controls the running strip shows
    const r = $('run'); r.hidden = !o; $('more').hidden = $('topm').hidden = true; if (!o) return; $('runn').textContent = o.n; $('scrub').hidden = !o.scrub; $('now').textContent = o.now || ''; $('now').hidden = !!o.scrub && !demo; $('play').hidden = !!o.still;
    for (const [id, on] of [['spdl', !o.still], ['kgl', !!o.kg], ['sevl', !!o.sev], ['ratel', !!o.rate], ['agel', !!o.age]]) $(id).hidden = !on; if (o.kg) {$('kg').max = o.kg[1]; $('kg').value = load; setKg();} ageFn = o.skin ? setSkinAge : setAge; if (o.rate) {const e = $('rate'); [e.min, e.max] = o.rate === 'hr' ? [40, 190] : [6, 40]; e.value = vital[o.rate]; e.dataset.k = o.rate; $('raten').textContent = o.rate === 'hr' ? 'Syke' : 'Hengitys'; setRate();}
    speed = o.speed || 1; $('spd').value = Math.log2(speed); setSpd();
  }
  const setSpd = () => {speed = 2**$('spd').value; $('spdv').textContent = fi(speed, speed < 1 ? 2 : 1) + '×'; pct($('spd'));}, setKg = () => {load = +$('kg').value; $('kgv').textContent = fi(load) + ' kg'; pct($('kg')); if (posed) {if (clip) {body.load = load; if (!F.playing) poseClip(true);} else dirtyPose = true;} A.wake(1);}, setRate = () => {const e = $('rate'); vital[e.dataset.k] = +e.value; $('ratev').textContent = fi(+e.value); pct(e);}, setSev = () => {sev = +$('sev').value; U.uSev.value = sev; pct($('sev')); effects(); A.wake(1);};
  $('age').oninput = e => {agePlay = 0; ageFn(+e.target.value);}; $('spd').oninput = setSpd; $('kg').oninput = setKg; $('rate').oninput = setRate; $('sev').oninput = setSev; $('play').onclick = () => play(!F.playing); $('stop').onclick = F.escape = () => {if ($('run').hidden && $('note').hidden) return go('rakenne'); if (F.tab === 'kipu') {$('note').hidden = true; return A.nudge();} if (F.tab === 'visa') return go('rakenne'); stop(); $('about')?.replaceChildren(); meters(); whole(); A.link(F.tab); A.sheet(true); A.frame(P.filter(p => p.s === 'bone'), [.32,.05,1]);};
  $('topm').onclick = () => {A.sheet(true); $('meters').scrollIntoView();};
  $('more').onclick = () => {$('note').hidden = false; $('more').hidden = true; A.select(null); A.nudge();};
  $('scrub').oninput = e => {pct(e.target); if (clip) {t = e.target.value*clip.f/clip.fps0*.9999; play(false); poseClip(true);} else if (demo?.tick) {x01 = +e.target.value; ends(); $('now').textContent = demo.tick(x01);} A.wake(1);};
  function stop() {clip = demo = cond = null; play(false); transport(null); reset(); rest(); $('note').hidden = true; mark(null); load = 0; manual = {};}
  function mark(b) {document.querySelectorAll('.pick[aria-pressed=true]').forEach(x => x.setAttribute('aria-pressed', false)); b?.setAttribute('aria-pressed', true);}
  function view(o, dir, keep) {const s = new Set(o.solid.map(p => p.k)); F.ghosts = new Set((o.ghost || []).map(p => p.k).filter(k => !s.has(k))); A.setPlane(null); A.setScope(s); A.setEx(0); A.apply(); F.quiet = F.tab !== 'vaivat'; for (const p of P) if (p.s === 'skin' && p.id === 'FMA7163') core.set1(p, 7, 3, .2); const near = o.fit || (o.solid.length > 2 && dir ? o.solid : [...o.solid, ...(o.ghost || [])]); A.frame(o.solid.some(p => p.id === 'FMA7163') ? o.solid.filter(p => p.s === 'skin') : near.filter(p => p.s !== 'skin' || near.length < 3), dir || null, keep || !dir);}
  const srcs = L => {const d = el('details', 'src'), u = el('ul'); d.append(el('summary', '', 'Lähteet'), u); for (const s of L || []) {const li = el('li'), a = el('a', '', s.t); a.href = s.u; a.target = '_blank'; a.rel = 'noopener'; li.append(a); u.append(li);} return d;};
  function note(o) {const n = $('note'), was = n.hidden; n.replaceChildren(); n.hidden = false; n.scrollTop = 0; $('more').hidden = true; $('say').textContent = o.n; const x = button('×', () => {n.hidden = true; $('more').hidden = false; A.nudge(); if (F.tab === 'kipu') {A.link('kipu'); painBack();}}, 'x'); x.setAttribute('aria-label', 'Sulje'); n.append(x, el('h2', '', o.n)); if (o.la) n.append(el('p', 'la', o.la)); for (const [h, v] of o.rows) {if (!v || v.length === 0) continue; if (h) n.append(el('h3', '', h)); if (Array.isArray(v)) {const u = el('ul'); v.forEach(z => u.append(el('li', '', z))); n.append(u);} else n.append(v instanceof Node ? v : el('p', '', v));} if (o.src?.length) n.append(srcs(o.src)); if (o.k) n.append(el('p', 'k', o.k)); if (was) A.nudge(); return n;}
  const at3 = (p, part) => {const v = new T.Vector3(...zup(p)).multiplyScalar(.01); if (core.posed && part) core.xf(part.dom, v); return v;};
  const row = (t, sub, f) => {const b = button('', () => {mark(b); A.sheet(false); f();}, 'pick'); b.setAttribute('aria-pressed', false); b.append(el('span', '', t)); if (sub) b.append(el('i', '', sub)); return b;};
  const chips = (L, cur, f, c = 'chips') => {const d = el('div', c); L.forEach(([k, n]) => {const b = button(n, () => {[...d.children].forEach(x => x.setAttribute('aria-pressed', x === b)); f(k);}); b.setAttribute('aria-pressed', k === cur); d.append(b);}); return d;};

  /* ---------- movement panel ---------- */
  const T_ = {rakenne:$('t-rakenne'), liike:$('t-liike'), keho:$('t-keho'), vaivat:$('t-vaivat'), kipu:$('t-kipu'), visa:$('t-visa')};
  function runClip(c, b) {
    A.link('liike/' + c.id); $('free').hidden = true; reset(); demo = cond = null; $('note').hidden = true; clip = c; c.fps0 = clips.fps; t = 0; pel = null; want = null; c.vesi = /uinti/.test(c.id); c.maassa = /^punnerrus|istumaan|jooga|karry/.test(c.id); c.noForce = c.vesi || c.maassa; {const n = c.r.length/6, X = [3,4].map(k => {let a = 1e9, b = -1e9; for (let i = 0; i < n; i++) {const v = c.r[i*6+k]; a = Math.min(a, v); b = Math.max(b, v);} return b-a;}); c.free = Math.max(...X) > 350;} at = c.kuorma?.paikka === 'none' || !c.kuorma ? 'hand' : c.kuorma.paikka; load = c.kuorma && c.kuorma.paikka !== 'none' ? c.kuorma.kg[0] : 0; F.noFloor = c.vesi; heat = !c.noForce; poseClip(true); mark(b);
    whole(); transport({n:c.n, scrub:1, speed:c.vauhti, kg:c.kuorma && c.kuorma.paikka !== 'none' ? c.kuorma.kg : c.vesi ? null : [0, 40]}); play(true); meters();
    $('about').replaceChildren(el('p', '', [c.t, c.kohde ? `Mitattu: ${c.kohde}.` : ''].filter(Boolean).join(' ')), el('p', 'k', [c.mitattu ? (c.tapa ? 'Mitattu, ' + c.tapa + '.' : 'Mitattu liike.') : 'Liikerata on tehty tyypillisten nivelkulmien mukaan, ei mittauksesta.', c.noForce ? 'Lihasvoimia ei näytetä, koska malli osaa laskea vain jalkojen tuen lattiaan.' : '', c.huom].filter(Boolean).join(' ')), srcs([c.src].flat().filter(Boolean)));
    setTimeout(() => {const g = new T.Box3(); let L = P.filter(p => ['bone'].includes(p.s)); if (at === 'back' || at === 'bar') {const q = L.reduce((b, p) => b.union(p.box), new T.Box3()); q.min.x = Math.min(q.min.x, -9); q.max.x = Math.max(q.max.x, 9); L = [...L, {rbox:0, box:q, to:new T.Vector3(), dom:0}];} A.frame(L, DIRS[c.id] || [.75,.08,1]);}, 0);
  }
  const DIRS = {};
  function whole() {F.quiet = true; F.ghosts.clear(); A.setScope(null, 'koko'); for (const y of A.SYS) A.mode[y.k] = y.k === 'iho' || y.s?.includes?.('uro') ? 0 : 2; A.setPlane(null); A.setEx(0); A.apply();}
  function free() {A.link('liike/vapaa'); $('free').hidden = false; A.hint('Vedä kädestä, jalasta tai päästä'); stopKeep(); clip = null; load = 0; at = 'hand'; heat = true; whole(); dirtyPose = true; transport({n:'Vapaa asento', still:1, kg:[0, 120]}); $('about').replaceChildren(el('p', '', 'Tartu käteen, jalkaan, päähän tai selkään ja vedä, tai käytä säätimiä. Laskenta pitää kehon jaloillaan ja etsii lihaksille pienimmän mahdollisen kuormituksen.')); A.frame(P.filter(p => p.s === 'bone'), [.6,.06,1]);}
  const stopKeep = () => {reset(); demo = cond = null; play(false); $('note').hidden = true;};
  const PRE = {'Perusasento':{}, 'T-asento':{aE:90, aP:0}, 'Kädet ylös':{aE:145, aP:30}, 'Hauiskoukistus':{eF:95, pS:-70, fF:1}, 'Kyykky':{hF:105, kF:100, nF:28, sFE:-12, aE:75, aP:90}, 'Etunoja':{hF:70, kF:18, sFE:-28, aE:55, aP:90}, 'Varpaille nousu':{nF:-27, tF:28}, 'Yhdellä jalalla':{hFL:75, kFL:85}};
  const sliders = {};
  function panelMove() {
    const b = T_.liike; b.replaceChildren(); const g = {}; for (const c of clips?.klipit || []) (g[c.laji || 'Muut'] ||= []).push(c);
    const h = el('div', 'load'); h.id = 'meters'; b.append(h, Object.assign(el('div', 'about'), {id:'about'}));
    b.append(row('Vapaa asento', 'Liikuta raajoja itse', free)); const fr = el('div'); fr.id = 'free'; fr.hidden = true; b.append(fr); // the joint sliders appear with the free pose, otherwise they bury the list
    for (const k of ['Kuntosali', ...Object.keys(g).filter(k => k !== 'Kuntosali')]) {if (!g[k]) continue; b.append(el('h3', '', k)); for (const c of g[k]) {const r = row(c.n, c.mitattu ? '' : 'mallinnettu liikerata', () => runClip(c, r)); r.dataset.c = c.id; b.append(r);}}
    const pre = el('div', 'chips'); for (const n in PRE) pre.append(button(n, () => {manual = {}; for (const k in PRE[n]) for (const s of DOF[k] && !MID.includes(k) ? ['R', 'L'] : ['']) manual[k + s] = PRE[n][k]*(k === 'fF' ? 1 : D); if (!demoFree()) free(); dirtyPose = true; sync();})); fr.append(pre, chips([['B', 'Molemmat'], ['R', 'Oikea'], ['L', 'Vasen']], 'B', k => {side = k; sync();}));
    for (const k in DOF) {const [n, a, z, s] = DOF[k], l = el('label', 'sl'), o = el('output'), i = el('input'); Object.assign(i, {type:'range', min:a, max:z, step:k === 'fF' ? .01 : 1}); i.setAttribute('aria-label', n); l.append(el('span', '', n), o, i); i.oninput = () => {const v = +i.value*(s || 1)*(k === 'fF' ? 1 : D); for (const e of MID.includes(k) ? [''] : side === 'B' ? ['R', 'L'] : [side]) manual[k + e] = v; if (!demoFree()) free(); dirtyPose = true; o.textContent = k === 'fF' ? fi(i.value*100) + ' %' : fi(+i.value) + '°'; pct(i);}; sliders[k] = {i, o, s:s || 1, k}; fr.append(l);} sync(); meters();
  }
  const demoFree = () => posed && !clip;
  function sync() {for (const k in sliders) {const {i, o, s} = sliders[k], e = MID.includes(k) ? '' : side === 'L' ? 'L' : 'R', v = (manual[k+e] ?? body.rest[k+e])*s/(k === 'fF' ? 1 : D); i.value = v; o.textContent = k === 'fF' ? fi(v*100) + ' %' : fi(v) + '°'; pct(i);}}
  let metAt = 0;
  const low = n => /^.[A-ZÅÄÖ0-9]/.test(n) ? n : n[0].toLowerCase() + n.slice(1); // names inside a sentence keep codes such as T2 and L4
  function meters() {
    const h = $('meters'); if (!h) return; if (!posed || !want) {h.hidden = true; return;} const now = performance.now(); if (now - metAt < 240) return; metAt = now; h.hidden = false;
    const by = new Map(); P.forEach((p, k) => {const w = want[k]; if (!w) return; const o = by.get(p.n); if (!o || w.a > o.a) by.set(p.n, {...w, p});}); const L = [...by.values()].filter(w => w.a > .03).sort((a, b) => b.a - a.a).slice(0, 7);
    h.replaceChildren(el('h3', '', 'Eniten kuormittuvat lihakset')); for (const w of L) {const r = button('', () => A.select(w.p), 'mt'); r.append(el('span', '', w.p.n), el('b', '', fi(w.a*100) + ' %')); r.style.setProperty('--v', w.a); r.title = `Voima noin ${fi(w.N)} N`; h.append(r);}
    if (L.length) h.append(el('p', 'k', 'Prosentti lihaksen suurimmasta voimasta tässä asennossa.')); $('topm').hidden = !L.length; $('topm').textContent = L.length ? `Eniten kuormittuu ${low(L[0].p.n)}, ${fi(L[0].a*100)} %` : '';
    const over = Object.entries(last?.res || {}).some(([k, v]) => Math.abs(v) > 18 && Math.abs(v) > .3*Math.abs(last.joint[k] || 1)); if (!L.length) h.append(el('p', 'k', 'Lihakset ovat lähes levossa.')); if (over) h.append(el('p', 'k', 'Kuorma ylittää mallin lihasvoiman tässä kohdassa.')); if (!clip && last?.out > 25) h.append(el('p', 'k', 'Painopiste on tukipinnan ulkopuolella. Oikea keho kaatuisi.'));
  }

  /* dragging limbs: damped least squares on the joint angles */
  let drag = null; const canvas = A.gl.domElement;
  const chainOf = g => {const L = []; const G = body.g; let i = g, leaf = G[g].n; while (i >= 0) {for (const j of G[i].j) if (!L.includes(j.d) && !(MID.includes(j.d) && !/chest|neck|head|^L\d/.test(leaf)) && !/^(fF|tF|wD|pS)/.test(j.d)) L.push(j.d); i = G[i].p;} return L;};
  canvas.addEventListener('pointerdown', e => {if (F.tab !== 'liike' || clip || !posed || e.button) return; const h = A.hit(e, null, true); if (!h) return; const d = chainOf(h.p.dom); if (!d.length) return; e.stopImmediatePropagation(); ctl.enabled = false; canvas.setPointerCapture(e.pointerId);
    const w = new T.Vector3(...zup(M.pt(body.fk(body.q)[h.p.dom], h.rest))).multiplyScalar(.01), n = cam.getWorldDirection(new T.Vector3()); drag = {g:h.p.dom, r:h.rest, d, pl:new T.Plane().setFromNormalAndCoplanarPoint(n, w), id:e.pointerId}; A.select(null);}, true);
  addEventListener('pointermove', e => {if (!drag || e.pointerId !== drag.id) return; const ray = new T.Raycaster(); ray.setFromCamera({x:e.clientX/innerWidth*2-1, y:1-e.clientY/innerHeight*2}, cam); const w = ray.ray.intersectPlane(drag.pl, new T.Vector3()); if (!w) return; pull([w.x*100, -w.z*100, w.y*100]); sync(); dirtyPose = true; A.wake(1);});
  const drop = () => {if (drag) {drag = null; ctl.enabled = true;}}; addEventListener('pointerup', drop); addEventListener('pointercancel', drop);
  function pull(to) {const q = body.q; for (let it = 0; it < 6; it++) {const p0 = M.pt(body.fk(q)[drag.g], drag.r), e = to.map((v, i) => clamp(v - p0[i], -60, 60)); if (Math.hypot(...e) < 3) break; const J = drag.d.map(k => {const v = q[k]; q[k] = v + .01; const p = M.pt(body.fk(q)[drag.g], drag.r); q[k] = v; return p.map((x, i) => (x - p0[i])/.01);});
    const A3 = [0,1,2].map(r => [0,1,2].map(c => J.reduce((s, j) => s + j[r]*j[c], 0) + (r === c ? 9000 : 0))), y = solve3(A3, e); drag.d.forEach((k, i) => {body.set(k, q[k] + clamp(J[i][0]*y[0] + J[i][1]*y[1] + J[i][2]*y[2], -.25, .25)); manual[k] = body.q[k];});}}
  const solve3 = (m, b) => {const d = (a, b, c) => a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0]), D0 = d(...m), col = i => m.map((r, k) => r.map((v, j) => j === i ? b[k] : v)); return [0,1,2].map(i => d(...col(i))/D0);};

  /* ---------- body functions panel ---------- */
  const srcOf = (d, L) => (L || []).map(i => typeof i === 'number' ? d.lahteet[i] : i).filter(Boolean);
  function runDemo(k, b) {
    A.link('keho/' + k);
    stop(); demo = DEMO[k]; x01 = 0; wall = 0; demo.on(); view(demo.see(), demo.dir); mark(b); transport({n:demo.n, scrub:!!demo.tick, rate:demo.unit, now:''}); $('now').hidden = false; play(true); const o = phys?.demot?.find(d => d.id === k || d.id.startsWith(k.slice(0, 5)));
    if (k === 'ruoansulatus' && MEALS.length) foodNote(); else if (k === 'virtsa' && DRINKS.length) urineNote(o); else if (o && k !== 'lyonti') note({n:o.n || demo.n, rows:[['', o.t], ['Vaiheet', (o.vaiheet || []).map(v => v.t + (v.kesto ? ` (${v.kesto})` : ''))]], src:o.src, k:'Havainnollistus julkaistujen arvojen mukaan.'});
  }
  const pick1 = (L, cur, f, lab) => {const s = el('select'); s.setAttribute('aria-label', lab); L.forEach(([g, M]) => {if (!M.length) return; const o = document.createElement('optgroup'); o.label = g; M.forEach(m => o.append(new Option(m.n, m.id))); s.append(o);}); s.value = cur; s.onchange = () => f(s.value); return s;}, hm = m => m < 90 ? fi(m) + ' min' : fi(m/60, 1) + ' h';
  const drinkOnly = m => m.osat.every(o => o.n === 'Neste') && food.ateriat.includes(m);
  function foodNote() {
    const m = mealD, cut = m.osat.filter(o => o.mahassa?.length > 1), box = el('div'); box.append(pick1([['Ruoka ja juoma yhdessä', MEALS.filter(z => food.yhdistelmat.includes(z))], ['Ruoka yksinään', MEALS.filter(z => food.ateriat.includes(z) && !drinkOnly(z))], ['Juoma yksinään', MEALS.filter(drinkOnly)]], m.id, id => {mealId = id; x01 = 0; eat(MEALS.find(z => z.id === id)); play(true); foodNote();}, 'Mitä syödään'), el('p', '', m.t || ''));
    if (cut.length) {chart = plot({title:'Osuus mahassa ajan mukaan', series:cut.map(o => ({n:o.n, p:o.mahassa})), x:hm, y:v => fi(v*100) + ' %', max:1}); box.append(el('h3', '', 'Mahassa jäljellä'), chart);} for (const o of m.osat) if (o.t50) box.append(el('p', '', `${m.osat.length > 1 ? o.n + ': puolet' : 'Puolet'} poistui mahasta ${hm(o.t50)} kohdalla.`));
    const K = kul, row = (t, k, u) => K[k] ? `${t} ${u(K[k].v)}${K[k].vali ? ` (${u(K[k].vali[0])}–${u(K[k].vali[1])})` : ''}` : null, sc = v => fi(v, 1) + ' s';
    const ul = food.uloste || {}, u2 = [ul.kerrat_vrk && `Tavallisesti ${fi(ul.kerrat_vrk?.v ?? ul.kerrat_vrk, 1)} kertaa vuorokaudessa`, ul.maara_g_vrk && `noin ${fi(ul.maara_g_vrk?.v ?? ul.maara_g_vrk)} g vuorokaudessa`, ul.kesto_s && `kesto noin ${fi(ul.kesto_s?.v ?? ul.kesto_s)} s`].filter(Boolean).join(', ');
    note({n:m.n, rows:[['', box], ['Matka muualla suolistossa', [row('Ruokatorvi, neste', 'ruokatorvi_neste_s', sc), row('Ruokatorvi, kiinteä', 'ruokatorvi_kiintea_s', sc), row('Ohutsuoli', 'ohutsuoli_min', hm), row('Paksusuoli', 'paksusuoli_min', hm), row('Koko matka', 'koko_min', hm)].filter(Boolean)], ['Lopuksi', u2 ? u2 + '.' + (drinkOnly(m) ? ' Juoma ei itse muodosta ulostetta. Näytetty uloste on aiemmin syödystä ruoasta.' : '') : '']], src:[...srcOf(food, m.src), ...srcOf(food, Object.values(K).flatMap(v => v?.src || [])), ...srcOf(food, ul.src)].filter((x, i, a) => a.findIndex(y => y.u === x.u) === i), k:'Mahan tyhjenemisen luvut ovat tästä ateriasta. Ohut- ja paksusuolen ajat on mitattu kapselilla 66 terveeltä aikuiselta, eivät tästä ateriasta. Lukujen välissä liike on piirretty tasaisena.'});
  }
  function urineNote(o) {
    const d = drink, box = el('div'), v = mans; box.append(pick1([['Juomat', DRINKS]], d.id, id => {drinkId = id; pour(DRINKS.find(z => z.id === id)); x01 = 0; play(true); urineNote(o);}, 'Mitä juodaan'), el('p', '', `Juotu ${fi(d.juotu_ml || d.juotu_vetta_ml)} ml. ${d.kertyma.map(([t, ml]) => `Virtsaa kertyi ${hm(t)} aikana keskimäärin ${fi(ml)} ml`).join(', ')}${d.n_hlo ? ` (${d.n_hlo} ihmistä)` : ''}. Mukana on muutakin kuin juoman vesi.`));
    note({n:'Virtsa', rows:[['', box], ['Vaiheet', (o?.vaiheet || []).map(z => z.t)], ['Mitattuja arvoja', [uri.gfr_ml_min && `Munuaiset suodattavat ${fi(v(uri.gfr_ml_min))} ml minuutissa`, uri.rakko_ensitunne_ml && `Ensimmäinen tarve tuntuu noin ${fi(v(uri.rakko_ensitunne_ml))} ml:n kohdalla`, uri.rakko_kapasiteetti_ml && `Rakkoon mahtuu noin ${fi(v(uri.rakko_kapasiteetti_ml))} ml`, uri.kesto_s && `Rakon tyhjeneminen kestää noin ${fi(v(uri.kesto_s))} s`].filter(Boolean)]], src:[...srcOf(food, d.src), ...srcOf(food, Object.values(uri).flatMap(z => z?.src || []))].filter((x, i, a) => a.findIndex(y => y.u === x.u) === i), k:'Mitattu on lopullinen määrä. Rakon tyhjennykset on jaettu sen matkalle tavallisen kertamäärän mukaan.'});
  }
  /* ---------- ageing ---------- */
  const AC = (ageD?.kayrat || []).filter(c => !c.regressio && c.id !== 'aivot'), /* only values measured in age groups */ ac = id => AC.find(c => c.id === id), av = (id, a, d) => {const c = ac(id); if (!c) return d; const P = c.pisteet; return a <= P[0][0] ? P[0][1] : interp(P, a);}, rel = (id, a, d = 1) => {const c = ac(id); return c ? av(id, a)/c.pisteet[0][1] : d;};
  /* share of the fitted old-age shape at each age, from men's mean girths in NHANES (thigh, calf and upper arm; waist) */
  const SHAPE = {limb:[[20, 0], [45, 0], [55, .07], [65, .21], [75, .52], [83, 1]], waist:[[20, 0], [25, 0], [35, .41], [45, 1.26], [55, 1.59], [65, 2.12], [75, 1.82], [83, 1]]};
  let age = 30, layer = 'iho', bald = true, agePlay = 0; U.uAge2.value.y = A.flow?.ika || 0;
  const YK = {'%':' %', mm:' mm', cm:' cm', 'aste':'°', 'astetta':'°'}, val = (c, v) => fi(v, Math.abs(v) < 10 ? 1 : 0) + (YK[c.yks] ?? (c.yks ? ' ' + c.yks : ''));
  function setAge(a) {
    age = a; const k = clamp((a-30)/55, 0, 1), wr = ac('rypyt'), wm = wr ? Math.max(...wr.pisteet.map(p => p[1])) : 1; U.uAge.value.set(k, wr ? clamp((av('rypyt', a) - av('rypyt', 20))/Math.max(.01, wm - av('rypyt', 20)), 0, 1) : k, clamp((a-30)/25*.74, 0, .95), bald ? clamp((av('kaljuuntuminen_korea', a, k*47) - 4)/43, 0, 1)*.85 : 0);
    U.uAgeW.value.set(interp(SHAPE.limb, Math.min(a, 83)), interp(SHAPE.waist, Math.min(a, 83))); U.uAge2.value.x = clamp(1 - Math.sqrt(rel('lihasmassa', a, 1 - .25*k)), 0, .4)*1.6; U.uAge2.value.z = k; const ky = k*14; manual = {sFE:-ky*.55*D, hN:-ky*.25*D, kFR:k*5*D, kFL:k*5*D, hFR:k*4*D, hFL:k*4*D};
    Object.assign(body.q, body.rest); for (const q in manual) body.set(q, manual[q]); body.load = 0; body.stand = body.balance = true; body.plant(); show(body.fk(body.q)); $('agev').textContent = fi(a) + ' v'; const e = $('age'); e.value = a; pct(e); for (const c of AC) {const o = document.getElementById('ik-' + c.id); if (o) {const p = c.pisteet, z = p.length < 2 ? null : a < p[0][0] - 2.5 || a > p[p.length-1][0] + 2.5; o.textContent = z === null ? val(c, p[0][1]) : z ? 'ei mitattu' : val(c, av(c.id, a)); o.className = z ? 'na' : '';} F.ageP?.[c.id]?.at(a);} A.wake(1);
  }
  function ageLayer(k) {layer = k; const S = {iho:outer, lihakset:p => p.s !== 'skin', luut:p => ['bone', 'cart', 'tooth', 'lig'].includes(p.s)}[k]; view({solid:P.filter(S), ghost:k === 'luut' ? find(/^skin$/) : []}, [.5,.05,1]);}
  function runAge(b) {
    A.link('keho/ika'); stop(); demo = {n:'Ikääntyminen', age:1}; mark(b); ageLayer('iho'); transport({n:'Ikääntyminen', still:1, age:1}); F.ageP = {}; const box = el('div'), list = el('div');
    box.append(chips([['iho', 'Iho'], ['lihakset', 'Lihakset'], ['luut', 'Luusto']], 'iho', ageLayer), chips([['1', 'Taipumus kaljuuntua'], ['', 'Hiukset säilyvät']], bald ? '1' : '', k => {bald = !!k; setAge(age);}));
    for (const c of AC) {const d = el('details', 'curve'), h = el('summary'), v = el('b'); v.id = 'ik-' + c.id; h.append(el('span', '', c.n), v); d.append(h); d.ontoggle = () => {if (!d.open || F.ageP[c.id]) return; const pl = c.pisteet.length > 1, q = F.ageP[c.id] = !pl ? el('p', '', `Mitattu vain yhdestä ikäryhmästä, noin ${fi(c.pisteet[0][0])}-vuotiailta.`) : plot({title:c.n, series:[{n:'', p:c.pisteet}], x:x => fi(x) + ' v', y:z => val(c, z), now:age}); d.append(q, el('p', '', c.t || ''), srcs(srcOf(ageD, c.src)));}; list.append(d);}
    box.append(list); note({n:'Ikääntyminen', rows:[['', box], ['Mitä yleensä tapahtuu', (ageD?.tapahtumat || []).map(z => `${z.ika[0]}–${z.ika[1]} v: ${z.t}`)]], k:'Luvut on mitattu ikäryhmistä, ja yksilöiden erot ovat suuria. Raajojen ja vyötärön ympärysmitat seuraavat yhdysvaltalaismiesten mittauksia (NHANES). Malli on yksi mieskeho, johon muutokset on sovitettu, joten kuva on havainnollistus. ' + 'Ryppyjen, ihon löystymisen, harmaantumisen ja ryhdin muutoksen nopeudesta ei löytynyt ikäryhmittäisiä mittauksia, joten ne on piirretty tasaisesti etenevinä. ' + (ageD?.huom || '').replace(/Kohdat, joissa[^.]*\. /, '')}); setAge(30); if (!calm) agePlay = 1;
  }

  /* ---------- skin ---------- */
  let block = null; async function skinOpen(p, c) { // the cross-section replaces the body while it is shown
    if (!block) {const m = await import('./ihopala.js').catch(() => null); if (!m) return; block = m.skinBlock(T, {small}); block.group.scale.setScalar(.5); block.group.position.set(0, 9, 0); A.scene.add(block.group);}
    stop(); demo = {n:c?.n || 'Ihon rakenne', skin:1}; F.quiet = true; F.ghosts.clear(); A.setPlane(null); A.setScope(new Set(), 'iho'); A.apply(); block.group.visible = true; F.block = block; block.want = {vari:new T.Color(c?.vari || '#b8564a'), age:0, hair:1, orvaskesi:1, hilse:0, tulehdus:0, tukos:0, kasvain:0, syvyys:.3, rakkula:0, paukama:0, ...p}; F.playing = !calm; block.set(block.want); A.frame([{box:new T.Box3().setFromObject(block.group), to:new T.Vector3(), dom:0}], [-.5,.42,1]);
  }
  function runSkin(b) {A.link('keho/iho'); mark(b); skinOpen({}).then(() => {mark(b); transport({n:'Ihon rakenne', still:1, age:1, skin:1}); setSkinAge(30); note({n:'Ihon rakenne', rows:(skinD?.rakenne || []).map(z => [z.n + (z.paksuus_mm ? ` · ${z.paksuus_mm.map(v => fi(v, 2)).join('–')} mm` : ''), z.t]), src:srcOf(skinD, (skinD?.rakenne || []).flatMap(z => z.src || [])).filter((x, i, a) => a.indexOf(x) === i), k:'Leikkaus on piirretty malli, jossa ohut orvaskesi on kuvattu todellista paksumpana.'});});}
  const setSkinAge = a => {age = a; $('agev').textContent = fi(a) + ' v'; $('age').value = a; pct($('age')); if (block) {block.want.age = clamp((a-20)/65, 0, 1); block.want.hair = 1 - .7*clamp(av('kaljuuntuminen_korea', a, 0)/47, 0, 1); block.set(block.want); A.wake(1);}};
  function runSkinCond(c, b) {
    A.link('vaivat/' + c.id); stop(); mark(b); cond = null; F.see = 'iho'; F.quiet = true; F.ghosts.clear(); A.setPlane(null); A.setScope(new Set(P.filter(outer).map(p => p.k)), 'kipu'); A.setEx(0); A.apply(); const Z = (c.alueet || []).flatMap(z => c.peili && Math.abs(z.p[0]) > 12 ? [z, {...z, p:[-z.p[0], z.p[1], z.p[2]]}] : [z]); sev = 1; $('sev').value = 1; pct($('sev'));
    marks(Z.map(z => ({p:z.p, r:z.r*1.25, c:c.vari || '#b8564a', b:c.kuvio === 'nappy' && z.r < 11 ? 502.2 : ({hilse:100.8, paukama:200.4, rakkula:300, nappy:400, luomi:600.4, laiska:700})[c.kuvio] || 0})), P.filter(p => p.s === 'skin')); transport({n:c.n, still:1, sev:1}); if (Z.length) {const z0 = Z[0], bx = new T.Box3(), near = c.alueet.filter(z => Math.hypot(...z.p.map((v, i) => v - z0.p[i])) < 260), band = c.id === 'vyoruusu'; for (const z of band ? Z.slice(0, 6) : [z0]) bx.expandByPoint(at3(z.p)); const mid = bx.getCenter(new T.Vector3()), sz = bx.getSize(new T.Vector3()); bx.setFromCenterAndSize(mid, sz.max(new T.Vector3().setScalar(Math.max(.8, z0.r*(z0.r < 14 ? .075 : .055)))));
      const d = band ? new T.Vector3(.42, .08, -1) : at3(z0.p).sub(new T.Vector3(z0.p[0]*.004, z0.p[2]*.01, .85)); if (!band) d.y = 0; A.frame([{box:bx, to:new T.Vector3(), dom:0}], d.lengthSq() > .05 ? d.normalize().toArray() : [0,0,1]);}
    const l = c.lohko, cut = l ? button('Katso ihon sisältä', () => skinOpen({orvaskesi:l.orvaskesi || 1, hilse:c.kuvio === 'hilse' ? 1 : 0, tulehdus:l.tulehdus || 0, tukos:l.tukos || 0, kasvain:l.kasvain || 0, syvyys:l.syvyys || 0, rakkula:l.rakkula || 0, paukama:c.kuvio === 'paukama' ? 1 : 0, hair:/kalju/.test(c.id) ? .15 : 1}, c).then(() => {mark(b); transport({n:c.n, still:1}); nt();}), 'again') : '';
    const nt = () => note({n:c.n, la:c.la, rows:[['', cut], ['', c.t], ['Tyypilliset oireet', c.oire], ['Tutkittua', c.fakta], ['Milloin hoitoon', c.hoitoon]], src:srcOf(skinD, c.src), k:'Yleistä tietoa opetukseen, ei diagnoosi. Kuva näyttää tyypillisen paikan, ei oikeaa valokuvaa.'}); nt();
  }

  function panelBody() {const b = T_.keho; b.replaceChildren(el('p', 'k', 'Elintoiminnot on animoitu julkaistujen tyypillisten arvojen mukaan. Nopeutta voi säätää.')); const sub = {ruoansulatus:'Mitä syödään ja milloin se on missäkin', sydan:'Pulssiaalto ja veren virtaus', lyonti:'Eteiset ja kammiot vuorotellen', hengitys:'Pallea, kylkiluut ja keuhkot', hermo:'Aivoista raajoihin', virtsa:'Munuaisista rakkoon ja ulos'}; for (const k in DEMO) {const r = row(DEMO[k].n, sub[k], () => runDemo(k, r)); r.dataset.c = k; b.append(r);} if (AC.length) {const r = row('Ikääntyminen', 'Keho 20–90-vuotiaana', () => runAge(r)); r.dataset.c = 'ika'; b.append(r);} if (skinD) {const r = row('Ihon rakenne', 'Leikkaus karvatuppeen ja rasvakudokseen', () => runSkin(r)); r.dataset.c = 'iho'; b.append(r);}}

  /* ---------- conditions and injuries ---------- */
  let kind = 'vammat', sport = 'koripallo';
  function effects() { // physiology changes scale with the severity slider
    const f = cond?.fys; if (!f) return; const s = sev; Object.assign(vital, {hr:base.hr, rr:base.rr, af:false, pump:1, reflux:0, stomach:1, bowel:1}); if (f.syke) vital.hr = base.hr + (f.syke - base.hr)*s; if (f.hengitys) vital.rr = base.rr + (f.hengitys - base.rr)*s; vital.af = f.rytmi === 'eteisvarina' && s > .3; if (f.supistusvoima !== undefined) vital.pump = 1 + (f.supistusvoima - 1)*s; vital.reflux = (f.refluksi || 0)*s;
    U.uAir.value.set((f.keuhkoputket || 0)*s, f.keuhko?.puoli === 'L' ? f.keuhko.kutistuma*s : 0, f.keuhko?.puoli === 'R' ? f.keuhko.kutistuma*s : 0, 0); vital.lungL = U.uAir.value.y; vital.lungR = U.uAir.value.z; if (f.mahan_tyhjeneminen) vital.stomach = 1 + (f.mahan_tyhjeneminen - 1)*s; if (f.suoli) vital.bowel = 1 + (f.suoli - 1)*s;
  }
  function runCond(c, b, injury) {F.hot = new Set(c.hot || []); 
    A.link('vaivat/' + c.id); stop(); cond = c; const L = x => (x || []).map(i => byId.get(i)).filter(Boolean), hot = L(c.hot), solid = L(c.show); sev = 1; $('sev').value = 1; pct($('sev'));
    if (c.pose && Object.keys(c.pose).length) {manual = {}; for (const k in c.pose) manual[k] = c.pose[k]*D; Object.assign(body.q, body.rest); for (const k in manual) body.set(k, manual[k]); body.root = M.id(); show(body.fk(body.q));}
    const f = c.fys || {}; if (f.syke || f.rytmi || f.supistusvoima !== undefined || f.aivotukos) vital.blood = 1; if (f.hengitys || f.keuhkoputket || f.keuhko) vital.depth = 1; if (f.refluksi || f.mahan_tyhjeneminen || f.suoli) {vital.gut = 1; eat();} effects();
    const d = zup(c.cam || [0,-1,0]); view({solid, ghost:L(c.ghost)}, d); marks(c.marks || [], hot.length ? hot : solid); mark(b); const mv = vital.blood || vital.depth || vital.gut; transport({n:c.n, still:!mv, sev:1}); play(!!mv);
    const lj = (c.laj || []).map(l => {const n = inj.lajit.find(x => x.id === l.id)?.n; return `${n}: ${l.t}`;});
    note({n:c.n, la:c.la, rows:[['', c.t], ['Tyypilliset oireet', c.oire], [injury ? 'Hoito ja toipuminen' : '', injury ? c.hoito : ''], ['Yleisyys lajeittain', lj], ['Tutkittua', c.fakta], ['Ehkäisy', c.ehkaisy], ['Milloin hoitoon', c.hoitoon]], src:c.src, k:'Yleistä tietoa opetukseen, ei diagnoosi.'});
    if (c.marks?.length) {const bx = new T.Box3(); for (const m of c.marks) bx.union(new T.Box3().setFromCenterAndSize(at3(m.p, hot[0]), new T.Vector3().setScalar(Math.max(injury ? 1.5 : 1.05, m.r*(injury ? .055 : .07))))); A.frame([{box:bx, to:new T.Vector3(), dom:0}], d);}
  }
  function panelCond() {
    const b = T_.vaivat, list = el('div'); b.replaceChildren(chips([['vammat', 'Urheiluvammat'], ['sairaudet', 'Sairaudet'], ...(skinD ? [['iho', 'Iho']] : [])], kind, k => {kind = k; panelCond();}));
    if (kind === 'vammat' && inj) {const s = el('select'); s.setAttribute('aria-label', 'Laji'); s.append(new Option('Kaikki lajit', '')); inj.lajit.forEach(l => s.append(new Option(l.n, l.id))); s.value = sport; const ab = el('p', 'k'), fold = el('details'); fold.append(el('summary', '', 'Mitä lajista on mitattu'), ab); s.onchange = () => {sport = s.value; fill();}; const fill = () => {const l = inj.lajit.find(x => x.id === sport); ab.replaceChildren(l?.t || 'Valitse laji, niin näet sille tyypilliset vammat.'); if (l?.src) ab.append(srcs(l.src)); list.replaceChildren(); const L = inj.vammat.map(v => ({v, l:(v.laj || []).find(x => x.id === sport)})).filter(x => !sport || x.l).sort((a, b) => (a.l?.alue ? 1 : 0) - (b.l?.alue ? 1 : 0) || (b.l?.share ?? -1) - (a.l?.share ?? -1)); for (const {v, l} of L) {const r = row(v.n, l?.t || '', () => runCond(v, r, 1)); r.dataset.c = v.id; list.append(r);}}; b.append(s, fold, list); fill();}
    else if (kind === 'iho') {for (const c of skinD.taudit) {const r = row(c.n, '', () => runSkinCond(c, r)); r.dataset.c = c.id; list.append(r);} b.append(list);}
    else if (dis) {const g = {}; for (const d of dis.sairaudet) (g[d.ryhma || 'Muut'] ||= []).push(d); for (const k in g) {list.append(el('h3', '', k)); for (const d of g[k]) {const r = row(d.n, '', () => runCond(d, r)); r.dataset.c = d.id; list.append(r);}} b.append(list);}
  }

  /* ---------- pain map ---------- */
  let spot = null, ptype = ''; const skin = P.find(p => p.id === 'FMA7163'), TY = {lihas:'Lihas', hermo:'Hermo', hermojuuri:'Hermojuuri', nivel_janne:'Nivel tai jänne', sisaelin:'Sisäelin'};
  const zones = (c, s) => c.vyoh.map(z => ({...z, p:c.peili && s < 0 ? [-z.p[0], z.p[1], z.p[2]] : z.p}));
  // the arms hang beside the trunk: a click on one must not pick up zones of the other
  const limb = p => p[2] > 1330 ? 0 : Math.abs(p[0]) > 165 + (1350-p[2])*.06 && p[2] > 640 ? 1 : 2, apart = (a, b) => limb(a) + limb(b) === 3;
  function rank(p) {return pain.syyt.filter(c => !ptype || (ptype === 'hermo' ? /^hermo/.test(c.tyyppi) : c.tyyppi === ptype)).map(c => {let best = 0, s = 1; for (const g of c.peili ? [1, -1] : [1]) {let v = 0, m = 0; for (const z of zones(c, g)) {const k = apart(z.p, p) ? 0 : z.w*Math.max(0, 1 - Math.hypot(p[0]-z.p[0], p[1]-z.p[1], p[2]-z.p[2])/(z.r*1.15)); v += k; m = Math.max(m, k);} v = m + .35*(v-m); if (v > best) {best = v; s = g;}} return {c, s, v:best*(.8 + .05*(c.yleis || 2))};}).filter(x => x.v > .1).sort((a, b) => b.v - a.v).slice(0, 9);}
  let endOn = false; const ends = () => {const on = !!demo?.gut && poo.visible; if (on !== endOn) {endOn = on; document.body.classList.toggle('ends', on);}}; // on a phone the text folds away while the stool leaves
  function painBack() {painOpen = false; const s = spot; painView(); spot = s; panelPain(); A.sheet(true);}
  for (const b of $('flip').children) b.onclick = () => {A.frame(P.filter(p => p.s === 'skin'), [b.dataset.z*.4, .05, +b.dataset.z]);};
  {const o = new ResizeObserver(() => document.body.style.setProperty('--run', $('run').offsetHeight + 18 + 'px')); o.observe($('run'));}
  let painOpen = false; const slugId = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-');
  function painView() {painOpen = false; stop(); F.quiet = true; if (!skin) return; F.see = 'iho'; F.ghosts.clear(); A.setPlane(null); A.setScope(new Set(P.filter(outer).map(p => p.k)), 'kipu'); A.setEx(0); A.apply(); A.frame(P.filter(p => p.s === 'skin'), [.5,.05,1]);}
  function runPain(o, b) {
    A.link('kipu/' + slugId(o.c.id)); painOpen = true;
    const {c, s} = o, flip = p => {if (s > 0 || !c.peili) return p; const q = P.find(x => x.n === p.n && x.s === p.s && x.e === (p.e === 'L' ? 'R' : p.e === 'R' ? 'L' : p.e)); return q || p;}, src = (c.lahde || []).map(i => byId.get(i)).filter(Boolean).map(flip), near = new T.Vector3(...zup(spot)).multiplyScalar(.01), bones = P.filter(p => p.s === 'bone' && p.rbox.distanceToPoint(near) < 1.4);
    mark(b); $('note').hidden = true; F.see = null; for (const p of P) if (p.lm) {p.lm = 0; core.set1(p, 5, 3, 0);} const Z = zones(c, s).sort((a, b) => b.w - a.w); U.uMc.value.forEach(v => v.set(0,0,0,0)); U.uMk.value.forEach(v => v.set(0,0,0,1)); sev = 1; marks(Z.map(z => ({p:z.p, r:z.r*1.15, c:z.w > .75 ? '#ff5a36' : '#ffb061'})), [skin]);
    F.ghosts = new Set([skin.k, ...bones.map(p => p.k)]); A.setScope(new Set(src.map(p => p.k)), 'kipu'); A.apply(); for (const p of src) p.hot = 0; const d = near.clone().sub(new T.Vector3(near.x > 0 ? Math.min(near.x, 1.6)*.6 : Math.max(near.x, -1.6)*.6, near.y, .85)); d.y = 0; if (d.length() < .2) d.set(0,0,1); const box = [...src, {rbox:0, box:new T.Box3().setFromCenterAndSize(near, new T.Vector3(2.4,2.4,2.4)), to:new T.Vector3(), dom:0}]; A.frame(box, d.normalize().toArray());
    note({n:c.n, la:c.la, rows:[['', c.t], ['Tähän sopii', c.piirteet], ['Tätä vastaan puhuu', c.ei], [`Tutkimusnäyttö: ${c.naytto}`, c.naytto_t], ['Milloin hoitoon', c.hoitoon]], src:c.src, k:'Mahdollinen selitys, ei diagnoosi. Oranssi alue on suuntaa antava kuvaus siitä, missä kipu tutkimuksissa tuntui.'});
  }
  function panelPain() {
    const b = T_.kipu; b.replaceChildren(); if (!pain) {b.append(el('p', 'k', 'Kipukartta ei latautunut.')); return;}
    if (!spot) {b.append(el('p', '', 'Napauta kehosta kohtaa, johon sattuu.'), el('p', 'k', pain.ohje || '')); warns(b, null); return;}
    b.append(button('Osoita uusi kohta', () => {spot = null; painView(); panelPain();}, 'again'), chips([['', 'Kaikki'], ['lihas', 'Lihas'], ['hermo', 'Hermo'], ['nivel_janne', 'Nivel']], ptype, k => {ptype = k; panelPain();})); warns(b, spot, 1);
    const L = rank(spot); b.append(el('h3', '', L.length ? 'Kipu voi johtua näistä' : 'Tähän kohtaan ei löytynyt tutkittua yhteyttä')); L.forEach(o => {const r = row(o.c.n, `${TY[o.c.tyyppi] || ''} · näyttö ${o.c.naytto}`, () => runPain(o, r)); b.append(r);}); b.append(el('p', 'k', pain.ohje || '')); warns(b, null);
  }
  function warns(b, p, only) {for (const w of pain.varoitus || []) {const hit = w.alue && p && w.alue.some(z => [1].some(s => !apart(z.p, p) && Math.hypot(p[0]-z.p[0]*s, p[1]-z.p[1], p[2]-z.p[2]) < z.r)); if (only ? !hit : w.alue || p) continue; const d = el('div', 'warn ' + (w.kiire === '112' ? 'red' : '')); d.append(el('b', '', {'112':'Soita 112', paivystys:'Päivystykseen', laakari:'Lääkäriin'}[w.kiire] || ''), el('p', '', w.t)); b.append(d);}}

  /* ---------- quiz ---------- */
  const KEY = 'atlas-visa'; let box = {}; try {box = JSON.parse(localStorage.getItem(KEY) || '{}');} catch {} let q = null, qset = 'bone', score = [0, 0], tries = 0;
  const QS = {bone:['Luut', p => p.s === 'bone' && /femur|tibia$|fibula$|patella|humerus|ulna|radius|scapula|clavicle|sternum|mandible|hip bone|sacrum|talus|calcaneus|frontal|parietal|occipital|temporal bone|maxilla|zygomatic|axis|atlas/.test(p.en)], muscle:['Lihakset', p => p.s === 'muscle' && !!mt?.[p.n] && units[p.k]], organ:['Elimet', p => ['resp', 'digest', 'uro', 'endo'].includes(p.s) && !/taenia|gingiva|duct|labial/.test(p.en) && p.id !== 'thyroid']};
  function ask2() {const L = [...new Map(P.filter(QS[qset][1]).map(p => [p.n, p])).values()], now = Date.now(), rnd = new Map(L.map(p => [p, Math.log(p.rbox.getSize(new T.Vector3()).length()) + Math.random()*1.6])); L.sort((a, b) => ((box[a.n]?.d || 0) - now > 0 ? 1 : 0) - ((box[b.n]?.d || 0) - now > 0 ? 1 : 0) || rnd.get(b) - rnd.get(a)); q = L[0] === q ? L[1] : L[0]; tries = 0; panelQuiz();}
  function quizView() {stop(); F.quiet = true; F.ghosts.clear(); const L = P.filter(p => qset === 'bone' ? p.s === 'bone' || p.s === 'tooth' || p.s === 'cart' : qset === 'muscle' ? p.s === 'muscle' || p.s === 'bone' || p.s === 'lig' && p.en : ['resp', 'digest', 'uro', 'endo', 'heart'].includes(p.s)); A.setScope(new Set(L.map(p => p.k)), 'visa'); A.setEx(qset === 'muscle' ? .35 : 0); A.setPlane(null); A.apply(); A.frame(L, [.3,.05,1]);}
  function panelQuiz(msg, ok) {const b = T_.visa, keys = b.contains(document.activeElement); b.replaceChildren(chips(Object.entries(QS).map(([k, v]) => [k, v[0]]), qset, k => {qset = k; quizView(); ask2();})); if (!q) return ask2(); b.append(el('p', 'k', 'Missä on'), el('h2', 'ask', q.n), el('p', 'la', q.l)); if (msg) b.append(el('p', ok ? 'ok' : 'no', msg)); if (ok || tries > 2) b.append(button('Seuraava', () => {A.select(null); quizView(); ask2();}, 'again')); else b.append(button('Näytä vastaus', () => {tries = 3; learn(false); A.select(q); panelQuiz('Tässä. Tämä tulee pian uudestaan.');}, 'again')); b.append(el('p', 'k', `Oikein ${score[0]} / ${score[1]}. Vaikeat palaavat useammin.`)); if (keys) b.querySelector('.again')?.focus({preventScroll:true});}
  function learn(ok) {const c = box[q.n] || {n:0}; c.n = ok ? c.n + 1 : 0; c.d = Date.now() + (ok ? 6e4*4**c.n : 0); box[q.n] = c; score[1]++; if (ok) score[0]++; try {localStorage.setItem(KEY, JSON.stringify(box));} catch {}}

  function click(e) {
    if (F.tab === 'kipu' && pain) {const h = A.hit(e, p => p.s === 'skin', true); if (!h) return true; spot = h.rest; panelPain(); for (const p of P) if (p.lm) {p.lm = 0; core.set1(p, 5, 3, 0);} F.see = 'iho'; F.ghosts.clear(); A.setScope(new Set(P.filter(outer).map(p => p.k)), 'kipu'); A.apply(); U.uMc.value.forEach(v => v.set(0,0,0,0)); U.uMk.value.forEach(v => v.set(0,0,0,1)); sev = 1; marks([{p:spot, r:26, c:'#ff4326'}], [skin]); $('note').hidden = true; A.hint(); A.sheet(true); return true;}
    if (F.tab === 'visa' && q) {const p = A.hit(e)?.p; if (!p) return true; if (p.n === q.n) {if (tries < 3) learn(tries === 0); A.select(p); tries = 3; panelQuiz('Oikein.', true);} else {tries++; panelQuiz(tries > 2 ? `Tuo on ${low(p.n)}. Oikea vastaus näkyy nyt.` : `Tuo on ${low(p.n)}. Yritä uudelleen.`); if (tries > 2) {learn(false); A.select(P.find(x => x === q));}} return true;}
    return false;
  }
  function card(p, e) { // extra rows for a muscle in the info panel
    const m = mt?.[p.n]; if (m && p.s === 'muscle') {const d = el('dl'); for (const [k, n] of [['toiminta', 'Toiminta'], ['alku', 'Lähtee'], ['kiinnitys', 'Kiinnittyy'], ['hermo', 'Hermotus']]) if (m[k]) d.append(el('dt', '', n), el('dd', '', m[k])); e.append(d);}
    const w = want?.[p.k]; if (w && posed) e.append(el('p', 'k', `Nyt: kuormitus ${fi(w.a*100)} %, voima noin ${fi(w.N)} N, suurin voima noin ${fi(w.max)} N.`));
  }
  const names = {rakenne:'Rakenne', liike:'Liike', keho:'Elintoiminnot', vaivat:'Vammat ja sairaudet', kipu:'Kipu', visa:'Visa'};
  const PICK = {rakenne:'Kerrokset', liike:'Valitse liike', keho:'Valitse elintoiminto', vaivat:'Valitse vamma tai sairaus', kipu:'Kivun syyt', visa:'Kysymys'};
  function go(k, first, id) { // id opens a given movement, function or condition instead of the usual first one
    const was = F.tab; if (!first && was === k && !id && innerWidth <= 1000) return A.sheet(!document.body.classList.contains('sheet')); F.tab = k; for (const n in T_) T_[n].hidden = n !== k; [...$('modes').children].forEach(b => b.setAttribute('aria-pressed', b.dataset.k === k)); document.body.dataset.tab = k; $('menu').textContent = $('sheett').textContent = PICK[k]; if (first) return;
    A.hint(); A.sheet(k !== 'rakenne' && k !== 'kipu' && !id); A.select(null); if (was !== k) stop(); if (k === 'rakenne') {F.quiet = false; A.setView('koko');} if (k === 'liike') {const c = clips?.klipit?.find(c => c.id === (id || 'kyykky')) || clips?.klipit?.[0]; if (c && id !== 'vapaa') runClip(c, T_.liike.querySelector(`[data-c="${c.id}"]`)); else free();} if (k === 'keho') {const r = n => T_.keho.querySelector(`[data-c="${n}"]`), d = DEMO[id] ? id : 'sydan'; if (id && !DEMO[id] && r(id)) r(id).click(); else runDemo(d, r(d));} if (k === 'vaivat') {const v = id && inj?.vammat.find(c => c.id === id), s = id && dis?.sairaudet.find(c => c.id === id), h = !v && !s && id && skinD?.taudit.find(c => c.id === id); if (v) {kind = 'vammat'; if (sport && !v.laj?.some(l => l.id === sport)) sport = '';} else if (s) kind = 'sairaudet'; else if (h) kind = 'iho'; panelCond(); const r = (v || s) && T_.vaivat.querySelector(`[data-c="${id}"]`) || T_.vaivat.querySelector('.pick'); if (v || s) runCond(v || s, r, !!v); else if (kind === 'iho') T_.vaivat.querySelector(h ? `[data-c="${id}"]` : '.pick')?.click(); else {const L = kind === 'vammat' ? inj?.vammat : dis?.sairaudet, c = L?.find(c => c.id === r?.dataset.c); if (c) runCond(c, r, kind === 'vammat');} if (id) r?.scrollIntoView({block:'nearest'});} if (k === 'kipu' && was === k && spot && pain) {const o = id && rank(spot).find(o => slugId(o.c.id) === id); if (o) return runPain(o, null); $('note').hidden = true; A.link(k); return painBack();} if (k === 'kipu') {A.link(k); spot = null; if (pain) A.hint('Käännä kehoa vetämällä ja napauta kohtaa, johon sattuu'); painView(); panelPain();} if (k === 'visa') {A.link(k); quizView(); ask2(); A.nudge();}
  }
  const SHORT = {keho:'Toiminnot', vaivat:'Vaivat'}; // the phone fits all six tabs on one row
  for (const k in names) {const b = button(names[k], () => go(k)); b.dataset.k = k; if (SHORT[k]) b.innerHTML = `<span class="wide">${names[k]}</span><span class="slim">${SHORT[k]}</span>`; $('modes').append(b);}
  F.tabs = Object.keys(names).slice(1); F.finds = [...(inj?.vammat || []).map(c => [c, 'Vamma', 'vaivat']), ...(dis?.sairaudet || []).map(c => [c, 'Sairaus', 'vaivat']), ...(skinD?.taudit || []).map(c => [c, 'Ihosairaus', 'vaivat']), ...(AC.length ? [[{id:'ika', n:'Ikääntyminen'}, 'Elintoiminto', 'keho']] : []), ...(skinD ? [[{id:'iho', n:'Ihon rakenne'}, 'Leikkauskuva', 'keho']] : []), ...(clips?.klipit || []).map(c => [c, 'Liike', 'liike']), ...Object.entries(DEMO).map(([id, d]) => [{id, n:d.n}, 'Elintoiminto', 'keho'])].map(([c, l, t]) => ({n:c.n, l, go:() => go(t, 0, c.id)}));
  panelMove(); panelBody(); panelCond(); go('rakenne', 1);
  Object.assign(F, {dragState:() => JSON.stringify({drag:drag && drag.d, clip:!!clip, posed, tab:F.tab}), probe:e => A.hit(e, null, true), loads:() => P.filter(p => want?.[p.k]).map(p => [p.en, want[p.k].a, shown[p.k][0]]), dur:() => clip ? (clip.f-1)/clip.fps0 : 1, joint:n => {const i = body.ix[n]; return new T.Vector3(...zup(M.pt(body.fk(body.q)[i], body.g[i].j[0]?.p || [0,-80,930]))).multiplyScalar(.01).toArray();}, runClip:id => runClip(clips.klipit.find(c => c.id === id)), runDemo, runCond:id => {const v = inj?.vammat.find(c => c.id === id); runCond(v || dis.sairaudet.find(c => c.id === id), null, !!v);}, free, set(o) {manual = {}; for (const k in o) for (const s of DOF[k] && !MID.includes(k) ? ['R', 'L'] : ['']) manual[k + s] = o[k]*(k[0] === 'f' ? 1 : D); dirtyPose = true; sync();}, seek(x) {t = x*clip.f/clip.fps0; play(false); poseClip(true);}, at(s) {play(false); let n = s*50; while (n-- > 0) {if (vital.blood) hearts(.02); } br = s*vital.rr/60; U.uBr.value = vital.depth*(.5 - .5*Math.cos(br*6.283)); A.wake();}, demoAt(x, id) {if (id) {mealId = drinkId = id; demo.on(); demo.gut ? foodNote() : urineNote();} x01 = x; wall = x*40; play(false); $('scrub').value = x; pct($('scrub')); $('now').textContent = demo.tick(x); A.wake(1);}, painAt(p) {go('kipu'); spot = p; panelPain(); return rank(p).map(o => o.c.n);}, clips, body, get last() {return last;}, get want() {return want;}, setLoad(k, a) {load = k; at = a || at; dirtyPose = true;}, stop, units});
  return F;
}
