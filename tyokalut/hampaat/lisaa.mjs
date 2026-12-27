// Adds the tooth layers to the model and puts the carved lower jaw in place of the solid one.
import fs from 'fs';import {MeshoptEncoder as M,MeshoptDecoder as D} from '../npm/node_modules/meshoptimizer/index.module.js';await M.ready;await D.ready;
const R='../site/',m=JSON.parse(fs.readFileSync(R+'data/osat.json')),J=JSON.parse(fs.readFileSync('uudet.json')),B=new Uint8Array(fs.readFileSync('uudet.bin'));m.parts=m.parts.filter(p=>!p.id.startsWith('hammas_'));const base=m.parts.length;for(const p of m.parts)p.c=p.c.filter(c=>c[0]<base);
const data=m.chunks.map(c=>fs.readFileSync(R+c.f)),segs=m.parts.map(p=>{let a=p.o;return p.b.map(n=>{const s=data[p.g].subarray(a,a+n);a+=n;return s})});
const u8=f=>new Uint8Array(fs.readFileSync(f)),jaw=m.parts[146];if(jaw.en!=='mandible')throw 1;const w0=new Uint8Array(jaw.v*8);D.decodeVertexBuffer(w0,jaw.v,8,segs[146][1]);const hw=w0.slice(0,8);console.log('leuan luuryhmä',[...hw]);
const same=n=>{const w=new Uint8Array(n*8);for(let i=0;i<n;i++)w.set(hw,i*8);return w};
{const v=u8('leuka.v'),f=u8('leuka.f'),l=u8('leuka.f1');jaw.v=v.length/16;jaw.f=f.length/4;jaw.f1=l.length/4;segs[146]=[M.encodeVertexBuffer(v,jaw.v,16),M.encodeVertexBuffer(same(jaw.v),jaw.v,8),M.encodeIndexBuffer(f,jaw.f,4),M.encodeIndexBuffer(l,jaw.f1,4)];jaw.b=segs[146].map(s=>s.length);jaw.kuopat=1}
let at=0;const take=n=>{const r=B.slice(at,at+n);at+=n;return r},g=m.chunks.findIndex(c=>c.f==='data/lisat.bin');
J.forEach((j,k)=>{const x=new Float32Array(take(j.v*12).buffer),n=take(j.v*3),a=take(j.v),f=take(j.f*4),f1=take(j.f1*4),v=new Uint8Array(j.v*16),u=new Uint16Array(v.buffer);
 for(let i=0;i<j.v;i++){for(let q=0;q<3;q++){u[i*8+q]=Math.round((x[i*3+q]-m.lo[q])/m.sc*65535);v[i*16+8+q]=n[i*3+q]}v[i*16+6]=v[i*16+7]=a[i]}
 const e=[M.encodeVertexBuffer(v,j.v,16),M.encodeVertexBuffer(same(j.v),j.v,8),M.encodeIndexBuffer(f,j.f,4),M.encodeIndexBuffer(f1,j.f1,4)],c=j.c.map(([r,...q])=>[base+r,...q]);if(j.luu)c.push(j.luu);
 m.parts.push({id:j.id,n:j.n,l:j.l,s:j.s,d:j.d,e:j.e,v:j.v,f:j.f,c,x:0,k:0,en:j.en,f1:j.f1,g,o:0,b:e.map(q=>q.length),mi:j.mi,lah:j.lah,ham:j.ham});segs.push(e)});
const out=m.chunks.map(()=>[]),pos=m.chunks.map(()=>0);m.parts.forEach((p,i)=>{p.o=pos[p.g];for(const s of segs[i]){out[p.g].push(s);pos[p.g]+=s.length}});
m.chunks.forEach((c,q)=>{c.n=pos[q];fs.writeFileSync(R+c.f,Buffer.concat(out[q]));console.log(c.f,data[q].length,'->',pos[q])});
const ps=m.parts;delete m.parts;fs.writeFileSync(R+'data/osat.json',JSON.stringify(m).slice(0,-1)+',"parts":[\n'+ps.map(x=>JSON.stringify(x)).join(',\n')+'\n]}');console.log(ps.length);
