import fs from 'fs';import {MeshoptDecoder as D} from './npm/node_modules/meshoptimizer/index.module.js';await D.ready;
const m=JSON.parse(fs.readFileSync('site/data/osat.json'));const B=m.chunks.map(c=>fs.readFileSync('site/'+c.f));const out=[];
for(const p of m.parts){let o=p.o;const g=k=>{const r=B[p.g].subarray(o,o+p.b[k]);o+=p.b[k];return r};const v=new Uint8Array(p.v*16),w=new Uint8Array(p.v*8);D.decodeVertexBuffer(v,p.v,16,g(0));D.decodeVertexBuffer(w,p.v,8,g(1));const u=new Uint16Array(v.buffer);
 [p.f,p.f1].forEach((n,l)=>{const a=new Uint8Array(n*4);D.decodeIndexBuffer(a,n,4,g(2+l));const q=new Uint32Array(a.buffer);let mx=0,bad=0;for(let i=0;i<n;i++){if(q[i]>=p.v)bad++;const j=i%3==2?i-2:i+1;let r=0;for(let k=0;k<3;k++)r+=((u[q[i]*8+k]-u[q[j]*8+k])*m.sc/65535)**2;mx=Math.max(mx,Math.sqrt(r))}out.push([Math.round(mx),bad,l,p.id,p.n,p.v,n])})
 let s=0;for(let i=0;i<p.v;i++){const t=w[i*8+4]+w[i*8+5]+w[i*8+6]+w[i*8+7];if(Math.abs(t-255)>3)s++;}if(s)console.log('weights',p.id,p.n,s)}
out.sort((a,b)=>b[0]-a[0]||b[1]-a[1]);console.log(out.filter((o,i)=>i<8||o[1]).map(o=>o.join(' ')).join('\n'));
