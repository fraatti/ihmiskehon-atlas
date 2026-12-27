// Fuses the measured auricle (AudioEar3D, CC BY 4.0) with the head of the skin (part FMA7163) and trims the separate auricles korvalehti_L/R.
// node liita.mjs <folder> [--korvat]   --korvat also gives the solid part Korvat (FMA52780) the measured shape; without it the old small ears show inside the new outline. The folder holds data/osat.json and either data/*.bin (site) or data/*.muoto.json (published copy). Run it on the untouched data; it refuses a second run.
import fs from 'fs';import zlib from 'zlib';import path from 'path';import {execFileSync} from 'child_process';
import {MeshoptEncoder as M,MeshoptDecoder as D,MeshoptSimplifier as Q} from '../npm/node_modules/meshoptimizer/index.module.js';await M.ready;await D.ready;await Q.ready;Q.useExperimentalFeatures=true;
const H=import.meta.dirname,R=path.resolve(process.argv[2])+'/',T=process.env.TMPK||H+'/tyo',U=H+'/../ulkokorva/tulos/korvalehti_anatominen_L.npz',W=H+'/../ulkokorva_skriptit/raaka_anatominen.npz';fs.mkdirSync(T,{recursive:true});
const FINE=6600,LIGHT=1250; // triangles per ear with its skirt
const file=f=>{const b=R+f,j=b.replace(/\.bin$/,'.muoto.json');if(fs.existsSync(b))return {get:()=>fs.readFileSync(b),put:x=>{fs.writeFileSync(b,x);return f}};
 return {get:()=>zlib.gunzipSync(Buffer.from(JSON.parse(fs.readFileSync(j)).data,'base64')),put:x=>{fs.writeFileSync(T+'/x.bin',x);execFileSync('python3',['-I','-c',`import sys,gzip,base64,json
b=open(sys.argv[1],'rb').read();g=gzip.compress(b,9,mtime=0);open(sys.argv[2],'w').write(json.dumps({'selite':'Kehon muodot, ks. muoto.js','koodaus':'gzip+base64','tavut':len(b),'data':base64.b64encode(g).decode()},separators=(',',':')))`,T+'/x.bin',j]);return f.replace(/\.bin$/,'.muoto.json')}}};
const EARS=process.argv.includes('--korvat'),text=fs.readFileSync(R+'data/osat.json','utf8'),m=JSON.parse(text),skin=m.parts.find(p=>p.id==='FMA7163');if(skin.korva)throw Error('already fused: start from untouched data');
const used=[...new Set(m.parts.filter(p=>p.id==='FMA7163'||p.id.startsWith('korvalehti_')||EARS&&p.id==='FMA52780').map(p=>p.g))],F=used.map(g=>file(m.chunks[g].f)),B=new Map(used.map((g,i)=>[g,F[i].get()])),va=file('data/vanha.bin'),old=va.get();
const segs=new Map(m.parts.filter(p=>B.has(p.g)).map(p=>{let a=p.o;return [p,p.b.map(n=>{const s=B.get(p.g).subarray(a,a+n);a+=n;return s})]}));
const S=segs.get(skin),v0=new Uint8Array(skin.v*16),w0=new Uint8Array(skin.v*8),i0=new Uint32Array(skin.f),l0=new Uint32Array(skin.f1),by=a=>new Uint8Array(a.buffer,a.byteOffset,a.byteLength);
D.decodeVertexBuffer(v0,skin.v,16,S[0]);D.decodeVertexBuffer(w0,skin.v,8,S[1]);D.decodeIndexBuffer(by(i0),skin.f,4,S[2]);D.decodeIndexBuffer(by(l0),skin.f1,4,S[3]);if(old.length!==skin.v*4)throw Error('vanha.bin does not fit the skin');
const put=(n,a)=>fs.writeFileSync(T+'/'+n,by(a)),get=(n,C)=>{const b=fs.readFileSync(T+'/'+n);return new C(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};
put('FMA7163.v16',v0);put('FMA7163.w8',w0);put('FMA7163.i',i0);put('FMA7163.l',l0);put('vanha.bin',old);fs.writeFileSync(T+'/FMA7163.json',JSON.stringify({sc:m.sc,lo:m.lo,v:skin.v,ika:m.flow.ika}));
const py=(...a)=>execFileSync('python3',a,{stdio:'inherit',env:{...process.env,OPENBLAS_NUM_THREADS:'1'}});py(H+'/korva.py',T,U,W);py(H+'/kapea.py',U,T+'/kapea');if(EARS)py(H+'/korvat.py',T);

// thin the patches with their borders locked, number the vertices that are left after the old ones
const V=[get('uusi.v16',Uint8Array)],Wt=[w0],A=[new Uint8Array(old)],I=[get('uusi.i',Uint32Array)],L=[get('uusi.l',Uint32Array)];const own=[I[0],L[0]].map(f=>{const s=new Set();for(let i=0;i<f.length;i+=3)for(let j=0;j<3;j++){const a=f[i+j],b=f[i+(j+1)%3];s.add(a+','+b);s.add(b+','+a)}return s});let next=skin.v;const shared={};
JSON.parse(fs.readFileSync(T+'/paikat.json')).forEach((p,q)=>{
 const r=get(`p${q}.v16`,Uint8Array),w=get(`p${q}.w8`,Uint8Array),a=get(`p${q}.va`,Uint8Array),f=get(`p${q}.i`,Uint32Array),x=get(`p${q}.x`,Float32Array),lock=get(`p${q}.lock`,Uint8Array),ru=get(`p${q}.ru`,Uint32Array),sid=get(`p${q}.sid`,Int32Array),fine=p.taso==='hieno';
 const at=new Float32Array(p.nv*4);for(let i=0;i<p.nv;i++){for(let k=0;k<3;k++)at[i*4+k]=(r[i*16+8+k]<<24>>24)/127;at[i*4+3]=r[i*16+6]/255;}
 const c=[0,1,2].map(k=>{let s=0;for(let i=0;i<p.nv;i++)s+=x[i*3+k];return s/p.nv});for(let i=0;i<x.length;i++)x[i]-=c[i%3];
 let t,e;for(let n=fine?FINE:LIGHT,k=0;;n+=50,k++){[t,e]=Q.simplifyWithAttributes(f,x,3,at,4,fine?[.5,.5,.5,.3]:[.8,.8,.8,.3],lock,n*3,5,['ErrorAbsolute']);const s=new Set();for(let i=0;i<t.length;i+=3)for(let j=0;j<3;j++)s.add(t[i+j]+','+t[i+(j+1)%3]);
  if(![...s].some(q=>{const [a,b]=q.split(',').map(Number);return a<p.nr&&b<p.nr&&s.has(b+','+a)&&own[fine?0:1].has(ru[a]+','+ru[b])}))break;if(k>20)throw Error('a chord across the border stays')} // no edge may join two border vertices through the patch: the old skin may have the same edge
 const mp=new Map(),out=new Uint32Array(t.length),sh=shared[p.side]||={},add=[];
 t.forEach((o,k)=>{let n=mp.get(o);if(n===undefined){if(o<p.nr)n=ru[o];else if(sid[o]>=0&&sh[sid[o]]!==undefined)n=sh[sid[o]];else{n=next++;add.push(o);if(sid[o]>=0)sh[sid[o]]=n}mp.set(o,n)}out[k]=n});
 const g=(b,s)=>{const y=new Uint8Array(add.length*s);add.forEach((o,k)=>y.set(b.subarray(o*s,o*s+s),k*s));return y};V.push(g(r,16));Wt.push(g(w,8));A.push(g(a,4));(fine?I:L).push(out);console.log(p.side,p.taso,'kolmioita',f.length/3,'->',t.length/3,'virhe mm',e.toFixed(3),'uusia pisteita',add.length)});
const cat=a=>Buffer.concat(a.map(by)),V1=new Uint8Array(cat(V)),W1=new Uint8Array(cat(Wt)),I1=new Uint32Array(new Uint8Array(cat(I)).buffer),L1=new Uint32Array(new Uint8Array(cat(L)).buffer);
for(let i=0;i<skin.v;i++)for(let k=0;k<6;k++)if(V1[i*16+k]!==v0[i*16+k])throw Error('an old vertex moved');
const pack=(p,v,w,f,l)=>{const E=[M.encodeVertexBuffer(v,v.length/16,16),M.encodeVertexBuffer(w,w.length/8,8),M.encodeIndexBuffer(by(f),f.length,4),M.encodeIndexBuffer(by(l),l.length,4)];Object.assign(p,{v:v.length/16,f:f.length,f1:l.length,b:E.map(e=>e.length)});segs.set(p,E)};
pack(skin,V1,W1,I1,L1);skin.korva=1;

const light=(f,y,v,n)=>{const c=[0,1,2].map(k=>{let s=0;for(let i=k;i<y.length;i+=3)s+=y[i];return s*3/y.length}),z=y.map((q,i)=>q-c[i%3]),at=new Float32Array(y.length);for(let i=0;i<at.length;i++)at[i]=(v[(i/3|0)*16+8+i%3]<<24>>24)/127;return Q.simplifyWithAttributes(f,z,3,at,3,[1,1,1],null,n,5,['ErrorAbsolute'])[0]};
// the separate auricles, trimmed
const x0=get('kapea.v',Float32Array),n0=get('kapea.n',Int8Array),a0=get('kapea.a',Uint8Array),f0=get('kapea.f',Uint32Array),nv=a0.length;
for(const s of [1,-1]){const p=m.parts.find(p=>p.id==='korvalehti_'+(s>0?'L':'R'));if(!p)continue;const ow=new Uint8Array(p.v*8);D.decodeVertexBuffer(ow,p.v,8,segs.get(p)[1]);const f=f0.slice();if(s<0)for(let i=0;i<f.length;i+=3)[f[i+1],f[i+2]]=[f[i+2],f[i+1]];
 const [re]=M.reorderMesh(f,true,true),v=new Uint8Array(nv*16),u=new Uint16Array(v.buffer),w=new Uint8Array(nv*8),y=new Float32Array(nv*3);for(let i=0;i<nv;i++){const o=re[i];for(let q=0;q<3;q++){const x=x0[i*3+q]*(q?1:s);y[o*3+q]=x;u[o*8+q]=Math.round((x-m.lo[q])/m.sc*65535);v[o*16+8+q]=n0[i*3+q]*(q?1:s)}v[o*16+6]=v[o*16+7]=a0[i];w.set(ow.subarray(0,8),o*8)}
 pack(p,v,w,f,light(f,y,v,12000))}

if(EARS){const p=m.parts.find(p=>p.id==='FMA52780'),X=get('korvat.v',Float32Array),N=get('korvat.n',Int8Array),C=get('korvat.a',Uint8Array),f=get('korvat.f',Uint32Array),n=C.length,ov=new Uint8Array(p.v*16),ow=new Uint8Array(p.v*8);D.decodeVertexBuffer(ov,p.v,16,segs.get(p)[0]);D.decodeVertexBuffer(ow,p.v,8,segs.get(p)[1]);
 const [re]=M.reorderMesh(f,true,true),v=new Uint8Array(n*16),u=new Uint16Array(v.buffer),w=new Uint8Array(n*8),y=new Float32Array(n*3),ou=new Uint16Array(ov.buffer);for(let i=0;i<n;i++){const o=re[i];for(let q=0;q<3;q++){y[o*3+q]=X[i*3+q];u[o*8+q]=Math.round((X[i*3+q]-m.lo[q])/m.sc*65535);v[o*16+8+q]=N[i*3+q]}v[o*16+6]=v[o*16+7]=C[i];
  let b=0,bd=1e18;for(let k=0;k<p.v;k++){const d=(ou[k*8]-u[o*8])**2+(ou[k*8+1]-u[o*8+1])**2+(ou[k*8+2]-u[o*8+2])**2;if(d<bd){bd=d;b=k}}w.set(ow.subarray(b*8,b*8+8),o*8);v.set(ov.subarray(b*16+11,b*16+16),o*16+11)}
 pack(p,v,w,f,light(f,y,v,9000));console.log('Korvat',n,f.length/3,p.f1/3)}

for(const [i,g] of used.entries()){const out=[];let o=0;for(const p of m.parts)if(p.g===g){p.o=o;for(const s of segs.get(p)){out.push(s);o+=s.length}}m.chunks[g].n=o;console.log(F[i].put(Buffer.concat(out)),B.get(g).length,'->',o)}
console.log(va.put(cat(A)),old.length,'->',V1.length/4);
const ps=m.parts,h={...m};delete h.parts;fs.writeFileSync(R+'data/osat.json',JSON.stringify(h).slice(0,-1)+',"parts":[\n'+ps.map(x=>JSON.stringify(x)).join(',\n')+'\n]}');console.log('data/osat.json','iho',skin.v,skin.f/3,skin.f1/3);
