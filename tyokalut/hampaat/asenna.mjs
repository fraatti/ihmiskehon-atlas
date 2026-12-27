// node asenna.mjs <site folder>   puts the tooth layers, jaws, thyroid, spinal cord and roots of paketti/ into the model in that folder (data/osat.json + chunks). Safe to run again.
import fs from 'fs';import path from 'path';import {fileURLToPath,pathToFileURL} from 'url';const H=path.dirname(fileURLToPath(import.meta.url))+'/',MO=[H+'meshoptimizer/index.module.js',H+'../npm/node_modules/meshoptimizer/index.module.js'].find(f=>fs.existsSync(f));
const {MeshoptEncoder:M,MeshoptDecoder:D}=await import(pathToFileURL(MO));await M.ready;await D.ready;
const R=process.argv[2].replace(/\/?$/,'/'),m=JSON.parse(fs.readFileSync(R+'data/osat.json')),Q=JSON.parse(fs.readFileSync(H+'paketti/muutos.json')),B=new Uint8Array(fs.readFileSync(H+'paketti/muutos.bin'));
const data=m.chunks.map(c=>new Uint8Array(fs.readFileSync(R+c.f))),segs=m.parts.map(p=>{let a=p.o;return p.b.map(n=>{const s=data[p.g].subarray(a,a+n);a+=n;return s})});
const ix=new Map(m.parts.map((p,i)=>[p.id,i])),g=m.chunks.findIndex(c=>c.f==='data/lisat.bin');
const raw=i=>{const p=m.parts[i],v=new Uint8Array(p.v*16),w=new Uint8Array(p.v*8);D.decodeVertexBuffer(v,p.v,16,segs[i][0]);D.decodeVertexBuffer(w,p.v,8,segs[i][1]);return{v,w,u:new Uint16Array(v.buffer),n:p.v}};
const bone={};for(const n of['mandible',...new Set(Q.map(q=>q.luut).filter(Boolean))]){const i=m.parts.findIndex(p=>p.en===n);if(i<0)throw Error(n);bone[n]=raw(i).w.slice(0,8)}
const pinta=(o,i)=>{ // distance mm of a point (quantised units) from the old surface
 const p=m.parts[i],f=new Uint32Array(p.f);D.decodeIndexBuffer(new Uint8Array(f.buffer),p.f,4,segs[i][2]);const k=m.sc/65535,C=2,G=new Map(),T=[];
 for(let t=0;t<p.f;t+=3){const P=[0,1,2].map(q=>[0,1,2].map(r=>o.u[f[t+q]*8+r]*k)),n=T.push(P)-1,lo=[0,1,2].map(r=>Math.floor((Math.min(P[0][r],P[1][r],P[2][r])-.3)/C)),hi=[0,1,2].map(r=>Math.floor((Math.max(P[0][r],P[1][r],P[2][r])+.3)/C));for(let x=lo[0];x<=hi[0];x++)for(let y=lo[1];y<=hi[1];y++)for(let z=lo[2];z<=hi[2];z++){const h=(x*4096+y)*4096+z;G.has(h)?G.get(h).push(n):G.set(h,[n])}}
 const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cl=v=>Math.max(0,Math.min(1,v)),seg=(p,a,b)=>{const e=sub(b,a),t=cl(dot(sub(p,a),e)/(dot(e,e)||1));return Math.hypot(...sub(p,a.map((v,i)=>v+e[i]*t)))};
 return(X,Y,Z)=>{const q=[X*k,Y*k,Z*k],h=(Math.floor(q[0]/C)*4096+Math.floor(q[1]/C))*4096+Math.floor(q[2]/C);let best=9;for(const n of G.get(h)||[]){const[a,b,c]=T[n],u=sub(b,a),v=sub(c,a),w=sub(q,a),uu=dot(u,u),uv=dot(u,v),vv=dot(v,v),wu=dot(w,u),wv=dot(w,v),dd=uu*vv-uv*uv,s=(vv*wu-uv*wv)/dd,t=(uu*wv-uv*wu)/dd;let d;if(dd>0&&s>=0&&t>=0&&s+t<=1){const N=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];d=Math.abs(dot(w,N))/Math.hypot(...N)}else d=Math.min(seg(q,a,b),seg(q,b,c),seg(q,a,c));if(d<best)best=d}return best}};
let at=0;const take=n=>{const r=B.slice(at,at+n);at+=n;return r},mean=(a,o)=>{let s=0,n=0;for(let i=o;i<a.length;i+=16){s+=a[i];n++}return s/n};
for(const j of Q){const x=new Float32Array(take(j.v*12).buffer),nn=take(j.v*3),a=take(j.v),f=new Uint32Array(take(j.f*4).buffer),l=new Uint32Array(take(j.f1*4).buffer),V=new Uint8Array(j.v*16),u=new Uint16Array(V.buffer),W=new Uint8Array(j.v*8),i0=ix.get(j.id),old=i0===undefined?null:raw(i0);
 for(let i=0;i<j.v;i++){for(let q=0;q<3;q++){u[i*8+q]=Math.max(0,Math.min(65535,Math.round((x[i*3+q]-m.lo[q])/m.sc*65535)));V[i*16+8+q]=nn[i*3+q]}V[i*16+6]=V[i*16+7]=a[i]}
 if(j.w==='lahin'){const near=j.ao==='lahin'?pinta(old,i0):null;const m6=mean(old.v,6),m7=mean(old.v,7);
  for(let i=0;i<j.v;i++){let b=0,bd=1e18;const X=u[i*8],Y=u[i*8+1],Z=u[i*8+2];for(let k=0;k<old.n;k++){const e=(old.u[k*8]-X)**2+(old.u[k*8+1]-Y)**2+(old.u[k*8+2]-Z)**2;if(e<bd){bd=e;b=k}}
   W.set(old.w.subarray(b*8,b*8+8),i*8);for(const q of[11,12,13,14,15])V[i*16+q]=old.v[b*16+q];
   if(j.ao==='lahin'){const uus=near(X,Y,Z)>.12;V[i*16+6]=uus?a[i]:old.v[b*16+6];V[i*16+7]=uus?Math.max(200,a[i]):old.v[b*16+7]}else{V[i*16+6]=Math.min(255,Math.round(m6*a[i]/235));V[i*16+7]=Math.min(255,Math.round(m7*a[i]/235))}}}
 else for(let i=0;i<j.v;i++)W.set(bone[j.luut],i*8);
 const[rm,cnt]=M.reorderMesh(f,true,true),V2=new Uint8Array(cnt*16),W2=new Uint8Array(cnt*8);for(let i=0;i<j.v;i++)if(rm[i]<cnt){V2.set(V.subarray(i*16,i*16+16),rm[i]*16);W2.set(W.subarray(i*8,i*8+8),rm[i]*8)}
 const l2=l.map(k=>rm[k]);for(const k of l2)if(k>=cnt)throw Error('kevyt '+j.id);
 const e=[M.encodeVertexBuffer(V2,cnt,16),M.encodeVertexBuffer(W2,cnt,8),M.encodeIndexBuffer(new Uint8Array(f.buffer),j.f,4),M.encodeIndexBuffer(new Uint8Array(l2.buffer),j.f1,4)];
 const p=old?m.parts[i0]:{id:j.id,n:j.n,l:j.l,s:j.s,d:j.d,e:j.e,v:0,f:0,c:[],x:0,k:0,en:j.en,f1:0,g,o:0,b:[]};p.v=cnt;p.f=j.f;p.f1=j.f1;p.b=e.map(q=>q.length);for(const k of['mi','lah','kuopat'])if(j[k])p[k]=j[k];if(j.ham)p.ham=ix.get(j.ham);if(j.id==='thyroid')p.x=0;
 if(old)segs[i0]=e;else{ix.set(j.id,m.parts.length);m.parts.push(p);segs.push(e)}}
// neighbours: both ways for the parts whose shape changed
const mine=new Set(Q.filter(j=>j.tark).map(j=>ix.get(j.id)));
for(const j of Q){const i=ix.get(j.id),p=m.parts[i];if(j.tark){m.parts.forEach((q,k)=>{if(!mine.has(k))q.c=q.c.filter(c=>c[0]!==i)});p.c=j.c.filter(c=>ix.has(c[0])).map(([a,...r])=>[ix.get(a),...r]);for(const c of p.c)if(!mine.has(c[0]))m.parts[c[0]].c.push([i,...c.slice(1)])}else if(j.ham)p.c=j.c.map(([a,...r])=>[ix.get(a),...r])}
const out=m.chunks.map(()=>[]),pos=m.chunks.map(()=>0);m.parts.forEach((p,i)=>{p.o=pos[p.g];for(const s of segs[i]){out[p.g].push(s);pos[p.g]+=s.length}});let was=0,now=0;
m.chunks.forEach((c,q)=>{was+=data[q].length;now+=pos[q];c.n=pos[q];fs.writeFileSync(R+c.f,Buffer.concat(out[q]));if(data[q].length!==pos[q])console.log(c.f,data[q].length,'->',pos[q])});
const ps=m.parts;delete m.parts;fs.writeFileSync(R+'data/osat.json',JSON.stringify(m).slice(0,-1)+',"parts":[\n'+ps.map(x=>JSON.stringify(x)).join(',\n')+'\n]}');console.log('osia',ps.length,'kolmioita',ps.reduce((s,p)=>s+p.f/3,0),'kevyt',ps.reduce((s,p)=>s+p.f1/3,0),'tavuja',now-was);
