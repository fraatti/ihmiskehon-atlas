// pura.mjs <site> <outdir>: decode vertices, skin weights, triangles of all parts
import fs from 'fs';import {MeshoptDecoder as D} from '../npm/node_modules/meshoptimizer/index.module.js';await D.ready;const [,,S,O]=process.argv;
const m=JSON.parse(fs.readFileSync(S+'/data/osat.json')),B=m.chunks.map(c=>fs.readFileSync(S+'/'+c.f)),V=[],W=[],I=[],J=[];
for(const p of m.parts){let o=p.o;const g=k=>{const r=B[p.g].subarray(o,o+p.b[k]);o+=p.b[k];return r};const v=new Uint8Array(p.v*16),w=new Uint8Array(p.v*8);D.decodeVertexBuffer(v,p.v,16,g(0));D.decodeVertexBuffer(w,p.v,8,g(1));V.push(v);W.push(w);[[p.f,I,2],[p.f1,J,3]].forEach(([n,L,k])=>{const a=new Uint8Array(n*4);D.decodeIndexBuffer(a,n,4,g(k));L.push(a)})}
fs.mkdirSync(O,{recursive:true});fs.writeFileSync(O+'/a.v',Buffer.concat(V));fs.writeFileSync(O+'/a.w',Buffer.concat(W));fs.writeFileSync(O+'/a.i',Buffer.concat(I));fs.writeFileSync(O+'/a.j',Buffer.concat(J));
