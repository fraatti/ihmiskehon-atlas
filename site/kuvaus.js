// X-ray and MR pictures worked out from the model itself.
// X-ray: every surface adds its distance along the ray, with a minus sign where the ray goes in and a plus sign where it comes out. Summed over a closed body
// this is the thickness of the tissue, and times the attenuation coefficient it is what a detector would record.
// MR: the same sum taken only behind the slice tells which tissue the slice cuts at each point; its signal comes from published relaxation times.
import * as T from 'three';
import {HEAD, U, Batch, MARKS} from './ydin.js';

// attenuation at 60 keV, 1/cm: mass attenuation coefficient worked out from the make-up of the tissues (ICRU-44) with the tables of Elam ym. 2002, times density
const MU = {luu:.3148*1.92, pehmyt:.2048*1.06, rasva:.1974*.95, keuhko:.2053*.26, hohka:.24*1.18, kiille:.395*2.9, hammas:.345*2.14};
// relaxation times at 3 T in ms (T1, T2) and share of protons
const TT = {lihas:[1412,50,.8], rasva:[371,133,1], ydin:[365,133,.95], neste:[3620,767,1], rusto:[1240,37,.75], kudos:[1100,45,.8], valkea:[1084,69,.7], harmaa:[1820,99,.8], selkaydin:[993,78,.75], maksa:[809,34,.8], munuainen:[1142,76,.85], perna:[1328,61,.85], haima:[725,43,.8], hermo:[1083,78,.75], limakalvo:[1200,55,.8]};
const sig = ([a, b, p], TR, TE) => p*(1 - Math.exp(-TR/a))*Math.exp(-TE/b), SEQ = {t1:k => sig(TT[k], 600, 12)*1.75, fs:k => k === 'rasva' || k === 'ydin' ? .055 : sig(TT[k], 4000, 45)*1.35};
const LONG = {femur:[.62,1], tibia:[.52,1], humerus:[.40,1], radius:[.27,1], ulna:[.28,1], fibula:[.25,1], metacarpal:[.16,1], metatarsal:[.17,1], phalanx:[.10,1], clavicle:[.2,.8]}; // thickness of the hard wall in the middle of the shaft, cm
const SKIP = /capsule|membrane|bursa|ear$|hair|brow|fascia|kapseli|kalvo$|Verkkokalvo|Kovakalvo/i;

function matter(p) { // [extra attenuation, wall thickness, how hollow, 0], [T1, fluid-weighted, bone, 0]
  const e = p.en || '', n = p.n, s = p.s; let mu = 0, t = 0, hol = 0, k = 'kudos', bone = 0, dark = 0;
  if (p.kind === 4 || p.ham === undefined && SKIP.test(e) && s !== 'skin') return null;
  if (s === 'skin') return e === 'skin' ? [[.205, 0, 0, 1], [SEQ.t1('rasva'), SEQ.fs('rasva'), 0, 1]] : null;
  if (s === 'bone') {const L = Object.keys(LONG).find(q => e.includes(q) && !/condyle|head|patella/.test(e)); t = Math.min(L ? LONG[L][0] : /skull|frontal|parietal|occipital|temporal|mandible/.test(e) ? .16 : .07, p.wide*.03); hol = L ? LONG[L][1] : 0; mu = MU.hohka; k = 'ydin'; bone = 1;}
  else if (/^enamel/.test(e)) {mu = MU.kiille; dark = 1;} else if (/^dentine|^cementum/.test(e)) {mu = MU.hammas; dark = 1;} else if (/^dental pulp/.test(e)) k = 'limakalvo'; else if (/^periodontal/.test(e)) return null;
  else if (s === 'tooth') {mu = MU.hammas; t = .06; dark = 1;}
  else if (/lung/.test(e)) {mu = MU.keuhko; dark = .93;} else if (/trachea|bronch|sinus$/.test(e) || /^Henkitorvi|keuhkoputk/i.test(n)) {mu = .02; dark = 1;}
  else if (s === 'muscle') {mu = MU.pehmyt; k = 'lihas';} else if (s === 'heart') {mu = MU.pehmyt*1.01; k = 'lihas';} else if (s === 'artery' || s === 'vein') {mu = MU.pehmyt; dark = .9;}
  else if (s === 'cart') {mu = MU.pehmyt*1.03; if (/disc|Välilevy/i.test(e + n)) k = 'rusto'; else if (/menisc|kierukka/i.test(e + n)) dark = .95; else k = 'rusto';} else if (s === 'lig') {mu = MU.pehmyt; dark = .93;}
  else if (/ventricle$|aqueduct/.test(e) || /bladder$|eyeball|vitreous|Lasiainen/i.test(e + n)) {mu = MU.pehmyt; k = 'neste';}
  else if (/liver/.test(e)) {mu = MU.pehmyt*1.02; k = 'maksa';} else if (/kidney/.test(e)) {mu = MU.pehmyt; k = 'munuainen';} else if (/spleen/.test(e)) {mu = MU.pehmyt; k = 'perna';} else if (/pancrea/.test(e)) {mu = MU.pehmyt; k = 'haima';}
  else if (/spinal_cord/.test(p.id)) {mu = MU.pehmyt; k = 'selkaydin';} else if (/white matter|corpus callosum|fornix|commissure|capsule|stria|optic|pons|medulla|midbrain/.test(e)) {mu = MU.pehmyt; k = 'valkea';} else if (s === 'nerve') {mu = MU.pehmyt; k = 'harmaa';} else if (s === 'nervep') {mu = MU.pehmyt; k = 'hermo';}
  else if (s === 'digest') {mu = MU.pehmyt; k = 'limakalvo';} else mu = MU.pehmyt;
  const d = 1 - dark; return [[mu - .205, t, hol, 0], [SEQ.t1(k)*d - SEQ.t1('rasva'), SEQ.fs(k)*d - SEQ.fs('rasva'), bone, 0]];
}

const FRAG = `
centroid varying vec3 vRest,vW;varying float vPid;varying vec3 vNn;uniform highp sampler2D tP,tX;uniform float uSev,uTop;uniform vec4 uPl,uWk[${MARKS}],uWn[${MARKS}];
vec4 PF(int k){return texelFetch(tP,ivec2(k,int(vPid+.5)),0);}
float tri(float x){return abs(fract(x)-.5)-.25;}
void main(){
 int id=int(vPid+.5);vec4 a=texelFetch(tX,ivec2(0,id),0),b=texelFetch(tX,ivec2(1,id),0);if(b.w<-.5)discard;if(b.w>.5&&vG>.5)discard;
 vec3 R=vW-cameraPosition;float L=length(R);vec3 D=R/L;float s=gl_FrontFacing?-1.:1.;
#ifdef SLICE
 float t=(uPl.w-dot(cameraPosition,uPl.xyz))/dot(D,uPl.xyz);if(t<=0.||L<t)discard;vec3 X=cameraPosition+D*t;vec4 v=b;
 if(uSev>0.)for(int i=0;i<${MARKS};i++){float r=uWk[i].w;if(r<=0.)continue;vec3 e=(X-uWk[i].xyz)*100.;float R1=length(e)/r,w=(1.-smoothstep(.35,1.25,R1))*uSev;bool own=PF(5).w>0.;float ty=uWn[i].w;
  if(own&&ty>999.){float g=mod(ty,100.)*.5+.6;w=max(w*.45,(1.-smoothstep(g,g+1.2,abs(dot(e,uWn[i].xyz))))*(1.-smoothstep(.7,1.,R1))*uSev);v.y=mix(v.y,.95,w);v.x=mix(v.x,-.45,w*.6);} // blood and fluid fill the tear
  else if(own&&b.z>.5){float f=ty>799.?(1.-smoothstep(.7,2.2,abs(dot(e,uWn[i].xyz))))*(1.-smoothstep(.8,1.,R1))*uSev:0.;v.y=mix(v.y,.55,w*.8)-f*.5;v.x=mix(v.x,-.55,w*.6);v.z=b.z;} // marrow swells round a break, the break itself is a dark line
  else if(own)v.y=mix(v.y,.75,w*.7);
  else if(b.w>.5)v.y=mix(v.y,.5,w*.5);}
 gl_FragColor=vec4(v.xyz,b.w)*s;
#else
 float q=dot(vW-(cameraPosition+D*dot(PCEN,D)),D)*10.,q1=q;if(uTop>0.){if(vW.y>uTop)discard;q=(L-(uTop-cameraPosition.y)/D.y)*10.;}float mu=a.x,cr=1.,cut=0.;
 vec4 ax=PF(3);float al=abs(dot(vRest-PF(4).xyz,ax.xyz))/max(ax.w,1.),sh=1.-smoothstep(.5,.86,al),th=mix(min(a.y,.09),a.y,a.z>.5?sh:1.);mu=mix(mu,-.02,a.z*sh*.9);
 if(uSev>0.&&PF(5).w>0.&&b.z>.5)for(int i=0;i<${MARKS};i++){float ty=uWn[i].w;if(uWk[i].w<=0.||ty<799.||ty>999.)continue;vec3 N=uWn[i].xyz,C=uWk[i].xyz;
  vec3 e=(cameraPosition+D*dot(C-cameraPosition,D)-C)*100.;float f=1.-smoothstep(.86,1.,length(e)/uWk[i].w);if(f<=0.)continue; // where the ray passes the break, the same for every surface on the ray
  float g=clamp(uWk[i].w/30.,.25,1.);vec3 A=normalize(cross(N,vec3(.31,.22,1.))),B=cross(N,A);vec2 u=vec2(dot(e,A),dot(e,B))/g;float jag=g*(tri(u.x*.071+u.y*.018)*11.+tri(u.x*.043-u.y*.088+.3)*9.+tri(u.x*.23+u.y*.19)*3.4);
  float c=dot(D,N);c=c<0.?min(c,-.06):max(c,.06);float q0=dot(PCEN-(C-cameraPosition),D)*100.,z=dot(e,N)+jag+c*(q1*10.+q0),bb=mod(ty,100.);
  if(ty>899.){float h=4.;cut-=.45*clamp(z,-h,h)/c*.1*f*uSev;} // crushed bone is denser
  else{float h=(.6+.09*bb)*uSev;cut+=clamp(z,-h,h)/c*.1*f;cr*=1.-(1.-smoothstep(h,h+.25,abs(z)))*f;}}
 float wall=th>0.?(${MU.luu.toFixed(4)}-max(mu+.205,0.))*th/max(abs(dot(normalize(vNn),D)),.2)*cr:0.;
 gl_FragColor=vec4(s*mu*q-s*(mu+.18)*cut+wall,0.,0.,b.w*s*q);
#endif
}`;

export class Kuvaus {
  constructor(core) {
    this.core = core; const P = core.P, N = P.length, d = new Float32Array(N*2*4); P.forEach((p, i) => {const m = matter(p); d.set(m ? [...m[0], ...m[1]] : [0,0,0,0, 0,0,0,-1], i*8); p.xr = !!m;});
    this.tx = new T.DataTexture(d, 2, N, T.RGBAFormat, T.FloatType); this.tx.needsUpdate = true; const gl = core.gl, fl = gl.extensions.has('EXT_float_blend') && gl.extensions.has('EXT_color_buffer_float'); this.type = fl ? T.FloatType : T.HalfFloatType;
    this.un = {tX:{value:this.tx}, uWk:{value:Array.from({length:MARKS}, () => new T.Vector4())}, uWn:{value:Array.from({length:MARKS}, () => new T.Vector4())}, uTop:{value:0}, uDrop:{value:new T.Vector4(-1, -1, -1, -1)}}; this.away = '';
    const mat = slice => new T.ShaderMaterial({uniforms:{...U, ...this.un}, side:T.DoubleSide, transparent:true, depthTest:false, depthWrite:false, blending:T.CustomBlending, blendEquation:T.AddEquation, blendSrc:T.OneFactor, blendDst:T.OneFactor, defines:slice ? {SLICE:1} : {},
      vertexShader:HEAD + '\nvarying vec3 vNn;flat varying vec3 vCen;varying float vG;uniform vec4 uDrop;void main(){float g=bi.x;vG=g>uDrop.x&&g<uDrop.y||g>uDrop.z&&g<uDrop.w?1.:0.;vec3 p,n;body(p,n);vNn=n;vec3 c=PT(4).xyz*.01;vCen=c-cameraPosition;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}'.replace('flat varying vec3 vCen;', 'varying vec3 vCen;'), fragmentShader:'varying vec3 vCen;varying float vG;\n#define PCEN vCen\n' + FRAG});
    this.b = new Batch(core.geo, mat(0), N); this.mx = this.b.material; this.ms = mat(1); this.sc = new T.Scene(); this.sc.add(this.b);
    this.post = new T.ShaderMaterial({depthTest:false, depthWrite:false, blending:T.NoBlending, uniforms:{a:{value:null}, bl:{value:null}, eq:{value:0}, w:{value:new T.Vector4(0, 2, 0, 0)}, px:{value:new T.Vector2()}, m:{value:0}, cx:{value:1}, seed:{value:0}}, vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader:`
      varying vec2 u;uniform sampler2D a,bl;uniform float eq;uniform vec4 w;uniform vec2 px;uniform float m,cx,seed;float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float gn(vec2 p){return h(p)+h(p+17.3)+h(p+41.7)-1.5;}
      vec4 g(vec2 o){return texture2D(a,u+o*px);}
      void main(){vec4 c=g(vec2(0.))*.4+(g(vec2(1.,0.))+g(vec2(-1.,0.))+g(vec2(0.,1.))+g(vec2(0.,-1.)))*.15;
       if(m>4.5){vec4 s=vec4(0.);for(int i=-4;i<=4;i++)for(int j=-4;j<=4;j++)s+=texture2D(a,u+vec2(float(i),float(j))*px*1.5)*exp(-float(i*i+j*j)*.09);gl_FragColor=s;return;}
       if(m>3.5){vec4 s=vec4(0.);for(int i=0;i<8;i++)for(int j=0;j<8;j++){vec4 q=texture2D(a,u+(vec2(float(i),float(j))/7.-.5)*px);float k=smoothstep(.05,.5,q.a);s+=vec4(max(q.r,0.)*k,0.,0.,k);}gl_FragColor=s/64.;return;}
       if(eq>0.){vec4 b=texture2D(bl,u);c.r-=eq*(b.r/max(b.a,1e-3)-1.);} // thick and thin places are evened out, as digital X-ray machines do
       if(m>2.5){float v=clamp((c.r+3.)/12.,0.,1.)*255.;gl_FragColor=vec4(floor(v)/255.,fract(v),c.a>.4?1.:0.,1.);return;}
       float v;if(m<.5){v=clamp((c.r-w.x)/max(w.y-w.x,.05),0.,1.4);v=v*(1.35-.35*v);float in_=smoothstep(.05,.5,c.a);v=mix(0.,v,in_)+gn(gl_FragCoord.xy+seed)*.012*in_;}
       else{float body=clamp(c.a,0.,1.),bo=c.b,ed=1.;if(bo>.4)for(int i=0;i<8;i++){float t=float(i)*.785;ed=min(ed,g(vec2(cos(t),sin(t))*cx).b);}v=(m<1.5?c.r:c.g);v=mix(v,.03,smoothstep(.75,.25,ed)*smoothstep(.4,.6,bo));v=max(v,.012)*body;
        v+=gn(gl_FragCoord.xy+seed)*(.022*body+.008);v=pow(clamp(v,0.,1.),.82);}
       gl_FragColor=vec4(vec3(v)*vec3(.985,1.,1.01),1.);}`});
    this.q = new T.Scene(); const f = new T.Mesh(new T.PlaneGeometry(2, 2), this.post); f.frustumCulled = false; this.q.add(f); this.qc = new T.Camera(); this.lo = [0, 1].map(() => new T.WebGLRenderTarget(4, 4, {depthBuffer:false, type:T.HalfFloatType})); this.small = new T.WebGLRenderTarget(48, 48, {depthBuffer:false}); this.px = new Uint8Array(48*48*4); this.at = 0;
  }
  marks(L) {this.un.uWk.value.forEach((v, i) => {const m = L[i]; if (!m) {v.set(0,0,0,0); return;} v.set(m.at.x, m.at.y, m.at.z, m.r); this.un.uWn.value[i].set(m.n.x, m.n.y, m.n.z, m.ty);});}
  // what is held out of the way while the picture is taken: the arms, or the other leg. mark: where the picture is aimed
  aside(at, side, foot) {this.foot = foot && at && at.y < 1.6 ? at.x > 0 ? 58.5 : 32.5 : 0; if (this.foot) {this.arms = this.leg = this.only = 0; this.un.uDrop.value.set(-1, -1, -1, -1); this.un.uTop.value = .95; return;} this.un.uTop.value = 0; const arms = at && at.y < 13 && Math.abs(at.x) < 2.1, leg = side && at && at.y < 8.2 ? Math.sign(at.x) : 0; this.arms = arms; this.leg = leg; this.un.uDrop.value.set(arms ? 10.5 : -1, arms ? 29.5 : -1, arms ? 36.5 : -1, arms ? 55.5 : -1); this.only = at && !arms && at.y < 12.3 && Math.abs(at.x) > 1.9 ? Math.sign(at.x) : 0; if (this.only) this.un.uDrop.value.set(...(this.only > 0 ? [-1, 36.5, 55.5, 99] : [-1, 10.5, 29.5, 99])); if (leg) this.un.uDrop.value.set(...(leg > 0 ? [29.5, 34.5] : [55.5, 60.5]), arms ? 10.5 : -1, arms ? 29.5 : -1);}
  gone(p) {const g = p.dom; if (this.foot) return p.en !== 'skin' && (g < this.foot - 2 || g > this.foot + 2); if (this.only && p.en !== 'skin') return this.only > 0 ? g < 36.5 || g > 55.5 : g < 10.5 || g > 29.5; return this.arms && (g > 10.5 && g < 29.5 || g > 36.5 && g < 55.5) || this.leg > 0 && g > 29.5 && g < 34.5 || this.leg < 0 && g > 55.5;}
  render(cam, mode, hidden) { // mode: rontgen, t1, fs
    const gl = this.core.gl, size = gl.getDrawingBufferSize(new T.Vector2()), slice = mode !== 'rontgen'; if (!this.rt || this.rt.width !== size.x || this.rt.height !== size.y) {this.rt?.dispose(); this.rt = new T.WebGLRenderTarget(size.x, size.y, {type:this.type, depthBuffer:false, minFilter:T.NearestFilter, magFilter:T.NearestFilter});}
    const B = this.b; B.material = slice ? this.ms : this.mx; B._multiDrawCount = 0; U.uRest.value = this.core.posed ? 0 : 1; const f = new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)), b = new T.Box3(), k = innerHeight*gl.getPixelRatio()/(2*Math.tan(cam.fov*Math.PI/360)), tooth = new Set(this.core.P.filter(p => p.ham !== undefined).map(p => p.ham));
    for (const p of this.core.P) {if (!p.m || !p.xr || hidden.has(p.k) || tooth.has(p.k) || this.gone(p)) continue; b.copy(p.box).translate(p.off); if (!f.intersectsBox(b)) continue; const r = b.min.distanceTo(b.max)*.5, d = Math.max(.05, b.getCenter(new T.Vector3()).distanceTo(cam.position) - r*.6); B.add(p, r*k/d*Math.sqrt(9e3/p.f) < 140);}
    const c0 = gl.getClearColor(new T.Color()), a0 = gl.getClearAlpha(), tm = gl.toneMapping, sm = gl.shadowMap.autoUpdate; gl.shadowMap.autoUpdate = false; gl.toneMapping = T.NoToneMapping; gl.setClearColor(0, 0); gl.setRenderTarget(this.rt); gl.clear(); gl.render(this.sc, cam);
    const u = this.post.uniforms; u.a.value = this.rt.texture; u.px.value.set(1/size.x, 1/size.y); u.seed.value = 0; u.eq.value = 0;
    if (!slice) {const w = Math.ceil(size.x/size.y*48), h = 48; for (const l of this.lo) if (l.width !== w) l.setSize(w, h); u.m.value = 4; u.px.value.set(1/w, 1/h); gl.setRenderTarget(this.lo[0]); gl.render(this.q, this.qc); u.a.value = this.lo[0].texture; u.m.value = 5; gl.setRenderTarget(this.lo[1]); gl.render(this.q, this.qc); u.a.value = this.rt.texture; u.px.value.set(1/size.x, 1/size.y); u.bl.value = this.lo[1].texture; u.eq.value = .85;}
    if (!slice && performance.now() - this.at > 300) { // exposure: from the thinnest to the thickest place in the picture
      this.at = performance.now(); u.m.value = 3; gl.setRenderTarget(this.small); gl.render(this.q, this.qc); gl.readRenderTargetPixels(this.small, 0, 0, 48, 48, this.px); const v = []; for (let i = 0; i < this.px.length; i += 4) if (this.px[i+2] > 128) v.push((this.px[i] + this.px[i+1]/255)/255*12 - 3);
      if (v.length > 20) {v.sort((x, y) => x - y); u.w.value.set(v[v.length*.06|0] - .1, Math.max(v[Math.min(v.length - 1, v.length*.99|0)], v[v.length*.06|0] + .55), 0, 0);} }
    u.m.value = slice ? mode === 't1' ? 1 : 2 : 0; u.cx.value = Math.max(1.2, k/cam.position.distanceTo(this.at3 || cam.position)*.012 || 1.2); gl.setRenderTarget(null); gl.render(this.q, this.qc); gl.setClearColor(c0, a0); gl.toneMapping = tm; gl.shadowMap.autoUpdate = sm;
  }
}
