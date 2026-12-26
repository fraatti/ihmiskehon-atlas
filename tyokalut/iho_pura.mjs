// node iho_pura.mjs <site> <dir>: decodes the three parts of data/iho.bin into <dir>/<id>.v .w .i .j + meta
import {MeshoptDecoder as D} from './npm/node_modules/meshoptimizer/index.module.js';import fs from 'fs';await D.ready;
const [,,S,O]=process.argv,m=JSON.parse(fs.readFileSync(S+'/data/osat.json')),g=m.chunks.findIndex(c=>c.f==='data/iho.bin'),B=fs.readFileSync(S+'/data/iho.bin');
for(const p of m.parts.filter(p=>p.g===g)){let o=p.o;const v=new Uint8Array(p.v*16),w=new Uint8Array(p.v*8),x=new Uint8Array(p.f*4),y=new Uint8Array(p.f1*4);D.decodeVertexBuffer(v,p.v,16,B.subarray(o,o+=p.b[0]));D.decodeVertexBuffer(w,p.v,8,B.subarray(o,o+=p.b[1]));D.decodeIndexBuffer(x,p.f,4,B.subarray(o,o+=p.b[2]));D.decodeIndexBuffer(y,p.f1,4,B.subarray(o,o+=p.b[3]));for(const [k,a] of Object.entries({v,w,i:x,j:y}))fs.writeFileSync(`${O}/${p.id}.${k}`,a);}
fs.writeFileSync(O+'/meta.json',JSON.stringify({lo:m.lo,sc:m.sc,ika:m.flow.ika}));
