// Render core. Every body part lives in one shared vertex/index buffer and is drawn with a handful of multi-draw calls.
// Posing, breathing, heartbeat, gut waves, muscle bulging and lesions are all computed in the vertex shader from small data textures.
import * as T from 'three';

export const KINDS = 5, MARKS = 12, COLS = 12; // column 8: bump strength, surface type, subsurface softness, slenderness (see SURF in atlas.js); 9-11: how a disease changes the whole part (paint in toiminnot.js): tint and its strength | swelling mm, height and width of nodules mm, opacity when see-through | from-to along the vessel or gut, winding mm, softness of the ends
function noiseTable() { // 64^3 random lattice. Each texel also holds its y and z neighbours, so two fetches give all eight corners of a cell.
  const n = 64, h = new Uint8Array(n*n*n), d = new Uint8Array(n*n*n*4), f = v => {v = v*.3183099; return v - Math.floor(v);}; let i = 0;
  for (let z = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {const a = f(x + 2.2305)*17, b = f(y + .355)*17, c = f(z + 1.3163)*17, v = a*b*c*(a+b+c); h[i++] = (v - Math.floor(v))*255.99;}
  const at = (x, y, z) => h[(z%n)*n*n + (y%n)*n + x]; i = 0; for (let z = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {d[i++] = at(x, y, z); d[i++] = at(x, y+1, z); d[i++] = at(x, y, z+1); d[i++] = at(x, y+1, z+1);}
  const t = new T.Data3DTexture(d, n, n, n); t.wrapS = t.wrapT = t.wrapR = T.RepeatWrapping; t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; return t;
}
export const U = { // shared uniforms
  tP:{value:null}, tB:{value:null}, tG:{value:null}, tN:{value:null}, uRest:{value:1}, uLo:{value:new T.Vector3()}, uSc:{value:1}, uGrp:{value:1}, uCut:{value:0}, uFront:{value:0}, uPl:{value:new T.Vector4()}, uDis:{value:new Float32Array(16)},
  uBr:{value:0}, uHb:{value:new T.Vector4(0,0,0,0)}, uTau:{value:new T.Vector4(9,9,0,0)}, uFx:{value:new T.Vector4(0,0,0,0)}, uFlow:{value:new T.Vector4(0,0,0,0)}, uAir:{value:new T.Vector4(0,0,0,0)},
  uMk:{value:Array.from({length:MARKS}, () => new T.Vector4(0,0,0,1))}, uMc:{value:Array.from({length:MARKS}, () => new T.Vector4(0,0,0,0))}, uSev:{value:0}, uHeat:{value:0},
  uAge:{value:new T.Vector4(0,0,0,0)}, uAge2:{value:new T.Vector4(0,0,0,0)}, uAgeW:{value:new T.Vector2()}, tA:{value:null}, uAn:{value:new T.Vector2()},
};
/* uAge: shape change of the skin, wrinkles, share of grey hair, hair loss front (Norwood order); uAge2: muscle thinning, mm per step of the skin displacement, age spots, sag of brightness
   uHb: atrial contraction, ventricular contraction (0..1); uTau: seconds since the last and the previous heartbeat, pulse wave speed mm/s, pulse strength
   tA: change of the skin normals from young to old, one texel per vertex of the skin; uAn: its first vertex, 1 when loaded
   uFx: strength of blood streaks, gut content, nerve signals, air; uFlow: travelled mm in arteries, veins, nerves, air; uAir: airway narrowing, left/right lung collapse */

// Domes on a surface, one per cell of a random lattice: x = height 0..1, yzw = its slope. Marks carry their kind in uMc.w: 0-99 a plain bulge, 800 and 900 broken bone, from 1000 on kind*100 + 50 + bulge.
const KNOB = `vec3 kh(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
vec4 knob(vec3 p){vec3 c=floor(p),b=vec3(0.);float d=9.;for(int i=0;i<27;i++){vec3 o=c+vec3(float(i%3)-1.,float((i/3)%3)-1.,float(i/9)-1.),k=kh(o+71.),e=p-o-.1-.8*k;float w=.8+2.4*fract(k.x*7.3+k.y*3.1),r=dot(e,e)*w;if(r<d){d=r;b=e*w;}}return vec4(1.-min(d,1.),d<1.?-2.*b:vec3(0.));}
float mb(float w){return w<0.?w:w<1000.?mod(w,100.):mod(w,100.)-50.;}
float span(vec4 s,float f){if(s.y<=s.x)return 1.;float e=max((s.y-s.x)*s.w,1e-5);return smoothstep(s.x,s.x+e,f)*(1.-smoothstep(s.y-e,s.y,f));}`;
const HEAD = `
attribute vec4 pa,nt,fb,bi,bw;attribute float pid;
uniform highp sampler2D tP,tB;uniform sampler2D tG,tA;uniform vec2 uAn;uniform vec3 uLo;uniform float uSc,uBr,uSev,uRest;uniform vec2 uAgeW;uniform vec4 uAge,uAge2,uHb,uTau,uFx,uAir,uMk[${MARKS}],uMc[${MARKS}];
${KNOB}
vec4 PT(int k){return texelFetch(tP,ivec2(k,int(pid+.5)),0);}
vec3 sg(vec3 b){return (b-step(127.5,b)*256.)/127.;}
vec3 zup(vec3 v){return vec3(v.x,v.z,-v.y);}
vec4 fetchB(float g,int r){return texelFetch(tB,ivec2(int(g+.5)*3+r,0),0);}
float pressure(float s){return s<0.?0.:smoothstep(0.,.07,s)*exp(-max(s-.12,0.)*4.2);}
float pulseAt(float mm){float d=mm/max(uTau.z,1.);float a=uTau.x-.09-d;return a>=0.?pressure(a):pressure(uTau.y-.09-d);}
bool hairy(vec4 t6){return t6.x>9.5&&t6.y>30.&&PT(8).y>13.5;}
float ageF(vec3 q){float hd=smoothstep(1400.,1450.,q.y),ws=smoothstep(770.,1000.,q.y)*(1.-smoothstep(1080.,1290.,q.y))*(1.-smoothstep(150.,175.,abs(q.x)));return mix(mix(uAgeW.x,uAgeW.y,ws),uAge.x,hd);} // limbs, waist and head follow their own measured curves
void deform(inout vec3 p,vec3 n,vec3 q,float flow,vec4 t5,vec4 t6,out float mk){
  mk=0.;
  if(uBr!=0.){ // breathing: ribs swing up and out, the dome of the diaphragm sinks, the belly gives way
    float tor=1.-smoothstep(150.,190.,abs(q.x));float dz=clamp((q.z-45.)/150.,0.,1.2);
    float rib=smoothstep(1090.,1190.,q.y)*(1.-smoothstep(1330.,1430.,q.y))*tor;
    p+=uBr*rib*vec3(q.x*.045,dz*7.,dz*9.);
    float rr=length(vec2(q.x/128.,(q.z-112.)/92.));
    float dome=smoothstep(940.,1110.,q.y)*(1.-smoothstep(1160.,1330.,q.y))*(1.-smoothstep(.5,.98,rr));p.y-=uBr*dome*17.;
    float bel=smoothstep(900.,1000.,q.y)*(1.-smoothstep(1080.,1160.,q.y))*tor;p.z+=uBr*bel*dz*9.;
  }
  if(t6.w>.5&&t6.w<1.5){ // heart: ventricles shorten, narrow and twist, atria squeeze just before
    vec3 C=vec3(22.,1238.,122.),ax=normalize(vec3(.62,-.62,.48)),r=q-C;float a=dot(r,ax);float wv=smoothstep(-22.,8.,a),wa=1.-wv;
    float s=1.-.15*uHb.y*wv-.10*uHb.x*wa+.04*uHb.x*wv;float th=.16*uHb.y*wv*smoothstep(0.,60.,a);vec3 rr=r*cos(th)+cross(ax,r)*sin(th)+ax*a*(1.-cos(th));p+=rr*s-r;
  }else if(t6.w>1.5&&t6.w<3.5){float k=t6.w<2.5?uAir.y:uAir.z;vec3 H=vec3(t6.w<2.5?22.:-22.,1262.,86.);p+=(H-q)*k;p+=n*uFx.w*0.;}
  if(t6.x>.5&&t6.x<1.5)p+=n*pulseAt(flow)*uTau.w*(.35+.25*min(t6.y,6.)*.2);
  else if(t6.x>2.5&&t6.x<3.5&&uFx.y>0.){vec4 g=texture2D(tG,vec2(flow,.5));p+=n*(g.r*(flow>.22&&flow<.64?1.2:3.6)-g.g*3.2)*uFx.y;}
  else if(t6.x>4.5&&t6.x<5.5)p-=n*uAir.x*min(t6.y*.5,2.2)*smoothstep(40.,150.,flow);
  if(t6.x>9.5){
    if(hairy(t6)){float x=fb.w/255.;p-=zup(sg(fb.xyz))*127.*uAge2.y*(1.-mix(1.,smoothstep(-.02,.34,x-uAge.w),smoothstep(0.,.06,uAge.w))*(1.-.5*uAge.x));} // the free bytes of hair hold its height above the scalp: it sinks into the skin where it falls out and is cut shorter with age
    else if(uAge.x>0.)p+=zup(sg(fb.xyz))*127.*uAge2.y*ageF(q);}
  float sw=t5.z-(t6.x>8.5&&t6.x<9.5?uAge2.x:0.);if(sw!=0.){vec4 a=PT(3),m=PT(4);float al=dot(q-m.xyz,a.xyz)/a.w;p+=n*sw*t6.y*max(0.,1.-al*al);}
  if(uSev>0.&&t5.w>0.)for(int i=0;i<${MARKS};i++){vec4 k=uMk[i];float w=1.-smoothstep(.25,1.,distance(q,k.xyz)/k.w);if(w>0.){
    if(uMc[i].w>999.&&uMc[i].w<1999.){float b=mod(uMc[i].w,100.)*.5*uSev;p-=n*(uMc[i].w<1099.?1.5:1.+b*.35)*(1.-smoothstep(b*.7,b+6.,abs(dot(q-k.xyz,uMc[i].xyz))))*w*uSev;} // torn soft tissue: 10 cut through, 11 a split in a muscle, b mm wide; the ends taper
    else if(uMc[i].w>799.&&uMc[i].w<1999.){vec3 N=uMc[i].xyz;float s=dot(q-k.xyz,N),b=mod(uMc[i].w,100.)*w*uSev;if(uMc[i].w>899.)p-=N*s*b*.01;else if(s>0.)p+=normalize(cross(N,vec3(.03,.05,1.)))*b;} // broken bone: 8 the far side slips b mm, 9 the bone is crushed by b per cent
    else p+=n*mb(uMc[i].w)*w*uSev;mk=max(mk,w);}}
  if(uSev>0.&&t6.x<9.5){vec4 a=PT(10),b=PT(11);if(a.x!=0.||a.y>0.||b.z>0.){float w=span(b,flow)*uSev; // the whole part swells, shrinks, turns nodular or winds
    float s=a.x;if(b.z>0.){p+=b.z*w*vec3(sin(flow*.115)+.5*sin(flow*.31),.0,sin(flow*.083+1.3)*.8+.4*sin(flow*.27));s*=.55+.45*sin(flow*.19)+.35*sin(flow*.071+2.);}
    if(a.y>0.)s+=a.y*(knob(q/a.z).x-.4);p+=n*s*w;}}
}
centroid varying vec3 vRest,vW,vFib;centroid varying vec4 vAF;centroid varying float vEx;flat varying float vPid;
void body(out vec3 P,out vec3 N){
  vec3 q=zup(pa.xyz*uSc/65535.+uLo),n=zup(sg(nt.xyz));vec4 t0=PT(0),t5=PT(5),t6=PT(6);float raw=fb.x+fb.y*256.,flow=t6.x>2.5&&t6.x<3.5?raw/65535.:raw*.1;
  bool sk=t6.x>9.5&&PT(8).y<13.5;
  if(sk&&uAn.y>0.&&uAge.x>0.){int i=gl_VertexID-int(uAn.x+.5);n=normalize(n+sg(texelFetch(tA,ivec2(i&511,i>>9),0).xyz*255.)*ageF(q));} // folds catch the light
  float mk;vec3 p=q;deform(p,n,q,flow,t5,t6,mk);p*=.01;
  vec4 w=bw/255.;vec3 o=vec3(0.),m=vec3(0.);
  if(uRest>.5){o=p;m=n;}else for(int i=0;i<4;i++){float k=w[i];if(k<=0.)continue;float g=bi[i];vec4 a=fetchB(g,0),b=fetchB(g,1),c=fetchB(g,2);vec4 h=vec4(p,1.);o+=k*vec3(dot(a,h),dot(b,h),dot(c,h));m+=k*vec3(dot(a.xyz,n),dot(b.xyz,n),dot(c.xyz,n));}
  P=o+t0.xyz;N=m;vRest=q;vW=P;vFib=t6.x>8.5?zup(sg(fb.xyz)):vec3(0.);float ao=floor(pa.w/256.);vAF=vec4((pa.w-ao*256.)/255.,ao/255.,t6.x>8.5?nt.w/255.:flow,mk);vPid=pid;vEx=t6.x>9.5?sk?-fb.w/255.:max(fb.w,1.)/255.:0.;if(t6.x>9.5)vFib=vec3(0.);
  #ifdef KIND
  #if KIND==4
  vFib=n;
  #endif
  #endif
}`;
const FHEAD = `centroid varying vec3 vRest,vW,vFib;centroid varying vec4 vAF;centroid varying float vEx;flat varying float vPid;uniform highp sampler2D tP;uniform sampler2D tG;uniform highp sampler3D tN;uniform float uCut,uGrp,uDis[16],uSev,uHeat;uniform vec4 uAge,uAge2,uPl,uTau,uFx,uFlow,uMk[${MARKS}],uMc[${MARKS}];
${KNOB}
vec4 PF(int k){return texelFetch(tP,ivec2(k,int(vPid+.5)),0);}
float h3(vec3 p){p=fract(p*.3183099+vec3(.71,.113,.419));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn(vec3 x){vec3 i=floor(x),f=x-i;return texture(tN,(i+f*f*(3.-2.*f)+.5)/64.).r;}
vec4 vd(vec3 x){vec3 i=floor(x),f=x-i,u=f*f*(3.-2.*f),d=6.*f*(1.-f);ivec3 I=ivec3(i);vec4 A=texelFetch(tN,I&63,0),B=texelFetch(tN,(I+ivec3(1,0,0))&63,0),D=B-A;
 vec2 y=vec2(1.-u.y,u.y),z=vec2(1.-u.z,u.z);vec4 w=vec4(y*z.x,y*z.y),M=A+D*u.x;
 return vec4(dot(M,w),d*vec3(dot(D,w),(M.y-M.x)*z.x+(M.w-M.z)*z.y,(M.z-M.x)*y.x+(M.w-M.y)*y.y));}
float tri(float x){return abs(fract(x)-.5)-.25;}
float torn(vec3 e,vec3 N,float r,float b){ // mm to the frayed edge of a tear across the fibres N, negative inside the gap; e = offset from the mark
 vec3 A=normalize(cross(N,vec3(.31,.22,1.))),B=cross(N,A);vec2 u=vec2(dot(e,A),dot(e,B));float s=dot(e,N),z=s<0.?3.:21.,h=b*.5*uSev*(1.-smoothstep(.55,1.,length(e)/r));
 return abs(s)-h+min(1.,h/3.)*((vn(vec3(u*1.7,z))-.5)*b*.55+(vn(vec3(u*.5,z+7.))-.5)*b*.45)+(h<.05?.3:0.);}
float crack(vec3 e,vec3 N,float r,float px,float thin,out float halo){ // jagged break where the plane through the mark cuts the bone; e = offset from the mark, N = along the bone
 float g=clamp(r/30.,.25,1.),R=length(e)/r;vec3 A=normalize(cross(N,vec3(.31,.22,1.))),B=cross(N,A);vec2 u=vec2(dot(e,A),dot(e,B))/g;
 float s=abs(dot(e,N)+g*(tri(u.x*.071+u.y*.018)*11.+tri(u.x*.043-u.y*.088+.3)*9.+tri(u.x*.23+u.y*.19)*3.4)),w=max((.18+.62*uSev)*(.35+.65*g)*thin,px*.75),f=(1.-smoothstep(.86,1.,R))*min(1.,uSev*3.);
 halo=(1.-smoothstep(w,w+4.*g,s))*f;return (1.-smoothstep(w,w+max(px,.12),s))*f;}
const mat3 RO=mat3(.36,.48,-.8,-.8,.6,0.,.48,.64,.6); // turns the noise lattice away from the body axes
float brow(vec3 p,float far){float x=abs(p.x);vec2 d=normalize(vec2(1.,.34-x*.011));float u=x*d.x+p.y*d.y,v=p.y*d.x-x*d.y;vec3 q=vec3(u*.17,v*2.6,p.z*.5+sign(p.x)*9.);float w=max(max(fwidth(v),far*.045)*2.6,.02);return mix(smoothstep(.40,.60,vn(q)*.65+vn(q*vec3(1.4,2.1,1.))*.35),.55,smoothstep(.5,1.4,w));} // single brow hairs
float line(float n,float w){float a=max(fwidth(n),1e-4);return (1.-smoothstep(w,w+a*1.5,abs(n-.5)))*min(1.,w*2.2/a);} // thin vessel-like line that fades instead of flickering
float fade(vec3 q){vec3 w=fwidth(q);return 1.-smoothstep(.22,.75,max(w.x,max(w.y,w.z)));}
vec3 foodCol(float h){return h<.5?mix(vec3(1.,.72,.30),vec3(.80,.62,.16),h*2.):mix(vec3(.80,.62,.16),vec3(.42,.22,.08),h*2.-1.);}
float pressF(float s){return s<0.?0.:smoothstep(0.,.07,s)*exp(-max(s-.12,0.)*4.2);}
vec3 flowGlow(float ty,float f,float hotm){vec3 o=vec3(0.);
 if(uFx.x>0.&&ty>.5&&ty<2.5){bool ar=ty<1.5;float s=ar?fract((f-uFlow.x)/70.):fract((f+uFlow.y)/70.);float b=smoothstep(.0,.12,s)*(1.-smoothstep(.12,.55,s));float d=f/max(uTau.z,1.);float a=uTau.x-.09-d;float pw=ar?(a>=0.?pressF(a):pressF(uTau.y-.09-d)):.35;o+=(ar?vec3(1.,.36,.22):vec3(.34,.55,1.))*(b*.75+pw*.35)*uFx.x;}
 if(uFx.z>0.&&ty>3.5&&ty<4.5&&hotm>0.){float s=(fract((f-uFlow.z)/520.)-.5)*520.;o+=vec3(1.,.93,.55)*exp(-s*s/900.)*2.2*uFx.z;}
 return o;}`;
const DISC = `
 if(uSev>0.&&PF(5).w>0.)for(int i=0;i<${MARKS};i++)if(uMc[i].w>999.&&uMc[i].w<1099.&&torn(vRest-uMk[i].xyz,uMc[i].xyz,uMk[i].w,uMc[i].w-1000.)<0.)discard;
#ifndef KIND
 if(PF(8).y>13.5&&PF(6).y<30.)discard; // the thin sheet of eyebrow hairs throws no speckled shadow on the skin under it
#endif
#if !defined(KIND)||KIND==4
 if(uAge.w>0.&&vEx>0.&&vEx+(vn(vec3(vRest.x*2.1,vRest.y*.07,vRest.z*2.1)+3.)-.5)*.16<uAge.w)discard; // hair that has gone casts no shadow either
#endif
#ifdef CUTS
 if(uCut>.5&&dot(vW,uPl.xyz)>uPl.w)discard;
 float dis=uDis[int(PF(5).x+.5)];float dedge=0.;
 if(dis>0.){float dn=vn(vRest*.055)*.6+vn(vRest*.21)*.4;float dh=dis*1.5-.25+(dn-.5)*.5;float dv=vRest.y/1685.;if(dv>1.-dh)discard;dedge=smoothstep(.035,.0,1.-dh-dv);}
#endif`;
const share = s => Object.assign(s.uniforms, U);
const vert = src => (HEAD + '\n' + src).replace('#include <batching_pars_vertex>', '').replace('#include <batching_vertex>', 'vec3 gP,gN;body(gP,gN);')
  .replace('#include <beginnormal_vertex>', 'vec3 objectNormal=gN;').replace('#include <defaultnormal_vertex>', 'vec3 transformedNormal=normalMatrix*gN;')
  .replace('#include <begin_vertex>', 'vec3 transformed=gP;').replace('#include <project_vertex>', 'vec4 mvPosition=viewMatrix*vec4(gP,1.);gl_Position=projectionMatrix*mvPosition;')
  .replace('#include <worldpos_vertex>', 'vec4 worldPosition=vec4(gP,1.);');

export const LOOKS = {}; // extra shader defines; NAIS: the female body, whose face and hands are not where the painted details of the male skin are
export function tissue(kind, cuts) {
  const m = new T.MeshPhysicalMaterial({clearcoat:1, clearcoatRoughness:kind === 3 ? .42 : .24, side:cuts ? T.DoubleSide : T.FrontSide}); m.defines = {...m.defines, KIND:kind, ...LOOKS}; if (cuts) m.defines.CUTS = 1;
  m.onBeforeCompile = s => {
    share(s); s.vertexShader = vert(s.vertexShader);
    s.fragmentShader = FHEAD + '\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', DISC)
      .replace('#include <color_fragment>', `
        vec4 t0=PF(0),t1=PF(1),t2=PF(2),t5=PF(5),t6=PF(6),t8=PF(8);vec2 AO=clamp(vAF.xy,0.,1.);AO.y=mix(AO.y,1.,uAge.w*smoothstep(1555.,1580.,vRest.y)); /* a bald scalp is no longer in the shade of hair */ float occ=AO.x*mix(1.,AO.y,uGrp*.75);float mkw=0.,matt=0.;vec3 uB=t2.rgb;vec3 gh=vec3(0.);float rgh=0.;vec3 cA=t1.rgb;float big=vn(vRest*.045);
        #if KIND==1
          vec4 t3=PF(3),t4=PF(4);vec3 rel=vRest-t4.xyz;float al=dot(rel,t3.xyz);float ff=dot(vFib,vFib);float fb1,kk1,f2,k2;
          vec3 pr=rel-t3.xyz*al;pr+=(vn(vRest*.03)-.5)*5.;vec3 q2=pr*1.35+t3.xyz*al*.03;f2=.5;k2=0.;
          if(ff>.2){vec3 fd=normalize(vFib);vec3 ax=t3.xyz*.62,rs=rel-ax*dot(rel,t3.xyz),fs=fd-ax*dot(fd,t3.xyz);fs*=.76/max(length(fs),.45);vec3 b=RO*(rs*.72),fr=RO*fs;kk1=fade(b);fb1=.5;if(kk1>.01){vec4 a=vec4(0.);for(int i=-3;i<=3;i++){float t=float(i);a+=vd(b+fr*t)*(1.-t*t*.055);}a/=5.46;fb1=clamp((a.x-.5)*2.7+.5,0.,1.);vec3 gg=(a.yzw*RO)*2.7*.72*.40*kk1;gh+=gg-ax*dot(gg,t3.xyz);}
            vec3 c=RO*(rs*2.1)+5.3;float kc=fade(c);if(kc>.02){vec4 a=vec4(0.);for(int i=-2;i<=2;i++){float t=float(i);a+=vd(c+fr*t)*(1.-t*t*.11);}a/=3.9;f2=clamp((a.x-.5)*2.3+.5,0.,1.);k2=kc;vec3 gg=(a.yzw*RO)*2.3*2.1*.10*kc;gh+=gg-ax*dot(gg,t3.xyz);}}
          else{vec3 q1=pr*.42+t3.xyz*al*.012;vec4 a=vd(q1);fb1=a.x;kk1=fade(q1);gh+=a.yzw*.42*.6*kk1;}
          float fbr=.5+(fb1-.5)*kk1*1.1+(f2-.5)*k2*.8;cA=mix(cA,uB,clamp(.12+(1.-fbr)*.85+(big-.5)*.7,0.,1.));cA=mix(cA,vec3(.56,.40,.36),smoothstep(.5,.95,vn(vRest*.021+3.))*.22+(fbr>.62?(fbr-.62)*.35:0.));
          float te;if(ff>.2)te=smoothstep(.22,.82,vAF.z+.10*(fbr-.5));else te=t4.w*smoothstep(.70+.16*(vn(pr*.16)-.5)+.10*(fbr-.5),1.0,abs(al)/t3.w)*1.5;
          te=clamp(te,0.,1.);cA=mix(cA,vec3(.80,.74,.63)*(.80+.28*fbr),te*.92);rgh=-.08*te+(1.-fbr)*.12+(big-.5)*.16;
          float sep=smoothstep(.80,.42,AO.y+(big-.5)*.35)*uGrp*(1.-te);cA=mix(cA,vec3(.74,.55,.34),sep*.24); // loose connective tissue and fat between muscles
          if(uHeat>0.){vec3 hc=t5.y<0.?vec3(.17,.19,.24):mix(vec3(.20,.24,.36),mix(vec3(.95,.42,.10),vec3(1.,.88,.35),smoothstep(.45,1.,t5.y)),smoothstep(.02,.45,t5.y));cA=mix(cA,hc*(.62+.5*fbr),uHeat*.86*(1.-te*.7));}
        #elif KIND==2
          vec3 q=vRest*.33;vec4 g1=vd(q);float n1=g1.x,kf=fade(q);vec3 qq=RO*(vRest*1.2);vec4 g2=vd(qq);g2.yzw=g2.yzw*RO;float k2=fade(qq);gh+=(g1.yzw*.33*.42*kf+g2.yzw*1.2*.09*k2)*t8.x;rgh=(big-.5)*.16+(g2.x-.5)*.10*k2;
          cA=mix(cA,uB,clamp((1.-big)*.55+(1.-n1)*.4*kf,0.,1.));
          float ty=t8.y;
          if(ty<.5||ty>3.5&&ty<4.5){float vv=vn(vRest*.12+7.);cA=mix(cA,cA*vec3(.76,.42,.42),line(vv,.010+.03*n1)*.42*smoothstep(.35,.6,big));} // small vessels under the serosa
          if(ty>.5&&ty<1.5){cA*=mix(vec3(1.),mix(vec3(.84,.78,.76),vec3(1.12,1.10,1.05),g2.x),k2*.8);} // liver, spleen, kidney: fine lobules under a smooth capsule
          else if(ty>1.5&&ty<2.5){float w=vn(vRest*.31+3.),v1=vn(vRest*.075+w*.55),v2=vn(vRest*.13+w*.35+11.);float su=.10+.75*smoothstep(1.,.62,occ);cA=mix(cA,vec3(.36,.10,.14),line(v1,.020*smoothstep(.35,.7,big)+.002)*su*smoothstep(.30,.55,n1));cA=mix(cA,vec3(.50,.08,.07),line(v2,.012*smoothstep(.7,.3,big)+.001)*su*.8);cA=mix(cA,vec3(.60,.33,.30),smoothstep(.75,.35,occ)*.45);} // pial veins and arteries
          else if(ty>2.5&&ty<3.5){float s=line(n1,.022);cA=mix(cA,cA*vec3(.62,.48,.50),s*.55*kf);cA=mix(cA,vec3(.20,.16,.18),smoothstep(.70,.86,g2.x)*smoothstep(.42,.75,big)*.42*k2);} // lobules and carbon specks of the lung
          else if(ty>4.5&&ty<5.5){float f=smoothstep(.98,1.62,(1.-AO.y)*1.5+(1.-AO.x)*.75+(big-.5)*.6+(n1-.5)*.22*kf);cA=mix(cA,mix(vec3(.84,.61,.31),vec3(.91,.74,.46),n1),f*.88);gh+=g1.yzw*.33*.5*kf*f;rgh+=.08*f;} // epicardial fat in the grooves and around the coronary vessels
          if(t6.x>2.5&&t6.x<3.5&&uFx.y>0.){vec4 g=texture2D(tG,vec2(vAF.z,.5));cA=mix(cA,mix(vec3(.42,.66,.92),foodCol(g.b),g.a),g.r*.55*uFx.y);}
        #elif KIND==3
          vec3 q=RO*(vRest*.9);vec4 g1=vd(q);float n1=g1.x,kf=fade(q);vec3 qq=RO*(vRest*2.7)+4.;float k2=fade(qq);vec4 g2=vec4(.5,0.,0.,0.);if(k2>.01)g2=vd(qq);
          gh+=((g1.yzw*RO)*.9*.05*kf+(g2.yzw*RO)*2.7*.048*k2)*t8.x*smoothstep(.12,.55,abs(dot(normalize(vNormal),normalize(vViewPosition))));
          vec3 a=vec3(abs(vRest.x),vRest.yz);float hd=smoothstep(1405.,1440.,a.y);
          float mot=vn(vRest*.021+2.),blo=vn(vRest*.16+5.);
          cA=mix(cA,uB,clamp((1.-big)*.55+(blo-.5)*.35+(n1-.5)*.40*kf+(g2.x-.5)*.35*k2,0.,1.));
          #ifndef NAIS
          float red=smoothstep(.5,.9,mot)*.25+(blo-.5)*.12; // blood shows through on cheeks, nose, ears, knees, hands and feet
          vec3 e=a-vec3(42.,1500.,166.);red+=.6*exp(-dot(e,e)/480.);e=a-vec3(0.,1499.,206.);red+=.75*exp(-dot(e,e)/190.);
          e=a-vec3(84.,415.,115.);red+=.55*exp(-dot(e,e)/1500.);red+=.45*smoothstep(800.,690.,a.y)*smoothstep(165.,200.,a.x)+.40*smoothstep(45.,8.,a.y);
          cA*=mix(vec3(1.),vec3(1.02,.76,.72),clamp(red,0.,1.)*.62);
          if(hd>0.){ // shaved beard, lash line
            float top=1487.-15.*smoothstep(7.,26.,a.x)+clamp((168.-a.z)*.30,0.,30.),be=smoothstep(1408.,1432.,a.y)*smoothstep(top+5.,top-6.,a.y)*smoothstep(92.,118.,a.z);
            cA*=mix(vec3(1.),vec3(.80,.82,.86)*(1.-.22*smoothstep(.55,.75,g2.x)*k2),be*.55);rgh+=.05*be-.08*exp(-a.x*a.x/900.)*smoothstep(1490.,1510.,a.y);
            {float bx=a.x-31.,by=a.y-(1549.5-bx*bx*.006),tp=1.-.55*smoothstep(0.,22.,bx),m=smoothstep(25.,17.,abs(bx))*step(140.,a.z)*step(abs(by),8.);if(m>0.){float s=brow(vRest,length(vViewPosition));m*=1.-smoothstep(1.6,5.2,abs(by)/tp+(1.-s)*1.6);cA=mix(cA,mix(vec3(.060,.034,.022),vec3(.30,.28,.25),clamp(uAge.z*.7,0.,1.)),m*(.42+.50*s));}} // hair roots under the eyebrow
            float ed=distance(a,vec3(28.6,1527.6,157.));float up=smoothstep(1525.,1530.,a.y);cA=mix(cA,vec3(.09,.055,.045),(1.-smoothstep(13.1,14.8+up*.8,ed+(n1-.5)*.8))*(.30+.6*up));}
          vec3 cc=vRest/27.,ci=floor(cc);float mr=h3(ci+9.);if(mr>.90){vec3 o=.25+.5*fract(mr*vec3(173.,391.,947.));float d=length((cc-ci-o)*27.);cA=mix(cA,vec3(.30,.16,.10),(1.-smoothstep(.5,1.1+fract(mr*61.)*1.3,d))*.62);} // a few moles
          #endif
          rgh+=(n1-.5)*.10*kf+(big-.5)*.10;
          if(vEx<-.004){ // roots of the hair on the scalp, a thin down where it has gone
            float rt=-vEx,ed=smoothstep(.02,.36,rt+(blo-.5)*.12),ha=uAge.w>0.?smoothstep(-.30,.05,rt-.35-.65*uAge.w+(blo-.5)*.10):1.,gy=clamp(uAge.z,0.,1.);
            cA=mix(cA,mix(vec3(.070,.045,.032),vec3(.21,.195,.175),gy)*(.75+.5*g2.x),ed*(.16+.62*ha)*(.72+.7*(n1-.5)*kf));rgh+=.12*ha;}
          if(t6.x>9.5&&uAge.y>0.){ // wrinkles where the face folds: across the forehead, between the brows and fanning out from the eyes; fine crepe elsewhere
            float ax=abs(vRest.x),sx=sign(vRest.x),hd=smoothstep(1420.,1450.,vRest.y),near=smoothstep(.35,.12,length(fwidth(vRest)));
            vec3 q=vRest*vec3(.036,.02,.036);float ph=vRest.y*.40+2.2*vn(q)+.9*vn(vRest*vec3(.09,.05,.09)),s=sin(ph),e=exp(-s*s*7.),w=smoothstep(1547.,1557.,vRest.y)*(1.-smoothstep(1590.,1608.,vRest.y))*(1.-smoothstep(40.,62.,ax))*step(90.,vRest.z)*(.45+.8*vn(vRest*.045+5.));
            float gr=w*e;gh+=vec3(0.,.40,0.)*(14.*s*cos(ph)*e)*w*.52*uAge.y*near;
            float dy=vRest.y-1527.,l=max((148.-vRest.z)*.7+(ax-42.)*.7,.01),r=length(vec2(dy,l)),an=atan(dy,l);ph=an*7.5+1.3*vn(vRest*.12);s=sin(ph);e=exp(-s*s*6.);w=smoothstep(3.,8.,r)*(1.-smoothstep(17.,29.,r))*(1.-smoothstep(.65,1.05,abs(an)))*step(60.,vRest.z)*hd;
            gr+=w*e;gh+=(vec3(0.,1.,0.)*l+vec3(-.7*sx,0.,.7)*dy)/(r*r)*7.5*(12.*s*cos(ph)*e)*w*.42*uAge.y*near;
            ph=ax*.62+.8*vn(vRest*.08);s=sin(ph-1.2);e=exp(-s*s*8.);w=(1.-smoothstep(5.,9.,ax))*smoothstep(1532.,1539.,vRest.y)*(1.-smoothstep(1550.,1560.,vRest.y))*step(120.,vRest.z);gr+=w*e;gh+=vec3(sx*.62,0.,0.)*(16.*s*cos(ph-1.2)*e)*w*.42*uAge.y*near;
            vec3 c2=vRest*vec3(.85,.5,.85);vec4 a2=vd(c2);float g2a=smoothstep(.22,.0,abs(a2.x-.5));gh+=a2.yzw*vec3(.85,.5,.85)*sign(a2.x-.5)*g2a*mix(.50,.34,hd)*(vAF.z*.6+.15)*uAge.y*fade(c2);if(hd<1.){vec3 c3=RO*(vRest*vec3(.11,.24,.11)+vec3(0.,.8*blo,0.));vec4 a3=vd(c3);gh+=(a3.yzw*RO)*vec3(.11,.24,.11)*(.45*min(vAF.z,.6)+.30)*uAge.y*uAge.y*(1.-hd);} /* loose folds on the body */ cA*=1.-.24*min(gr,1.)*uAge.y;}
          if(uAge2.z>0.){vec3 qs=RO*(vRest+1.6*(vec3(n1,g2.x,blo)-.5));float sp=smoothstep(.70,.84,vn(qs*.23+11.))*(.35+.65*smoothstep(.35,.7,vn(vRest*.03+5.)))*.75+smoothstep(.74,.86,vn(qs*.55+3.))*.35;float sun=max(max(smoothstep(1400.,1470.,vRest.y),smoothstep(165.,190.,abs(vRest.x))*(1.-smoothstep(1040.,1120.,vRest.y))),.18*smoothstep(1180.,1300.,vRest.y));cA=mix(cA,cA*vec3(.74,.60,.50),min(sp,1.)*uAge2.z*sun);cA=mix(cA,vec3(dot(cA,vec3(.35,.5,.15)))*vec3(1.08,.98,.90),.20*uAge2.z);}
        #elif KIND==4
          vec3 hn=normalize(vFib+1e-5),gd;float bw=step(t6.y,30.);
          if(bw>.5)gd=vec3(sign(vRest.x)*1.,.28-abs(vRest.x)*.012,-.25);else gd=normalize(vRest-vec3(0.,1572.,78.))+vec3(0.,-.35,.12);
          vec3 hT=normalize(gd-hn*dot(gd,hn)+vec3(1e-4,2e-4,1e-4)),fd4=RO*hT*.8;
          vec3 q=RO*(vRest*1.05);float kf=fade(q);vec4 g1=vec4(0.);for(int i=-3;i<=3;i++)g1+=vd(q+fd4*float(i));g1/=7.;float n1=clamp((g1.x-.5)*3.2+.5,0.,1.);
          vec3 qq=RO*(vRest*3.2)+3.;float k2=fade(qq);vec4 g2=vec4(.5,0.,0.,0.);if(k2>.01){g2=vec4(0.);for(int i=-2;i<=2;i++)g2+=vd(qq+fd4*float(i));g2/=5.;}float n2=clamp((g2.x-.5)*2.6+.5,0.,1.);
          float st=mix(.5,n1,kf)*.6+mix(.5,n2,k2)*.4;cA=mix(uB*.75,cA*1.12,smoothstep(.15,.9,st));gh+=(g1.yzw*RO)*1.05*2.6*kf+(g2.yzw*RO)*3.2*.7*k2;
          {float ed=1.-abs(dot(normalize(vNormal),normalize(vViewPosition)));if(bw>.5){float s=brow(vRest,length(vViewPosition));if(length(vViewPosition)>2.6||length(fwidth(vRest))>.13||s<.60+.25*smoothstep(36.,54.,abs(vRest.x)))discard;cA=mix(uB,cA,.55);}else{float th=min(vAF.z,uAge.w>0.?smoothstep(-.02,.30,vEx-uAge.w):1.);if(st<max(smoothstep(.55,1.,ed)*.66*max(kf,.35),(1.-th)*.62))discard;}} // loose strands at the outline
          if(t6.x>9.5&&uAge.z>0.){float gs=vn(vec3(vRest.x*2.6,vRest.y*.09,vRest.z*2.6)+9.)*.6+n1*.4,gz=uAge.z*(bw>.5?.6:1.+.3*smoothstep(1590.,1540.,vRest.y)*smoothstep(35.,65.,abs(vRest.x))); // white hairs among the others, the temples first
            cA=mix(cA,vec3(.50,.47,.42)*(.68+.45*n1),mix(clamp(gz*gz*.35+gz*.6,0.,1.),smoothstep(-.36,.36,gz-((gs-.5)*1.55+.58)),.55)*smoothstep(0.,.08,uAge.z));}
        #else
          vec3 q=vRest*.55;vec4 g1=vd(q);float n1=g1.x,kf=fade(q);gh+=g1.yzw*.55*.2*kf*t8.x;cA=mix(cA,uB,clamp((1.-big)*.7+(1.-n1)*.3*kf,0.,1.));float ty=t8.y;rgh=(big-.5)*.10;
          if(ty>5.5&&ty<6.5){vec3 qq=RO*(vRest*1.35);float k2=fade(qq);if(k2>.01){vec4 g2=vd(qq);float pit=smoothstep(.70,.88,g2.x);gh-=(g2.yzw*RO)*1.35*(.10+.35*pit)*k2;cA*=1.-.38*pit*k2;}
            cA=mix(cA,vec3(.60,.42,.27),smoothstep(.85,.35,occ)*.42);cA*=mix(vec3(1.),vec3(1.02,.90,.82),smoothstep(.55,.85,vn(vRest*.10+9.))*.6);} // bone: vascular pores, stained hollows
          else if(ty>9.5&&ty<10.5){vec4 t3=PF(3),t4=PF(4);vec2 d=vRest.xy-t4.xy;float r=length(d)/t3.w;vec2 u=d/max(length(d),1e-3);float f1=vn(vec3(u*11.,r*1.6)),f2=vn(vec3(u*26.,r*2.5+4.)),f=f1*.6+f2*.4;
            cA=mix(vec3(.055,.10,.13),vec3(.30,.42,.46),smoothstep(.25,.8,f));cA=mix(cA,vec3(.36,.22,.09)*(.5+f),(1.-smoothstep(.42,.68,r+(f1-.5)*.25))*.75);cA*=1.-.8*smoothstep(.82,1.,r);cA*=smoothstep(.34,.39,r);gh=vec3(0.);} // iris: radial fibres, amber collarette, limbal ring, pupil
          else if(ty>10.5&&ty<11.5){vec4 t4=PF(4);float r=length(vRest.xy-t4.xy);float v=line(vn(vRest*.9+vn(vRest*1.7)*.8),.03);cA=mix(cA,vec3(.62,.16,.12),v*smoothstep(7.,11.,r)*.42);cA*=mix(vec3(.62,.60,.62),vec3(1.),smoothstep(5.6,7.2,r));gh*=0.;} // white of the eye
        #endif
        #if KIND==3
        if(uSev>0.&&t5.w>0.){ // skin conditions: patches grow with severity and have an edge, scale, blisters, bumps or pigment of their own
          float W=0.,D=9.,RR=1.,ty=0.;vec3 C=vec3(0.);vec3 Q=RO*vRest;Q+=vec3(vn(Q*.21),vn(Q*.21+17.),vn(Q*.21+31.))*3.6;float ed=(vn(Q*.075+3.)-.5)*.7+(vn(Q*.2)-.5)*.28;
          for(int i=0;i<${MARKS};i++){vec4 k=uMk[i];if(k.w<=0.||uMc[i].a<0.)continue;float T=floor(uMc[i].a/100.+.01),r=T>0.?k.w*(.5+.5*uSev):k.w,d=distance(vRest,k.xyz)/r+ed*(r<13.?.35:1.),w=1.-smoothstep(T==1.||T==2.||T==6.||T==7.?.86:.45,1.,d);if(w>W){W=w;D=d;RR=r;C=uMc[i].rgb;ty=T;}}
          float near=smoothstep(1.6,.35,length(fwidth(vRest)));
          if(W>0.){float m1=vn(Q*.33+7.),m2=vn(Q.yzx*.83+vn(Q*.6)*1.3);
            if(ty<.5)cA=mix(cA,C,W*.88*uSev*(.82+.36*m1));
            else if(ty<1.5){float sc=smoothstep(.34,.80,m1*.55+m2*.45)*smoothstep(1.,.72,D);cA=mix(cA,C*(.86+.2*m1),W*.82);cA=mix(cA,vec3(.86,.74,.69),sc*.8*uSev);rgh+=.18*W;gh+=(vd(Q*.8).yzw*RO)*.8*.4*W*near;}
            else if(ty<4.5){float dense=ty<2.5?.52:ty<3.5?.5:.62,cs=ty<2.5?19.:ty<3.5?5.4:9.;cA=mix(cA,C,W*(ty<2.5?.10:ty<3.5?.62:.30)*(.65+.7*m1)); // 2 wheals, 3 blisters, 4 pimples
              vec3 cc=vRest/cs,ci=floor(cc);float best=9.;vec3 bo=vec3(0.);float br=1.;for(int a=0;a<27;a++){vec3 c=ci+vec3(float(a%3)-1.,float((a/3)%3)-1.,float(a/9)-1.);float h=h3(c+3.);if(h<dense)continue;vec3 o=(c+.25+.5*vec3(fract(h*91.),fract(h*317.),fract(h*733.)))*cs;float R=cs*((ty<2.5?.30:.20)+.16*fract(h*57.));vec3 e=vRest-o;float q=length(e)/R+(ty<2.5?ed*.9:0.);if(q<best){best=q;bo=e;br=R;}}
              float in1=smoothstep(1.,.86,best)*smoothstep(.05,.45,W),halo=smoothstep(2.1,.9,best)*W;cA=mix(cA,C*.92,halo*.45);
              if(ty<2.5){cA=mix(cA,C*vec3(1.,.82,.80),in1*.75);cA=mix(cA,vec3(.92,.74,.66),smoothstep(.75,.3,best)*in1*.7);}else if(ty<3.5){cA=mix(cA,mix(vec3(.93,.80,.62),C,.22),in1*.72);rgh-=.22*in1;}else{cA=mix(cA,C*.95,in1*.7);cA=mix(cA,vec3(.93,.84,.66),smoothstep(.42,.2,best)*in1*.8);}
              gh-=2.*bo/(br*br)*br*(ty<2.5?.12:.40)*in1*near;}
            else if(ty<5.5){float in1=smoothstep(1.,.75,D);cA=mix(cA,mix(C,vec3(dot(C,vec3(.33))),.1)*(.82+.36*m2),in1*.85);cA=mix(cA,C*vec3(.62,.36,.32),smoothstep(.40,.12,D)*.45*uSev);cA=mix(cA,vec3(.62,.16,.13),line(vn(Q*.8),.03)*in1*.4);rgh-=.10*in1;gh+=(vd(Q*.9).yzw*RO)*.3*in1*near;} // single lump
            else if(ty<6.5){float in1=smoothstep(1.02,.86,D);cA=mix(cA,mix(vec3(.018,.010,.009),mix(vec3(.13,.055,.030),vec3(.030,.026,.040),smoothstep(.5,.7,vn(Q*.45+40.))),smoothstep(.30,.75,vn(Q*.38)*.7+m2*.3)),in1*.95);} // mole
            else cA=mix(cA,C*(.95+.1*m1),W*(.25+.65*uSev));}
        }
        #else
        {vec4 s1=PF(9),s2=PF(10);if(uSev>0.&&(s1.a>0.||s2.y>0.)){float w=span(PF(11),vAF.z)*uSev,m1=vn(vRest*.085+4.),m2=vn(vRest*.33); // the whole part takes a sick colour, patchy as tissue is
          cA=mix(cA,s1.rgb*(.62+.45*m1+.35*m2),w*min(1.,s1.a*(.75+.5*m1)));
          if(s2.y>0.){vec4 k=knob(vRest/s2.z);gh+=k.yzw/s2.z*s2.y*.95*w;cA*=mix(1.,.80+.42*k.x,w);cA=mix(cA,vec3(.42,.27,.20)*(.7+.5*m2),smoothstep(.28,.0,k.x)*.6*w);rgh+=.30*w;matt=w;}}}
        if(uSev>0.&&t5.w>0.)for(int i=0;i<${MARKS};i++){vec4 k=uMk[i];if(k.w<=0.)continue;
          if(uMc[i].a>1999.){float T=floor(uMc[i].a/100.)-20.,m1=vn(vRest*3.1/k.w+5.),m2=vn(vRest*.42+9.),m3=vn(vRest*9./k.w),d=distance(vRest,k.xyz)/k.w+(m1-.5)*.75+(m3-.5)*.35,w;vec3 C=uMc[i].rgb;
            if(T<1.5){w=(1.-smoothstep(.55,1.,d))*uSev;cA=mix(cA,C*(.7+.6*m2),w*.65);} // tissue around a tumour
            else if(T<2.5){w=(1.-smoothstep(.72,.90,d))*uSev;float e=(1.-smoothstep(.88,1.12,d))*uSev;cA=mix(cA,vec3(.45,.07,.06),(e-w)*.75);cA=mix(cA,mix(C,C*vec3(1.75,1.6,1.45),smoothstep(.35,.7,m2)),w*.93);rgh+=.22*w;matt=max(matt,w*.8);} // dead tissue: dull, mottled, with a red rim
            else if(T<3.5){w=(1.-smoothstep(.40,1.,d))*uSev;cA=mix(cA,C*(.62+.75*m2),w*.80);cA=mix(cA,vec3(.36,.02,.03),line(vn(vRest*.45+m3*.8),.03)*w*.55);} // inflamed
            else if(T<4.5)continue; else if(T<5.5){w=(1.-smoothstep(.82,1.,d))*uSev;cA=mix(cA,C*(.6+.8*m2),w*.97);rgh-=.10*w;} // clotted blood
            else if(T<7.5){w=(1.-smoothstep(.92,1.02,d))*uSev;float o=(1.-smoothstep(.45,.58,d))*uSev;cA=mix(cA,vec3(.62,.13,.11)*(.7+.6*m2),w*.9);cA=mix(cA,mix(vec3(.80,.68,.44),vec3(.42,.12,.08),smoothstep(.55,.72,m2)),o);} // ulcer: fibrin floor, raised red edge
            else if(T<8.5){w=(1.-smoothstep(.70,.92,d))*uSev;float e=(1.-smoothstep(.90,1.12,d))*uSev;cA=mix(cA,vec3(.60,.27,.21),(e-w)*.8);cA=mix(cA,mix(vec3(.72,.42,.34),vec3(.93,.86,.72),smoothstep(.38,.56,m2)),w*.9);rgh-=.12*w;gh+=vd(vRest*.8).yzw*.55*w;} // worn joint surface: cartilage gone, bare pitted bone
            else{w=(1.-smoothstep(.60,1.,d))*uSev;cA=mix(cA,mix(C,vec3(.88,.74,.42),smoothstep(.45,.75,m2)),w*.95);rgh+=.12*w;} // fatty plaque
            mkw=max(mkw,w);continue;}
          if(uMc[i].a>999.){if(t8.y>5.5&&t8.y<6.5)continue;vec3 e=vRest-k.xyz;float g=torn(e,uMc[i].rgb,k.w,mod(uMc[i].a,100.)),R=length(e)/k.w,fw=max(length(fwidth(vRest)),.15);
            if(uMc[i].a<1099.)cA=mix(cA,vec3(.36,.035,.03),(1.-smoothstep(0.,4.5,g))*.85*(1.-smoothstep(.7,1.,R)));
            else{float br=(1.-smoothstep(.45,1.,R+(vn(vRest*.12)-.5)*.5))*uSev;cA=mix(cA,vec3(.13,.018,.045),br*.72);vec3 A=normalize(cross(uMc[i].rgb,vec3(.31,.22,1.)));float st=smoothstep(.60,.68,vn(vec3(dot(e,A)*.75,dot(e,cross(uMc[i].rgb,A))*.75,dot(e,uMc[i].rgb)*.05)));
              cA=mix(cA,mix(vec3(.012,.002,.003),vec3(.42,.10,.07),st),1.-smoothstep(-fw,fw,g));cA=mix(cA,vec3(.60,.20,.15),(smoothstep(-fw,fw,g)-smoothstep(1.2,2.6,g))*.6);rgh-=.12*br;}continue;}
          if(uMc[i].a>799.){if(t8.y>5.5&&t8.y<6.5){float hl,cr=crack(vRest-k.xyz,uMc[i].rgb,k.w,length(fwidth(vRest)),mod(uMc[i].a,100.)<.3?.45:1.,hl);cA=mix(cA,vec3(.42,.085,.06),hl*.55);cA=mix(cA,vec3(.022,.006,.005),cr);rgh+=.3*cr;}continue;}
          float w=1.-smoothstep(.45,1.,(distance(vRest,k.xyz)/k.w)+(vn(vRest*.35)-.5)*.35);cA=mix(cA,uMc[i].rgb,w*.92*uSev);mkw=max(mkw,w*uSev);}
        #endif
        
        #if KIND==3
          occ=mix(occ,1.,.3);cA=mix(cA*vec3(.74,.50,.43),cA,smoothstep(.1,.85,occ));
        #else
          cA=mix(cA*cA*vec3(.85,.62,.58)*1.1,cA,smoothstep(.05,.8,occ));
        #endif
        diffuseColor.rgb=cA;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(t1.a+rgh,.08,1.);')
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat=t2.a*(1.-.85*matt);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        {vec3 dx=dFdx(vViewPosition),dy=dFdy(vViewPosition),r1=cross(dy,normal),r2=cross(normal,dx),qx=dFdx(vRest),qy=dFdy(vRest);float dt=dot(dx,r1);
         vec3 gr=sign(dt)*(dot(gh,qx)*.01*r1+dot(gh,qy)*.01*r2);float mg=length(gr)/max(abs(dt),1e-12);gr*=1./(1.+mg*.9);vec3 nn=abs(dt)*normal-gr;float nl=dot(nn,nn);if(nl>1e-30)normal=nn/sqrt(nl);}`)
      .replace('#include <clearcoat_normal_fragment_maps>', '#include <clearcoat_normal_fragment_maps>\nclearcoatNormal=normalize(mix(clearcoatNormal,normal,.6));')
      .replace('#include <aomap_fragment>', `reflectedLight.indirectDiffuse*=occ;reflectedLight.indirectSpecular*=occ*occ;reflectedLight.directDiffuse*=mix(.45,1.,occ);reflectedLight.directSpecular*=occ;
        #ifdef USE_CLEARCOAT
        clearcoatSpecularIndirect*=occ;clearcoatSpecularDirect*=occ;
        #endif
        #if NUM_DIR_LIGHTS>0
        {float nl=dot(geometryNormal,directionalLights[0].direction);vec3 w=vec3(.24,.11,.07)*t8.z; // light that has travelled under the surface reddens the edge of the shade
         reflectedLight.directDiffuse+=max((nl+w)/(1.+w)-max(nl,0.),0.)*directionalLights[0].color*diffuseColor.rgb*RECIPROCAL_PI*occ*occ;}
        #if KIND==4
        {vec3 T4=normalize(mat3(viewMatrix)*hT+normal*(st-.5)*.35),V=normalize(vViewPosition),hs=vec3(0.);for(int i=0;i<NUM_DIR_LIGHTS;i++){vec3 L=directionalLights[i].direction;float th=dot(T4,normalize(L+V)),s=sqrt(max(0.,1.-th*th)),d=smoothstep(-.1,.6,dot(geometryNormal,L));hs+=directionalLights[i].color*d*(pow(s,90.)*.035+pow(s,18.)*.10*(cA*3.));}
         reflectedLight.directSpecular=reflectedLight.directSpecular*.15+hs*occ*smoothstep(.2,.9,st)*1.3;reflectedLight.indirectSpecular*=.35;}
        #endif
        #endif`)
      .replace('#include <opaque_fragment>', `
        float fr=pow(1.-clamp(dot(normalize(vViewPosition),normal),0.,1.),3.);
        outgoingLight+=diffuseColor.rgb*fr*(KIND==3?.14:.22)*occ;
        outgoingLight=mix(outgoingLight,outgoingLight*1.18+vec3(1.,.78,.5)*(.05+fr*1.1),t0.w);
        outgoingLight+=flowGlow(t6.x,vAF.z,t5.w)*(1.-mkw);
        #ifdef CUTS
        outgoingLight+=vec3(1.,.42,.16)*dedge*1.6;
        if(uCut>.5&&!gl_FrontFacing){ // the cut face: where the ray meets the plane, painted as the inside of the tissue
          vec3 rd=vW-cameraPosition;float dn=dot(rd,uPl.xyz),t=(uPl.w-dot(cameraPosition,uPl.xyz))/(abs(dn)<1e-5?-1e-5:dn);
          if(t>0.&&t<1.){vec3 X=cameraPosition+rd*t,R=vRest+(X-vW)*100.;float dp=length(X-vW)*100.;vec3 q=R*1.15;float ks=fade(q),c1=vn(q),c2=vn(R*.42+3.);vec3 cc=mix(cA,uB,.5);
            #if KIND==1
              float fz=line(vn(R*.62),.035);cc=mix(uB,t1.rgb,.5+.3*(c1-.5)*ks);cc=mix(cc,vec3(.70,.48,.38),fz*.3);
            #elif KIND==3
              cc=mix(vec3(.80,.60,.30),vec3(.90,.74,.46),c2)*(.86+.28*c1);cc=mix(t1.rgb,cc,smoothstep(1.,2.6,dp));
            #elif KIND==0
              if(t8.y>5.5&&t8.y<6.5){float g=mix(.5,c1*.6+vn(R*2.4)*.4,ks);vec4 t3=PF(3),t4=PF(4);vec3 rl=R-t4.xyz;float rr=length(rl-t3.xyz*dot(rl,t3.xyz))/max(t6.y,1.),al=abs(dot(rl,t3.xyz))/t3.w;
                vec3 mar=mix(vec3(.52,.24,.17),vec3(.80,.58,.30),t8.w);cc=mix(mar,vec3(.86,.76,.58),.25+.65*smoothstep(.36,.58,g));cc=mix(cc,mar*(.9+.2*c1),t8.w*(1.-smoothstep(.45,.65,rr))*(1.-smoothstep(.55,.75,al)));cc=mix(vec3(.86,.78,.62),cc,smoothstep(1.2,3.5,dp));}
              else if(t8.y>8.5&&t8.y<9.5)cc=mix(vec3(.80,.62,.52),uB*uB*.7,smoothstep(.6,1.8,dp));
              else cc*=.9+.2*c1;
            #elif KIND==2
              cc=mix(cc*.92,t1.rgb*1.08,c2)*(.88+.24*mix(.5,c1,ks));cc=mix(cc,cc*vec3(.5,.3,.3),line(c2,.02)*.4);
            #endif
            outgoingLight=cc*(.50+.38*max(0.,dot(uPl.xyz,normalize(vec3(-.75,.95,1.1)))));
          }else outgoingLight=mix(cA,uB,.35)*.62;}
        #endif
        outgoingLight=clamp(outgoingLight,vec3(0.),vec3(6.));if(!(outgoingLight.x+outgoingLight.y+outgoingLight.z>=0.))outgoingLight=cA*.3; // no fireflies in the averaged picture
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 't' + kind + (cuts ? 'c' : ''); return m;
}
export function ghostMaterial() {
  const s = {uniforms:{...U}, transparent:true, depthWrite:false, defines:{CUTS:1},
    vertexShader:HEAD + '\nuniform float uFront;varying vec3 vN,vV;void main(){vec3 p,n;body(p,n);vec4 q=viewMatrix*vec4(p,1.);vN=normalMatrix*n;vV=-q.xyz;if(uFront>0.&&PT(5).x<.5)q.xyz*=1.-uFront/length(q.xyz);gl_Position=projectionMatrix*q;}', // uFront: a see-through skin is drawn this much nearer (0.1 = 1 cm), so that a bone that reaches the surface of the scan stays behind it
    fragmentShader:FHEAD + `\nvarying vec3 vN,vV;void main(){${DISC}
      vec4 g=PF(7),t5=PF(5),t6=PF(6);float f=1.-abs(dot(normalize(vN),normalize(vV)));vec3 c=g.rgb;float a=pow(f,3.)*g.a+g.a*.03;a=min(a+PF(0).w*.25,1.);
      if(t6.x>2.5&&t6.x<3.5&&uFx.y>0.){vec4 q=texture2D(tG,vec2(vAF.z,.5));float w=smoothstep(.02,.45,q.r)*uFx.y,li=.42+.85*max(0.,dot(normalize(vN),normalize(mat3(viewMatrix)*vec3(-.75,.95,1.1))));vec3 fc=mix(vec3(.50,.78,1.),foodCol(q.b),q.a)*li;c=mix(c,mix(fc,g.rgb*.62,smoothstep(.45,1.,f)*.75),w);a=mix(a,.93,w);} // the contents fill the inside, the wall shows at the edge of each loop
      vec4 s1=PF(9),s2=PF(10),s3=PF(11);float lit=1.; if(uSev>0.||s2.w>0.){vec3 N=normalize(vN);lit=.60+.75*max(0.,dot(N,normalize(mat3(viewMatrix)*vec3(-.75,.95,1.1))))+.25*f*f;}
      if(s2.w>0.){c=mix(c,PF(1).rgb,.75)*lit;a=max(a,s2.w*(.75+.6*f));}
      if(uSev>0.&&s1.a>0.){float w=span(s3,vAF.z)*s1.a*uSev*(s3.y>s3.x?1.:1.-.8*f);c=mix(c,s1.rgb*lit,w);if(s3.y>s3.x)a=mix(a,.95,min(1.,w*1.3));else a=mix(a,a*(1.-.45*f),w);}
      if(uSev>0.&&s2.y>0.){vec4 k=knob(vRest/s2.z);float e=smoothstep(.35,.0,k.x)*uSev;c=mix(c,vec3(.93,.90,.86)*lit,e*.6);a=min(.9,a*(1.-.45*uSev*smoothstep(.2,.8,k.x))+e*.22);} // blebs with thin walls
      if(uSev>0.&&t5.w>0.)for(int i=0;i<${MARKS};i++){vec4 k=uMk[i];if(uMc[i].a>799.&&uMc[i].a<1999.||uMc[i].a>2399.&&uMc[i].a<2500.)continue;bool nw=uMc[i].a>1999.;float w=nw?(1.-smoothstep(.5,1.,distance(vRest,k.xyz)/k.w+(vn(vRest*3.1/k.w+5.)-.5)*.6))*uSev:(1.-smoothstep(.3,1.,distance(vRest,k.xyz)/k.w))*uSev;c=mix(c,uMc[i].rgb*(nw?lit:1.),w);a=mix(a,nw?.86:.78,w);}
      if(PF(8).y>11.5&&PF(8).y<12.5){vec3 L=normalize(mat3(viewMatrix)*vec3(-.62,.75,1.1)),V=normalize(vV),N=normalize(mat3(viewMatrix)*(vRest-PF(4).xyz+vec3(0.,0.,6.5)));f=1.-abs(dot(N,V));a=pow(f,4.)*.5+.02;vec3 H=normalize(L+V);vec3 s=abs(H-N*dot(H,N)),u=normalize(cross(N,vec3(0.,1.,.01)));float gx=abs(dot(H-N*dot(H,N),u)),gy=length(s);float w=(1.-smoothstep(.07,.11,gx))*(1.-smoothstep(.09,.14,gy));c=mix(c,vec3(1.6),w);a=max(a*.6,w*.85);} // window reflected in the wet cornea
      if(PF(8).y>14.5&&PF(8).y<15.5){c=vec3(.004,.004,.005);a=.97;} // the lens seen through the iris is a black pupil
      vec3 e=flowGlow(t6.x,vAF.z,t5.w);c+=e;a=min(1.,a+max(e.r,e.b)*.6);
      gl_FragColor=vec4(c,a);}`};
  return new T.ShaderMaterial(s);
}
function foodDepth() { // drawn before the see-through parts: a filled loop hides the filled loops behind it
  return new T.ShaderMaterial({uniforms:{...U}, transparent:true, colorWrite:false, polygonOffset:true, polygonOffsetFactor:1, polygonOffsetUnits:2, defines:{CUTS:1}, vertexShader:HEAD + '\nvoid main(){vec3 p,n;body(p,n);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}',
    fragmentShader:FHEAD + `\nvoid main(){${DISC}\n vec4 t6=PF(6);if(t6.x<2.5||t6.x>3.5||texture2D(tG,vec2(vAF.z,.5)).r*uFx.y<.16)discard;gl_FragColor=vec4(1.);}`});
}
function depthMaterial() {
  const m = new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking, side:T.DoubleSide}); m.defines = {CUTS:1};
  m.onBeforeCompile = s => {share(s); s.vertexShader = vert(s.vertexShader).replace('#include <common>', '#include <common>'); s.fragmentShader = FHEAD + '\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', DISC);}; m.customProgramCacheKey = () => 'depth'; return m;
}
function pickMaterial() {
  return new T.ShaderMaterial({uniforms:{...U, uWhat:{value:0}}, side:T.DoubleSide, defines:{CUTS:1}, blending:T.NoBlending, vertexShader:HEAD + '\nvoid main(){vec3 p,n;body(p,n);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}',
    fragmentShader:FHEAD + `\nuniform int uWhat;vec2 pk(float v){v=clamp(v,0.,1.)*65535.;float h=floor(v/256.);return vec2(h,floor(v-h*256.+.5))/255.;}
      void main(){${DISC}\n vec3 r=(vRest+vec3(1000.,200.,1000.))/2200.;gl_FragColor=uWhat==0?vec4(pk((vPid+1.)/65535.),0.,1.):uWhat==1?vec4(pk(r.x),pk(r.y)):vec4(pk(r.z),0.,1.);}`});
}
class Batch extends T.Mesh { // draws any subset of the shared index buffer in one call
  constructor(g, m, n) {super(g, m); this.isBatchedMesh = true; this._multiDrawStarts = new Int32Array(n); this._multiDrawCounts = new Int32Array(n); this._multiDrawCount = 0; this._multiDrawInstances = null; this._colorsTexture = null; this.colorTexture = null; this.frustumCulled = false; this.matrixAutoUpdate = false; this.sh = {s:new Int32Array(n), c:new Int32Array(n), n:0};}
  add(p, light) {const i = this._multiDrawCount++; this._multiDrawStarts[i] = (light ? p.i1 : p.i0)*4; this._multiDrawCounts[i] = light ? p.f1 : p.f;}
  swap() {const s = this.sh, a = this._multiDrawStarts, b = this._multiDrawCounts, c = this._multiDrawCount; this._multiDrawStarts = s.s; this._multiDrawCounts = s.c; this._multiDrawCount = s.n; s.s = a; s.c = b; s.n = c;}
  onBeforeShadow() {this.swap();} onAfterShadow() {this.swap();}
}

export class Core {
  constructor(gl, scene, man, groups) {
    this.gl = gl; this.scene = scene; this.P = man.parts; const P = this.P; let V = 0, I = 0;
    for (const p of P) {p.v0 = V; V += p.v; p.i0 = I; I += p.f; p.i1 = I; I += p.f1;}
    this.lo = man.lo; this.sc = man.sc; U.uLo.value.set(...man.lo); U.uSc.value = man.sc;
    // The mesh goes straight into GPU buffers, part by part, in the layout of the files: no second copy in memory and no single huge upload.
    const c = this.c = gl.getContext(), was = c.getParameter(c.VERTEX_ARRAY_BINDING), buf = (n, t = c.ARRAY_BUFFER) => {const b = c.createBuffer(); c.bindBuffer(t, b); c.bufferData(t, n, c.STATIC_DRAW); return b;};
    c.bindVertexArray(null); this.b = {v:buf(V*16), s:buf(V*8), id:buf(V*2), ix:buf(I*4, c.ELEMENT_ARRAY_BUFFER)}; c.bindVertexArray(was); // the first binding fixes what a buffer is for
    const g = this.geo = new T.BufferGeometry(), view = (b, type, elementSize, stride) => ({isGLBufferAttribute:true, buffer:b, type, elementSize, stride, count:V, version:1}), h = view(this.b.v, c.UNSIGNED_SHORT, 2, 8), q = view(this.b.v, c.UNSIGNED_BYTE, 1, 16), w = view(this.b.s, c.UNSIGNED_BYTE, 1, 8);
    for (const [n, d, k, o] of [['pa', h, 4, 0], ['nt', q, 4, 8], ['fb', q, 4, 12], ['bi', w, 4, 0], ['bw', w, 4, 4], ['pid', view(this.b.id, c.UNSIGNED_SHORT, 2, 1), 1, 0]]) g.setAttribute(n, new T.InterleavedBufferAttribute(d, k, o));
    g.index = new T.GLBufferAttribute(this.b.ix, c.UNSIGNED_INT, 1, 4, I); g.boundingSphere = new T.Sphere(new T.Vector3(0,8,0), 50);
    this.pd = new Float32Array(P.length*COLS*4); this.tp = new T.DataTexture(this.pd, COLS, P.length, T.RGBAFormat, T.FloatType); this.tp.needsUpdate = true; U.tP.value = this.tp;
    this.bd = new Float32Array(groups*12); for (let g = 0; g < groups; g++) for (let r = 0; r < 3; r++) this.bd[g*12 + r*5] = 1;
    this.tb = new T.DataTexture(this.bd, groups*3, 1, T.RGBAFormat, T.FloatType); this.tb.needsUpdate = true; U.tB.value = this.tb;
    this.gd = new Uint8Array(512*4); this.tg = new T.DataTexture(this.gd, 512, 1); this.tg.minFilter = this.tg.magFilter = T.LinearFilter; this.tg.needsUpdate = true; U.tG.value = this.tg; U.tN.value = noiseTable();
    this.posed = false; this.triangles = 0; this.lodPx = 70; this.buried = new Set(); this.whole = false; // buried: parts wrapped inside others from every direction, skipped while the body is whole
  }
  send(b, at, data) {const c = this.c; c.bindBuffer(c.COPY_WRITE_BUFFER, b); c.bufferSubData(c.COPY_WRITE_BUFFER, at, data);}
  fill(p, D, buf) { // decode one part, hand it to the GPU and measure it
    const {v, v0} = p, raw = new Uint8Array(v*16), sk = new Uint8Array(v*8); let o = p.o;
    D.decodeVertexBuffer(raw, v, 16, buf.subarray(o, o += p.b[0])); D.decodeVertexBuffer(sk, v, 8, buf.subarray(o, o += p.b[1])); this.send(this.b.v, v0*16, raw); this.send(this.b.s, v0*8, sk); this.send(this.b.id, v0*2, new Uint16Array(v).fill(p.k));
    for (const [n, at, b] of [[p.f, p.i0, p.b[2]], [p.f1, p.i1, p.b[3]]]) {const x = new Uint32Array(n); D.decodeIndexBuffer(new Uint8Array(x.buffer), n, 4, buf.subarray(o, o += b)); for (let i = 0; i < n; i++) x[i] += v0; this.send(this.b.ix, at*4, x);}
    const q = new Uint16Array(raw.buffer), f = this.sc/65535*.01, X = this.lo[0]*.01, Y = this.lo[2]*.01, Z = -this.lo[1]*.01, bx = [], W = new Float64Array(256), st = Math.max(1, v/900|0), m = [0,0,0], S = []; let n = 0;
    for (let i = 0; i < v; i++) {
      const x = q[i*8]*f + X, y = q[i*8+2]*f + Y, z = Z - q[i*8+1]*f, b = bx[sk[i*8]] ||= [x,y,z,x,y,z]; if (x < b[0]) b[0] = x; if (x > b[3]) b[3] = x; if (y < b[1]) b[1] = y; if (y > b[4]) b[4] = y; if (z < b[2]) b[2] = z; if (z > b[5]) b[5] = z;
      if (i%st === 0) {m[0] += x; m[1] += y; m[2] += z; n++; S.push(x, y, z); for (let j = 0; j < 4; j++) W[sk[i*8+j]] += sk[i*8+4+j];}
    }
    const box = new T.Box3(); p.sub = []; bx.forEach((a, g) => {const b = new T.Box3(new T.Vector3(a[0], a[1], a[2]), new T.Vector3(a[3], a[4], a[5])); box.union(b); p.sub.push({g, c:b.getCenter(new T.Vector3()), h:b.getSize(new T.Vector3()).multiplyScalar(.5)});}); p.dom = W.indexOf(Math.max(...W));
    p.rbox = box.clone(); p.box = box; const c = p.rc = new T.Vector3(...m).divideScalar(n); p.c = c.clone(); const k = [0,0,0,0,0,0];
    for (let i = 0; i < S.length; i += 3) {const x = S[i] -= c.x, y = S[i+1] -= c.y, z = S[i+2] -= c.z; k[0]+=x*x; k[1]+=x*y; k[2]+=x*z; k[3]+=y*y; k[4]+=y*z; k[5]+=z*z;}
    const ax = new T.Vector3(.1,1,.12); let l1 = 0; for (let i = 0; i < 24; i++) {const {x,y,z} = ax; ax.set(k[0]*x+k[1]*y+k[2]*z, k[1]*x+k[3]*y+k[4]*z, k[2]*x+k[4]*y+k[5]*z); l1 = ax.length(); ax.normalize();}
    let hi = .01, wd = 0; for (let i = 0; i < S.length; i += 3) {const x = S[i], y = S[i+1], z = S[i+2], d = x*ax.x+y*ax.y+z*ax.z; hi = Math.max(hi, Math.abs(d)); wd += Math.sqrt(Math.max(0, x*x+y*y+z*z-d*d));}
    p.ax = ax; p.len = hi*100; p.wide = wd/n*100; p.slim = l1/Math.max(1e-9, k[0]+k[3]+k[5]-l1); p.off = new T.Vector3(); p.to = new T.Vector3(); p.hot = 0; p.m = true;
  }
  put(p, col, a, b, c, d) {const o = (p.k*COLS + col)*4, t = this.pd; t[o] = a; t[o+1] = b; t[o+2] = c; if (d !== undefined) t[o+3] = d; this.tp.needsUpdate = true;}
  set1(p, col, i, v) {this.pd[(p.k*COLS + col)*4 + i] = v; this.tp.needsUpdate = true;}
  start() { // the batches that draw it
    const g = this.geo;
    const N = this.P.length, dm = depthMaterial(); this.solid = [];
    for (let k = 0; k < KINDS; k++) {const b = new Batch(g, tissue(k, false), N); b.plain = b.material; b.customDepthMaterial = dm; b.castShadow = b.receiveShadow = true; b.renderOrder = [0, -1, 0, -2, 0][k]; /* skin, then muscles: what they cover is never shaded */ this.solid.push(b); this.scene.add(b);}
    this.ghost = new Batch(g, ghostMaterial(), N); this.ghost.renderOrder = 5; this.scene.add(this.ghost);
    const gh = this.ghost, fd = this.food = new Batch(g, foodDepth(), 0); fd._multiDrawStarts = gh._multiDrawStarts; fd._multiDrawCounts = gh._multiDrawCounts; Object.defineProperty(fd, '_multiDrawCount', {get:() => gh._multiDrawCount}); fd.renderOrder = 4; fd.visible = false; this.scene.add(fd);
    this.pickB = new Batch(g, pickMaterial(), N); this.pickS = new T.Scene(); this.pickS.add(this.pickB); this.rt = new T.WebGLRenderTarget(1, 1); this.px = new Uint8Array(4);
  }
  cuts(on) {for (const b of this.solid) {const m = on ? (b.cutm ||= tissue(b.plain.defines.KIND, true)) : b.plain; if (b.material !== m) b.material = m;}}
  aged(p, a) { // change of the normals with age for skin part p, four signed bytes per vertex
    const h = Math.ceil(p.v/512), d = new Uint8Array(512*h*4); d.set(a.subarray(0, p.v*4)); const t = new T.DataTexture(d, 512, h); t.needsUpdate = true; U.tA.value = t; U.uAn.value.set(p.v0, a.length === p.v*4 ? 1 : 0);
  }
  bones(G) { // z-up millimetres -> y-up decimetres
    const d = this.bd; for (let g = 0; g < G.length; g++) {const m = G[g], o = g*12, r = (k, s) => {const a = m[k*4]*s, b = m[k*4+1]*s, c = m[k*4+2]*s; return [a, c, -b, m[k*4+3]*s*.01];}; d.set(r(0, 1), o); d.set(r(2, 1), o+4); d.set(r(1, -1), o+8);}
    this.tb.needsUpdate = true; this.posed = true; this.refit();
  }
  xf(g, v, w = 1) {const d = this.bd, o = g*12, {x,y,z} = v; v.x = d[o]*x + d[o+1]*y + d[o+2]*z + d[o+3]*w; v.y = d[o+4]*x + d[o+5]*y + d[o+6]*z + d[o+7]*w; v.z = d[o+8]*x + d[o+9]*y + d[o+10]*z + d[o+11]*w; return v;}
  refit() { // posed boxes and centres
    const c = new T.Vector3(), d = this.bd; for (const p of this.P) {if (!p.m) continue; p.box.makeEmpty(); for (const s of p.sub) {this.xf(s.g, c.copy(s.c)); const o = s.g*12, h = s.h, x = Math.abs(d[o])*h.x+Math.abs(d[o+1])*h.y+Math.abs(d[o+2])*h.z, y = Math.abs(d[o+4])*h.x+Math.abs(d[o+5])*h.y+Math.abs(d[o+6])*h.z, z = Math.abs(d[o+8])*h.x+Math.abs(d[o+9])*h.y+Math.abs(d[o+10])*h.z;
      const b = p.box; b.min.x = Math.min(b.min.x, c.x-x); b.min.y = Math.min(b.min.y, c.y-y); b.min.z = Math.min(b.min.z, c.z-z); b.max.x = Math.max(b.max.x, c.x+x); b.max.y = Math.max(b.max.y, c.y+y); b.max.z = Math.max(b.max.z, c.z+z);} this.xf(p.dom, p.c.copy(p.rc));}
  }
  // choose what to draw: st(p) -> 0 hidden, 1 see-through, 2 solid. Off-screen parts are skipped, small ones use the light mesh.
  gather(cam, st, fading) {
    U.uRest.value = this.posed ? 0 : 1; const f = this.fr ||= new T.Frustum(), m = this.mm ||= new T.Matrix4(), b = new T.Box3(), k = innerHeight*this.gl.getPixelRatio()/(2*Math.tan(cam.fov*Math.PI/360)); f.setFromProjectionMatrix(m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    for (const s of this.solid) s._multiDrawCount = s.sh.n = 0; this.ghost._multiDrawCount = 0; this.food.visible = U.uFx.value.y > 0; let tri = 0; const L = this.L ||= []; L.length = 0; const skip = this.whole && this.buried.size && !this.P.some(p => p.m && p.s !== 'skin' && p.box.containsPoint(cam.position)) ? this.buried : null;
    for (const p of this.P) {
      if (!p.m || skip?.has(p.k)) continue; const s = st(p) || (fading(p) ? 2 : 0); if (!s) continue; b.copy(p.box).translate(p.off); const solid = s === 2 && !p.glass;
      if (solid) {const h = this.solid[p.kind].sh; h.s[h.n] = p.i1*4; h.c[h.n++] = p.f1;}
      if (!f.intersectsBox(b)) continue; const c = b.getCenter(m.v ||= new T.Vector3()), r = b.min.distanceTo(b.max)*.5, d = Math.max(.05, c.distanceTo(cam.position) - r*.6);
      L.push([d, p, solid, r*k/d]);
    }
    L.sort((a, b) => a[0] - b[0]); for (const [, p, solid, px] of L) {const light = px*Math.sqrt(9e3/p.f) < this.lodPx*2; (solid ? this.solid[p.kind] : this.ghost).add(p, light); tri += (light ? p.f1 : p.f)/3;}
    this.triangles = tri; this.shown = L.length;
  }
  pick(cam, x, y, ok, rest) { // what is under the pointer: exact also for bent, cut or exploded bodies
    const ray = this.ray ||= new T.Raycaster(), b = new T.Box3(), B = this.pickB; ray.setFromCamera({x:x/innerWidth*2-1, y:1-y/innerHeight*2}, cam); B._multiDrawCount = 0;
    for (const p of this.P) if (p.m && ok(p) && ray.ray.intersectsBox(b.copy(p.box).translate(p.off).expandByScalar(.06))) B.add(p, false); if (!B._multiDrawCount) return null;
    const c = this.pc ||= new T.PerspectiveCamera(); c.copy(cam); const v = cam.view, ox = v?.enabled ? v.offsetX : 0, oy = v?.enabled ? v.offsetY : 0; c.setViewOffset(innerWidth, innerHeight, ox + x, oy + y, 1, 1);
    const g = this.gl, au = g.shadowMap.autoUpdate, rd = w => {B.material.uniforms.uWhat.value = w; g.setRenderTarget(this.rt); g.setClearColor(0, 0); g.clear(); g.render(this.pickS, c); g.readRenderTargetPixels(this.rt, 0, 0, 1, 1, this.px); g.setRenderTarget(null); return [...this.px];};
    const id = rd(0), k = id[0]*256 + id[1] - 1; g.shadowMap.autoUpdate = au; if (k < 0) return null; const o = {p:this.P[k], ray:ray.ray.clone()};
    if (rest) {const a = rd(1), d = rd(2), u = (h, l) => (h*256 + l)/65535*2200; const X = u(a[0], a[1]) - 1000, Y = u(a[2], a[3]) - 200, Z = u(d[0], d[1]) - 1000; o.rest = [X, -Z, Y];} // back to z-up millimetres
    return o;
  }
}
