// Cycling: a bike whose measures can be changed, and a rider who is fitted to it by inverse kinematics each time a measure changes.
// The bike is measured from the bottom bracket: f forwards, u upwards, x to the rider's left (mm). In the body forwards is -y.
import {M} from './liike.js';
import {OTE, handle} from './ote.js';
const D = Math.PI/180, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), V = (a, b, k = 1) => a.map((v, i) => v + k*b[i]), len = a => Math.hypot(...a), unit = a => {const l = len(a) || 1; return a.map(v => v/l);};
export const N = 48, FPS = 72; // one turn of the crank in 48 pictures: 90 turns a minute at normal speed

/* Frames in the size that fits this body (166 cm). Stack, reach, angles and chainstays are middle values of published geometry tables, st: seat tube, one: how much one size changes [stack, reach, seat tube].
   E: elbow angle the rider settles in, lean: the limits of the trunk (deg from upright), knee: smallest knee angle that the saddle is set to.
   crank: about a fifth of the inside leg of this body (757 mm; Martin and Spirduso 2001 found most power at a fifth of the leg). Common 170 mm cranks belong to longer legs and would fold the knee to 122 degrees at the top.
   Saddle and crank together come to 96-97 % of the leg from the hip (829 mm), as on 50 riders (Holliday and Swart 2022: 97.1 +- 2.2 %), and the knee stays inside what was measured on 16 riders (Clancy 2023, fig. 2, mean 112 and two standard deviations about 6 at the top). */
export const TYPES = {
  maantie:{n:'Maantiepyörä', stack:540, reach:376, st:470, sta:73.5, hta:72, cs:415, drop:72, rake:47, wheel:338, tyre:14, stem:90, rise:-6, spacer:10, tj:30, bar:'drop', q:150, E:19, one:[20,7,25], knee:33, crank:155, color:'#b23a2e'},
  gravel:{n:'Gravel', stack:560, reach:380, st:470, sta:73.5, hta:71.6, cs:429, drop:72, rake:49, wheel:351, tyre:21, stem:70, rise:-6, spacer:20, tj:45, bar:'gravel', q:154, E:19, one:[17,7,25], knee:33, crank:155, color:'#5f7350'},
  maasto:{n:'Maastopyörä', stack:605, reach:420, st:410, sta:75, hta:68, cs:434, drop:60, rake:44, wheel:368, tyre:29, stem:55, rise:10, spacer:10, tj:110, bar:'flat', q:172, E:25, one:[10,22,40], fork:1, knee:34, crank:155, color:'#2f6d86'},
  kaupunki:{n:'Kaupunkipyörä', stack:690, reach:356, st:470, sta:71, hta:68, cs:465, drop:65, rake:55, wheel:350, tyre:20, stem:60, rise:35, spacer:30, tj:240, bar:'swept', q:160, E:30, one:[25,20,50], knee:37, crank:155, color:'#3c4a57'},
  aika:{n:'Aika-ajopyörä', stack:490, reach:405, st:470, sta:78, hta:72, cs:410, drop:75, rake:45, wheel:338, tyre:13, stem:70, rise:0, spacer:10, tj:25, bar:'aero', q:146, E:92, one:[25,14,25], knee:33, crank:155, color:'#40474b'}
};
export const SIZES = {'-2':'Liian pieni', '0':'Sopiva', '2':'Liian iso'};
export const START = {type:'maantie', size:0, sh:null, sf:0, bh:0, br:0, crank:null, knees:0, grip:'kahvat', map:55};
/* Left half of each handlebar from the middle of the clamp [x, f, u], and the place [p] and direction [a, towards the index finger] of the grip. */
const BARS = {
  drop:{path:[[0,0,0],[165,0,2],[196,14,2],[208,45,2],[210,72,-18],[210,80,-52],[211,62,-92],[212,25,-118],[213,-30,-124]], hood:1, grips:{kahvat:[[205,100,19],[-.08,.94,.33]], alaote:[[211.5,48,-104],[0,.80,.60]]}},
  gravel:{path:[[0,0,0],[180,0,4],[214,14,4],[226,42,4],[231,66,-16],[238,72,-48],[247,56,-84],[256,22,-108],[264,-32,-114]], hood:1, grips:{kahvat:[[225,99,19],[-.05,.94,.33]], alaote:[[251,42,-96],[-.17,.80,.57]]}},
  flat:{path:[[0,0,0],[45,4,4],[110,8,16],[365,-34,34]], grips:{kahvat:[[312,-25.5,30.5],[-.985,.162,-.07]]}},
  swept:{path:[[0,0,0],[60,18,0],[150,34,30],[222,8,46],[262,-50,58],[288,-150,34]], grips:{kahvat:[[277,-108,44],[-.25,.94,.22]]}},
  aero:{path:[[0,0,0],[150,0,0],[190,20,0],[200,60,0],[203,130,6]], aero:1, grips:{kahvat:[[52,292,112],[0,.34,.94]]}, pad:[88,-12,58]}
};

/* the whole bike from its measures; s: the settings of the user */
export function bike(s) {
  const t = TYPES[s.type], k = +s.size, stack = t.stack + k*t.one[0], reach = t.reach + k*t.one[1], st = t.st + k*t.one[2], hta = (t.hta + k*.25)*D, sta = t.sta*D, wheel = t.wheel, bb = wheel - t.drop;
  const up = [-Math.cos(hta), Math.sin(hta)], top = [reach, stack], cut = (u) => [top[0] + (top[1]-u)/Math.tan(hta), u], ax = [cut(t.drop)[0] + t.rake/Math.sin(hta), t.drop], rear = [-Math.sqrt(t.cs**2 - t.drop**2), t.drop];
  const hl = Math.max(75, (t.fork ? 100 : t.bar === 'swept' ? 170 : 120) + k*18), head = [top[0] - up[0]*hl, top[1] - up[1]*hl], sp = t.spacer, base = [top[0] + up[0]*(sp + 20), top[1] + up[1]*(sp + 20)];
  const stem = [base[0] + t.stem*Math.cos(t.rise*D) + s.br, base[1] + t.stem*Math.sin(t.rise*D) + s.bh]; // clamp of the handlebar; the sliders move it straight forwards and up
  const post = [st + 45, st + 45 + (t.fork ? 300 : 260)]; // lowest and highest saddle on this frame: the clamp needs room above the seat tube, and a 350 mm seat post has to stay about 10 cm in the frame
  return {t, k, stack, reach, st, hta, sta, wheel, bb, top, head, up, tt:[[top[0] - up[0]*(t.bar === 'swept' ? 70 : 35), top[1] - up[1]*(t.bar === 'swept' ? 70 : 35)], [-Math.cos(sta)*(st - t.tj), Math.sin(sta)*(st - t.tj)]], base, ax, rear, stem, post, crank:s.crank ?? t.crank, bar:BARS[t.bar], wb:ax[0] - rear[0], seatTop:[-Math.cos(sta)*st, Math.sin(sta)*st], toe:Math.hypot(ax[0], ax[1]) - wheel};
}

/* measured movement of the ankle: mean of 16 people (Clancy 2023, fig. 2), dorsiflexion in degrees at the crank angle a from the top; three harmonics, largest difference 1 degree */
const AN = [[0.43,0],[7.94,0.92],[-1.92,2.46],[0.52,-0.9]];
export const ankle = a => AN.reduce((v, [c, s], i) => v + c*Math.cos(i*a) + s*Math.sin(i*a), 0);
const SOLE = [90, -160, -25], SIT = [[40,-91,793],[58,-62,777],[62,-50,767],[60,-42,765]], RAMUS = [[29,-84,766],[29,-96,767],[24,-100,768],[14,-108,777],[13,-129,788]]; // RAMUS: the branches further forward, which take the weight when the pelvis tilts forwards; axle of the pedal under the ball of the left foot; underside of the left sit bone and the branch in front of it

function solve(H, b) { // small dense system
  const n = b.length, m = H.map((r, i) => [...r, b[i]]); for (let c = 0; c < n; c++) {let p = c; for (let r = c+1; r < n; r++) if (Math.abs(m[r][c]) > Math.abs(m[p][c])) p = r; [m[c], m[p]] = [m[p], m[c]]; const d = m[c][c] || 1e-9; for (let r = 0; r < n; r++) if (r !== c) {const f = m[r][c]/d; for (let k = c; k <= n; k++) m[r][k] -= f*m[c][k];}} return m.map((r, i) => r[n]/(r[i] || 1e-9));
}
function fit(x, res, h, its, tol = 1e-3) { // damped least squares with a numeric Jacobian
  let r = res(x), e = r.reduce((a, v) => a + v*v, 0), lam = 1e-4; const n = x.length;
  for (let it = 0; it < its; it++) {
    const J = x.map((_, i) => {const z = [...x]; z[i] += h[i]; return res(z).map((v, k) => (v - r[k])/h[i]);}), g = J.map(j => -j.reduce((a, v, k) => a + v*r[k], 0)), A = J.map(a => J.map(b => a.reduce((s, v, k) => s + v*b[k], 0))); let ok = false, de = 0;
    for (let q = 0; q < 8 && !ok; q++) {const d = solve(A.map((a, i) => a.map((v, j) => i === j ? v*(1 + lam) + 1e-9 : v)), g), z = x.map((v, i) => v + d[i]), rz = res(z), ez = rz.reduce((a, v) => a + v*v, 0); if (ez < e) {de = e - ez; x = z; r = rz; e = ez; lam = Math.max(lam/6, 1e-9); ok = true;} else lam *= 8;}
    if (!ok || de < tol) break;
  } return {x, e, r};
}

export class Rider {
  constructor(body) {this.b = body; this.path = {}; for (const n of ['footL', 'handL', 'shinL', 'chest', 'ulnaL', 'humL']) {const L = []; for (let i = body.ix[n]; i >= 0; i = body.g[i].p) L.unshift(i); this.path[n] = L;} this.arm = null; this.hold = [body.g[body.ix.footL].j[0].p, body.g[body.ix.thighL].j[0].p, body.g[body.ix.humL].j[0].p, body.g[body.ix.shinL].j[2].p, body.g[body.ix.ulnaL].j[0].p, body.g[body.ix.handL].j[0].p];}
  chain(n, q, root) { // only the bones from the pelvis to the end asked for
    const g = this.b.g, out = {}; let t = root; for (const i of this.path[n]) {for (const j of g[i].j) {let v = 0; for (let k = j.c.length; k--;) v = v*q[j.d] + j.c[k]; v -= j.z; if (Math.abs(v) > 1e-9) t = M.mul(t, j.t === 'r' ? M.rot(j.a, v, j.p) : [1,0,0,j.a[0]*v, 0,1,0,j.a[1]*v, 0,0,1,j.a[2]*v]);} out[g[i].n] = t;} return out;
  }
  /* s: settings, face: 'muscle' or 'skin' (the grip differs by a few millimetres). Returns the clip {k, f, q, r}, the bike and the angles. */
  fit(s, face = 'muscle') {
    const {b} = this, B = bike(s), t = B.t, H = [], rest = b.rest, hip0 = this.hold[1], note = {}, X = t.q/2 + 50, hz = [.0001,.0001,.0001,.0001]; let sh = s.sh; const auto = sh === null || sh === undefined;
    const world = ([x, f, u]) => [x, -f, u + B.bb];
    const seat = (h, tilt, list) => { // the pelvis on the saddle: tilted forwards by tilt, one side down by list
      const R = M.rot([1,0,0], tilt, [0,0,0]), low = SIT.map(p => M.pt(R, p)).reduce((a, p) => p[2] < a[2] ? p : a), deep = Math.min(low[2], ...RAMUS.map(p => M.pt(R, p)[2])), P = world([0, -Math.cos(B.sta)*h - 30 + s.sf, Math.sin(B.sta)*h]), top = P[2] + 16; // 16 mm of pressed tissue between bone and saddle
      R[7] = P[1] - low[1]; R[11] = top - deep; return list ? M.mul(M.rot([0,1,0], list, [0, P[1], top - 16]), R) : R;
    };
    const pedal = a => world([X, Math.sin(a)*B.crank, Math.cos(a)*B.crank]);
    let dip = 0, hard = false; // dip: extra pointing of the foot round the lowest part of the stroke when the saddle is too high
    const leg = (a, root, x0, k0) => { // hip and knee that put the ball of the foot on the pedal with the toes forwards, when the ankle moves as measured
      const P = pedal(a), nf = (ankle(a) - dip*((1 - Math.cos(a))/2)**3)*D, q = {...rest, tFL:0}; let kneeFix = null, best = null; const kneeX = s.knees*(s.knees < 0 ? 26 : 34);
      const run = (free, x) => fit(x, v => {q.hFL = v[0]; q.hAL = v[1]; q.hRL = v[2]; if (free) {q.kFL = v[3]; q.nFL = nf;} else {q.kFL = kneeFix; q.nFL = v[3];} const G = this.chain('footL', q, root), p = M.pt(G.footL, SOLE), o = [p[0]-P[0], p[1]-P[1], p[2]-P[2]]; if (kneeX) {const k = M.pt(G.shinL, this.hold[3]), m = k0(a); o.push((k[0] - m - kneeX)*.9, G.footL[1]*25);} else o.push(G.footL[1]*8, (M.pt(G.shinL, this.hold[3])[0] - 104)*.3); /* the knee goes straight up and down over the foot, which may turn a few degrees */ if (free) o.push(Math.max(0, v[3] - 150*D, -v[3])*3000); else o.push(Math.max(0, -42*D - v[3], v[3] - 25*D)*3000); return o;}, hz, 12);
      const off = o => Math.hypot(o.r[0], o.r[1], o.r[2]), F = 10*D; best = run(true, x0); for (const g of [[100,0,0,110],[60,0,0,60],[120,5,5,140]]) {if (off(best) < 3 && best.x[3] > 0) break; const o = run(true, g.map(v => v*D)); if (o.x[3] > 0 && (off(o) < off(best) || best.x[3] < 0)) best = o;} let x = best.x, nF = nf; if (x[3] < F || off(best) > 3) {kneeFix = F; let o = null; for (const g of [[...x.slice(0, 3), nf], [...x0.slice(0, 3), nf - 8*D], [38*D, 0, 0, nf - 20*D]]) {const z = run(false, g); if (!o || z.e < o.e) o = z; if (off(o) < .5) break;} if (off(o) < off(best) + .3 || x[3] < F) {best = o; nF = o.x[3]; x = [o.x[0], o.x[1], o.x[2], F]; hard = true;}}
      const miss = off(best); return {x, nF, miss};
    };
    const lap = (h, tilt, rock) => {const L = []; hard = false; let x = [60*D, 0, 0, 80*D], bad = 0; const mid = this.mid; for (let i = 0; i < N; i++) {const a = i/N*2*Math.PI, r = seat(h, tilt, -rock*Math.cos(a)), o = leg(a, r, x, mid); x = o.x; bad = Math.max(bad, o.miss); L.push({...o, root:r});} return {L, bad:hard ? 99 : bad};};
    const lean2 = L => {const tilt = Math.min(.55*L, 32*D); return {tilt, bend:tilt - L};}; // share of the pelvis and the lower back in the lean of the trunk: a modelling choice. Tilted further, the pelvis would bring the buttocks over the edge of the saddle
    const at = i => ((i % N) + N) % N, knees = W => {let a = 0, z = 9; W.L.forEach((o, i) => {a = Math.max(a, o.x[3]); z = Math.min(z, o.x[3]);}); return [z/D, a/D];};

    /* 1. arms and trunk: the trunk leans until the elbow has the angle of the riding position */
    const grip = B.bar.grips[s.grip] || B.bar.grips.kahvat, hd = handle(face, 'L'), C = B.stem; let G0, pad; const move = k => {C[0] = C0[0] + k*s.br; C[1] = C0[1] + k*s.bh; G0 = world([grip[0][0], C[0] + grip[0][1], C[1] + grip[0][2]]); pad = B.bar.pad && world([B.bar.pad[0], C[0] + B.bar.pad[1], C[1] + B.bar.pad[2]]);}, ga = unit([grip[1][0], -grip[1][1], grip[1][2]]), C0 = [C[0] - s.br, C[1] - s.bh]; move(1);
    const setSaddle = tilt => { // the saddle height that gives the knee angle of the type
      let a = 480, z = 720; for (let i = 0; i < 13; i++) {const h = (a + z)/2, o = leg(170*D, seat(h, tilt, 0), [35*D, 0, 0, 35*D], null); if (o.x[3] > t.knee*D && o.miss < 3) a = h; else z = h;} return Math.round(a/5)*5;
    };
    const Emax = 125, kn = s.knees; s = {...s, knees:0}; let Emin = 3;
    const arms = (h, L0) => {let o = reach1(h, L0); for (const d of [12, -12, 24]) {if (o.miss < 1.5 && o.turn < 3) break; const z = reach1(h, L0 + d*D); if (z.cost < o.cost - 1) o = z;} return o;}, reach1 = (h, L0) => {
      const q = {...rest}, Q = {drop:[45,72,-30,19,-60,-12,4], gravel:[48,70,-30,19,-60,-12,4], flat:[55,60,-45,28,10,-20,2], swept:[25,35,-25,35,-55,-10,4], aero:[70,85,-20,92,-60,0,6]}[t.bar].map(v => v*D), E = (s.grip === 'alaote' && B.bar.grips.alaote ? 28 : t.E)*D;
      const wide = [9, 9, 9, 0, 7, 16, 14], lim = [[-.5,145],[-11,115],[-88,58],[Emin,Emax],[-93,85],[-55,55],[-30,24]].map(l => l.map(v => v*D));
      const set = v => {const {tilt, bend} = lean2(v[0]); q.sFE = bend; ['aEL','aPL','aRL','eFL','pSL','wFL','wDL'].forEach((k, i) => {q[k] = v[i+1];}); return seat(h, tilt, 0);};
      const res = v => {const r = set(v), G = this.chain('handL', q, r), p = M.pt(G.handL, hd.p), a = V(M.pt(G.handL, V(hd.p, hd.ax, 100)), p, -1).map(x => x/100), o = [p[0]-G0[0], (p[1]-G0[1])*(pad ? .06 : 1), p[2]-G0[2], ...[0,1,2].map(i => (a[i] - ga[i])*130)];
        for (let i = 0; i < 7; i++) {o.push((v[i+1] - (i === 3 ? E : Q[i]))*(i === 3 ? 26 : wide[i])); const [lo, hi] = lim[i]; o.push(Math.max(0, lo - v[i+1], v[i+1] - hi)*2500);} const [lo, hi] = LEAN[t.bar]; o.push(Math.max(0, lo*D - v[0], v[0] - hi*D)*2500);
        if (pad) {const e = M.pt(G.ulnaL, this.hold[4]); o.push((e[0] - pad[0] - 14)*.2, (e[1] - pad[1] - 22)*.05, (e[2] - pad[2] - 48)*.3);} return o;};
      const o = fit([L0, ...Q], res, Array(8).fill(1e-4), 40, 1e-4), r = set(o.x), G = this.chain('handL', q, r); return {L:o.x[0], at:M.pt(G.handL, hd.p), ax:V(M.pt(G.handL, V(hd.p, hd.ax, 100)), M.pt(G.handL, hd.p), -1).map(x => x/100), ext:pad ? (p => [p[0] - G0[0], G0[1] - p[1], p[2] - G0[2]])(M.pt(G.handL, hd.p)) : null, cost:o.e, x:o.x.slice(1), miss:Math.hypot(o.r[0], o.r[1], o.r[2]), turn:Math.hypot(o.r[3], o.r[4], o.r[5])/130/D, root:r, sh:M.pt(G.humL, this.hold[2]), el:M.pt(G.ulnaL, this.hold[4])};
    };
    let L = {drop:47, gravel:44, flat:38, swept:18, aero:68}[t.bar]*D, A = null; if (sh === null || sh === undefined) {sh = setSaddle(lean2(L).tilt); for (let i = 0; i < 2; i++) {A = arms(sh, A ? A.L : L); sh = setSaddle(lean2(A.L).tilt);}} const wish = sh; sh = clamp(sh, B.post[0], B.post[1]); if (sh !== wish) note.post = sh > wish ? 'low' : 'high'; let part = 1; const far = () => A.miss > (pad ? 20 : 3.5) || A.turn > 12;
    const settle = l => {A = arms(sh, l); while (far() && part > 0 && (s.br || s.bh)) {part = Math.max(0, +(part - .2).toFixed(1)); move(part); note.hand = true; A = arms(sh, L);} // the hands cannot hold a bar that is out of reach: it stays where they still can
    while (far() && Math.abs(s.sf) > 1) {s.sf *= .5; note.hand = true; A = arms(sh, L);} while (far() && sh > B.post[0] + 10) {sh -= 10; note.hand = true; A = arms(sh, A.L);}}; settle(A ? A.L : L); if (auto) for (let i = 0; i < 4; i++) {const w = clamp(setSaddle(lean2(A.L).tilt), B.post[0], B.post[1]); if (w === sh) break; sh = w; settle(A.L);}
    /* 2. legs. A saddle so high that the knee would open past 30 degrees is met by rocking the pelvis from side to side */
    const {tilt, bend} = lean2(A.L); this.mid = null; let W = lap(sh, tilt, 0), rock = 0, still = knees(W);
    const redo = () => {dip = 0; W = lap(sh, lean2(A.L).tilt, rock); while (still[0] < 27 && (W.bad > 2 || knees(W)[0] < 16) && dip < 24) {dip += 3; W = lap(sh, lean2(A.L).tilt, rock);}};
    if (still[0] < 27) {rock = clamp((27 - still[0])*.45, 0, 7)*D; Emin = 14; settle(A.L); redo();} while (W.bad > 2 && sh > B.post[0] && knees(W)[1] < 130) {sh -= 5; note.reach = true; settle(A.L); redo();}
    while ((knees(W)[1] > 135 || W.L.some(o => o.x[0] > 128*D) || W.bad > 2) && sh < B.post[0] + 230 && !note.reach) {sh += 10; note.deep = true; settle(A.L); redo();}
    /* 3. the rows of the clip: the right leg does what the left one did half a turn earlier */
    let slip = 0, arm = null; const grasp = () => {slip = 0; arm = W.L.map(() => A.x); if (!rock) return; let v = A.x; const w = [9, 9, 9, 3, 7, 16, 14]; W.L.forEach((o, i) => { // hands stay on the bar when the pelvis rocks
      const q = {...rest, sFE:lean2(A.L).bend, sLB:-rock*Math.cos(i/N*2*Math.PI)}, res = v => {['aEL','aPL','aRL','eFL','pSL','wFL','wDL'].forEach((k, j) => {q[k] = v[j];}); const G = this.chain('handL', q, o.root), p = M.pt(G.handL, hd.p), a = V(M.pt(G.handL, V(hd.p, hd.ax, 100)), p, -1).map(x => x/100); return [(p[0]-A.at[0])*2.5, (p[1]-A.at[1])*2.5, (p[2]-A.at[2])*2.5, ...[0,1,2].map(j => (a[j] - A.ax[j])*130), ...v.map((x, j) => (x - A.x[j])*Math.max(1.5, w[j]*.15)), Math.max(0, 2*D - v[3])*2500];};
      const z = fit(v, res, Array(7).fill(1e-4), i ? 8 : 40, 1e-3); v = arm[i] = z.x; slip = Math.max(slip, Math.hypot(z.r[0], z.r[1], z.r[2])/2.5);}); const raw = arm; arm = raw.map((_, i) => A.x.map((_, j) => {let v = 0; for (let m = -N/2; m < N/2; m++) {let k = 1; for (let h = 1; h < 4; h++) k += 2*Math.cos(2*Math.PI*h*m/N); v += raw[at(i + m)][j]*k/N;} return v;}));} // three harmonics keep the wrists calm
    grasp(); while (slip > 4.5 && sh > B.post[0]) {sh -= 10; note.hand = true; rock = dip = 0; settle(A.L); W = lap(sh, lean2(A.L).tilt, 0); still = knees(W); rock = clamp((27 - still[0])*.45, 0, 7)*D; redo(); grasp();}
    if (dip) note.point = true;
    if (kn) {const m = W.L.map(o => {const q = {...rest, hFL:o.x[0], hAL:o.x[1], hRL:o.x[2], kFL:o.x[3], nFL:o.nF}; return M.pt(this.chain('shinL', q, o.root).shinL, this.hold[3])[0];}); s.knees = kn; this.mid = a => m[at(Math.round(a/2/Math.PI*N))]; W = lap(sh, lean2(A.L).tilt, rock);}
    const pitch = A.L, look = clamp(pitch/D - (t.bar === 'aero' ? 22 : 12), 0, 45)*D, K = ['hF','hA','hR','kF','nF','tF','aE','aP','aR','eF','pS','wF','wD','fF'], k = [...K.flatMap(n => [n + 'L', n + 'R']), 'sFE','sLB','sAR','hN','hY','hT'], q = [], r = [], R1 = 10/D;
    for (let i = 0; i < N; i++) {const l = W.L[i], o = W.L[at(i + N/2)], a = i/N*2*Math.PI, ls = -rock*Math.cos(a); for (const [n, j] of [['hF',0],['hA',1],['hR',2],['kF',3]]) q.push(l.x[j]*R1, o.x[j]*R1); q.push(l.nF*R1, o.nF*R1, 0, 0); arm[i].forEach((v, j) => q.push(v*R1, arm[at(i + N/2)][j]*R1)); q.push(8.5*R1*D, 8.5*R1*D);
      q.push(lean2(A.L).bend*R1, ls*R1, 0, -look*R1, 0, 0);
      const m = l.root, th = Math.acos(clamp((m[0] + m[5] + m[10] - 1)/2, -1, 1)), S = 2*Math.sin(th) || 1, ax = th < 1e-6 ? [0,0,0] : [(m[9]-m[6])/S*th*1000, (m[2]-m[8])/S*th*1000, (m[4]-m[1])/S*th*1000]; r.push(...ax, m[3], m[7], m[11]);}
    /* 4. angles as they are measured on a cyclist: trunk from the hip joint to the shoulder joint against the ground, hip between the thigh and the same line at the top of the stroke */
    const hp = M.pt(A.root, hip0), v = V(A.sh, hp, -1), trunk = Math.atan2(v[2], Math.hypot(v[0], v[1]) && -v[1])/D, hipA = W.L.map(o => {const G = this.chain('shinL', {...rest, hFL:o.x[0], hAL:o.x[1], hRL:o.x[2], kFL:o.x[3]}, o.root), kp = M.pt(G.shinL, this.hold[3]), h = M.pt(o.root, hip0), u = unit(V(kp, h, -1)), w = unit([0, v[1], v[2]]); return Math.acos(clamp(u[1]*w[1] + u[2]*w[2], -1, 1))/D;}), kk = knees(W), bdc = W.L[N/2].x[3]/D;
    const crotch = 757, tt = B.tt[0][1]*.45 + B.tt[1][1]*.55 + B.bb + 16; // crotch of this body and the middle of the top tube, both above the ground
    return {k, f:N, fps:FPS, q, r, bike:B, sh, sf:s.sf, pads:B.bar.pad ? A.el : null, ext:A.ext, info:{part, bh:C[1] - C0[1], br:C[0] - C0[0], sh, knee:kk, bdc, still, hip:Math.min(...hipA), hipMax:Math.max(...hipA), trunk, elbow:A.x[3]/D, rock:rock/D, spine:-lean2(A.L).bend/D, neck:look/D, wrist:A.x[5]/D, note, miss:{foot:Math.max(...W.L.map(o => o.miss)), hand:(pad ? 0 : A.miss) + slip, ext:A.miss, turn:A.turn}, stand:crotch - tt, toe:B.toe - (B.crank + 80), ankle:[Math.min(...W.L.map(o => o.nF))/D, Math.max(...W.L.map(o => o.nF))/D]}};
  }
}
const LEAN = {drop:[25,72], gravel:[25,72], flat:[15,68], swept:[0,60], aero:[45,82]};

/* ---------- muscle electricity ----------
   Envelopes read from figure 2 of Pouliquen 2021 (CC BY 4.0): 12 trained cyclists, five steps of power, a value every 10 degrees from the top of the stroke, per cent of the highest value the muscle reached in the whole test. */
const EMG = {VL:[[14,16,18,19,19,20,20,18,16,15,12,8,5,3,2,1,1,1,1,1,2,2,2,1,1,2,1,2,2,2,2,2,4,5,7,10],[20,22,24,25,25,24,23,22,18,14,12,8,5,3,2,1,1,1,1,1,2,2,2,1,1,2,3,3,3,3,3,4,5,7,11,16],[26,27,28,27,27,27,25,22,21,17,15,12,5,3,2,1,1,1,1,1,2,2,2,1,1,2,3,3,3,3,4,5,6,10,17,22],[31,31,33,32,30,29,26,24,22,17,15,12,5,3,2,1,1,1,1,1,2,2,2,1,1,2,3,3,4,4,5,6,8,12,17,25],[36,38,37,35,34,32,30,26,22,16,14,10,5,3,2,1,1,1,1,1,2,2,2,2,3,4,4,5,6,6,7,9,12,16,22,30]],VM:[[18,20,21,22,23,23,22,21,19,17,14,9,5,3,2,2,1,1,2,2,2,3,3,3,3,2,2,1,1,2,2,3,3,5,9,14],[26,27,28,30,31,30,29,27,24,22,18,14,5,3,2,2,1,1,2,2,2,3,3,3,3,2,2,1,1,2,2,3,5,9,15,22],[29,30,31,32,33,32,32,29,26,22,18,14,10,4,2,2,1,1,2,2,2,3,3,3,3,2,2,1,1,2,2,3,5,9,20,25],[34,35,36,37,36,33,31,29,26,22,18,14,10,4,2,2,1,1,2,2,2,3,3,3,3,2,2,1,1,2,2,3,5,10,19,28],[40,42,41,40,39,37,34,30,26,19,16,12,7,5,4,3,3,3,2,2,2,3,3,3,3,2,2,3,3,3,5,8,12,18,26,34]],RF:[[8,8,8,7,5,4,4,3,3,2,2,2,2,1,1,1,1,1,1,1,1,1,1,3,2,3,3,4,4,4,5,6,6,7,6,6],[13,13,12,10,8,6,5,3,3,4,3,3,2,1,1,1,1,1,1,1,1,1,1,3,4,4,6,6,6,7,8,8,9,10,9,10],[18,18,17,14,10,7,5,5,4,4,3,3,2,1,1,1,1,1,1,1,1,1,1,2,3,4,7,8,9,10,12,14,14,15,15,16],[22,23,21,17,13,9,6,5,4,4,4,3,2,1,1,1,1,1,1,1,1,1,1,2,3,4,8,10,12,15,17,20,20,20,20,21],[31,31,29,22,17,12,8,5,4,4,4,3,2,1,1,1,1,1,1,2,2,3,3,4,7,10,15,19,20,22,24,27,28,28,28,28]],GM:[[2,3,4,5,6,7,7,8,7,6,5,3,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2],[2,3,5,6,8,9,10,10,10,8,7,4,3,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2],[3,4,5,7,9,11,12,12,11,9,8,6,3,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2],[4,6,7,10,12,14,16,17,16,13,11,9,4,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3],[8,10,13,17,20,22,23,22,20,15,14,8,4,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,3,5]],BF:[[3,4,4,5,5,6,6,7,8,10,11,13,14,13,11,10,9,8,5,3,3,3,3,2,2,3,2,1,1,1,1,1,1,2,3,2],[4,5,6,7,7,8,9,10,11,14,15,16,17,17,15,13,12,9,7,4,4,4,4,3,2,3,2,1,1,1,1,1,1,2,3,4],[5,5,6,7,8,9,10,12,14,17,18,20,21,21,18,17,16,12,9,6,6,6,5,5,4,3,2,2,3,3,3,1,1,2,3,4],[6,6,7,8,9,10,12,14,17,20,21,22,25,26,25,22,20,16,10,7,7,7,7,6,6,5,4,3,3,3,3,1,1,2,3,4],[7,9,10,11,12,14,17,20,22,26,28,30,30,30,29,26,24,19,13,9,9,9,8,7,6,5,4,3,3,3,3,2,2,3,4,5]],GasM:[[2,2,1,1,2,3,4,6,10,16,21,25,35,35,33,27,22,18,12,9,7,7,6,4,3,3,2,1,2,2,1,1,2,2,1,2],[2,2,1,2,2,3,5,8,12,17,21,32,35,36,35,31,25,20,14,9,7,7,6,4,3,3,2,1,2,2,1,1,2,2,1,2],[2,2,1,2,4,5,8,11,14,19,23,27,32,36,36,33,27,23,16,12,10,9,7,5,3,3,2,1,2,2,1,1,2,2,1,2],[2,2,1,2,4,5,6,11,17,21,23,27,33,38,38,34,31,22,18,14,12,11,10,7,5,4,2,1,2,2,1,1,2,2,1,2],[2,2,3,4,5,8,11,15,19,23,25,29,33,38,38,36,33,26,20,15,14,12,10,7,5,4,2,1,2,2,1,1,2,2,1,2]],GasL:[[2,3,3,4,6,8,10,12,13,15,16,17,15,12,7,4,3,2,3,5,6,8,6,5,4,3,3,2,2,3,2,3,2,2,2,2],[2,3,4,5,7,9,11,13,16,18,19,20,17,13,8,5,3,2,3,5,7,8,6,5,4,3,3,2,2,3,2,3,2,2,2,2],[3,3,4,6,9,11,13,16,18,20,22,21,19,16,12,8,4,3,3,5,6,6,6,5,4,3,3,2,2,3,3,3,2,2,3,3],[3,4,5,7,10,12,15,18,20,22,22,22,20,18,12,8,5,3,3,5,6,7,7,6,5,4,3,2,2,3,3,3,3,3,3,3],[4,5,6,10,13,16,18,20,23,25,26,25,21,18,12,7,5,4,4,6,6,7,7,7,6,4,4,3,3,3,3,3,3,3,3,3]],TA:[[8,7,7,5,3,3,4,4,4,4,4,4,4,3,3,2,3,2,2,3,2,2,3,2,3,3,4,5,7,8,10,12,12,12,11,10],[9,8,7,5,3,3,4,4,4,4,4,4,4,3,3,2,3,2,4,4,3,3,3,3,4,5,6,8,9,10,12,14,14,14,13,11],[10,8,7,4,3,3,4,4,4,4,4,4,4,3,3,2,3,2,4,6,4,4,4,5,5,6,8,10,13,16,17,19,19,19,17,13],[13,9,7,4,3,3,4,4,4,4,4,4,4,3,3,2,3,4,7,8,8,8,7,8,8,9,12,15,16,18,20,22,24,25,22,17],[14,8,6,4,3,3,4,4,4,4,4,4,4,4,5,5,6,9,12,12,13,13,13,13,13,14,16,19,20,22,25,28,29,28,24,19]]};
const WATT = [150, 200, 250, 300, 350], MUS = [['VL', 'Ulompi reisilihas', /vastus lateralis/], ['VM', 'Sisempi reisilihas', /vastus medialis/], ['RF', 'Suora reisilihas', /rectus femoris/], ['GM', 'Iso pakaralihas', /gluteus maximus/], ['BF', 'Kaksipäinen reisilihas, pitkä pää', /long head of .*biceps femoris/], ['GasM', 'Kaksoiskantalihas, sisempi pää', /medial head of .*gastrocnemius/], ['GasL', 'Kaksoiskantalihas, ulompi pää', /lateral head of .*gastrocnemius/], ['TA', 'Etummainen säärilihas', /tibialis anterior/]];
export const emgAt = (m, step, a) => {const L = EMG[m][step], x = ((a/D/10) % 36 + 36) % 36, i = Math.floor(x), w = x - i; return (L[i]*(1-w) + L[(i+1) % 36]*w)/100;};

/* ---------- the saddle ---------- */
// Half width and top of the saddle, f mm forwards from the sit bones. PRESS in ydin.js has the same width: there the soft tissue gives way to the saddle.
const st3 = (a, b, x) => {x = clamp((x - a)/(b - a), 0, 1); return x*x*(3 - 2*x);};
export const NOSE = 15.5, seatW = (f, rear) => (NOSE + (rear - NOSE)*(1 - st3(4, 92, f)))*Math.sqrt(Math.max(0, 1 - (Math.max(0, -12 - f)/52)**2)), REAR = {drop:70, gravel:71, flat:72, swept:80, aero:66};

export function press(x, f, u, rear, thigh, side) { // the same as press() in ydin.js, for the tests: what belongs to the pelvis goes up on the saddle, what belongs to the thigh beside it, and between them the way goes round the edge
  const w = seatW(f, rear), sm = d => .5*(d + Math.sqrt(d*d + 256)), near = st3(-90, -64, f), t = st3(.35, .85, thigh), ta = Math.min(1, 2*t), tb = Math.max(0, 2*t - 1);
  const a = x*side, we = 17 + (Math.max(w, 17) - 17)*st3(-105, -65, u), b = near*(1 - st3(3, 14, u))*st3(-330, -230, u)*(1 - st3(230, 300, f)), X = x + (side*(a + (we + 7 + sm(a - we - 7) - a)*b) - x)*ta;
  const e = Math.abs(X), c = near*(1 - st3(212, 240, f))*Math.max((1 - st3(w + 3, w + 18, e))*(1 - tb), (1 - st3(w + 1, w + 7, e))*st3(-110, -40, u)); return [X, f, u < 14 ? u + (1.5 + 12.5/(1 + (14 - u)/12.5) - u)*c : u];
}
export const loin = (x, y, thigh) => thigh*(1 - (1 - st3(8, 26, Math.abs(x)))*st3(640, 690, y)); // the crotch goes with the pelvis
export function lie(x, y, z, thigh, turn) { // body at rest (x, height, forwards): the outer genitals turn forwards round the pubic arch, as they lie in front of a seated body
  const k = (1 - st3(26, 44, Math.abs(x)))*(1 - st3(752, 800, y))*st3(100, 128, z)*(1 - st3(.3, .65, thigh))*turn, a = y - 782, b = z - 122, c = Math.cos(k), d = Math.sin(k); return [x, 782 + a*c + b*d, 122 + b*c - a*d];
}

/* ---------- the bike as a picture ---------- */
export function drawn(T, scene, U = null) {
  const S = .01, g = new T.Group(); g.visible = false; scene.add(g);
  const mat = {frame:new T.MeshStandardMaterial({metalness:.35, roughness:.42}), dark:new T.MeshStandardMaterial({color:'#15191b', metalness:.2, roughness:.7}), steel:new T.MeshStandardMaterial({color:'#b9c1c1', metalness:.85, roughness:.32}), wire:new T.LineBasicMaterial({color:'#aeb8b8', transparent:true, opacity:.55})};
  if (U) for (const m of Object.values(mat)) { // the cut plane cuts the bike too: what is seen of the inside is painted as a flat cut face
    if (m.isMeshStandardMaterial) m.side = T.DoubleSide; m.onBeforeCompile = s => {s.uniforms.uPl = U.uPl; s.uniforms.uCut = U.uCut; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPy;').replace('#include <project_vertex>', '#include <project_vertex>\nvPy = (modelMatrix*vec4(transformed, 1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPy; uniform vec4 uPl; uniform float uCut;').replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif (uCut > .5 && uCut < 1.5 && dot(vPy, uPl.xyz) > uPl.w) discard;'); if (m.isMeshStandardMaterial) s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'if (uCut > .5 && uCut < 1.5 && !gl_FrontFacing) {outgoingLight = diffuseColor.rgb*.42 + .035;}\n#include <opaque_fragment>');};
  }
  const v3 = ([x, f, u], b = 0) => new T.Vector3(x*S, (u + b)*S, f*S), Y = new T.Vector3(0,1,0), X = new T.Vector3(1,0,0);
  let crank = null, wheels = [], pedals = [], cur = null, place = null;
  const tube = (a, b, r0, r1 = r0, n = 24) => {const d = b.clone().sub(a), c = new T.CylinderGeometry(r1*S, r0*S, d.length(), n, 1); c.applyQuaternion(new T.Quaternion().setFromUnitVectors(Y, d.normalize())); const m = a.clone().add(b).multiplyScalar(.5); return c.translate(m.x, m.y, m.z);};
  const curve = (L, r, n = L.length*6) => join([new T.TubeGeometry(new T.CatmullRomCurve3(L, false, 'centripetal'), n, r*S, 14), ...[L[0], L.at(-1)].map(p => new T.SphereGeometry(r*S, 14, 8).translate(p.x, p.y, p.z))]), box = (w, h, d, x, y, z) => new T.BoxGeometry(w*S, h*S, d*S).translate(x*S, y*S, z*S);
  const join = L => {const P = [], N = [], I = []; for (const o of L) {const b = P.length/3; P.push(...o.attributes.position.array); N.push(...o.attributes.normal.array); if (o.index) for (const i of o.index.array) I.push(i + b); else for (let i = 0; i < o.attributes.position.count; i++) I.push(b + i); o.dispose();} const q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute(P, 3)); q.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); q.setIndex(I); return q;};
  const mesh = (L, m, to) => {if (!L.length) return; const o = new T.Mesh(join(L), m); o.castShadow = o.receiveShadow = true; to.add(o); return o;};
  const mir = f => [-1, 1].map(f);
  function seat(B, c, rear) { // a closed shell: wide behind for the sit bones, a narrow nose, a shallow groove in the middle, hollow underneath
    const F = [], C = 40, P = [], I = []; for (let i = 0; i <= 8; i++) F.push(-12 - 51.98*Math.cos(i/8*Math.PI/2)); for (let f = 0; f <= 190; f += 9.5) F.push(f); for (let i = 1; i <= 6; i++) F.push(190 + 22*Math.sin(i/6*Math.PI/2));
    for (const f of F) {const tip = Math.sqrt(Math.max(.004, 1 - (Math.max(0, f - 190)/22.1)**2)), w = Math.max(.5, seatW(f, rear))*tip, tail = f < -30 ? Math.sqrt(Math.min(1, seatW(f, rear)/(.75*rear))) : 1, top = 5*st3(-15, -62, f) - 7*st3(150, 212, f), deep = (22 + 9*st3(20, 110, f))*(.45 + .55*tip)*(.6 + .4*st3(-63, -30, f)), groove = 4*st3(-50, -20, f)*(1 - st3(120, 170, f));
      for (let i = 0; i < C; i++) {const a = i/C*2*Math.PI, x = Math.sign(Math.cos(a))*Math.abs(Math.cos(a))**.62*w, k = Math.sin(a), u = k >= 0 ? top - deep*.55*(1 - k**.5) - groove*Math.exp(-((x/9)**2)) : top - deep*.55 - deep*.45*Math.min(1, -k*3.2) + deep*.38*st3(.35, 1, -k)*st3(-63, -42, f)*(1 - st3(185, 206, f)); P.push(x*S, (c[1] + top - deep*.4 + (u - top + deep*.4)*(.15 + .85*tail) + B.bb)*S, (c[0] + f)*S);}}
    for (let q = 0; q < F.length - 1; q++) for (let i = 0; i < C; i++) {const a = q*C + i, b = q*C + (i+1) % C; I.push(a, b, a + C, b, b + C, a + C);}
    for (const [q, d] of [[0, 1], [F.length - 1, 0]]) {const m = P.length/3; let y = 0; for (let i = 0; i < C; i++) y += P[(q*C + i)*3 + 1]/C; P.push(0, y, (c[0] + F[q])*S); for (let i = 0; i < C; i++) {const a = q*C + i, b = q*C + (i+1) % C; d ? I.push(m, b, a) : I.push(m, a, b);}}
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
  }
  function build(c, grip) {
    for (const o of [...g.children]) g.remove(o); g.traverse(o => o.geometry?.dispose()); for (const o of trash.splice(0)) o.dispose();
    const B = cur = c.bike, t = B.t, bb = B.bb, W = p => v3(p.length === 2 ? [0, ...p] : p, bb), fr = [], dk = [], st = []; mat.frame.color.set(t.color); g.position.set(0, 0, 0);
    const [ttF, ttR] = B.tt, hl = (k) => [B.top[0] - B.up[0]*k, B.top[1] - B.up[1]*k], low = Math.hypot(B.top[0] - B.head[0], B.top[1] - B.head[1]), R = t.fork ? 1.15 : 1;
    fr.push(tube(W(B.head), W(B.top), 22), tube(W(ttR), W(ttF), 15*R), tube(W([0,0]), W(hl(low - 32)), 20*R), tube(W([0,0]), W(B.seatTop), 16.5), tube(W([-36,0,0]), W([36,0,0]), 22));
    const ax = t.fork ? 74 : 62; mir(e => fr.push(tube(W([e*32,-8,0]), W([e*ax, ...B.rear]), 10, 8, 8), tube(W([e*14, ttR[0] - 12, ttR[1] - 12]), W([e*ax, ...B.rear]), 7.5, 7, 8)));
    const crown = [B.head[0] - B.up[0]*14, B.head[1] - B.up[1]*14], mid = [crown[0]*.45 + B.ax[0]*.55, crown[1]*.45 + B.ax[1]*.55]; (t.fork ? dk : fr).push(tube(W([-ax+8, ...crown]), W([ax-8, ...crown]), 15)); mir(e => {if (t.fork) {st.push(tube(W([e*(ax-8), ...crown]), W([e*(ax-8), ...mid]), 16)); dk.push(tube(W([e*(ax-8), ...mid]), W([e*ax, ...B.ax]), 21, 17));} else fr.push(tube(W([e*(ax-14), ...crown]), W([e*ax, ...B.ax]), 13, 8, 8));});
    /* saddle, post, stem and handlebar */
    const h = c.sh, sd = [-Math.cos(B.sta)*h - 30 + c.sf, Math.sin(B.sta)*h], po = [-Math.cos(B.sta)*(h - 52), Math.sin(B.sta)*(h - 52)], rear = REAR[t.bar], ps = po[0] - sd[0]; dk.push(tube(W(B.seatTop), W(po), 13.6), box(56, 15, 32, 0, B.bb + po[1] + 1, po[0]), seat(B, sd, rear));
    st.push(...mir(e => curve([[e*24, -46, -17], [e*23, -34, -36], [e*22, Math.min(-12, ps - 24), -47], [e*22, ps, -48], [e*20, Math.max(92, ps + 24), -46], [e*12, 128, -34], [e*7, 158, -20]].map(([x, f, u]) => W([x, sd[0] + f, sd[1] + u])), 3.5, 40))); place = [sd[0]*S, (sd[1] + B.bb)*S, rear, .6 + Math.max(0, c.r[0]/1000)];
    dk.push(tube(W(B.top), W([B.base[0] + B.up[0]*18, B.base[1] + B.up[1]*18]), 17), tube(W(B.base), W(B.stem), 17, 16), tube(W([-24, ...B.stem]), W([24, ...B.stem]), 21));
    const H = p => W([p[0], p[1] + B.stem[0], p[2] + B.stem[1]]), bar = B.bar, tape = t.bar === 'drop' || t.bar === 'gravel'; for (const e of [-1, 1]) {const m = L => L.map(p => H([p[0]*e, p[1], p[2]])); (tape ? dk : st).push(curve(m(bar.path), tape ? 14 : 12.5)); const G = bar.grips.kahvat, along = (k, x = 0, f = 0, u = 0) => [G[0][0] + G[1][0]*k + x, G[0][1] + G[1][1]*k + f, G[0][2] + G[1][2]*k + u];
      if (bar.hood) {const L = m([along(-48), along(38), along(56, 0, 0, 14)]); dk.push(tube(L[0], L[1], 14, 14), tube(L[1], L[2], 14, 11)); st.push(curve(m([along(50, 0, 0, -6), along(62, 0, 0, -45), along(40, 0, 0, -100)]), 5, 6));} else if (bar.aero) {const [ex, x, eu] = c.ext, gx = 52 + ex, gu = 112 + eu; dk.push(curve(m([[62 + ex,-40,34],[60 + ex,110,34],[gx + 1,225 + x,38],[gx,266 + x,gu - 62],[gx,275 + x,gu - 47],[gx,309 + x,gu + 47]]), 13.5, 24)); const E = c.pads, q = new T.BoxGeometry(.95, .22, 1.1).applyMatrix4(new T.Matrix4().makeRotationZ(e*.0)); dk.push(q.translate(E[0]*e*S - e*.1, E[2]*S - .5, -E[1]*S + .45)); const a = v3([E[0]*e*.9, -E[1] + 45, E[2] - 55]), b = H([e*82, 0, 0]); dk.push(tube(a, b, 9, 11, 8));}
      else {const L = m([along(-66), along(66)]); dk.push(tube(L[0], L[1], 15.5, 15.5));}}
    /* chain, cog and the turning parts */
    const ring = t.fork ? 66 : t.bar === 'swept' ? 78 : 98, cog = 36, cx = -44; for (const e of [1, -1]) dk.push(tube(W([cx, -4, e*ring]), W([cx, B.rear[0], B.rear[1] + e*cog]), 3.2, 3.2, 5)); st.push(tube(W([cx - 4, ...B.rear]), W([cx + 6, ...B.rear]), cog, cog, 20)); mesh(fr, mat.frame, g); mesh(dk, mat.dark, g); mesh(st, mat.steel, g);
    crank = new T.Group(); crank.position.y = bb*S; g.add(crank); const q = t.q/2, l = B.crank, cd = [new T.TorusGeometry(ring*S, .035, 6, 40).rotateY(Math.PI/2).translate(cx*S, 0, 0), ...[0,1,2,3].map(i => new T.BoxGeometry(.05, .16, (ring*2 - 4)*S).rotateX(i*Math.PI/4 + .4).translate(cx*S, 0, 0))], cs = mir(e => box(13, l + 26, 26, e*(q - 8), e*l/2, 0)); cs.push(tube(new T.Vector3(-q*S, 0, 0), new T.Vector3(q*S, 0, 0), 11), ...mir(e => tube(new T.Vector3(e*(q - 8)*S, e*l*S, 0), new T.Vector3(e*(q + 95)*S, e*l*S, 0), 5, 5, 8))); mesh(cd, mat.dark, crank); mesh(cs, mat.steel, crank);
    pedals = mir(e => {const p = new T.Group(); p.userData.e = e; mesh([box(88, 14, 14, 0, -5, 36), box(88, 14, 14, 0, -5, -36), box(12, 14, 72, 38, -5, 0), box(12, 14, 72, -38, -5, 0), box(20, 12, 66, 0, -6, 0)], mat.dark, p); g.add(p); return p;});
    wheels = [B.rear, B.ax].map((a, i) => {const w = new T.Group(), ty = t.tyre, r = B.wheel, rim = r - 2*ty - 5; w.position.copy(W(a)); const k = [], hub = tube(new T.Vector3(-ax*S, 0, 0), new T.Vector3(ax*S, 0, 0), 8), hb = tube(new T.Vector3(-.3, 0, 0), new T.Vector3(.3, 0, 0), i ? 16 : 22); mesh([new T.TorusGeometry((r - ty)*S, ty*S, 14, 84).rotateY(Math.PI/2)], mat.dark, w); const rg = new T.TorusGeometry(rim*S, 1, 8, 84), pa = rg.attributes.position; {const deep = t.bar === 'aero' ? 26 : 8; for (let j = 0; j < pa.count; j++) {const x = pa.getX(j), y = pa.getY(j), z = pa.getZ(j), an = Math.atan2(y, x), d = Math.hypot(x, y) - rim*S; const rr = (rim - deep + 6)*S + d*deep*S; pa.setXYZ(j, Math.cos(an)*rr, Math.sin(an)*rr, z*(ty*.72)*S);} rg.computeVertexNormals();} mesh([rg.rotateY(Math.PI/2)], t.bar === 'aero' ? mat.dark : mat.steel, w); mesh([hub, hb], mat.steel, w);
      for (let j = 0; j < 20; j++) {const an = j/20*2*Math.PI, bn = an + (j%2 ? .5 : -.5), s = j%4 < 2 ? .27 : -.27; k.push(s, Math.cos(bn)*.16, Math.sin(bn)*.16, 0, Math.cos(an)*rim*S, Math.sin(an)*rim*S);} const lg = new T.BufferGeometry(); lg.setAttribute('position', new T.Float32BufferAttribute(k, 3)); w.add(new T.LineSegments(lg, mat.wire)); g.add(w); return w;});
    g.traverse(o => o.geometry && trash.push(o.geometry));
  }
  const trash = [], ax = new T.Vector3(), one = new T.Matrix4(), gear = () => cur.t.fork ? 2 : cur.t.bar === 'swept' ? 2.25 : 2.75;
  const press = on => {if (U?.uSat) on && place ? U.uSat.value.set(...place) : U.uSat.value.set(0, 0, 0, 0);};
  return {g, build, hide() {g.visible = false; press(false);}, turn(a, foot) { // a: angle of the left crank from the top, forwards
    if (!cur) return; g.visible = true; press(true); crank.rotation.x = a; for (const w of wheels) w.rotation.x = a*gear(); for (const p of pedals) {const e = p.userData.e, b = a + (e < 0 ? Math.PI : 0); p.position.set(e*(cur.t.q/2 + 50)*S, (cur.bb + Math.cos(b)*cur.crank)*S, Math.sin(b)*cur.crank*S); const m = foot(e); p.rotation.x = Math.atan2(m[9], m[5]);}
  }, points() {const B = cur, L = []; for (const a of [B.rear, B.ax]) for (let i = 0; i < 8; i++) L.push([0, -(a[0] + Math.cos(i*Math.PI/4)*B.wheel), a[1] + B.bb + Math.sin(i*Math.PI/4)*B.wheel]); return L;}, count() {let n = 0; g.traverse(o => {if (o.isMesh) n += (o.geometry.index?.count || 0)/3;}); return n;}};
}

/* ---------- sources ---------- */
const PM = (t, i) => ({t, u:'https://pubmed.ncbi.nlm.nih.gov/' + i + '/'}), PC = (t, i) => ({t, u:'https://pmc.ncbi.nlm.nih.gov/articles/PMC' + i + '/'}), Q = {
  emg:PC('Pouliquen ym. 2021, Front Sports Act Living (lihassähkö eri tehoilla, CC BY 4.0)', 7988189), kul:PC('Clancy ym. 2023, Sci Rep (nivelkulmat 16 pyöräilijältä, CC BY 4.0)', 10700567), silva:PC('da Silva ym. 2016, Eur J Appl Physiol (kulmat ja lihasten ajoitus, CC BY 4.0)', 4983295), ohje:PC('Holliday ja Swart 2022 (50 pyöräilijän ajoasento ja suositusten kooste, CC BY 4.0)', 9219349),
  bini:PM('Bini ym. 2011, Sports Med (satulan korkeus ja polvi)', 21615188), eri:PM('Ericson ja Nisell 1987 (polvilumpion kuormitus)', 3628491), john:PC('Johnston ym. 2017 (polvikipu ja pyörän säädöt, katsaus)', 5717478), selka:PC('Streisfeld ym. 2016 (alaselkäkipu ja ajoasento, katsaus)', 5315261), kasi:PM('Patterson ym. 2003 (käsien hermo-oireet pitkällä matkalla)', 12860549), kahva:PC('Tangon aiheuttama hermopinne, tapauksia', 7656046), koko:PM('Priego Quesada ym. 2019 (849 pyöräilijän kysely sovituksesta)', 30556469), geo:{t:'Geometriataulukoita: Bike Insights', u:'https://bikeinsights.com/'}, geo2:{t:'Geometriataulukoita: Geometry Geeks', u:'https://geometrygeeks.bike/'}
};
const PRE = {ok:['Sopivat säädöt', {}], matala:['Satula liian matala', {dsh:-60}], korkea:['Satula liian korkea', {dsh:30}], sisaan:['Polvet sisään', {knees:-1}], ulos:['Polvet ulos', {knees:1}], pitka:['Tanko kaukana ja matalalla', {bh:-60, br:50}]};
const TRUNK = {maantie:[30, 45, 'kilpa-ajo'], gravel:[40, 50, 'kuntoajo'], maasto:[40, 60, 'kunto- ja rento ajo'], kaupunki:null, aika:null};

/* ---------- the movement in the app ----------
   c: {T, A, body, el, button, chips, fi, srcs, face, redraw, frame, $} */
export function cycling(c) {
  const {T, el, chips, fi, $} = c, rider = new Rider(c.body), pic = drawn(T, c.A.scene, c.A.U); let S = {...START}, now = null, base = null, view = '', clip = null, step = 0, ui = {}, due = 0, metAt = 0, units = null, preset = 'ok';
  const cm = (v, d = 1) => fi(v/10, d) + ' cm', deg = v => fi(Math.round(v)) + '°';
  function solve() {
    view = c.face(); base = {}; const ask = {...S, type:S.type}; now = rider.fit(ask, view); for (const k of ['k', 'f', 'q', 'r', 'fps']) clip[k] = now[k]; clip.fps0 = now.fps; pic.build(now); if (S.sh === null) S.sh = now.sh; S.sh = now.sh; S.crank = now.bike.crank; S.bh = now.info.bh; S.br = now.info.br; S.sf = now.sf;
  }
  const ideal = {}; const right = () => ideal[[S.type, S.crank, S.grip, view].join()] ||= rider.fit({...START, type:S.type, crank:S.crank, grip:S.grip}, view); // the same bike in the fitting size with the fitting set-up
  function again(whole) {solve(); fill(); c.redraw(); if (whole) c.frame();}
  const later = () => {if (!due) due = requestAnimationFrame(() => {due = 0; if (clip) {solve(); fill(true); c.redraw();}});};
  const SL = [['sh', 'Satulan korkeus', 5, () => [now.bike.post[0], Math.min(now.bike.post[1], 720)], v => cm(v)], ['sf', 'Satula eteen tai taakse', 5, () => [-30, 30], v => (v > 0 ? '+' : v < 0 ? '−' : '') + cm(Math.abs(v))], ['bh', 'Ohjaustangon korkeus', 5, () => [-60, 60], v => (v > 0 ? '+' : v < 0 ? '−' : '') + cm(Math.abs(v))], ['br', 'Kurotus', 5, () => [-50, 60], v => (v > 0 ? '+' : v < 0 ? '−' : '') + cm(Math.abs(v))], ['crank', 'Kammen pituus', 2.5, () => [145, 180], v => fi(v, v % 1 ? 1 : 0) + ' mm']];
  function sliders() {
    const d = el('div', 'pyosl'); d.id = 'pyosl'; ui.sl = {}; for (const [k, n, st, , f] of SL) {const l = el('label', 'sl'), i = el('input'), o = el('output'); Object.assign(i, {type:'range', step:st}); i.dataset.k = k; l.append(el('span', '', n), o, i); i.oninput = () => {S[k] = +i.value; preset = ''; press(); later();}; i.onchange = () => setTimeout(fill, 60); ui.sl[k] = [i, o, f]; d.append(l);}
    const l = el('label', 'sl'), i = el('input'), o = el('output'); Object.assign(i, {type:'range', min:0, max:4, step:1, value:step}); l.append(el('span', '', 'Teho (lihassähkö)'), o, i); i.oninput = () => {step = +i.value; pct(i); o.textContent = WATT[step] + ' W'; metAt = 0; c.redraw();}; ui.w = [i, o]; d.append(l); return d;
  }
  const pct = i => i.style.setProperty('--p', (i.value - i.min)/(i.max - i.min)*100 + '%'), press = () => ui.pre && [...ui.pre.children].forEach((b, i) => b.setAttribute('aria-pressed', Object.keys(PRE)[i] === preset));
  function reset(keep) {S = {...START, type:S.type, size:S.size, crank:S.crank, grip:TYPES[S.type].bar === 'drop' || TYPES[S.type].bar === 'gravel' ? S.grip : 'kahvat'}; if (!keep) preset = 'ok';}
  function use(k) {preset = k; reset(true); const p = PRE[k][1]; if (p.dsh) {solve(); S.sh = now.sh + p.dsh;} Object.assign(S, Object.fromEntries(Object.entries(p).filter(([n]) => n !== 'dsh'))); again();}

  /* what the numbers mean, only from sources that were read */
  function notes() {
    const i = now.info, L = [], t = TYPES[S.type], b = right().info, use = new Set(), say = (h, x, ...s) => {L.push([h, x]); s.forEach(k => use.add(k));}, aero = t.bar === 'aero', hands = ['kasi', 'kahva'];
    if (i.note.hand) say('Kädet eivät yltäneet', 'Säätö pysähtyi kohtaan, jossa kädet yltävät vielä tankoon.');
    if (i.note.reach) say('Jalka ei yllä', `Näin korkealta jalka ei yllä polkimelle. Satula jäi ${cm(i.sh)} korkeudelle.`);
    if (i.note.deep) say('Satula ei laske enempää', `Tätä matalammalla polvi tai lonkka koukistuisi ylhäällä yli mallin rajan. Satula jäi ${cm(i.sh)} korkeudelle.`); else if (i.note.post === 'low') say('Satula ei laske enempää', 'Rungon satulaputki on tähän liian pitkä.'); if (i.note.post === 'high') say('Satula ei nouse enempää', 'Satulatolppa loppuu kesken tällä rungolla.');
    if (i.knee[0] > 44) say('Satula on matalalla', `Polvi jää alhaallakin ${deg(i.knee[0])} koukkuun ja koukistuu ylhäällä ${deg(i.knee[1])}. Matala satula lisää polvilumpion puristusta reisiluuta vasten.`, 'bini', 'eri');
    else if (i.knee[0] < 28) say('Satula on korkealla', `Polvi ojentuu ${deg(i.knee[0])} kulmaan.${i.rock > 1 ? ` Lantio keinuu mallissa ${deg(i.rock)} puolelta toiselle, jotta jalka yltää. Keinunnan määrä on arvio.` : ''}${i.note.point ? ' Myös nilkka ojentuu.' : ''} Korkea satula lisää polvessa säären eteenpäin vetävää voimaa, ja sitä epäillään yhdeksi syyksi polven ulkosivun kipuun.`, 'john');
    if (S.knees < 0) say('Polvet painuvat sisään', 'Polvi kulkee noin 3 cm jalan linjan sisäpuolella. Polvikipuisilla pyöräilijöillä polvi kulki useammin sisempänä kuin kivuttomilla. Näyttö on heikko, eikä syytä ja seurausta ole erotettu.', 'john');
    if (S.knees > 0) say('Polvet osoittavat ulos', 'Polvi kulkee noin 3 cm jalan linjan ulkopuolella. Suuri polvea ulospäin taivuttava vääntö on yhdistetty polven etuosan kipuun. Näyttö on heikko.', 'john');
    if (i.knee[1] > 119.5 && i.knee[0] <= 44) say('Kampi on pitkä tälle jalalle', `Polvi koukistuu ylhäällä ${deg(i.knee[1])}, kun mitatuilla pyöräilijöillä kulma oli noin 106–118°. Lyhyempi kampi avaa polvea ja lonkkaa.`, 'kul');
    if (i.hip < 50 && !aero) say('Lonkka menee ahtaaksi', `Lonkan kulma on ylhäällä ${deg(i.hip)}. Suositus on 55–65°.`, 'ohje');
    if (!aero && (i.trunk < 38 || i.trunk < b.trunk - 6)) say('Vartalo on matalalla', `Vartalo on ${deg(i.trunk)} vaakatasosta. Matala tanko pyöristää alaselkää. Selkäkipuisilla pyöräilijöillä alaselkä oli mittauksissa pyöreämpi kuin kivuttomilla. Myös pää kallistuu enemmän taakse, mutta niskan kuormasta emme löytäneet mittausta.`, 'selka');
    if (aero) say('Aika-ajoasento', 'Kyynärvarret lepäävät tuilla ja vartalo on lähes vaakasuorassa. Kädet eivät kanna painoa kuten tavallisella tangolla. Selkä pyöristyy ja pää kallistuu taakse selvästi enemmän kuin maantiepyörällä.');
    if (!aero && i.elbow < 12) say('Kyynärpäät ovat lähes suorina', 'Kurotus on pitkä. Suositus on 20–30° koukkua.', 'ohje');
    if (preset === 'pitka' || !aero && (i.br > 25 || i.bh < -30)) say('Kädet ja hermot', 'Pitkällä ajomatkalla käden pinne voi ärsyttää kyynär- ja keskihermoa. 600 kilometrin ajossa 23:lla 25 pyöräilijästä oli käsissä tunto- tai lihasoireita. Tutkijat neuvoivat vaihtamaan otetta usein, käyttämään hanskoja ja sovittamaan pyörän.', ...hands);
    if (!aero && i.elbow > 48) say('Asento on ahdas', `Kyynärpäät koukistuvat ${deg(i.elbow)}, koska tanko on lähellä.`);
    if (i.toe < -10) say('Varvas voi osua etupyörään', `Kun poljin on edessä, kengän kärki ulottuu noin ${cm(-i.toe)} etupyörän päälle. Jyrkässä käännöksessä ne voivat osua toisiinsa.`);
    if (i.stand < 0) say('Haarojen alla ei ole tilaa', `Vaakaputki on noin ${cm(-i.stand)} haarojen yläpuolella, kun seisot pyörän päällä.`);
    return [L, use];
  }
  function sizeText() {
    const k = +S.size, b = right(), i = now.info, dT = Math.round(i.trunk - b.info.trunk), dH = Math.round(i.hip - b.info.hip), sg = v => (v > 0 ? '+' : v < 0 ? '−' : '±') + fi(Math.abs(v)) + '°'; if (!k) return ['Runko on tälle keholle sopiva. Kokeile myös väärää kokoa.'];
    const a = `Runko on kaksi kokoa ${k < 0 ? 'liian pieni' : 'liian iso'}: pituus ${sg2(now.bike.reach - b.bike.reach)}, korkeus ${sg2(now.bike.stack - b.bike.stack)} ja akseliväli ${sg2(now.bike.wb - b.bike.wb)}. Vartalon kulma muuttuu ${sg(dT)} ja lonkan kulma ${sg(dH)}.`;
    return [a, k < 0 ? 'Satula on jo säädetty niin, että polven kulma on oikea. Myös pidempi tai korkeampi ohjainkannatin korjaa osan asennosta. Säädöt eivät muuta kaikkea: etupyörä jää lähelle varpaita ja pyörä lyhyeksi.' : 'Satula on jo säädetty niin, että polven kulma on oikea, jos satulaputki antaa myöten. Lyhyempi ohjainkannatin korjaa osan kurotuksesta. Säädöt eivät muuta kaikkea: runko jää korkeaksi haarojen alla ja pyörä pitkäksi.', 'Väärän runkokoon yhteyttä vammoihin ei ole mitattu tutkimuksissa, jotka löysimme. 849 pyöräilijän kyselyssä pyörän sovitus liittyi mukavampaan asentoon, mutta ei vammojen määrään.'];
  }
  const sg2 = v => (v > 0 ? '+' : v < 0 ? '−' : '±') + fi(Math.abs(v)/10, 1) + ' cm';
  function fill(light) { // the figures and the notes under the controls
    if (!ui.fig) return; const i = now.info, b = right().info, off = +S.size || preset !== 'ok' || ['sh', 'sf', 'bh', 'br'].some(k => Math.abs(S[k] - (k === 'sh' ? right().sh : 0)) > 1), aero = S.type === 'aika', road = S.type === 'maantie' || S.type === 'gravel', R = TRUNK[S.type];
    for (const [k, , , lim, f] of SL) {const [e, o] = ui.sl[k], [lo, hi] = lim(); e.min = lo; e.max = hi; if (!light) e.value = S[k]; pct(e); o.textContent = f(S[k]);} pct(ui.w[0]); ui.w[1].textContent = WATT[step] + ' W';
    const t = el('table'), tr = (n, x, y, s, bad) => {const r = el('tr', bad ? 'ohi' : ''); r.append(el('th', '', n), el('td', '', x)); if (off) r.append(el('td', '', y)); r.append(el('td', 'k', s)); t.append(r);}, out = (v, lo, hi) => v < lo - 3 || v > hi + 3; const hd = el('tr'); hd.append(el('th', '', 'Kulma'), el('td', 'k', 'nyt')); if (off) hd.append(el('td', 'k', 'sopiva')); hd.append(el('td', 'k', 'suositus')); t.append(hd);
    tr('Polvi alhaalla', deg(i.knee[0]), deg(b.knee[0]), '25–35°', i.knee[0] > 44 || i.knee[0] < 28); tr('Polvi ylhäällä', deg(i.knee[1]), deg(b.knee[1]), '106–118°', i.knee[1] > 119.5); tr('Lonkka ylhäällä', deg(i.hip), deg(b.hip), road ? '55–65°' : '', road && i.hip < 50); tr('Vartalo vaakatasosta', deg(i.trunk), deg(b.trunk), R ? `${R[0]}–${R[1]}°` : '', R && i.trunk < R[0] - 2); tr('Kyynärpää', deg(i.elbow), deg(b.elbow), road ? '20–30°' : '', !aero && (i.elbow < 12 || i.elbow > 48)); ui.fig.replaceChildren(t);
    const [L, u] = notes(), n = ui.notes; n.replaceChildren(...L.flatMap(([h, x]) => [el('h4', '', h), el('p', '', x)])); if (!L.length) n.append(el('p', '', 'Asennossa ei ole huomautettavaa.')); ui.size.replaceChildren(...sizeText().map((x, j) => el('p', j ? 'k' : '', x)));
    const B = now.bike, g = ui.geo; g.replaceChildren(); const gt = el('table'); for (const [a, v] of [['Rungon korkeus (stack)', fi(B.stack) + ' mm'], ['Rungon pituus (reach)', fi(B.reach) + ' mm'], ['Satulaputken kulma', fi(B.t.sta, 1) + '°'], ['Ohjauskulma', fi(B.hta/D, 1) + '°'], ['Takahaarukka', fi(B.t.cs) + ' mm'], ['Akseliväli', fi(Math.round(B.wb)) + ' mm'], ['Keskiön pudotus', fi(B.t.drop) + ' mm'], ['Ohjainkannatin', fi(B.t.stem) + ' mm'], ['Tangon leveys', fi(Math.round(2*Math.max(...B.bar.path.map(p => p[0]))/10)*10) + ' mm'], ['Renkaan leveys', fi(B.t.tyre*2) + ' mm'], ...(B.t.fork ? [['Etuhaarukan jousto', 'noin 100 mm']] : [])]) {const r = el('tr'); r.append(el('th', '', a), el('td', '', v)); gt.append(r);} g.append(gt);
    ui.src.replaceChildren(c.srcs([...new Set([...u, 'ohje', 'kul', 'silva', 'emg', ...(+S.size ? ['koko'] : []), 'geo', 'geo2'])].map(k => Q[k]))); dockIt(); top();
  }
  const top = () => {const e = $('topm'); e.hidden = false; const [L] = notes(), h = L.find(x => !/^(Aika-ajo|Varvas)/.test(x[0])); e.textContent = h ? h[0] : `Polvi alhaalla ${deg(now.info.knee[0])}, vartalo ${deg(now.info.trunk)}`;};
  /* on a phone the sliders stand in the dock under the picture, elsewhere in the panel */
  const dockIt = () => {if (!ui.box) return; const to = document.body.classList.contains('puh') ? document.querySelector('#run .r2') : ui.home; if (to && ui.box.parentNode !== to) to.append(ui.box);};
  addEventListener('resize', () => clip && setTimeout(dockIt, 80));
  function box() {
    const d = el('div', 'emg tek pyo'), P = (x, k) => el('p', k || '', x); ui = {}; ui.fig = el('div'); ui.notes = el('div'); ui.size = el('div'); ui.home = el('div'); ui.src = el('div'); ui.geo = el('details'); const gd = el('details'); ui.geo = el('div'); gd.append(el('summary', '', 'Pyörän mitat'), P('Tyypillisiä mittoja julkisista geometriataulukoista, ei yhden pyörän mittoja. Kampi on valittu jalan mukaan: se on noin viidesosa jalan sisäsivun pituudesta. Pidempi kampi taittaisi polven ja lonkan ylhäällä ahtaammaksi.', 'k'), ui.geo); ui.box = sliders(); ui.home.append(ui.box);
    const grip = el('div'), hold = () => {const L = Object.keys(now.bike.bar.grips); grip.replaceChildren(); if (L.length > 1) grip.append(chips([['kahvat', 'Kahvoilla'], ['alaote', 'Alaotteella']], S.grip, k => {S.grip = k; again();}));};
    ui.pre = chips(Object.entries(PRE).map(([k, v]) => [k, v[0]]), preset, use);
    d.append(el('h3', '', 'Pyörä'), chips(Object.entries(TYPES).map(([k, t]) => [k, t.n]), S.type, k => {S.type = k; S.crank = null; reset(); press(); again(true); hold();}), grip, el('h3', '', 'Rungon koko'), chips(Object.entries(SIZES).sort((a, b) => a[0] - b[0]), String(S.size), k => {S.size = +k; reset(); press(); again(true);}), ui.size, el('h3', '', 'Säädöt'), ui.home, el('h3', '', 'Esimerkkejä'), ui.pre, el('h3', '', 'Asennon kulmat'), ui.fig, P('Suositus polvelle on mitattu paikallaan. Polkiessa polvi jää mittauksissa noin 35–42° koukkuun, ja malli tähtää siihen. Suositukset ovat koosteesta, ja näyttö parhaista arvoista on ohut.', 'k'), ui.notes, gd, ui.src); hold(); fill(); return [d];
  }
  function want(a) { // colours of the muscles that were measured, both legs half a turn apart
    units ||= MUS.flatMap(([m, , re]) => c.parts.map((p, k) => p.s === 'muscle' && re.test(p.en) ? [k, m, /right/.test(p.en) ? Math.PI : 0] : null).filter(Boolean)); const w = c.parts.map(() => null); for (const [k, m, o] of units) w[k] = {a:Math.min(1, emgAt(m, step, a + o)*2), r:1, N:0, max:1}; return w;
  }
  return {on(k) {clip = k; document.body.classList.add('pyoraily'); const s = $('spd'); s.min = -2; s.max = .4; S.sh = null; reset(); solve(); right();}, box, get active() {return !!clip;}, points:() => pic.points(), rods() { // the bar where the hands hold it, for the pressing of the palms (painauma.js)
      const B = now.bike, x = now.ext || [0, 0, 0], [p, a] = B.bar.grips[S.grip] || B.bar.grips.kahvat, l = Math.hypot(...a); /* x: the extensions of a time trial bar are set to the hands */ return [1, -1].map(e => ({p:[(p[0] + x[0])*e, -(p[1] + x[1] + B.stem[0]), p[2] + x[2] + B.stem[1] + B.bb], ax:[a[0]*e/l, -a[1]/l, a[2]/l], r:14, l:55, a:4}));
    }, want, pic, state:() => ({S, now}), set(o) {Object.assign(S, o); preset = ''; again('type' in o || 'size' in o);}, use,
    place(G, x) {if (!clip) return pic.hide(); pic.turn(x/N*2*Math.PI, e => G[c.body.ix[e > 0 ? 'footL' : 'footR']]);},
    off() {if (!clip) return; clip = null; document.body.classList.remove('pyoraily'); pic.hide(); ui.box?.remove(); ui = {}; const s = $('spd'); s.min = -4; s.max = 2;},
    look() {if (clip && view !== c.face()) {solve(); return true;}},
    meters(h, x) {const t = performance.now(); if (t - metAt < 200) return; metAt = t; const a = x/N*2*Math.PI + Math.PI; h.hidden = false; const hd = el('div', 'mh'); hd.append(el('span', '', 'Oikea jalka'), el('b', '', 'nyt'), el('b', '', 'huippu')); h.replaceChildren(el('h3', '', 'Mitattu lihassähkö polkiessa'), hd);
      for (const [m, n, re] of [...MUS].sort((p, q) => Math.max(...EMG[q[0]][step]) - Math.max(...EMG[p[0]][step]))) {const v = emgAt(m, step, a), w = Math.max(...EMG[m][step])/100, r = c.button('', () => {const p = c.parts.find(p => p.s === 'muscle' && re.test(p.en) && /right/.test(p.en)); if (p) c.A.select(p);}, 'mt'), pc = y => fi(Math.round(y*100)) + ' %'; r.append(el('span', '', n), el('b', '', pc(v)), el('b', '', pc(w))); r.style.setProperty('--v', v); r.style.setProperty('--w', w); h.append(r);}
      h.append(el('p', 'k', `12 kilpapyöräilijän keskiarvo ${WATT[step]} W teholla alaotteella. Luku on osuus lihaksen suurimmasta arvosta samassa kokeessa, ei voima. Säädöt, pyörän tyyppi ja poljinnopeus eivät muuta sitä. Väri näyttää luvun kaksinkertaisena, jotta erot näkyvät. Muilla lihaksilla ei ole väriä, koska niitä ei mitattu. Yksi niistä on leveä kantalihas.`));}};
}
