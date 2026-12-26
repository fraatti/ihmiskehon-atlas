// Movement and muscle-force model. Units: mm, degrees in the UI, radians inside. Axes: +x body left, -y front, +z up.
// Joint axes, couplings, masses, muscle paths and strengths come from MyoSim (Apache-2.0), registered onto this body.
export const G9 = 9.81;
const M = { // 3x4 row-major affine helpers
  id: () => [1,0,0,0, 0,1,0,0, 0,0,1,0],
  mul(a, b) {const o = new Array(12); for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) o[r*4+c] = a[r*4]*b[c] + a[r*4+1]*b[4+c] + a[r*4+2]*b[8+c] + (c === 3 ? a[r*4+3] : 0); return o;},
  pt: (a, p) => [a[0]*p[0]+a[1]*p[1]+a[2]*p[2]+a[3], a[4]*p[0]+a[5]*p[1]+a[6]*p[2]+a[7], a[8]*p[0]+a[9]*p[1]+a[10]*p[2]+a[11]],
  inv(a) {const t = [a[3],a[7],a[11]], r = [a[0],a[4],a[8],a[1],a[5],a[9],a[2],a[6],a[10]]; return [r[0],r[1],r[2],-(r[0]*t[0]+r[1]*t[1]+r[2]*t[2]), r[3],r[4],r[5],-(r[3]*t[0]+r[4]*t[1]+r[5]*t[2]), r[6],r[7],r[8],-(r[6]*t[0]+r[7]*t[1]+r[8]*t[2])];},
  rot([x,y,z], th, [px,py,pz]) {
    const c = Math.cos(th), s = Math.sin(th), k = 1-c, r = [c+x*x*k, x*y*k-z*s, x*z*k+y*s, y*x*k+z*s, c+y*y*k, y*z*k-x*s, z*x*k-y*s, z*y*k+x*s, c+z*z*k];
    return [r[0],r[1],r[2],px-r[0]*px-r[1]*py-r[2]*pz, r[3],r[4],r[5],py-r[3]*px-r[4]*py-r[5]*pz, r[6],r[7],r[8],pz-r[6]*px-r[7]*py-r[8]*pz];
  }};
export {M};
const poly = (c, x) => {let v = 0; for (let i = c.length; i--;) v = v*x + c[i]; return v;};
const D = Math.PI/180;
export const DOF = { // name, limits (deg), sign shown to the user
  aE:['Käden nosto', 1, 145], aP:['Noston suunta: sivulle – eteen', -11, 108], aR:['Olkavarren kierto', -80, 57], eF:['Kyynärpään koukistus', 0, 130], pS:['Kämmenen kääntö', -88, 80], wF:['Ranteen koukistus', -45, 45], wD:['Ranteen taivutus sivulle', -10, 25], fF:['Sormet nyrkkiin', 0, 1],
  hF:['Lonkan koukistus', -30, 115], hA:['Lonkan loitonnus', -28, 45, -1], hR:['Lonkan kierto', -40, 40], kF:['Polven koukistus', -2, 120], nF:['Nilkan koukistus', -40, 30], tF:['Varpaat', -30, 30],
  sFE:['Selän taivutus eteen', -25, 75, -1], sLB:['Selän taivutus sivulle', -30, 30], sAR:['Selän kierto', -20, 20], hN:['Pään nyökkäys', -45, 45], hY:['Pään kierto', -75, 75], hT:['Pään kallistus', -35, 35]};
export const MID = ['sFE','sLB','sAR','hN','hY','hT'];
const CH = {arm:['aP','aE','aR','eF','pS','wD','wF','fF'], leg:['hF','hA','hR','kF','nF'], trunk:['sFE','sLB','sAR']};
const TS = [1/1.875, 1/1.8645, 1/1.1356]; // MyoSim spreads one lumbar coordinate over five coupled joints

export class Body {
  constructor(rig, mus) {
    this.g = rig.groups; this.ix = Object.fromEntries(this.g.map((g, i) => [g.n, i])); this.mus = mus; this.rest = {};
    for (const k of Object.keys(DOF)) for (const s of MID.includes(k) ? [''] : ['R','L']) this.rest[k+s] = rig.rest[k] || 0;
    this.q = {...this.rest}; const tot = this.g.reduce((a, g) => a + g.m, 0); this.g.forEach(g => {g.m *= 70/tot; g.j.forEach(j => {j.z = poly(j.c, this.rest[j.d]);});}); this.mass = 70;
    this.load = 0; this.at = 'hand'; this.root = M.id(); this.stand = true; this.balance = true; this.G = this.fk(this.q); this.prep();
  }
  lim(k) {const [, a, b, s] = DOF[k.replace(/[RL]$/, '')] || DOF[k], f = k[0] === 'f' ? 1 : D; return s < 0 ? [-b*f, -a*f] : [a*f, b*f];}
  set(k, v) {const b = DOF[k] ? k : k.slice(0, -1); if (!DOF[b]) return; const [lo, hi] = this.lim(k); this.q[k] = Math.min(Math.max(hi, this.rest[k]), Math.max(Math.min(lo, this.rest[k]), v));}
  fk(q) {
    const o = [];
    for (const g of this.g) {
      let t = g.p < 0 ? this.root : o[g.p];
      for (const j of g.j) {const v = poly(j.c, q[j.d]) - j.z; if (Math.abs(v) < 1e-7) continue; t = M.mul(t, j.t === 'r' ? M.rot(j.a, v, j.p) : [1,0,0,j.a[0]*v, 0,1,0,j.a[1]*v, 0,0,1,j.a[2]*v]);}
      o.push(t);
    } return o;
  }
  prep() {
    this.kids = this.g.map((_, i) => {const s = new Set([i]); this.g.forEach((g, k) => {if (s.has(g.p)) s.add(k);}); return s;});
    this.sole = {}; for (const [s, x] of [['R',-1],['L',1]]) this.sole[s] = [[78*x,-18,-3],[70*x,-165,-1],[95*x,-150,-1]];
    this.unit = []; const rs = this.rest;
    for (const [c, t] of Object.entries(this.mus)) for (const s of c === 'trunk' ? [''] : ['R','L']) for (const m of t.m) {
      const u = {...m, co:m.c, s: s || (m.n.endsWith('_l') ? 'L' : 'R'), ch: c + s, k:m.d.map(i => CH[c][i] + s), mid:m.d.map(i => t.mid[i]), half:m.d.map(i => t.half[i]), sc:m.d.map(i => c === 'trunk' ? TS[i] : 1), ex:m.e.map(e => [...e].map(Number))}; u.F *= c === 'leg' ? 1.4 : 1; /* a trained adult; the source model's legs are those of an average one */ if (c === 'trunk') u.F *= 1.9; // the source model's back is weaker than measured trunk extension strength
      u.b = m.n.replace(/_[rl]$/, ''); u.len0 = this.len(u, rs)[0]; this.unit.push(u);
    }
  }
  len(u, q) { // muscle-tendon length (m) and its derivatives dL/dq
    const n = u.k.length, pw = []; for (let i = 0; i < n; i++) {const x = Math.max(-1.05, Math.min(1.05, (q[u.k[i]]*u.sc[i] - u.mid[i])/u.half[i])), p = [1]; for (let j = 1; j < 7; j++) p[j] = p[j-1]*x; pw.push(p);}
    let L = 0; const dL = new Array(n).fill(0);
    for (let t = 0; t < u.ex.length; t++) {const e = u.ex[t]; let v = u.co[t]; for (let i = 0; i < n; i++) v *= pw[i][e[i]]; L += v;
      for (let i = 0; i < n; i++) {if (!e[i]) continue; let w = u.co[t]*e[i]; for (let j = 0; j < n; j++) w *= pw[j][j === i ? e[j]-1 : e[j]]; dL[i] += w/u.half[i]*u.sc[i];}}
    return [L, dL];
  }
  static fl(L, a, b) {if (L <= a || L >= b) return 0; const p = .5*(a+1), r = .5*(1+b); let x; if (L <= p) {x = (L-a)/(p-a); return .5*x*x;} if (L <= 1) {x = (1-L)/(1-p); return 1-.5*x*x;} if (L <= r) {x = (L-1)/(r-1); return 1-.5*x*x;} x = (b-L)/(b-r); return .5*x*x;}
  static fp(L, b, m) {const r = .5*(1+b); if (L <= 1) return 0; if (L <= r) {const x = (L-1)/(r-1); return m*.5*x*x;} return m*(.5+(L-r)/(r-1));}
  // Plants the feet: turns and moves the whole body so that the standing foot lies flat on the floor, and leans at the ankles to keep the centre of mass over the feet.
  plant() {
    const ix = this.ix;
    const run = () => {
      this.root = M.id(); let G = this.fk(this.q); const nor = {}, want = {};
      for (const s of 'RL') {const H = G[ix['foot'+s]]; nor[s] = [H[2], H[6], H[10]]; const h = Math.max(0, this.q['tF'+s] || 0); want[s] = [0, -Math.sin(h), Math.cos(h)];}
      const pit = s => Math.atan2(nor[s][1], nor[s][2]) - Math.atan2(want[s][1], want[s][2]);
      const put = f => {let a = 0; for (const s of f) a += pit(s)/f.length; const R = M.rot([1,0,0], a, [0,0,0]);
        // keep the heading: only tilt, then put the ankles back where they stood
        this.root = R; G = this.fk(this.q); const low = {}; for (const s of 'RL') low[s] = Math.min(...this.sole[s].map(p => M.pt(G[ix['foot'+s]], p)[2])); return low;};
const ang = Math.abs(pit('R') - pit('L'))/D; let low = put('RL'), f = 'RL';
      if (ang > 9 || Math.abs(low.R - low.L) > 22) {const a = put('R'), b = put('L'); f = a.R - a.L < b.L - b.R ? 'R' : 'L'; low = put(f);}
      const z = f.length === 2 ? Math.min(low.R, low.L) : low[f]; let dx = 0, dy = 0; for (const s of f) {const p = [78*(s === 'L' ? 1 : -1), -60, 40], w = M.pt(G[ix['foot'+s]], p); dx += (p[0]-w[0])/f.length; dy += (p[1]-w[1])/f.length;}
      this.root = M.mul([1,0,0,dx, 0,1,0,dy, 0,0,1,-z], this.root); this.on = [...f]; G = this.fk(this.q); let c = 0, m = 0, k = 0; for (const [i, p, w] of this.points()) {const y = M.pt(G[i], p); c += y[1]*w; k += y[0]*w; m += w;} return [c/m, k/m];
    };
    let c = run()[0];
    if (this.balance) {const y = -78 - 80*Math.min(1, Math.max(0, this.q.tFR + this.q.tFL)/.6), q0 = {R:this.q.nFR, L:this.q.nFL}; let a = 0; for (let i = 0; i < 5 && Math.abs(c - y) > 4; i++) {a += Math.max(-.12, Math.min(.12, (c - y)/950)); a = Math.max(-.6, Math.min(.6, a)); for (const s of this.on) {const [lo, hi] = this.lim('nF'+s); this.q['nF'+s] = Math.max(lo, Math.min(hi, q0[s] + a));} c = run()[0];} this.lean = q0;}
  }
  points() {
    const p = this.g.map((x, i) => [i, x.c, x.m]).filter(x => x[2] > 0), ix = this.ix;
    if (this.load) {if (this.at === 'back') p.push([ix.chest, [0,22,1398], this.load]); else for (const s of this.at === 'handR' ? 'R' : this.at === 'handL' ? 'L' : 'RL') p.push([ix['hand'+s], [(this.at === 'bar' ? 312 : 255)*(s === 'L' ? 1 : -1),-146,752], this.load/(this.at === 'hand' || this.at === 'bar' ? 2 : 1)]); /* one bar in both hands also pushes them apart: its weight hangs straight below the shoulders */}
    return p;
  }
  // Muscle forces for the current pose. near = {before:{q,root}, after:{q,root}, h} adds inertia from a recorded movement.
  solve(near) {
    const q = this.q, g = this.g, ix = this.ix, pts = this.points(); if (!near && this.stand) this.plant(); const G = this.G = this.fk(q);
    const W = pts.map(([i, p]) => M.pt(G[i], p)); let A0 = W.map(() => [0,0,0]);
    if (near) {const keep = this.root, at = x => {this.root = x.root; const H = this.fk(x.q); return pts.map(([i, p]) => M.pt(H[i], p));}, a = at(near.before), b = at(near.after); this.root = keep; A0 = W.map((w, i) => w.map((v, k) => (a[i][k] - 2*v + b[i][k])/(near.h*near.h)*1e-3));}
    let mt = 0; const c = [0,0,0], F = [0,0,0]; W.forEach((w, i) => {const m = pts[i][2]; mt += m; for (let k = 0; k < 3; k++) {c[k] += w[k]*m; F[k] += m*(A0[i][k] + (k === 2 ? G9 : 0));}}); this.com = c.map(v => v/mt); this.total = mt;
    const low = {}; for (const s of 'RL') low[s] = Math.min(...this.sole[s].map(p => M.pt(G[ix['foot'+s]], p)[2]));
    const on = near ? near.on || ['R','L'].filter(s => low[s] < 30) : this.stand ? this.on : []; this.feet = on; this.grfz = F[2]; const cop = {}; this.out = 0;
    if (on.length && F[2] > 20) {
      const z = [0,0]; W.forEach((w, i) => {const m = pts[i][2]; for (const k of [0,1]) z[k] += m*((A0[i][2] + G9)*w[k] - A0[i][k]*w[2]);}); z[0] /= F[2]; z[1] /= F[2];
      const mid = s => {const H = G[ix['foot'+s]], a = M.pt(H, this.sole[s][0]), b = M.pt(H, this.sole[s][1]); return [a, b, [(a[0]+b[0])/2, (a[1]+b[1])/2]];}; const T = on.map(mid); let h = [1], base = T[0][2];
      if (on.length === 2) {const a = T[0][2], b = T[1][2], d = [b[0]-a[0], b[1]-a[1]], t = Math.max(0, Math.min(1, ((z[0]-a[0])*d[0] + (z[1]-a[1])*d[1])/(d[0]*d[0]+d[1]*d[1] || 1))); h = [1-t, t]; base = [a[0]+d[0]*t, a[1]+d[1]*t];}
      const r = [z[0]-base[0], z[1]-base[1]];
      on.forEach((s, i) => {const [a, b, m] = T[i], L = Math.hypot(b[0]-a[0], b[1]-a[1]) || 1, u = [(b[0]-a[0])/L, (b[1]-a[1])/L], along = r[0]*u[0]+r[1]*u[1], side = -r[0]*u[1]+r[1]*u[0], A = Math.max(-L/2-45, Math.min(L/2+22, along)), S = Math.max(-34, Math.min(34, side)); this.out = Math.max(this.out, Math.hypot(along-A, side-S));
        cop[s] = {f:F.map(v => v*h[i]), p:M.pt(M.inv(G[ix['foot'+s]]), [m[0]+u[0]*A-u[1]*S, m[1]+u[1]*A+u[0]*S, 0])};});
    }
    this.grf = cop; const act = on.filter(s => cop[s]);
    const res = {}; this.joint = {};
    for (const s of ['','R','L']) for (const ch of s ? ['arm','leg'] : ['trunk']) {
      const ks = CH[ch].filter(k => k !== 'fF').map(k => k + s), Q = [];
      for (const k of ks) { // generalised gravity/floor torque by central differences of the potential
        const h = 1e-3, E = [1,-1].map(d => {const H = this.fk({...q, [k]:q[k]+d*h}); let v = 0; for (let n = 0; n < pts.length; n++) {const [i, p, m] = pts[n], w = M.pt(H[i], p), a = A0[n]; v -= m*(a[0]*w[0] + a[1]*w[1] + (a[2] + G9)*w[2]);} for (const f of act) {const w = M.pt(H[ix['foot'+f]], cop[f].p), a = cop[f].f; v += a[0]*w[0] + a[1]*w[1] + a[2]*w[2];} return v;}); Q.push((E[0]-E[1])/(2*h)*1e-3); this.joint[k] = -Q[Q.length-1];}
      const U = this.unit.filter(u => u.ch === ch + s), A = U.map(u => {
        const [L, dL] = this.len(u, q), n = u.r0 + (L-u.lt)/u.l0, r = ks.map(k => {const i = u.k.indexOf(k); return i < 0 ? 0 : -dL[i]*.95;}); u.L = L; u.ratio = Math.max(.3, u.r0 + (L-u.lt)/u.l0)/Math.max(.3, u.r0 + (u.len0-u.lt)/u.l0); u.act = u.F*Body.fl(n, u.lmin, u.lmax); u.pas = u.F*Body.fp(n - Math.max(0, u.r0 + (u.len0-u.lt)/u.l0 - 1.05), u.lmax, u.fp); /* no resting muscle is taut when standing */ u.r = r; r.forEach((x, i) => {Q[i] += x*u.pas;}); return r.map(x => x*u.act);});
      // min 1/2 sum(a^2) + w/2 |A a + Q|^2 with 0<=a<=1, solved exactly through its small dual with a damped Newton method
      const n = Q.length, w = ks.map(k => /^[ha]R/.test(k) ? .004 : /^(hA|pS|wD)/.test(k) || /^eF/.test(k) && q[k] < .21 ? .03 : /^wF/.test(k) ? .1 : /^(sLB|sAR)/.test(k) ? .4 : 6), /* ligaments and joint shape carry part of twisting and side loads */ y = this.dual?.[ch+s] || new Array(n).fill(0), a = new Float64Array(U.length), dotA = (i, y) => {let v = 0; const r = A[i]; for (let k = 0; k < n; k++) v += r[k]*y[k]; return v;};
      const phi = y => {let v = 0; for (let k = 0; k < n; k++) v += y[k]*y[k]/(2*w[k]) - y[k]*Q[k]; for (let i = 0; i < U.length; i++) {const t = -dotA(i, y); v += t <= 0 ? 0 : t < 1 ? t*t/2 : t - .5;} return v;};
      let R = Q.slice();
      for (let it = 0; it < 60; it++) {
        const H = [], g = new Array(n); for (let k = 0; k < n; k++) {H[k] = new Array(n).fill(0); H[k][k] = 1/w[k]; g[k] = y[k]/w[k] - Q[k];}
        for (let i = 0; i < U.length; i++) {const t = -dotA(i, y), r = A[i], c = a[i] = t <= 0 ? 0 : t < 1 ? t : 1; if (c) for (let k = 0; k < n; k++) {g[k] -= r[k]*c; if (c < 1) for (let m = 0; m < n; m++) H[k][m] += r[k]*r[m];}}
        if (Math.max(...g.map(Math.abs)) < 1e-4) break;
        const d = lin(H, g.map(v => -v)), f0 = phi(y), sl = d.reduce((x, v, k) => x + v*g[k], 0); let t = 1; while (t > 1e-4 && phi(y.map((v, k) => v + t*d[k])) > f0 + 1e-4*t*sl) t *= .5; for (let k = 0; k < n; k++) y[k] += t*d[k];
      }
      (this.dual ||= {})[ch+s] = y; for (let i = 0; i < U.length; i++) for (let k = 0; k < n; k++) R[k] += A[i][k]*a[i];
      if (ch === 'arm' && this.at === 'back' && this.load > 0) a.fill(0); /* the bar rests on the shoulders, the hands only steady it */
      U.forEach((u, i) => {u.a0 = u.a = a[i]; u.force = a[i]*u.act + u.pas;}); ks.forEach((k, i) => {res[k] = R[i];});
    }
    this.res = res; return this;
  }
  muscle(names, s) { // totals for one atlas muscle
    const U = this.unit.filter(u => u.s === s && names.includes(u.b)); if (!U.length) return null; let F = 0, f = 0, a = 0, r = 0, L = 0, L0 = 0;
    for (const u of U) {F += u.F; f += u.force; a += u.a*u.F; r += u.ratio*u.F; L += u.L; L0 += u.len0;} return {F, f, a:a/F, ratio:r/F, len:L/L0};
  }
}
const ADD = 'addmagDist addmagIsch addmagMid';
export const MAP = [[/adductor brevis/,'addbrev'],[/adductor longus/,'addlong'],[/adductor magnus/,ADD],[/adductor minimus/,ADD],[/long head of biceps femoris/,'bflh'],[/short head of biceps femoris/,'bfsh'],[/extensor digitorum longus/,'edl'],[/extensor hallucis longus/,'ehl'],[/flexor digitorum longus/,'fdl'],[/flexor hallucis longus/,'fhl'],
  [/lateral head of gastroc/,'gaslat'],[/medial head of gastroc/,'gasmed'],[/calcaneal tendon/,'gaslat gasmed soleus'],[/gluteus maximus/,'glmax1 glmax2 glmax3'],[/gluteus medius/,'glmed1 glmed2 glmed3'],[/gluteus minimus/,'glmin1 glmin2 glmin3'],[/gracilis/,'grac'],[/iliacus/,'iliacus'],[/fibularis brevis/,'perbrev'],[/fibularis longus/,'perlong'],[/piriformis/,'piri'],[/psoas/,'psoas'],
  [/rectus femoris/,'recfem'],[/sartorius/,'sart'],[/semimembranosus/,'semimem'],[/semitendinosus/,'semiten'],[/soleus/,'soleus'],[/tensor fasciae/,'tfl'],[/tibialis anterior/,'tibant'],[/tibialis posterior/,'tibpost'],[/vastus intermedius/,'vasint'],[/vastus lateralis/,'vaslat'],[/vastus medialis/,'vasmed'],
  [/clavicular part of deltoid/,'DELT1'],[/acromial part of deltoid/,'DELT2'],[/spinal part of deltoid/,'DELT3'],[/supraspinatus/,'SUPSP'],[/infraspinatus/,'INFSP'],[/subscapularis/,'SUBSC'],[/teres minor/,'TMIN'],[/teres major/,'TMAJ'],[/clavicular part of pectoralis/,'PECM1'],[/sternocostal part/,'PECM2'],[/abdominal part of pec/,'PECM3'],[/latissimus/,'LAT1 LAT2 LAT3'],[/coracobrachialis/,'CORB'],
  [/long head of triceps/,'TRIlong'],[/lateral head of triceps/,'TRIlat'],[/medial head of triceps/,'TRImed'],[/anconeus/,'ANC'],[/supinator/,'SUP'],[/long head of biceps brachii/,'BIClong'],[/short head of biceps brachii/,'BICshort'],[/^brachialis/,'BRA'],[/brachioradialis/,'BRD'],[/carpi radialis longus/,'ECRL'],[/carpi radialis brevis/,'ECRB'],[/extensor carpi ulnaris/,'ECU'],[/flexor carpi radialis/,'FCR'],[/flexor carpi ulnaris/,'FCU'],[/palmaris longus/,'PL'],[/pronator teres/,'PT'],[/pronator quadratus/,'PQ'],
  [/flexor digitorum superficialis/,'FDS2 FDS3 FDS4 FDS5'],[/flexor digitorum profundus/,'FDP2 FDP3 FDP4 FDP5'],[/^extensor digitorum$/,'EDC2 EDC3 EDC4 EDC5'],[/extensor digiti minimi/,'EDM'],[/extensor indicis/,'EIP'],[/extensor pollicis longus/,'EPL'],[/extensor pollicis brevis/,'EPB'],[/flexor pollicis longus/,'FPL'],[/abductor pollicis longus/,'APL'],[/opponens pollicis/,'OP'],
  [/rectus abdominis/,'rect_abd'],[/iliocostalis lumborum/,'IL_*'],[/longissimus thoracis/,'LTp*'],[/quadratus lumborum/,'QL_*'],[/multifidus/,'MF_*'],[/external oblique/,'EO*'],[/internal oblique/,'IO*']];

function lin(H, b) { // small dense solve with pivoting
  const n = b.length; H = H.map((r, i) => [...r, b[i]]);
  for (let c = 0; c < n; c++) {let p = c; for (let r = c+1; r < n; r++) if (Math.abs(H[r][c]) > Math.abs(H[p][c])) p = r; [H[c], H[p]] = [H[p], H[c]]; const d = H[c][c] || 1e-9; for (let r = c+1; r < n; r++) {const f = H[r][c]/d; if (f) for (let k = c; k <= n; k++) H[r][k] -= f*H[c][k];}}
  const x = new Array(n); for (let i = n-1; i >= 0; i--) {let v = H[i][n]; for (let k = i+1; k < n; k++) v -= H[i][k]*x[k]; x[i] = v/(H[i][i] || 1e-9);} return x;
}
