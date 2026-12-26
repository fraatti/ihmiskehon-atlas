/* Ihopala: procedural cross-section block of human skin for three.js (WebGL2).
   Scale: 1 unit = 1 mm. Real sizes (typical body skin) and what is drawn:
     epidermis 0.05-0.15 mm   -> 0.19-0.36, thickness exaggerated about 3x so its strata can be read
     dermis 1-2 mm            -> 1.6      hypodermis: a 2 mm slice of what can be 1-50 mm
     terminal hair 0.07 mm    -> 0.08     bulb 3-4 mm deep -> 3.2
     sebaceous gland 0.3-1 mm -> 0.6      eccrine coil 0.4-0.5 mm -> 0.7
     Pacinian 1 x 0.5 mm      -> 0.85 x 0.5     Meissner 0.1 x 0.04 mm -> x2
     capillary 0.008 mm       -> 0.03, vessels and nerves widened 2-4x for legibility
   All parameters are uniforms: geometry is built once and never touched again. */

const X = 3, Z = 1.6, TOP = 2, BOT = -2;            // half width, half depth, skin surface, underside
const PERI = 4*(X + Z), LES = .65, ACNE = 1.95;     // perimeter, lesion centre, x of the follicle that gets plugged

/* ---------- small helpers ---------- */
const rng = s => () => {s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0)/4294967296;};
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a)*t;
const sstep = (a, b, v) => {v = clamp((v - a)/(b - a)); return v*v*(3 - 2*v);};
// '#rrggbb' -> linear GLSL vec3
const C = h => 'vec3(' + [1, 3, 5].map(i => {const c = parseInt(h.substr(i, 2), 16)/255; return (c < .04045 ? c/12.92 : ((c + .055)/1.055)**2.4).toFixed(4);}) + ')';

/* The four cut faces are unrolled to one coordinate a: front -3..3, right 3..6.2, back, left. w = distance outward. */
function wall(a, y, w) {
  if (a < X) return [a, y, Z + w];
  if (a < X + 2*Z) return [X + w, y, Z - (a - X)];
  if (a < 3*X + 2*Z) return [X - (a - X - 2*Z), y, -Z - w];
  return [-X - w, y, -Z + (a - 3*X - 2*Z)];
}
/* rete ridge phase along a (same formula in the shader); a papilla sits where cos(phase) = -1 */
const phase = a => 6.2832*2.9*a + 1.1*Math.sin(a*1.7 + .5) + .8*Math.sin(a*4.1);

/* ---------- tileable noise, baked once to two half-float textures with hand made mips ---------- */
function bake(T, N) {
  const r = rng(7), A = new Float32Array(N*N*4), B = new Float32Array(N*N*4);
  const noise = seed => {
    const q = rng(seed), oct = [4, 8, 16, 32, 64].map(p => ({p, v:Float32Array.from({length:p*p}, q)}));
    return (x, y) => {let s = 0, k = .5; for (const {p, v} of oct) {
      const fx = x*p, fy = y*p, ix = Math.floor(fx), iy = Math.floor(fy); let u = fx - ix, w = fy - iy; u = u*u*(3 - 2*u); w = w*w*(3 - 2*w);
      const X0 = ((ix % p) + p) % p, Y0 = ((iy % p) + p) % p, X1 = (X0 + 1) % p, Y1 = (Y0 + 1) % p;
      s += k*mix(mix(v[Y0*p + X0], v[Y0*p + X1], u), mix(v[Y1*p + X0], v[Y1*p + X1], u), w); k *= .5;} return s/.97;};
  };
  const n1 = noise(3), n2 = noise(11), K = 14, cell = Array.from({length:K*K}, () => [r(), r(), r()]);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const x = i/N, y = j/N, o = (j*N + i)*4, f = n1(x, y), g = n2(x, y);
    A[o] = f; B[o + 2] = g;
    // cells: F2-F1 (walls), F1 (nuclei), id
    const cx = x*K, cy = y*K, ix = Math.floor(cx), iy = Math.floor(cy); let d1 = 9, d2 = 9, id = 0;
    for (let v = -1; v < 2; v++) for (let u = -1; u < 2; u++) {
      const c = cell[((iy + v + K) % K)*K + (ix + u + K) % K], dx = ix + u + .15 + .7*c[0] - cx, dy = iy + v + .15 + .7*c[1] - cy, d = Math.hypot(dx, dy);
      if (d < d1) {d2 = d1; d1 = d; id = c[2];} else if (d < d2) d2 = d;
    }
    A[o + 1] = d2 - d1; B[o] = d1; B[o + 1] = id;
    // skin micro-relief: three sets of crossing furrows (0 = furrow bottom, 1 = plateau)
    let h = 1; [[5, 2, .95], [-3, 5, 1], [7, -5, .75], [9, 10, .55]].forEach(([m, n, k], q) => {
      const t = m*x + n*y + (f - .5)*1.5 + (q & 1 ? 1 : -1)*(g - .5)*1.1, e = Math.abs(t - Math.round(t))/Math.hypot(m, n)*9; h = Math.min(h, 1 - k*(.8*Math.exp(-e*e*60) + .2*Math.exp(-e*e*6))*(.35 + 1.1*g));});
    B[o + 3] = clamp(h, -.3, 1);
  }
  // collagen: wavy round bundles laid over each other, the highest one wins, so they really interweave
  for (let k = 0; k < 760; k++) {
    let x = r()*N, y = r()*N, an = (r() - .5)*1.5 + (r() < .12 ? 1.3 : 0); const w = N/512*(5 + r()*r()*15), lv = r()*.62, tone = r(), L = N*(.25 + r()*.5), p = r()*6, st = .9;
    for (let s = 0; s < L; s += st) {
      const t = an + .42*Math.sin(s/N*21 + p) + .16*Math.sin(s/N*50 + p*3), dx = Math.cos(t), dy = Math.sin(t); x += dx*st; y += dy*st;
      const W = w*Math.sqrt(Math.sin(Math.PI*clamp(s/L, .02, .98)));
      for (let q = -W; q <= W; q += .7) {
        const c = q/W, h = lv + .38*Math.sqrt(1 - c*c) + .022*Math.cos(q*512/N*1.7 + p), o = ((((y + dx*q | 0) % N + N) % N)*N + ((x - dy*q | 0) % N + N) % N)*4;
        if (h > A[o + 2]) {A[o + 2] = h; A[o + 3] = tone;}
      }
    }
  }
  const tex = src => {
    const mips = []; let n = N, d = src;
    for (;;) {
      mips.push({data:Uint16Array.from(d, T.DataUtils.toHalfFloat), width:n, height:n}); if (n < 2) break;
      const m = n >> 1, e = new Float32Array(m*m*4);
      for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) for (let c = 0; c < 4; c++) e[(j*m + i)*4 + c] = (d[(2*j*n + 2*i)*4 + c] + d[(2*j*n + 2*i + 1)*4 + c] + d[((2*j + 1)*n + 2*i)*4 + c] + d[((2*j + 1)*n + 2*i + 1)*4 + c])/4;
      d = e; n = m;
    }
    const t = new T.DataTexture(mips[0].data, N, N, T.RGBAFormat, T.HalfFloatType);
    Object.assign(t, {mipmaps:mips, wrapS:T.RepeatWrapping, wrapT:T.RepeatWrapping, magFilter:T.LinearFilter, minFilter:T.LinearMipmapLinearFilter, anisotropy:4, needsUpdate:true}); return t;
  };
  return [tex(A), tex(B)];
}

/* ---------- GLSL shared by every material ---------- */
const COMMON = `
uniform float uAge,uHair,uEpi,uFlake,uInf,uAcne,uTum,uDeep,uBlis,uWheal; uniform vec3 uCol; uniform sampler2D uA,uB;
varying vec3 vP,vN;
float hump(vec2 d,float r){return exp(-dot(d,d)/(r*r));}
float lesR(vec2 p){vec2 d=p-vec2(${LES},${Z}); return length(d*vec2(1.,1.15))+.22*sin(p.x*3.1+p.y*2.)*.5+.1*sin(p.y*7.+p.x*4.);}
float blis(vec2 p){float r=length((p-vec2(${LES}-.1,${Z}))*vec2(1.,1.12))/1.02; return uBlis*.66*pow(max(0.,1.-r*r),.62);}`;
const VERT = `
uniform vec3 uO[8];
// height of the dermis side of the surface: undulation, furrows, wrinkles, wheal, nodule, papule, pores
float wrk(vec2 p){float n=textureLod(uA,p*.13,2.).r-.5,s=abs(sin(p.x*2.35+n*5.+.45*sin(p.y*1.3))),t=abs(sin(p.x*1.1+p.y*2.4+n*7.)); return -uAge*(.15*exp(-s*s*26.)+.05*exp(-s*s*4.)+.09*exp(-t*t*24.));}
float baseH(vec2 p){
  float n=textureLod(uA,p*.13,2.).r-.5, h=.05*sin(p.x*1.1+.6)+.035*sin(p.y*1.9+p.x*.5)+n*.12;
  h-=.02*(1.-textureLod(uB,p*.5,1.5).a);
  h+=wrk(p)-uAge*(.045-.05*n);
  vec2 q=p-vec2(${LES}-.2,.9); float w=dot(q*vec2(.5,.72),q*vec2(.5,.72));
  h+=uWheal*.42*exp(-w*w*1.3)+(uEpi-1.)*.085;
  float l=lesR(p); h+=uTum*(.36*exp(-l*l*2.4)+.05*exp(-pow(l,4.)*.6));
  vec2 a=p-vec2(${ACNE},${Z}); float r=length(a); h+=uAcne*(.3*exp(-r*r*3.6)+.13*exp(-r*r*40.));
  for(int i=0;i<8;i++){vec2 d=p-uO[i].xy; float c=uO[i].z; float k=(i==1)?1.-uAcne:1.; h-=k*c*.95*exp(-dot(d,d)/(c*c));}
  return h;
}
float lift(vec3 p){float w=wrk(p.xz); return (baseH(p.xz)-w)*smoothstep(.1,1.6,p.y)+w*smoothstep(1.25,2.,p.y);}
// tissue pushed sideways by the plugged follicle
float push(vec3 p){float d=p.x-${ACNE}-.08; return p.z<.9?0.:uAcne*.34*d/sqrt(d*d+.002)*exp(-d*d*2.2)*smoothstep(.75,1.15,p.y);}
float soft(inout float v,float L,float m){float s=abs(v)-(L-m); if(s<0.)return 1.; float g=exp(-s/m); v=sign(v)*(L-m*g); return g;}`;
const FRAG = `
uniform mat3 normalMatrix;
vec3 bump(vec3 n,vec3 t,vec3 b,float h,float hx,float hy,float k){return normalize(n-k*((hx-h)*t+(hy-h)*b));}
float peg(float a){float c=.5+.5*cos(6.2832*2.9*a+1.1*sin(a*1.7+.5)+.8*sin(a*4.1)); return pow(c,1.25)*(.8+.2*sin(a*5.3+1.));}`;

/* Material factory: 'shape' moves the vertex, 'paint' sets col, rough, wet, ao, glow, nrm (object space). */
function skinMat(T, uni, {attr = '', shape, vary = '', paint, fh = '', side}) {
  const vs = COMMON + VERT + attr + vary + `void shape(inout vec3 p,inout vec3 n){${shape} vP=p;vN=n;}`;
  const world = 'vec4 worldPosition=modelMatrix*vec4(transformed,1.);';
  const project = 'vec4 mvPosition=modelViewMatrix*vec4(transformed,1.);gl_Position=projectionMatrix*mvPosition;';
  const m = new T.MeshPhysicalMaterial({color:'#fff', roughness:.5, clearcoat:1, clearcoatRoughness:.22, side:side ?? T.FrontSide, specularIntensity:.8});
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uni);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + vs)
      .replace('#include <beginnormal_vertex>', 'vec3 transformed=position,objectNormal=normal;shape(transformed,objectNormal);')
      .replace('#include <defaultnormal_vertex>', 'vec3 transformedNormal=normalMatrix*objectNormal;')
      .replace('#include <begin_vertex>', '').replace('#include <project_vertex>', project).replace('#include <worldpos_vertex>', world);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + COMMON + FRAG + vary + fh)
      .replace('#include <normal_fragment_maps>', `vec3 col=vec3(.5),nrm=normalize(vN),glow=vec3(0.); float rough=.5,wet=.5,ao=1.; {${paint}}
        diffuseColor.rgb=col; roughnessFactor=rough; totalEmissiveRadiance+=glow; normal=normalize(normalMatrix*nrm)${side ? '' : ''}; {vec3 vd=normalize(vViewPosition); float nv=dot(normal,vd); if(nv<.12)normal=normalize(normal+vd*(.12-nv));}`)
      .replace('#include <clearcoat_normal_fragment_begin>', 'vec3 clearcoatNormal=normalize(mix(nonPerturbedNormal,normal,.75));')
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat*=wet;')
      // cheap subsurface look: light leaks red past the terminator and lifts the shadows warmly
      .replace('#include <aomap_fragment>', `float lum=dot(reflectedLight.directDiffuse,vec3(.4)); reflectedLight.directDiffuse*=mix(vec3(1.4,.9,.78),vec3(1.),smoothstep(0.,.3,lum))*mix(.45,1.,ao);
        reflectedLight.indirectDiffuse=reflectedLight.indirectDiffuse*ao+col*col*vec3(.2,.085,.06)*ao; reflectedLight.indirectSpecular*=ao; reflectedLight.directSpecular*=ao; clearcoatSpecularIndirect*=ao; clearcoatSpecularDirect*=mix(.3,1.,ao);`);
  };
  m.customProgramCacheKey = () => 'ihopala' + shape.length + '_' + paint.length;
  const d = new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking, side:side ?? T.FrontSide});
  d.onBeforeCompile = s => {Object.assign(s.uniforms, uni); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + vs)
    .replace('#include <begin_vertex>', 'vec3 transformed=position,_n=normal;shape(transformed,_n);').replace('#include <project_vertex>', project).replace('#include <worldpos_vertex>', world);};
  d.customProgramCacheKey = () => 'ihopalaD' + shape.length;
  return [m, d];
}

/* ---------- geometry buffer ---------- */
function buf(T, spec) {
  const d = {}, ix = []; for (const k in spec) d[k] = []; let n = 0;
  return {add(o) {for (const k in spec) d[k].push(...o[k]); return n++;}, tri(...i) {ix.push(...i);}, get n() {return n;},
    make() {const g = new T.BufferGeometry(); for (const k in spec) g.setAttribute(k, new T.Float32BufferAttribute(d[k], spec[k])); g.setIndex(ix); return g;}};
}
const V = {sub:(a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add:(a, b, k = 1) => [a[0] + b[0]*k, a[1] + b[1]*k, a[2] + b[2]*k], dot:(a, b) => a[0]*b[0] + a[1]*b[1] + a[2]*b[2],
  cross:(a, b) => [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]], nor:a => {const l = Math.hypot(...a) || 1; return a.map(v => v/l);}};

export function skinBlock(T, {small = false} = {}) {
  const group = new T.Group(), R = rng(42), trash = [], q = small ? .5 : 1; group.name = 'ihopala';
  const [tA, tB] = bake(T, small ? 256 : 512); trash.push(tA, tB);
  const P = {age:0, hair:1, orvaskesi:1, hilse:0, tulehdus:0, tukos:0, kasvain:0, syvyys:.3, rakkula:0, paukama:0};
  const NAME = {age:'uAge', hair:'uHair', orvaskesi:'uEpi', hilse:'uFlake', tulehdus:'uInf', tukos:'uAcne', kasvain:'uTum', syvyys:'uDeep', rakkula:'uBlis', paukama:'uWheal'};
  const uni = {uA:{value:tA}, uB:{value:tB}, uCol:{value:new T.Color('#2a1712')}, uO:{value:[]}, uAO:{value:null}}, goal = {...P}, colGoal = uni.uCol.value.clone();
  for (const k in P) uni[NAME[k]] = {value:P[k]};

  /* ---- layout ---- */
  // sectioned follicles: opening a, bulb a, bulb y
  const FOL = [{a:-1.8, b:-1.28, y:-1.2, r:1}, {a:ACNE, b:2.32, y:-.75, r:.88}, {a:4.55, b:5.0, y:-1.0, r:.95}];
  const INNER = [[-.85, -.15], [.95, -.75], [-2.35, -.95]];           // whole hairs further back: x, z
  const PORE = -.28;                                                  // a of the sweat pore
  const open = [...FOL.map(f => {const p = wall(f.a, TOP, 0); return new T.Vector3(p[0], p[2], .13);}), ...INNER.map(p => new T.Vector3(p[0], p[1], .1)), new T.Vector3(PORE, Z, .05), new T.Vector3(1.4, .35, .05)];
  uni.uO.value = open;
  const obst = [], shade = [];                                        // keep-out circles for fat, contact shadow splats
  const papillae = []; for (let a = -X + .1; a < X + 2*Z - .1; a += .004) if (Math.cos(phase(a)) < Math.cos(phase(a - .004)) && Math.cos(phase(a)) <= Math.cos(phase(a + .004))) papillae.push(a);

  /* ---- tubes: vessels, nerves, muscle, sweat gland (one mesh) ---- */
  const tb = buf(T, {position:3, normal:3, aC:3, aT:3, aI:4});        // aI: kind, length, angle 0..1 (2+rho on end discs), radius
  function tube(pts, r, kind, {n = 0, m = 8, caps = false, raw = false} = {}) {
    const cv = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...(raw ? p : wall(...p)))), false, 'centripetal'), len = cv.getLength();
    n = Math.max(4, Math.round((n || len*9)*(small ? .6 : 1))); m = small ? Math.max(5, m*.7 | 0) : m; cv.arcLengthDivisions = n*6; cv.updateArcLengths();
    let u = null, last, first; const rf = typeof r === 'function' ? r : () => r;
    for (let i = 0; i <= n; i++) {
      const t = i/n, c = cv.getPointAt(t).toArray(), d = cv.getTangentAt(t).toArray(), rr = rf(t);
      if (!u) u = V.nor(V.cross(d, Math.abs(d[1]) > .8 ? [0, 0, 1] : [0, 1, 0])); u = V.nor(V.add(u, d, -V.dot(u, d))); const v = V.cross(d, u);
      const sl = (rf(Math.min(1, t + .01)) - rf(Math.max(0, t - .01)))/(.02*len);
      if (c[1] > BOT + .1 && kind != 6 && !raw) shade.push([c, rr]);
      for (let j = 0; j <= m; j++) {
        const f = j/m*2*Math.PI, e = V.add(u.map(k => k*Math.cos(f)), v, Math.sin(f)), k = tb.add({position:V.add(c, e, rr), normal:V.nor(V.add(e, d, -sl)), aC:c, aT:d, aI:[kind, kind == 6 ? t : t*len, j/m, rr]});
        if (i && j) tb.tri(k - m - 2, k - m - 1, k - 1, k - m - 1, k, k - 1);
      }
      if (i == 0) first = [c, d.map(k => -k), rr, u, v]; if (i == n) last = [c, d, rr, u, v];
    }
    if (caps) for (const [c, d, rr, a, b] of caps === 1 ? [first] : [first, last]) {
      const o = tb.add({position:c, normal:d, aC:c, aT:a, aI:[kind, 0, 2, rr]});
      for (let j = 0; j <= m; j++) {const f = j/m*2*Math.PI, k = tb.add({position:V.add(V.add(c, a, rr*Math.cos(f)), b, rr*Math.sin(f)), normal:d, aC:c, aT:a, aI:[kind, 0, 3, rr]}); if (j) d === last[1] ? tb.tri(o, k - 1, k) : tb.tri(o, k, k - 1);}
    }
  }
  const ART = 0, VEN = 1, NER = 2, MUS = 3, COIL = 4, DUCT = 5, CAP = 6, MEI = 7;
  const END = X + 2*Z, side = a => a > X - .12 && a < X + .12 ? .05 : 0;
  // horizontal plexuses follow the front and right faces, diving in and out of the cut
  const run = (y, amp, f, ph, w0, from = -X - .02, to = END + .02) => {const o = []; for (let a = from; a <= to + .001; a += (to - from)/90) o.push([a, y + amp*Math.sin(a*f + ph) + amp*.6*Math.sin(a*f*2.3 + ph), w0 + (w0 > .012 ? .04 : .018)*Math.sin(a*f*1.7 + ph) + side(a) - FOL.reduce((s, l) => s + (y < .6 ? .24 : .11)*Math.exp(-(((a - mix(l.b, l.a, clamp((y - l.y)/(TOP - l.y))))/.105)**4)), 0)]); return o;};
  const at = (y, amp, f, ph) => a => y + amp*Math.sin(a*f + ph) + amp*.6*Math.sin(a*f*2.3 + ph);
  const dA = [.2, .07, 1.7, .4], dV = [.04, .07, 1.5, 1.6], sA = [1.3, .035, 2.6, 0], sV = [1.19, .035, 2.4, 1.2];
  tube(run(...dA, .02), .058, ART, {n:150, m:10, caps:true}); tube(run(...dV, .03), .074, VEN, {n:150, m:10, caps:true});
  tube(run(...sA, .012), .026, ART, {n:170, m:7, caps:true}); tube(run(...sV, .01), .033, VEN, {n:170, m:7, caps:true});
  // ascending pairs between the plexuses
  for (const a of [-2.6, -.85, 1.25, 2.72, 3.75, 5.6]) for (const [k, D, S, r, o] of [[ART, dA, sA, .032, 0], [VEN, dV, sV, .04, .13]]) {
    const b = a + o, y0 = at(...D)(b), y1 = at(...S)(b + .12), s = R()*.12 - .06;
    tube([[b, y0, .02], [b - .05 + s, mix(y0, y1, .3), .025], [b + .07, mix(y0, y1, .6), .0], [b + .02 - s, mix(y0, y1, .82), .02], [b + .12, y1, .0]], t => mix(r, r*.7, t), k, {n:28, m:8});
  }
  // capillary loops: one hairpin per dermal papilla
  papillae.forEach((a, i) => {
    if (Math.abs(a - X) < .1) return; const h = 1.71 + .04*Math.sin(i*2.4), s = .037, ya = at(...sA)(a - .08), yv = at(...sV)(a + .1);
    tube([[a - .09, ya, .005], [a - s, 1.45, .012], [a - s*1.15, h - .1, .016], [a - s*.8, h - .025, .018], [a, h, .02], [a + s*.8, h - .025, .018], [a + s*1.15, h - .1, .014], [a + s*.8, 1.42, .012], [a + .09, yv, .005]], t => .0125 + .003*t, CAP, {n:34, m:6});
  });
  // neurovascular bundle from the subcutis
  tube([[.52, BOT, -.02], [.6, -1.5, .06], [.44, -.95, .05], [.56, -.4, .07], [.45, at(...dA)(.45) - .03, .03]], t => .07 - .03*t**5, ART, {n:34, m:12, caps:1});
  tube([[.8, BOT, -.04], [.8, -1.55, .05], [.68, -1, .04], [.78, -.5, .06], [.73, at(...dV)(.73) + .01, .02]], t => .085 - .035*t**5, VEN, {n:34, m:12, caps:1});
  const trunk = [[1.05, BOT, -.02], [1.0, -1.62, .06], [.93, -1.1, .07], [1.0, -.5, .12], [.99, .1, .15], [.95, .4, .08], [.86, .6, .03], [.6, 1.0, .02], [.45, 1.25, .02]];
  tube(trunk, t => .07*(1 - .62*t), NER, {n:60, m:10, caps:true});
  tube([[.97, -1.35, .07], [1.14, -1.4, .1], [1.3, -1.36, .1]], .036, NER, {n:12});
  // Meissner corpuscle in the papilla nearest to a = .35, other branches end freely between epidermal cells
  const near = x => papillae.reduce((b, a) => Math.abs(a - x) < Math.abs(b - x) ? a : b), mA = near(.36);
  tube([[.45, 1.25, .02], [mA + .06, 1.36, .03], [mA, 1.46, .03]], .016, NER, {n:10, m:6});
  tube([[mA, 1.45, .035], [mA, 1.55, .035], [mA + .005, 1.73, .035]], t => .064*Math.sqrt(Math.max(.02, Math.sin(Math.PI*clamp(t, .02, .98)))), MEI, {n:22, m:12});
  for (const [f, y, ends] of [[.6, 1.0, [.1, .72, 1.2]], [.93, .35, [1.45]], [-.9, .85, [-1.25, -.62]], [2.8, .7, [2.6]], [4.2, .75, [3.4, 3.95, 5.35, 5.8]]]) for (const e of ends) {
    const p = near(e) + .17, m1 = mix(f, p, .5); if (Math.abs(p - ACNE) < .25 || Math.abs(p - 4.55) < .25) continue;
    tube([[f, y, .015], [m1, mix(y, 1.2, .55), .03], [p - .02, 1.42, .02], [p + .02, 1.62, .012], [p - .03, 1.75, .01], [p + .01, 1.85, .008]], t => .017*(1 - .72*t), NER, {n:22, m:6});
  }
  tube([[.98, .1, .05], [.3, .42, .03], [-.4, .62, .02], [-.9, .85, .015], [-1.3, .7, .02]], t => .03*(1 - .5*t), NER, {n:30});
  tube([[3.35, .1, -.06], [3.42, .3, .02], [3.8, .52, .03], [4.2, .75, .015], [4.42, .64, -.02]], .024, NER, {n:22, m:7}); tube([[2.86, .1, -.06], [2.84, .35, .02], [2.8, .7, .015]], .02, NER, {n:10, m:6});
  // eccrine gland: tangled secretory coil at the dermis/fat border, straight duct, corkscrew through the epidermis
  const coil = [], cc = wall(-.36, -.22, .06);
  for (let i = 0; i <= 150; i++) {const t = i/150*6.2832; coil.push([cc[0] + .37*Math.sin(5*t + .4)*(.72 + .28*Math.cos(3*t)), cc[1] + .29*Math.sin(7*t + 1.2 + .4*Math.sin(t))*(.75 + .25*Math.sin(2*t)), cc[2] + .17*Math.sin(8*t + 2.1)]);}
  tube(coil, .056, COIL, {n:small ? 300 : 280, m:8, raw:true}); obst.push([-.36, -.22, .4]);
  const duct = [[-.28, -.12, .16], [-.12, .06, .12], [-.2, .35, .05], [-.32, .7, .035], [-.24, 1.05, .03], [-.31, 1.35, .025], [PORE, 1.6, .02]];
  for (let i = 1; i < 20; i++) duct.push([PORE + .032*Math.sin(i*1.25), 1.6 + i*.0195, .012 + .022*Math.cos(i*1.25)]);
  tube(duct, t => .031 - .008*t, DUCT, {n:110, m:8});
  for (let k = 0; k < 4; k++) {const o = []; for (let i = 0; i < 9; i++) {const f = k*1.6 + i*.55, b = 1.02 + .06*Math.sin(i*2 + k); o.push([cc[0] + .4*b*Math.sin(f), cc[1] + .32*b*Math.cos(f*1.3 + k), cc[2] + .12 + .08*Math.cos(f*2)]);} tube(o, .012, k & 1 ? VEN : ART, {n:36, m:5, raw:true});}
  // arrector pili: smooth muscle on the obtuse side, from the bulge to the papillary dermis
  const muscle = (a, y, b, z) => {for (let k = 0; k < 4; k++) {const o = (k - 1.5)*.036; tube([[a + o*.4, y + o, .02], [mix(a, b, .3), mix(y, z, .28) + o*1.5, .045 - Math.abs(o)*.3], [mix(a, b, .7), mix(y, z, .72) + o*1.4, .035], [b - o*2.4, z + .05 - o*2, .01]], t => .012 + .034*Math.sin(Math.PI*clamp(t, .03, .97))**.6, MUS, {n:20, m:8});}};
  muscle(-1.66, .72, -2.66, 1.46); muscle(4.72, .78, 3.62, 1.44);
  // feeding vessels of the follicle bulbs
  for (const f of FOL) {const x = f.b, y = f.y - .24*f.r; tube([[x + .5, at(...dA)(x + .5), .02], [x + .42, y + .5, -.02], [x + .16, y - .06, .03], [x + .01, y + .04, .05], [x, y + .12, .06]], .017, ART, {n:26, m:6}); tube([[x, y + .12, .06], [x - .02, y + .02, .06], [x - .2, y - .02, .03], [x - .38, y + .5, -.02], [x - .42, at(...dV)(x - .42), .02]], .021, VEN, {n:26, m:6});}
  const [mTube, dTube] = skinMat(T, uni, {
    attr:'attribute vec3 aC,aT;attribute vec4 aI;', vary:'varying vec4 vI;varying vec3 vT;',
    shape:`float k=aI.x,s=1.; vec3 c=aC; float cut=1.-smoothstep(0.,.08,blis(c.xz))*smoothstep(1.64,1.72,c.y);
      if(k<1.5)s=1.+uInf*.6; else if(k>5.5&&k<6.5){s=1.+uInf*.75; c.y=mix(c.y,min(c.y,1.38+(c.y-1.38)*.25),uAge*.85);} else if(k>2.5&&k<3.5)s=1.-.3*uAge; else if(k>6.5)s=1.-.45*uAge; else if(k>3.5&&k<4.5)s=1.-.18*uAge;
      if(k>1.5&&k<5.5)s*=cut; p=c+(p-c)*s; p.x+=push(c); p.y+=lift(c); vI=aI; vT=aT;`,
    fh:`float th(vec2 u,float k){
      if(k<.5)return .6*texture(uA,vec2(u.x*1.6,u.y)).r+.05*sin(u.x*170.+5.*texture(uA,u).r);
      if(k<1.5||(k>5.5&&k<6.5))return .7*texture(uA,vec2(u.x*1.2,u.y)).r;
      if(k<2.5)return .55*texture(uA,vec2(u.x*.25,u.y*2.)).r+.2*sin(u.y*44.);
      if(k<3.5)return 1.5*texture(uA,vec2(u.x*.22,u.y*1.)).r+.25*sin(u.y*50.+u.x*2.);
      if(k<5.5)return .45*smoothstep(0.,.5,texture(uA,vec2(u.x*2.4,u.y)).g)+.25*texture(uA,u*vec2(2.,1.)).r;
      return .55*sin(u.x*190.+2.*sin(u.y*12.6))+.4*texture(uA,u*vec2(3.,1.)).r;}`,
    paint:`float k=vI.x,n=texture(uA,vP.xy*.7+vP.z).r; vec2 u=vec2(vI.y,vI.z);
      if(vI.z>1.5){ // cut end: wall and lumen
        float r=vI.z-2.,w=k<.5?.52:.74; col=k>1.5?mix(${C('#f3dc8a')},${C('#d9b04f')},smoothstep(.4,.6,texture(uA,vP.xz*6.).r)):mix(k<.5?${C('#3b0504')}:${C('#150a22')},k<.5?${C('#d8685a')}:${C('#8d86b4')},smoothstep(w-.06,w+.04,r)); rough=.3; wet=1.;
      } else {
        if(k<.5)col=mix(${C('#6e0c0b')},${C('#a92a1e')},n*.8+.35*(texture(uA,vec2(u.x*1.6,u.y)).r-.4)); else if(k<1.5)col=mix(${C('#2b2a58')},${C('#5d639c')},n*.8+.4*(texture(uA,vec2(u.x*1.2,u.y)).r-.4));
        else if(k<2.5)col=mix(${C('#d79b2c')},${C('#ffe08a')},n+.15*sin(u.y*44.)); else if(k<3.5)col=mix(${C('#7c231c')},${C('#c9685a')},n);
        else if(k<4.5)col=mix(${C('#a4666e')},${C('#e6b4ab')},n); else if(k<5.5)col=mix(${C('#b07a78')},${C('#eec4b4')},n);
        else if(k<6.5)col=mix(${C('#cc2417')},${C('#454f9c')},smoothstep(.42,.78,u.x)); else col=mix(${C('#c98d4d')},${C('#fbe3b0')},.5+.5*sin(u.x*190.+2.*sin(u.y*12.6)));
        float h=th(u,k),e=.006,ea=.006/(6.283*max(vI.w,.01)); vec3 b=normalize(cross(nrm,vT));
        nrm=bump(nrm,normalize(vT),-b,h,th(u+vec2(e,0.),k),th(u+vec2(0.,ea),k),k<2.5?.5:.95); rough=.34; wet=.9;
        if(k>3.5&&k<5.5)col*=.72+.28*smoothstep(.02,.3,texture(uA,vec2(u.x*2.4,u.y)).g);
      }
      float o=max(abs(vP.x)-${X}.,abs(vP.z)-${Z}); ao=mix(.35,1.,smoothstep(-.09,.03,o));`});

  /* ---- sectioned bodies: follicles and the Pacinian corpuscle. Back half is a shell, the front is a flat cut painted in the shader ---- */
  const sb = buf(T, {position:3, normal:3, aC:3, aU:4, aB:4});        // aU: u (-1..1, 2 on the shell), length, radius, kind ; aB: pivot + weight
  function section(axis, rf, n, kind, pivot = [0, 0, 0], tb0 = 9) {
    const m = small ? 7 : 11, k2 = small ? 8 : 12; let L = 0, prev = null; n = Math.round(n*(small ? .6 : 1));
    for (let part = 0; part < 2; part++) {
      L = 0; prev = null; const cols = part ? m : k2;
      for (let i = 0; i <= n; i++) {
        const t = i/n, [a, y, w] = axis(t), [a1, y1] = axis(t + .004), l = Math.hypot(a1 - a, y1 - y), s = [(y1 - y)/l*-1, (a1 - a)/l]; // in-plane normal, points to +a when going down
        if (prev) L += Math.hypot(a - prev[0], y - prev[1]); prev = [a, y]; const r = rf(t, L), c = wall(a, y, w), nn = V.sub(wall(a, y, w + 1), c);
        if (part && y < TOP - .3 && i % 2 == 0) {shade.push([c, r*1.05]); if (y < .3) obst.push([a, y, r]);}
        for (let j = 0; j <= cols; j++) {
          let pos, nor, u; const j1 = j/cols;
          if (!part) {u = j1*2 - 1; pos = wall(a + s[0]*u*r, y + s[1]*u*r, w); nor = nn;}
          else {const f = j1*Math.PI, e = V.sub(wall(a + s[0], y + s[1], w), c); u = 2; pos = V.add(V.add(c, e, r*Math.cos(f)), nn, -r*Math.sin(f)); nor = V.nor(V.add(e.map(v => v*Math.cos(f)), nn, -Math.sin(f)));}
          const k = sb.add({position:pos, normal:nor, aC:c, aU:[u, L, r, kind], aB:[...pivot, t > tb0 ? 1 : 0]});
          if (i && j) sb.tri(k - cols - 2, k - 1, k - cols - 1, k - cols - 1, k - 1, k);
        }
      }
    }
  }
  const hb = buf(T, {position:3, normal:3, aC:3, aB:4, aH:3});         // hairs; aH: random, along, radius
  function hairTube(cv, r, below, rnd, n, m, O, B) {                   // cv(t) -> xyz, 'below' = t where it leaves the skin
    let u = null; for (let i = 0; i <= n; i++) {
      const t = i/n, c = cv(t), d = V.nor(V.sub(cv(t + .01), c)); if (!u) u = V.nor(V.cross(d, [0, 0, 1])); u = V.nor(V.add(u, d, -V.dot(u, d))); const v = V.cross(d, u), rr = r*(t > below ? Math.max(.06, 1 - ((t - below)/(1 - below))**2.2) : 1);
      const pv = t > below ? [...O, 2] : B && c[1] < B[1] ? [...B, 1] : [...O, 0];
      for (let j = 0; j <= m; j++) {const f = j/m*6.2832, e = V.add(u.map(k => k*Math.cos(f)), v, Math.sin(f)), k = hb.add({position:V.add(c, e, rr), normal:e, aC:c, aB:pv, aH:[rnd, t, r]}); if (i && j) hb.tri(k - m - 2, k - m - 1, k - 1, k - m - 1, k, k - 1);}
    }
  }
  FOL.forEach((f, i) => {
    const len = Math.hypot(f.b - f.a, TOP - f.y), bend = t => [f.a + (f.b - f.a)*(t*.75 + .25*t*t), TOP - (TOP - f.y + .2)*t, .04*sstep(.04, .2, t) + .004];
    const rf = (t, L) => {const e = len + .2 - L; let r = .098 + .02*sstep(.5, 1, t) + .27*Math.exp(-((L/.2)**1.5)) + .03*Math.exp(-(((L - 1.32)/.13)**2)); // funnel, bulge
      r = mix(r, .2, sstep(.62, .3, e)); return Math.max(.004, f.r*(e < .2 ? .2*Math.sqrt(Math.max(0, 1 - (1 - e/.2)**2)) : r));};
    const B = bend(.42); section(bend, rf, 84, i == 1 ? 1 : 0, wall(...B), .42);
    // hair shaft: grows from the bulb, leaves the pore leaning over
    const O = wall(f.a, TOP, .045), tO = .56, H = [1.65, 1.25, 1.5][i];
    hairTube(t => {if (t < tO) {const [a, y, w] = bend((1 - t/tO)*.9); return wall(a, y, w + .012);} const s = (t - tO)/(1 - tO); return [O[0] + (i == 2 ? .12*s : (i ? -.22 : -.24)*s - .62*s*s), O[1] + H*(s - .22*s*s), O[2] + (i == 2 ? .15 : .1)*s + .22*s*s*(i == 1 ? 1 : .4)];}, .04*f.r, tO, i*.33 + .02, small ? 40 : 64, small ? 7 : 10, O, wall(...B));
  });
  INNER.forEach(([x, z], i) => {const O = [x, TOP, z]; hairTube(t => {const s = (t - .1)/.9; return [x - .25*s - (.5 + .15*i)*s*s, TOP + (1.75 - i*.15)*(s - .2*s*s), z + .25*s*(i - .6) + .2*s*s];}, .037, .1, .2 + i*.31, small ? 18 : 30, small ? 6 : 9, O);});
  for (let i = 0; i < 26; i++) {const x = R()*5.6 - 2.8, z = R()*2.9 - 1.45, an = 2.6 + R()*1.1, h = .16 + R()*.2, O = [x, TOP - .03, z]; hairTube(t => [x + Math.cos(an)*h*(t + .4*t*t), TOP - .03 + h*(1.1*t - .45*t*t), z + Math.sin(an)*h*t*.8], .0075, .02, .9 + R()*.1, 7, 4, O);} // vellus
  // Pacinian corpuscle: onion of lamellae around one nerve ending
  const pc = [1.62, -1.27], pl = .43; section(t => [pc[0] + (t - .5)*2*pl, pc[1] + (t - .5)*.3, .1], t => .005 + .255*Math.sqrt(Math.max(0, 1 - (2*clamp(t) - 1)**2))*(1 + .12*t), 40, 2);
  const [mSec, dSec] = skinMat(T, uni, {
    attr:'attribute vec3 aC;attribute vec4 aU,aB;', vary:'varying vec4 vU;varying vec3 vL;',
    shape:`vec3 c=aC,q=p-c; float mi=1.-uHair,s=1.;
      if(aU.w<1.5){s=mix(1.,.52,mi*smoothstep(.35,.9,aU.y)); s*=1.-.12*uAge; if(aB.w>.5)c=aB.xyz+(c-aB.xyz)*(1.-.62*mi);}
      if(aU.w>.5&&aU.w<1.5){float g=(aU.y-.62)/.4; s*=1.+uAcne*2.5*exp(-g*g)+uAcne*.25*exp(-aU.y*aU.y*9.);}
      p=c+q*s; if(aU.w<1.5)p.y=min(p.y,2.); p.y+=lift(p); vU=vec4(aU.x,aU.y,aU.z*s,aU.w); vL=vec3(aU.x*aU.z*s,aB.w,s);`,
    fh:`float ch(vec2 p,float s){return .5*smoothstep(0.,.3,texture(uA,p*s).g)+.25*texture(uA,p*s*2.).r;}`,
    paint:`float k=vU.w,x=abs(vL.x),l=vU.y,R0=vU.z; vec2 uv=vec2(vL.x,l); float n=texture(uA,uv*1.3).r,cw=smoothstep(.0,.25,texture(uA,uv*1.7).g),nu=1.-smoothstep(.12,.3,texture(uB,uv*1.7).r);
      vec3 tx=abs(nrm.z)>.5?vec3(1.,0.,0.):vec3(0.,0.,-1.); rough=.42; wet=.75;
      if(vU.x>1.5){col=mix(${C('#c67f70')},${C('#eebfa8')},n); if(k>1.5)col=mix(${C('#c9a98e')},${C('#efe0c6')},n); ao=.55;}
      else if(k>1.5){ // Pacinian section
        float e=length(vec2(vL.x/.262,(l-.44)/.45)); float ring=e*15.+(n-.5)*1.1, s=sin(ring*6.2832), g=smoothstep(.12,.3,e);
        col=mix(${C('#b98f78')},${C('#f6ead2')},smoothstep(-.6,.7,s)*.8+.2*n); col=mix(mix(${C('#e8c987')},${C('#d9a24a')},smoothstep(.1,.03,x)),col,g);
        nrm=normalize(nrm+normalMatrix[0]*0.+.42*cos(ring*6.2832)*g*(tx*sign(vL.x)*x/.262)/max(e,.05)+vec3(0.,-.42*cos(ring*6.2832)*g*(l-.44)/.45/max(e,.05),0.)*0.); col=mix(col,${C('#a9705c')},smoothstep(.95,1.,e)); rough=.3; wet=1.;
      } else {
        float fun=.036+.07*exp(-l*l*40.)+.02*exp(-l*2.), aw=k>.5?uAcne:0.; fun=mix(fun,R0*.8,aw*smoothstep(1.35,1.,l));
        float up=smoothstep(.95,.75,l), hr=.036;
        vec3 ors=mix(${C('#b9604f')},${C('#f0b096')},cw)*(1.-.4*nu), irs=mix(${C('#c98a4a')},${C('#f5d59c')},n+.2*sin(l*120.));
        col=ors; float t=smoothstep(R0*.62,R0*.56,x)*(1.-up); col=mix(col,irs,t);
        col=mix(col,${C('#7c4630')},smoothstep(.024,.006,abs(x-R0*.93+.018))*.55*smoothstep(0.,.3,l)); // basal cells
        col=mix(col,${C('#f3d3c0')},smoothstep(R0-.02,R0-.01,x)*smoothstep(.15,.5,l)); // fibrous sheath
        float lu=smoothstep(fun+.006,fun-.006,x)*up; vec3 sebum=mix(${C('#5a2a1c')},${C('#a86a3c')},n*smoothstep(.1,.5,l));
        // plug: laminated keratin and sebum, pus towards the tip
        float lam=.5+.5*sin((x*38.+(texture(uA,uv*.8).r-.5)*7.)*2.); vec3 pl=mix(${C('#c79b52')},${C('#fbeec2')},lam*.6+.4*n); pl=mix(pl,mix(${C('#e2cf7c')},${C('#fdf6cf')},texture(uA,uv*.9).r*1.3-.15),smoothstep(.75,.25,l)*.9);
        col=mix(col,mix(sebum,pl,aw),lu); col=mix(col,${C('#e9c7a4')},smoothstep(.02,.0,abs(x-fun-.008))*up*(1.-aw*.5));
        col=mix(col,mix(${C('#d9ab86')},${C('#f6e2c6')},n),aw*smoothstep(.06,.035,l)); // stretched roof of the pustule
        col=mix(col,mix(col,${C('#c02c1e')},.6),aw*(1.-lu)*smoothstep(1.7,.9,l));
        // bulb: matrix cells, pigment over the dermal papilla
        float bl=${'(vL.y>.5?1.:0.)'}; vec2 b=vec2(vL.x,(l-uBulb(k)))/vL.z; float dp=length(b*vec2(1.,.62)-vec2(0.,.035)); float in1=bl*smoothstep(.3,.18,length(b*vec2(1.,.8)));
        col=mix(col,mix(${C('#7b3a4c')},${C('#d98e8c')},cw)*(1.-.45*nu),in1*smoothstep(R0-.005,R0-.03,x));
        col=mix(col,mix(${C('#24100c')},${C('#7a4a30')},uAge),bl*smoothstep(.045,.0,abs(dp-.105))*smoothstep(.06,-.02,b.y)*.85*uHair);
        float pa=bl*smoothstep(.085,.075,dp); col=mix(col,mix(${C('#c8453b')},${C('#f3a08c')},n),pa);
        float e=.008,h=ch(uv,1.7); nrm=bump(nrm,tx,vec3(0.,-1.,0.),h,ch(uv+vec2(e,0.),1.7),ch(uv+vec2(0.,e),1.7),.55*(1.-lu*mix(.5,.93,aw)));
        nrm=normalize(nrm+tx*sign(vL.x)*(-.7*smoothstep(.03,.0,abs(x-fun))*up*(1.-aw)+.55*smoothstep(R0-.03,R0,x)+.5*smoothstep(.018,.0,abs(x-R0*.6))*(1.-up)));
        ao=mix(1.,.45,lu*(1.-aw)); ao*=mix(1.,.55,(1.-aw)*smoothstep(.05,.0,abs(x-hr-.012))); wet=mix(.7,1.,aw*lu);
      }`.replaceAll('uBulb(k)', '(k>.5?' + (Math.hypot(FOL[1].b - FOL[1].a, TOP - FOL[1].y) + .02).toFixed(3) + ':(vP.x>2.99?' + (Math.hypot(FOL[2].b - FOL[2].a, TOP - FOL[2].y) + .02).toFixed(3) + ':' + (Math.hypot(FOL[0].b - FOL[0].a, TOP - FOL[0].y) + .02).toFixed(3) + '))')});

  const [mHair, dHair] = skinMat(T, uni, {
    attr:'attribute vec3 aC,aH;attribute vec4 aB;', vary:'varying vec3 vH;',
    shape:`vec3 c=aC,q=p-c; float mi=1.-uHair, gone=aH.x>.85?.35*uAge:smoothstep(aH.x*.75,aH.x*.75+.3,mi*(1.+.001)+.45*uAge*(1.-aH.x*.3)-.3), s=mix(1.,.3,mi)*(1.-.35*uAge);
      if(aB.w>1.5)c=aB.xyz+(c-aB.xyz)*mix(1.,.1,clamp(max(gone,mi*.85),0.,1.)); else if(aB.w>.5)c=aB.xyz+(c-aB.xyz)*(1.-.62*mi);
      if(aH.x>.85)s=1.; p=c+q*s*(1.-.6*gone); p.y+=aB.w>1.5||aH.z<.01?baseH(aB.xz)+(aH.z<.01?blis(aB.xz):.095):lift(c); vH=aH;`,
    paint:`float n=texture(uA,vec2(vH.y*9.,vP.y*.3+vH.x)).r; float g=smoothstep(.1,.75,uAge*1.15-fract(vH.x*7.3)*.4);
      col=mix(mix(${C('#1d0f09')},${C('#5b3620')},n),mix(${C('#a9a6a1')},${C('#ece9e2')},n),g); col=mix(col,mix(${C('#8a6242')},${C('#cfae8a')},n),smoothstep(.45,1.,1.-uHair)*.75); if(vH.x>.85)col=mix(${C('#b98a63')},${C('#e8dfd0')},g);
      float s=texture(uA,vec2(vP.y*2.5+vP.x,vH.x+atan(nrm.z,nrm.x)*.3)).r; nrm=normalize(nrm+vec3(0.,(s-.5)*.7,0.)); rough=.34; wet=.55;`});

  /* ---- fat lobules, sebaceous acini and tumour nodules: one instanced soft globule ---- */
  const gi = [], G = (a, y, w, r, kind, sq = [1, 1, 1], fol = 0) => gi.push({p:wall(a, y, w), r, kind, sq, fol, a});
  const acini = (x, y, s, dir, n, fol) => {for (let i = 0; i < n; i++) {const f = i*2.4, d = Math.sqrt(i/n)*.2*s; G(x + dir*d*Math.cos(f)*1.05, y + d*Math.sin(f)*1.25 - .05*s, .015 + .05*(1 - i/n), (.115 - .035*i/n)*s, 1, [1, 1.12, .85], fol); shade.push([wall(x + dir*d*Math.cos(f), y + d*Math.sin(f)*1.2, 0), .1]);}};
  acini(-2.06, 1.08, 1.12, 1, 11, 0); acini(-1.4, 1.14, .8, 1, 7, 0); acini(1.68, 1.1, .95, 1, 9, 1); acini(4.3, 1.12, 1.05, 1, 10, 0); acini(4.95, 1.1, .7, 1, 6, 0);
  { // tumour nodules: aS.y (order) decides how deep the growth must be before the nodule appears
    for (let i = 0; i < 44; i++) {const t = i/44, d = t*1.62, sp = .62*Math.sqrt(Math.max(.06, 1 - (t*.96)**2)); G(LES + (R()*2 - 1)*sp, TOP - .28 - d, -.035 - R()*.03, .12 + .08*R()*(1 - t*.4), 2, [1.1, 1, .8], t);}
  }
  [[1.62, -1.27, .3], [1.3, -1.32, .24], [1.93, -1.2, .24]].forEach(o => obst.push(o)); for (let y = BOT; y < .2; y += .1) {obst.push([.53, y, .02], [.75, y, .03], [1.0, y, .03]);}
  { // dart-throw packing over the unrolled hypodermis, large lobules first, gaps filled with small ones
    const put = [], S = .42, grid = new Map(), key = (i, j) => i*1000 + j, sizes = [[.25, 1100], [.2, 1500], [.155, 2400], [.115, small ? 0 : 3600]];
    for (const [r0, tries] of sizes) for (let k = 0; k < tries; k++) {
      const r = r0*(.88 + R()*.24), a = -X + R()*PERI; if (a > END && r0 < .18) continue; const y = BOT + .06 + R()*(2.12 - .02), gi0 = Math.floor(a/S), gj = Math.floor((y + 3)/S); let ok = y + r*.55 < .2 + .05*Math.sin(a*3.1) + .04*Math.sin(a*7.3 + 1);
      for (const [oa, oy, or] of obst) if (ok && Math.hypot(a - oa, y - oy) < r*.8 + or) ok = false;
      for (let i = -1; ok && i < 2; i++) for (let j = -1; ok && j < 2; j++) for (const p of grid.get(key(gi0 + i, gj + j)) || []) if (Math.hypot(p[0] - a, p[1] - y) < (p[2] + r)*.87) {ok = false; break;}
      if (!ok) continue; const kk = key(gi0, gj); grid.has(kk) || grid.set(kk, []); grid.get(kk).push([a, y, r]); put.push([a, y, r]);
    }
    const back = []; for (let k = 0; k < 900; k++) {const a = -X + R()*PERI, y = BOT + .1 + R()*1.95; if (!back.some(p => Math.hypot(p[0] - a, p[1] - y) < .3)) back.push([a, y]);}
    for (const [a, y] of back) G(a, y, -.36, .22, 3);
    for (const [a, y, r] of put) G(a, y, .05 - r*.88, r*1.1, 0, [1 + R()*.12, 1 + R()*.1 - .05, 1]);
  }
  const M = new T.Matrix4(), Q = new T.Quaternion(), globMesh = (list, detail) => {
    const g = new T.IcosahedronGeometry(1, detail), o = new T.InstancedMesh(g, null, list.length), aS = new Float32Array(list.length*4);
    list.forEach((e, i) => {const f = e.a > X && e.a < X + 2*Z || e.a > 3*X + 2*Z, r = e.r; o.setMatrixAt(i, M.compose(new T.Vector3(...e.p), Q, new T.Vector3(r*e.sq[f ? 2 : 0], r*e.sq[1], r*e.sq[f ? 0 : 2]))); aS.set([e.kind % 3, e.fol, R(), r], i*4);});
    g.setAttribute('aS', new T.InstancedBufferAttribute(aS, 4)); return o;
  };
  const globs = globMesh(gi.filter(g => g.kind < 3), small ? 2 : 3), globs2 = globMesh(gi.filter(g => g.kind == 3), 1);
  const [mGlob, dGlob] = skinMat(T, uni, {
    attr:'attribute vec4 aS;', vary:'varying vec4 vG;varying vec3 vO;',
    shape:`vO=p; float s=1.; vec3 o=instanceMatrix[3].xyz,k=vec3(instanceMatrix[0].x,instanceMatrix[1].y,instanceMatrix[2].z);
      float l=.09*sin(p.x*3.1+aS.z*40.)*sin(p.y*2.7+aS.z*17.)+.06*sin(p.z*4.+aS.z*9.+p.y*2.); p*=1.+l;
      if(aS.x<.5)s=1.-.13*uAge; else if(aS.x<1.5){s=1.+(aS.y>.5?.22*uAcne:0.)+.08*uAge; if(aS.y>.5)o.x-=.2*uAcne;}
      else {float d=.12+uDeep*.95; s=uTum*smoothstep(d+.06,d-.1,aS.y)*(.85+.4*uTum); }
      p=o+p*k*s; n=normalize(n/k); float m=aS.x<.5?.1:.07,L=aS.x<.5?.045:aS.x<1.5?.13:.035;
      float g=soft(p.x,${X}.+L,m); n.x/=max(g,.06); g=soft(p.z,${Z}+L,m); n.z/=max(g,.06); if(aS.x<.5){float h=p.y; g=soft(h,${-BOT}.,.08); if(p.y<0.){p.y=h; n.y/=max(g,.06);}} n=normalize(n);
      p.y+=lift(o); vG=aS;`,
    fh:`float cellH(vec3 p,vec3 w,float s,float o){vec3 h=vec3(texture(uA,p.zy*s+o).g,texture(uA,p.xz*s+o).g,texture(uA,p.xy*s+o).g); h=smoothstep(0.,.6,h); return dot(h,w);}`,
    paint:`vec3 w=pow(abs(nrm),vec3(6.)); w/=w.x+w.y+w.z; float k=vG.x,s=k<.5?1.15:1.7,e=.008,o=vG.z; float h=cellH(vP,w,s,o),n=texture(uA,vP.xy*.6+vP.zz+o).r;
      vec3 g=vec3(cellH(vP+vec3(e,0.,0.),w,s,o),cellH(vP+vec3(0.,e,0.),w,s,o),cellH(vP+vec3(0.,0.,e),w,s,o))-h; nrm=normalize(nrm-(k<.5?.5:.65)*(g-nrm*dot(g,nrm)));
      float d=max(abs(vP.x)-${X}.,abs(vP.z)-${Z}); ao=smoothstep(-.3,.02,d)*.7+.3;
      if(k<.5){col=mix(${C('#e79a1c')},${C('#ffd65c')},n*.7+.35*h+.25*(o-.5)); col=mix(col,${C('#c4581f')},(1.-smoothstep(-.24,-.02,d))*.5);
        float v=abs(texture(uB,vP.xy*.55+vP.zz*.4+o).b-.5); col=mix(col,${C('#c2412a')},smoothstep(.013,.0,v)*.5); col=mix(col,${C('#e8c07a')},uAge*.3); rough=.36; wet=1.; glow=col*vec3(.05,.03,.0)*ao;}
      else if(k<1.5){col=mix(${C('#c98a42')},${C('#f8dc9c')},h*.6+.4*n); float nu=1.-smoothstep(.1,.24,texture(uB,vP.xy*s+o).r); col=mix(col,${C('#b98458')},nu*w.z*.5); col=mix(col,${C('#d9604a')},uAcne*vG.y*.35); rough=.38; wet=.9; ao=mix(.4,1.,smoothstep(-.1,.03,d));}
      else {float pe=smoothstep(.02,.3,dot(uCol,vec3(.33))); col=uCol*(.7+.9*h*n+.5*o)+(1.-pe)*(${C('#8a4a28')}*.4*smoothstep(.45,1.,o*.6+n*.7)+${C('#59617c')}*.14*smoothstep(.4,0.,o))+${C('#7a3b2c')}*.12*n; col=mix(col,mix(${C('#a06a86')},${C('#f6d9d2')},h),pe*.45); rough=mix(.34,.22,pe); wet=1.; ao=mix(.45,1.,smoothstep(-.1,.02,d));}`});

  /* ---- free cells: lymphocytes round the vessels, neutrophils round the plugged follicle ---- */
  const ci = []; for (let i = 0; i < (small ? 130 : 240); i++) {
    const ac = i % 4 == 3, an = R()*6.283, rr = .46 + R()*.3, a = ac ? ACNE + .05 + Math.cos(an)*rr*1.05 : -X + .05 + R()*(END + X - .1), y = ac ? 1.38 + Math.sin(an)*rr*.95 : R() < .7 ? 1.62 - R()*R()*.62 : .1 + R()*.8;
    if (y < 1.72) ci.push([a, y, .004 + R()*.012, .021 + R()*.013, ac ? 1 : 0]);}
  const cg = new T.IcosahedronGeometry(1, 1), cells = new T.InstancedMesh(cg, null, ci.length), cS = new Float32Array(ci.length*2);
  ci.forEach(([a, y, w, r, k], i) => {cells.setMatrixAt(i, M.compose(new T.Vector3(...wall(a, y, w)), Q, new T.Vector3(r, r*(.8 + R()*.3), r))); cS.set([k, R()], i*2);}); cg.setAttribute('aK', new T.InstancedBufferAttribute(cS, 2));
  const [mCell, dCell] = skinMat(T, uni, {
    attr:'attribute vec2 aK;', vary:'varying vec2 vK;varying vec3 vO;',
    shape:`vO=p; vK=aK; float f=aK.x>.5?uAcne:max(uInf,uTum*.35); float s=smoothstep(aK.y*.8,aK.y*.8+.2,f); vec3 o=(instanceMatrix*vec4(0.,0.,0.,1.)).xyz; p=o+(instanceMatrix*vec4(p,0.)).xyz*s; p.y+=lift(o);`,
    paint:`float n=texture(uA,vO.xy*.4+vK.y).r; col=mix(${C('#4b3b86')},${C('#a79ad0')},n); if(vK.x>.5)col=mix(${C('#7a5a86')},${C('#e9ddc6')},n); nrm=normalize(nrm+(vec3(texture(uA,vO.xy*.6+vK.y).r,texture(uA,vO.yx*.6).r,.5)-.5)*1.2); rough=.4; wet=.8;`});

  /* ---- scales: curled keratin flakes on the surface ---- */
  const fg = buf(T, {position:3, normal:3}); {const s = small ? 6 : 8, rg = 3; fg.add({position:[0, 0, 0], normal:[0, 1, 0]});
    for (let i = 1; i <= rg; i++) for (let j = 0; j < s; j++) {const f = j/s*6.2832, r = i/rg*(1 + .22*Math.sin(f*3 + 1) + .14*Math.sin(f*5)), h = .3*(i/rg)**2.4*(.7 + .6*Math.sin(f + .5)); fg.add({position:[Math.cos(f)*r, h, Math.sin(f)*r], normal:V.nor([-Math.cos(f)*.5*i/rg, 1, -Math.sin(f)*.5*i/rg])});
      const a = 1 + (i - 1)*s + j, b = 1 + (i - 1)*s + (j + 1) % s; i == 1 ? fg.tri(0, b, a) : fg.tri(a - s, b - s, a, b - s, b, a);}}
  const flG = fg.make(), nF = small ? 150 : 280, flakes = new T.InstancedMesh(flG, null, nF), fS = new Float32Array(nF*4);
  for (let i = 0; i < nF; i++) {const r = .07 + R()*R()*.2, x = (R()*2 - 1)*(X - .1), z = (R()*2 - 1)*(Z - .06); flakes.setMatrixAt(i, M.compose(new T.Vector3(0, 0, 0), new T.Quaternion().setFromEuler(new T.Euler((R() - .5)*.55, R()*6.28, (R() - .5)*.55)), new T.Vector3(r, r*(.4 + R()*.6), r*(.6 + R()*.4)))); fS.set([x, z, R(), .015 + R()*.05], i*4);}
  flG.setAttribute('aF', new T.InstancedBufferAttribute(fS, 4));
  const [mFlake, dFlake] = skinMat(T, uni, {side:T.DoubleSide,
    attr:'attribute vec4 aF;', vary:'varying vec3 vO;',
    shape:`vO=vec3(p.xz,aF.z); float s=smoothstep(aF.z*.75,aF.z*.75+.25,uFlake); n=normalize((instanceMatrix*vec4(n,0.)).xyz); vec3 o=vec3(aF.x,${TOP}.+baseH(aF.xy)+blis(aF.xy)+aF.w,aF.y); p=o+(instanceMatrix*vec4(p,0.)).xyz*s-vec3(0.,(1.-s)*.1,0.);`,
    paint:`float n=texture(uA,vO.xy*.23+vO.z).r,l=texture(uA,vec2(vO.x*.1+vO.z,vO.y*.8)).r; float r=length(vO.xy); col=mix(${C('#cdb7a4')},${C('#fbf6ee')},n*.6+.5*l); col=mix(col,${C('#e3a58d')},smoothstep(.6,.0,r)*.45); nrm=normalize(nrm+vec3(l-.5,0.,n-.5)*.9); rough=.62; wet=.25; glow=col*.03;`});

  /* ---- the block itself: top grid, four cut faces, recessed hypodermis backing, underside ---- */
  const bb = buf(T, {position:3, normal:3, aA:2}), NX = small ? 120 : 190, NZ = small ? 64 : 100;
  for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) {const k = bb.add({position:[-X + 2*X*i/NX, TOP, -Z + 2*Z*j/NZ], normal:[0, 1, 0], aA:[0, 0]}); if (i && j) bb.tri(k - NX - 2, k - 1, k - NX - 1, k - NX - 1, k - 1, k);}
  { // face rows: y, outward offset; the dermis ends in a wavy lip that rolls inwards over the fat
    const rows = [2, 1.8, 1.5, 1.2, .9, .6, .35, 0, -.02, -.12, -1, -2], seg = [[-X, NX], [X, NZ], [X + 2*Z, NX/2 | 0], [3*X + 2*Z, NZ/2 | 0]], len = [2*X, 2*Z, 2*X, 2*Z];
    seg.forEach(([a0, n], f) => rows.forEach((y, j) => {for (let i = 0; i <= n; i++) {
      const s = i/n, a = a0 + len[f]*clamp(s, 1e-5, 1 - 1e-5), lip = .13 + .05*Math.sin(a*3.1) + .04*Math.sin(a*7.3 + 1), yy = j > 6 && j < 10 ? y + lip : y, inn = j < 8 ? 0 : j == 8 ? -.05 : -.3;
      const p = wall(a, yy, 0), n0 = V.sub(wall(a, yy, 1), p), e = clamp(1 - Math.min(s, 1 - s)*len[f]/.3); // keep recessed corners closed
      const pp = V.add(p, n0, inn); if (inn < -.1 && e > 0) {const t = f % 2 ? 2 : 0; pp[t] = clamp(pp[t], t ? -Z + .3 : -X + .3, t ? Z - .3 : X - .3);}
      const k = bb.add({position:pp, normal:j == 8 ? V.nor(V.add(n0, [0, -1, 0])) : n0, aA:[a, 1]}); if (i && j) bb.tri(k - n - 2, k - 1, k - n - 1, k - n - 1, k - 1, k);}}));
    const o = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, z]) => bb.add({position:[x*(X - .02), BOT + .005, z*(Z - .02)], normal:[0, -1, 0], aA:[0, 2]})); bb.tri(o[0], o[1], o[2], o[0], o[2], o[3]);
  }
  // contact shadows of everything that stands out of the cut, unrolled to a small texture (a, y)
  const AW = 512, AH = 96, ao = new Float32Array(AW*AH), aoD = new Uint8Array(AW*AH*4);
  for (const [c, r] of shade) {
    const f = c[2] > Z - .3 && c[0] < X - .001 ? c[0] : c[0] > X - .3 ? X + Z - c[2] : null; if (f === null || c[1] < -.2) continue; const px = (f + X)/PERI*AW, py = c[1]/2.1*AH, s = r*1.25 + .035, sx = s/PERI*AW, sy = s/2.1*AH;
    for (let y = Math.max(0, py - sy*2.4 | 0); y < Math.min(AH, py + sy*2.4); y++) for (let x = Math.floor(px - sx*2.4); x < px + sx*2.4; x++) {const d = ((x + .5 - px)/sx)**2 + ((y + .5 - py)/sy + .25)**2, v = Math.exp(-d*d*.8), i = y*AW + (x + AW) % AW; if (v > ao[i]) ao[i] = v;}
  }
  ao.forEach((v, i) => {aoD[i*4] = v*255; aoD[i*4 + 3] = 255;});
  const tAO = new T.DataTexture(aoD, AW, AH); Object.assign(tAO, {magFilter:T.LinearFilter, minFilter:T.LinearFilter, wrapS:T.RepeatWrapping, needsUpdate:true}); trash.push(tAO); uni.uAO.value = tAO;

  const [mBody, dBody] = skinMat(T, uni, {
    attr:'attribute vec2 aA;', vary:'varying vec2 vA;varying vec3 vS;',
    shape:`vA=aA; vec2 q=p.xz; float b=${TOP}.+baseH(q),bl=blis(q); vS=vec3(b+bl,b,bl);
      if(aA.y<.5){float e=.022; vec2 c=vec2(baseH(q+vec2(e,0.))+blis(q+vec2(e,0.)),baseH(q+vec2(0.,e))+blis(q+vec2(0.,e)))-(b+bl-${TOP}.); p.y=b+bl; n=normalize(vec3(-c.x,e,-c.y));}
      else if(aA.y<1.5)p.y=p.y>1.99?b+bl:p.y+lift(p);`,
    fh:`uniform sampler2D uAO;
      float pore(vec2 p){vec2 q=p*.27+.3; return smoothstep(.13,.02,texture(uB,q).r)*step(.55,texture(uB,q).g);}
      float topB(vec2 p){float s=texture(uB,p*.5).a, f=texture(uA,p*1.9).g; return .95*s+.16*smoothstep(0.,.3,f)+.45*texture(uA,p*1.4).r-pore(p)*.6+uFlake*1.1*smoothstep(0.,.2,texture(uA,p*.4).g)*texture(uB,p*1.3).b;}
      // epidermis thickness at a: x = suprapapillary (thin) part, y = bottom of the ridge there
      vec2 epi(float a){float E=.36*uEpi*(1.-.36*uAge),t=min(.19*pow(uEpi,.35)*(1.-.15*uAge),E*.82); return vec2(t,mix(t,E,mix(peg(a),.3,uAge*.88)));}
      float fib(vec2 u,float pap){float c=texture(uA,u*vec2(.5,.62)).b, f=texture(uA,vec2(u.y,u.x)*vec2(.9,1.5)).b; return mix(c,f*.7,pap)+.12*texture(uA,u*3.).r;}
      float lamH(float a,float d,float cn){float t=texture(uA,vec2(a*.7,d*3.)).r; return smoothstep(.3,.7,texture(uA,vec2(a*.55+d*2.,d*7.5+t*.25)).r)*.7+.3*(.5+.5*sin((d/cn*3.+t*4.)*6.2832));}
      float cellz(vec2 u){return smoothstep(0.,.28,texture(uA,u*vec2(1.55,1.9)).g);}
      float tumF(float a,float d){float W=.72+.18*uDeep, D=.42+uDeep*1.32; vec2 q=vec2((a-${LES})/W,d/D); float n=texture(uA,vec2(a,d)*.42).r-.5,m=texture(uB,vec2(a,d)*.95).b-.5; return uTum*1.25-(dot(q,q)+(n*1.5+m*.7)*min(1.,uTum*1.5)+(1.-uTum)*.25)-step(uTum,.001);}`,
    paint:`vec3 red=${C('#c4301f')};
      if(vA.y<.5){ // ---- skin surface
        vec2 p=vP.xz; float e=.01,h=topB(p),n=texture(uA,p*.31).r,m=texture(uB,p*.17).b,f=texture(uB,p*.5).a; nrm=bump(nrm,vec3(1.,0.,0.),vec3(0.,0.,1.),h,topB(p+vec2(e,0.)),topB(p+vec2(0.,e)),.4+.18*uAge+.3*uFlake);
        col=mix(${C('#d8987a')},${C('#efbfa2')},smoothstep(.2,.8,n*.6+m*.5)); col=mix(col,${C('#cf6f58')},smoothstep(.45,.8,texture(uB,p*.45+.2).b)*.45);
        col*=mix(vec3(.85,.74,.69),vec3(1.01),smoothstep(.1,1.,f)); col*=1.-.5*pore(p);
        col=mix(col,${C('#d9b48e')}*(.75+.4*n),uAge*.5); float ls=texture(uB,p*.13+.6).r+(n-.5)*.35; col=mix(col,${C('#94603c')}*(.8+.4*n),uAge*.8*smoothstep(.3,.2,ls)); col=mix(col,${C('#a83a30')},uAge*.5*smoothstep(.012,.0,abs(texture(uB,p*.24+.1).b-.47))*smoothstep(.4,.6,m));
        rough=mix(.5,.62,uAge); wet=mix(.24,.12,uAge);
        float inf=uInf*(.62+.5*smoothstep(.3,.6,m)); col=mix(col,col*vec3(1.05,.42,.36)+red*.14,clamp(inf,0.,1.));
        vec2 q=p-vec2(${LES}-.2,.9); float w=dot(q*vec2(.5,.72),q*vec2(.5,.72)); w=w*w*1.3+(n-.5)*.3; col=mix(col,${C('#f5d3bf')},uWheal*exp(-w*1.4)*.75); col=mix(col,red,uWheal*.55*exp(-pow((w-1.15)*1.6,2.)));
        float ar=length(p-vec2(${ACNE},${Z}))+(n-.5)*.12; col=mix(col,red,uAcne*.72*exp(-ar*ar*4.5)); col=mix(col,mix(${C('#f2dc8c')},${C('#fffbe2')},n),uAcne*smoothstep(.17,.09,ar)); wet=mix(wet,1.,uAcne*smoothstep(.5,.1,ar)); rough=mix(rough,.28,uAcne*smoothstep(.5,.1,ar));
        // lesion: irregular border, uneven pigment; light colours turn pearly with fine vessels
        float l=lesR(p)+(n-.5)*.9+(texture(uB,p*.8).b-.5)*.35, pe=smoothstep(.02,.3,dot(uCol,vec3(.33))), t=uTum*smoothstep(.98,.84,l/(.45+.55*uTum));
        vec3 pg=uCol*(.6+1.1*texture(uB,p*.5).b)+${C('#6b3a22')}*.5*smoothstep(.45,.7,n)*(1.-pe); pg=mix(pg,${C('#454a5c')},(1.-pe)*.35*smoothstep(.55,.7,m)); pg=mix(pg,mix(uCol,${C('#ffe9df')},.45),pe*.6); pg=mix(pg,red,pe*.75*smoothstep(.016,.0,abs(texture(uB,p*.33).b-.5)));
        pg+=(1.-pe)*${C('#8a4a28')}*(.25+.9*n)*smoothstep(.45,.85,l); col=mix(col,pg,t*mix(.96,.8,pe)); rough=mix(rough,mix(.55,.3,pe),t); wet=mix(wet,mix(.12,.85,pe),t);
        float bz=smoothstep(.02,.3,vS.z); col=mix(col,mix(${C('#e5a372')},${C('#f8d9a4')},n),bz*.62); col=mix(col,red,uBlis*.45*exp(-pow((length((p-vec2(${LES}-.1,${Z}))*vec2(1.,1.12))-1.1)*4.,2.))); rough=mix(rough,.2,bz); wet=mix(wet,1.,bz); nrm=normalize(mix(nrm,normalize(vN),bz*.55));
        float sc=uFlake*smoothstep(.36,.6,n*.5+m*.55+.1*uFlake); col=mix(col,mix(${C('#cdb5a4')},${C('#fffaf2')},texture(uB,p*1.3).b*1.2),sc*.85); rough=mix(rough,.7,sc); wet*=1.-.8*sc; ao=.75+.25*smoothstep(0.,.5,f); glow=col*vec3(.03,.012,.008);
      } else if(vA.y>1.5){col=${C('#b98a4c')}; ao=.5; }
      else { // ---- cut faces: painted from the depth under the surface
        float a=vA.x,y=vP.y,d=vS.x-y,db=vS.y-y,aa=max(fwidth(d),.002); vec2 u=vec2(a,y),ep=epi(a); float bl=smoothstep(.01,.07,vS.z),roof=mix(ep.y,ep.x,bl);
        float wob=(texture(uA,u*2.1).r-.5)*.03; float E=smoothstep(roof+aa+wob,roof-aa+wob,d), fl=(1.-E)*bl*smoothstep(ep.y+aa,ep.y-aa,db);
        float dd=db-ep.y,pap=smoothstep(.7,.05,dd-.1*peg(a)+(texture(uA,vec2(a,y)*.4).r-.5)*.8); vec2 fu=vec2(a,y-.4*(vS.y-2.)); float F=fib(fu,pap),tone=texture(uA,fu*vec2(.5,.62)).a,n=texture(uA,u*.45).r,cz=cellz(vec2(a,d)),nu=1.-smoothstep(.12,.27,texture(uB,vec2(a,d)*vec2(1.55,1.9)).r);
        // dermis: collagen bundles over a darker ground; ageing thins them, oedema pushes them apart
        float gap=smoothstep(.12+.24*uAge+.2*uWheal,.62+.2*uAge+.12*uWheal,F); vec3 co=mix(${C('#cf7c69')},${C('#f3bfa6')},tone*.7+.3*n); co=mix(co,${C('#e79a88')},pap*.5);
        vec3 gr=mix(${C('#7d2f2a')},${C('#a8503f')},n); gr=mix(gr,${C('#e9b7a4')},uWheal*.7); col=mix(gr,co,gap)*(.8+.3*F); col=mix(col,${C('#dcb189')}*(.6+.5*F),uAge*.38);
        float hy=smoothstep(.0,-.1,y-(.13+.05*sin(a*3.1)+.04*sin(a*7.3+1.))); 
        col=mix(col,col*vec3(1.1,.5,.45),uInf*.6*smoothstep(1.,.0,dd)); col=mix(col,${C('#f2c7b6')},uWheal*.3*smoothstep(1.3,.2,dd)); float ar=length((u-vec2(${ACNE}+.06,1.4))*vec2(1.,.8)); col=mix(col,col*vec3(1.1,.36,.3),uAcne*smoothstep(.95,.4,ar)*step(a,3.2));
        rough=.44; wet=.72;
        // epidermis, bottom up: basal row, spinous, granular, clear line, horny layer
        float bd=roof-d,cn=.05*(1.+1.5*uFlake+.35*(uEpi-1.))*(1.-.1*uAge)*(.85+.3*n); vec3 sp=mix(${C('#c87462')},${C('#eda68b')},cz); sp=mix(sp,${C('#8a3f52')},nu*.6);
        vec3 ec=mix(sp,mix(${C('#6d3122')},${C('#a85c42')},.35+.4*cz),smoothstep(.055,.012,bd)*.85); float gn=smoothstep(cn+.075,cn+.03,d); ec=mix(ec,mix(${C('#8c4a48')},${C('#dd9f86')},texture(uA,u*6.).r),gn*.75*(1.-.7*uFlake));
        float lam=lamH(a,d,cn); vec3 ho=mix(${C('#b98d6c')},${C('#fbe9d2')},lam*.65+.35*n); ec=mix(ec,${C('#f9dcc0')},smoothstep(.014,.0,abs(d-cn))*.7); float hs=smoothstep(cn+aa,cn-aa,d); ec=mix(ec,ho,hs);
        ec=mix(ec,ec*vec3(1.06,.62,.56),uInf*.45*(1.-hs)); col=mix(col,ec,E); wet=mix(wet,mix(.75,.3,hs),E); rough=mix(rough,mix(.4,.6,hs),E);
        // blister fluid
        vec3 fc=mix(${C('#d98a45')},${C('#ffe3a0')},smoothstep(0.,.5,d-roof)*.6+.4*n); col=mix(col,fc,fl*.9); float fr=smoothstep(.09,.0,d-roof)*fl;
        // tumour nests
        float tf=a<3.6?tumF(a,db-.12):-1., tm=smoothstep(-.03,.09,tf)*(1.-hs), pe=smoothstep(.02,.3,dot(uCol,vec3(.33))); vec3 tc=mix(uCol*.6,uCol*1.5+${C('#7a3b2c')}*.12,cz*n*1.3)+(1.-pe)*${C('#8a4a28')}*.55*smoothstep(.42,.75,n*.6+cz*.25+.2*(1.-tf)); tc=mix(tc,mix(${C('#8d5a78')},${C('#f2cfcb')},cz),pe*.45); tc=mix(tc,mix(uCol*.4,${C('#6b3a62')},pe),smoothstep(.16,.02,tf)*.7); col=mix(col,tc,tm*.96); wet=mix(wet,1.,tm);
        float sh=texture(uAO,vec2((a+${X}.)/${PERI.toFixed(2)},y/2.1)).r*step(-.1,y)*(1.-E*.7)*(1.-fl); 
        // relief: bundles, cells and the step where the epidermis stands proud of the dermis
        float ee=.009; vec3 tx=abs(nrm.z)>.5?vec3(sign(nrm.z),0.,0.):vec3(0.,0.,-sign(nrm.x)); vec2 ux=vec2(ee,0.),uy=vec2(0.,ee);
        float ka=(1.-E)*(1.-fl),h=fib(fu,pap),hx=fib(fu+ux,pap),hy2=fib(fu+uy,pap); vec3 nd=bump(nrm,tx,vec3(0.,1.,0.),h,hx,hy2,mix(2.3,1.3,uAge));
        vec2 cu=vec2(a,d); float c0=cellz(cu),c1=cellz(cu+ux),c2=cellz(cu-uy); vec3 ne=bump(nrm,tx,vec3(0.,1.,0.),c0,c1,c2,.38); ne=mix(ne,normalize(nrm+vec3(0.,(lamH(a,d+.004,cn)-lam)*1.6,0.)),hs);
        float bx=mix(epi(a+.02).y,epi(a+.02).x,bl)-roof, st=smoothstep(.045,.0,abs(bd-.012)); ne=normalize(ne+.9*st*normalize(vec3(0.,-1.,0.)+tx*bx/.02)*(1.-bl*.4));
        nrm=normalize(mix(nrm,nd,ka)+ne*E*2.); nrm=mix(nrm,normalize(vN),fl*.9); nrm=normalize(mix(nrm,normalize(ne*.6+nd*.6),tm));
        ao=mix(1.,.38,sh)*mix(1.,mix(.5,1.,smoothstep(.1,.6,F)),ka*(1.-tm)); ao*=mix(1.,.55,(1.-E)*(1.-bl)*smoothstep(.075,.0,d-roof)); ao*=1.-.5*fr; wet=mix(wet,1.,fl); rough=mix(rough,.12,fl);
        if(hy>0.){col=mix(col,mix(${C('#a5561f')},${C('#e3a34e')},texture(uA,u*.7).b),hy); ao=mix(ao,.5,hy);} glow=col*vec3(.035,.014,.01)*ao+fc*fl*.1;
      }`});

  /* ---- meshes ---- */
  const gm = [[bb.make(), mBody, dBody], [tb.make(), mTube, dTube], [sb.make(), mSec, dSec], [hb.make(), mHair, dHair]].map(([g, m, d]) => {const o = new T.Mesh(g, m); o.customDepthMaterial = d; return o;});
  [[globs, mGlob, dGlob], [globs2, mGlob, dGlob], [cells, mCell, dCell], [flakes, mFlake, dFlake]].forEach(([o, m, d]) => {o.material = m; o.customDepthMaterial = d; gm.push(o);});
  gm.forEach((o, i) => {o.name = 'ihopala-' + ['lohko', 'putket', 'tupet', 'karvat', 'rasva', 'rasva-tausta', 'solut', 'hilse'][i]; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; group.add(o); trash.push(o.geometry, o.material, o.customDepthMaterial);});

  /* ---- labels ---- */
  const L = (id, n, a, y, w = .05) => ({id, n, anchor:new T.Vector3(...wall(a, y, w))}), pap = near(-.62);
  const parts = [L('sarveiskerros', 'Sarveiskerros', .95, 1.98), L('orvaskesi', 'Orvaskesi', 1.3, 1.76), L('nystykerros', 'Verinahan nystykerros', pap, 1.55), L('verinahka', 'Verinahan verkkokerros', -.75, .5), L('ihonalaiskudos', 'Ihonalaiskudos (rasva)', -2.3, -1.1, .08),
    L('karva', 'Karva', -2.12, 2.75, .12), L('karvatuppi', 'Karvatuppi', -1.5, .2, .08), L('karvasipuli', 'Karvasipuli', -1.28, -1.15, .08), L('talirauhanen', 'Talirauhanen', -2.08, 1.02, .12), L('karvankohottajalihas', 'Karvankohottajalihas', -2.35, 1.2, .08),
    L('hikirauhanen', 'Hikirauhanen', -.4, -.25, .25), L('hikitiehyt', 'Hikirauhasen tiehyt', -.29, .85), L('hikihuokonen', 'Hikihuokonen', PORE, 1.99), L('valtimo', 'Syvä verisuonipunos: valtimo', -2.6, at(...dA)(-2.6), .08), L('laskimo', 'Syvä verisuonipunos: laskimo', 2.3, at(...dV)(2.3), .1),
    L('pintapunos', 'Pinnallinen verisuonipunos', -1.1, 1.27), L('hiussuonet', 'Nystyn hiussuonisilmukka', near(1.05), 1.68), L('hermo', 'Ihohermo', .97, -.2, .12), L('meissner', 'Meissnerin keränen (kevyt kosketus)', mA, 1.6, .08), L('pacini', 'Pacinin keränen (värinä, paine)', pc[0], pc[1], .1), L('hermopaate', 'Vapaa hermopääte', near(.72) + .17, 1.75)];

  /* ---- state ---- */
  const col = new T.Color();
  function set(params = {}, dt = 0) {                                  // eases towards the goal, returns true while still moving
    for (const k in P) if (Number.isFinite(params[k])) goal[k] = clamp(params[k], k == 'orvaskesi' ? .5 : 0, k == 'orvaskesi' ? 4 : 1);
    if (params.vari != null) colGoal.copy(col.set(params.vari));
    const e = dt > 0 ? 1 - Math.exp(-dt*5) : 1; let move = false;
    for (const k in P) {const d = goal[k] - P[k]; if (Math.abs(d) < 5e-4) P[k] = goal[k]; else {P[k] += d*e; move ||= P[k] !== goal[k];} uni[NAME[k]].value = P[k];}
    const c = uni.uCol.value; c.lerp(colGoal, e); if (Math.abs(c.r - colGoal.r) + Math.abs(c.g - colGoal.g) + Math.abs(c.b - colGoal.b) > .003) move = true; else c.copy(colGoal);
    cells.visible = P.tulehdus > .01 || P.tukos > .01 || P.kasvain > .01; flakes.visible = P.hilse > .01; return move;
  }
  set();
  return {group, parts, set, dispose() {group.removeFromParent(); [globs, globs2, cells, flakes].forEach(m => m.dispose()); trash.forEach(o => o.dispose());}};
}
