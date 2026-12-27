import fs from 'fs';import {MeshoptDecoder as D} from '../npm/node_modules/meshoptimizer/index.module.js';await D.ready;
const S='/tmp/claude-0/s/453578437598/scratchpad/',O=S+'site/data/',m=JSON.parse(fs.readFileSync(O+'osat.json')),B=m.chunks.map(c=>fs.readFileSync(O+c.f.replace('data/','')));
const out={};fs.mkdirSync(S+'ulkokorva_skriptit/nyky',{recursive:true});
for(const p of m.parts){if(!(p.en==='ear'||p.en==='skin'||/^korva_/.test(p.id)||/temporal bone|mandible/.test(p.en)))continue;
const b=B[p.g].subarray(p.o),v=new Uint8Array(p.v*16);D.decodeVertexBuffer(v,p.v,16,b.subarray(0,p.b[0]));const u=new Uint16Array(v.buffer),X=new Float32Array(p.v*3);for(let i=0;i<p.v;i++)for(let k=0;k<3;k++)X[i*3+k]=u[i*8+k]/65535*m.sc+m.lo[k];
const f=new Uint32Array(p.f),s=p.b[0]+p.b[1];D.decodeIndexBuffer(new Uint8Array(f.buffer),p.f,4,b.subarray(s,s+p.b[2]));
fs.writeFileSync(S+'ulkokorva_skriptit/nyky/'+p.id+'.v',Buffer.from(X.buffer));fs.writeFileSync(S+'ulkokorva_skriptit/nyky/'+p.id+'.f',Buffer.from(f.buffer));
let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];X.forEach((x,i)=>{lo[i%3]=Math.min(lo[i%3],x);hi[i%3]=Math.max(hi[i%3],x)});
console.log(p.id,p.en,p.fi||p.n||'',p.g,p.v,p.f/3,lo.map(x=>x.toFixed(1)),hi.map(x=>x.toFixed(1)))}
console.log(m.sc,m.lo)
