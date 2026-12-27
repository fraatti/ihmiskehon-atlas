// new weights (s2.bin, as numbered in ix.json) into the packed files; everything else is copied byte for byte
import fs from 'fs';import {MeshoptEncoder as E,MeshoptDecoder as D} from '../npm/node_modules/meshoptimizer/index.module.js';await E.ready;await D.ready;
const S='../varmuus/ennen_kiinni/',O='../site/data/',m=JSON.parse(fs.readFileSync(S+'osat.json')),ix=JSON.parse(fs.readFileSync('../tark/kiinni/ix.json')),W=fs.readFileSync(process.argv[2]||'s2.bin'),ch=new Set(JSON.parse(fs.readFileSync('muuttui.json')));
const SI=fs.existsSync('sillat.json')?JSON.parse(fs.readFileSync('sillat.json')):{new:{},drop:{}};
const dvb=(b,n,s)=>{const r=new Uint8Array(n*s);D.decodeVertexBuffer(r,n,s,b);return r},dib=(b,n)=>{const r=new Uint32Array(n);D.decodeIndexBuffer(new Uint8Array(r.buffer),n,4,b);return r};
const N=m.chunks.map(c=>fs.readFileSync(S+c.f.replace('data/',''))),out=m.chunks.map(()=>[]),pos=m.chunks.map(()=>0);
const ord=m.parts.map((p,i)=>i).sort((a,b)=>m.parts[a].g-m.parts[b].g||m.parts[a].o-m.parts[b].o);
for(const i of ord){const p=m.parts[i];let o=p.o;const seg=p.b.map(n=>{const r=N[p.g].subarray(o,o+n);o+=n;return r});
 if(ch.has(i)&&ix[i]){const [a,n]=ix[i];if(n!==p.v)throw p.id;const w=new Uint8Array(W.subarray(a*8,(a+n)*8)),e=E.encodeVertexBuffer(w,n,8),t=new Uint8Array(n*8);D.decodeVertexBuffer(t,n,8,e);if(Buffer.compare(Buffer.from(t),Buffer.from(w)))throw 'purku '+p.id;seg[1]=Buffer.from(e);p.b[1]=e.length;const s={};for(let k=0;k<n*8;k+=8)for(let j=0;j<4;j++)s[w[k+j]]=(s[w[k+j]]||0)+w[k+4+j];if('dom'in p)p.dom=+Object.entries(s).sort((x,y)=>y[1]-x[1])[0][0]}

 const nw=SI.new[i],dr=SI.drop[i];if(nw||dr){let v=dvb(seg[0],p.v,16),w=dvb(seg[1],p.v,8),f=dib(seg[2],p.f),l=dib(seg[3],p.f1);
  if(dr){const key=k=>v.subarray(k*16,k*16+6).join(),s=new Set(dr.map(key)),keep=a=>{const r=[];for(let k=0;k<a.length;k+=3)if(!s.has(key(a[k])))r.push(a[k],a[k+1],a[k+2]);return r};f=keep(f);l=keep(l);}
  if(nw){const o0=v.length/16;v=Buffer.concat([v,Uint8Array.from(nw.v)]);w=Buffer.concat([w,Uint8Array.from(nw.w)]);const g=nw.f.map(x=>x+o0);f=[...f,...g];l=[...l,...g];p.sil=1}
  f=Uint32Array.from(f);l=Uint32Array.from(l);p.v=v.length/16;p.f=f.length;p.f1=l.length;const by=a=>new Uint8Array(a.buffer);
  seg[0]=Buffer.from(E.encodeVertexBuffer(new Uint8Array(v),p.v,16));seg[1]=Buffer.from(E.encodeVertexBuffer(new Uint8Array(w),p.v,8));seg[2]=Buffer.from(E.encodeIndexBuffer(by(f),p.f,4));seg[3]=Buffer.from(E.encodeIndexBuffer(by(l),p.f1,4));p.b=p.b.map((b,k)=>seg[k]?seg[k].length:b);
  const c=dib(seg[2],p.f);for(let k=0;k<p.f;k++)if(c[k]>=p.v)throw 'indeksi '+p.id}
 p.o=pos[p.g];for(const s of seg){out[p.g].push(s);pos[p.g]+=s.length;const pad=(4-pos[p.g]%4)%4;if(0&&pad){}}}
m.chunks.forEach((c,g)=>{const b=Buffer.concat(out[g]);fs.writeFileSync(O+c.f.replace('data/',''),b);console.log(c.f,N[g].length,b.length);for(const k of ['b','n','size'])if(c[k]===N[g].length)c[k]=b.length});
for(const p of m.parts)if(p.sil){delete p.sil;if(p.s!=='bone'&&!/yhdys/.test(p.mi||''))p.silta=1}
fs.writeFileSync(O+'osat.json',JSON.stringify(m));
