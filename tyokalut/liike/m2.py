from muokkaa import *
t=open('ennen/liike.js').read()
# --- measured floor force
a="if (near && near.fz !== undefined) {push("
e('lattia1',a,"""const floor = near?.lattia; if (floor) {const w = mt*G9, sum = [0,0,0]; for (const s of on) {const [f, l, z] = floor[s]; sum[0] += l*w; sum[1] -= f*w; sum[2] += z*w;} push(sum.map((v, k) => (v - F[k])/mt)); this.grfz = F[2]; // measured with a force plate in the same recording, in body weights. The movement gets the small push that brings it into line with the plate
      for (const s of on) {const [f, l, z, u, v] = floor[s], x = s === 'L' ? 1 : -1, b = M.pt(G[ix['foot'+s]], [78*x, 6, -2]), d = sub3(M.pt(G[ix['toes'+s]], [84*x, -239, 4]), b), L = Math.hypot(...d), n = unit3(d), h = unit3([n[0], n[1], 0]), S = (u*L + b[2]*n[2])/Math.max(.2, dot3(h, n)); // the pressure point sits at the same share of the foot as in the measurement
        cop[s] = {f:[l*w, -f*w, z*w], p:M.pt(M.inv(G[ix['foot'+s]]), [b[0] + S*h[0] - h[1]*v*L, b[1] + S*h[1] + h[0]*v*L, 0])};}
    } else if (near && near.fz !== undefined) {push(""")
e('lattia2',"if (on.length && F[2] > 20) {","if (!floor && on.length && F[2] > 20) {")
e('lattia3',"this.strut = 0; if (act.length === 2) {","this.strut = 0; if (act.length === 2 && !floor) { // a measured force has it already")
e('lattia4',"tour(pose, n, loop, s, dt) {","""tour(pose, n, loop, s, dt, plate) { // plate: forces of a force plate for each frame, used near the recorded speed
    if (plate && Math.abs(s - 1) < .15) return {plate, on:plate.R.map((_, i) => ['R','L'].filter(f => plate[f][i][2] > .03)), fz:null, cop:plate.R.map(() => ({}))};""")
e('lattia5',"return s;}, c.f, c.loop, vs, 1/c.fps0)};","return s;}, c.f, c.loop, vs, 1/c.fps0, c.lattia)};",'toiminnot.js')
e('lattia6',"const i = Math.floor(x), j = c.loop ? (i+1)%c.f : Math.min(c.f-1, i+1), w = x-i, on = T.on[w < .5 ? i : j], u = T.cop[i], v = T.cop[j]; return {on,",
"const i = Math.floor(x), j = c.loop ? (i+1)%c.f : Math.min(c.f-1, i+1), w = x-i, on = T.on[w < .5 ? i : j], u = T.cop[i], v = T.cop[j]; if (T.plate) return plateAt(T.plate, i, j, w); return {on,",'toiminnot.js')
e('lattia7',"} from './liike.js';",", plateAt} from './liike.js';",'toiminnot.js')
e('lattia8',"const g0 = g => g.j[0]?.p || [0,0,0];","""const g0 = g => g.j[0]?.p || [0,0,0];
export function plateAt(T, i, j, w) { // force plate reading between two frames; a foot in the air has no pressure point, so there the other frame's is used
  const lattia = {}; for (const s of 'RL') {const a = T[s][i], b = T[s][j], p = a[2] ? b[2] ? w : 0 : 1; lattia[s] = a.map((v, k) => k < 3 ? v*(1-w) + b[k]*w : v*(1-p) + b[k]*p);} return {on:['R','L'].filter(s => lattia[s][2] > .03), lattia};
}""")
# --- more than the muscles can carry
e('raja',"const {a, R, y} = optimise(A, Q, ks.map(k => SLACK[k.slice(0, 2)] ?? .4), this.stops(ch, s, q, G, ks), this.dual?.[ch+s]); (this.dual ||= {})[ch+s] = y;",
"""const slack = ks.map(k => SLACK[k.slice(0, 2)] ?? .4), stops = this.stops(ch, s, q, G, ks);
      if (ch === 'arm') ['eF','aE','aP'].forEach(k => {const need = curve(k+s)/50; if (need < .02) return; const i = ks.indexOf(k+s), n = Q.length; U.forEach((u, j) => {A[j].push(-u.r[i]*u.r[i]*u.act*u.stiff/50);}); stops.forEach(p => p.j.push(0)); Q.push(need); slack.push(.05); stops.push({j:[...Array(n).fill(0), 1], s:20, one:true}); for (const p of stops) while (p.j.length < n + 1) p.j.push(0);}); // see curve
      const {a, R, y, part} = within(A, Q, slack, stops, (this.dual ||= {})[ch+s], n); this.dual[ch+s] = y; (this.part ||= {})[ch+s] = part;""")
e('jaykkyys',"    const names = (s, ch) => CH[ch].filter(k => k !== 'fF').map(k => k + s);","""    // A weight held above a joint is like a ball on top of a hill: it stays only if the muscles on both sides make the joint stiff enough. How stiff (Nm/rad): the second derivative of the potential.
    const curve = k => {const h = .02, [a, o, b] = [1,0,-1].map(d => {const H = this.fk({...q, [k]:q[k]+d*h}); let v = 0; for (let n = 0; n < pts.length; n++) {const [i, p, m] = pts[n], w = M.pt(H[i], p), c = A0[n]; v -= m*(c[0]*w[0] + c[1]*w[1] + (c[2] + G9)*w[2]);} return v;}); return Math.max(0, (a - 2*o + b)/(h*h)*1e-3);};
    const names = (s, ch) => CH[ch].filter(k => k !== 'fF').map(k => k + s);""")
e('jaykkyys2',"u.b = m.n.replace(/_[rl]$/, '');","{const tendon = Math.max(.02, u.lt - u.r0*u.l0), fibre = 23.4/u.l0; u.stiff = fibre/(1 + .25*fibre*tendon/35);} /* short-range stiffness of a muscle for each newton: 23.4 times force per fibre length (Cui 2008, Hu 2011), in series with its tendon at a quarter of full force */ u.b = m.n.replace(/_[rl]$/, '');")
e('raja2',"function lin(H, b) {","""// When a load asks for more than the muscles have, the least-squares answer lets go of the main task to save side torques, and a heavier weight then showed LESS work. So the largest part of the task that can be carried is found instead: all muscles that help stay at their limit. part: that share, 1 when the load can be held.
function within(A, Q, slack, stops, y0, n) {
  const ok = o => !o.R.some((r, k) => k < n && slack[k] < 1 && Math.abs(r) > Math.max(1, .03*Math.abs(Q[k]))), run = (p, y) => optimise(A, Q.map(v => v*p), slack, stops, y);
  let o = run(1, y0); if (ok(o)) return {...o, part:1}; let lo = 0, hi = 1, best = null; for (let i = 0; i < 7; i++) {const p = (lo + hi)/2, t = run(p); if (ok(t)) {lo = p; best = t;} else hi = p;}
  best ||= run(lo); return {...best, R:best.R.map((r, k) => k < n ? r - (1 - lo)*Q[k] : r), part:lo}; // the leftover counts from the whole task, so that the page can tell when the load is too much
}

function lin(H, b) {""")
save()
e('raja3',"y = y0 || new Array(n).fill(0), a = new Float64Array(N)","y = y0?.length === n ? y0 : new Array(n).fill(0), a = new Float64Array(N)")
save()

e('lepo',"u.pas = (ch === 'arm' ? .25 : 1)*u.F*","u.pas = (ch === 'arm' ? .35*this.raw[u.b] : u.F)*")
e('lepo2',"this.unit = []; const rs = this.rest;","this.unit = []; this.raw = {}; /* strength of the source model: training and the fit above change how hard an arm muscle pulls, not how tightly it stretches */ const rs = this.rest;")
save()
# the page's note about too much load
e('ylitys',"some(([k, v]) => Math.abs(v) > 18 && Math.abs(v) > .3*Math.abs(last.joint[k] || 1));","some(([k, v]) => !/^(hR|pS|w)/.test(k) && Math.abs(v) > (/^[ae]/.test(k) ? 5 : 18) && Math.abs(v) > .1*Math.abs(last.joint[k] || 1)); /* turning the hip is left out: its small deep rotators are not in the model */",'toiminnot.js')
save()
