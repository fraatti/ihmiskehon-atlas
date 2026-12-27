// vaihda.mjs dir manifest en newfile.f32 : moves the points of one part (position + normal), everything else stays. Rewrites its .bin and the offsets.
import fs from 'fs';import {MeshoptDecoder as D,MeshoptEncoder as M} from '../npm/node_modules/meshoptimizer/index.module.js';await D.ready;await M.ready;
const [,,dir,man,en,nf]=process.argv,m=JSON.parse(fs.readFileSync(dir+'/data/'+man)),p=m.parts.find(p=>p.en===en),c=m.chunks[p.g],B=fs.readFileSync(dir+'/'+c.f),q=new Float32Array(new Uint8Array(fs.readFileSync(nf)).buffer);
const v=new Uint8Array(p.v*16);D.decodeVertexBuffer(v,p.v,16,B.subarray(p.o,p.o+p.b[0]));const u=new Uint16Array(v.buffer),s=new Int8Array(v.buffer);
for(let i=0;i<p.v;i++)for(let k=0;k<3;k++){u[i*8+k]=Math.round((q[i*6+k]-m.lo[k])/m.sc*65535);s[i*16+8+k]=Math.round(q[i*6+3+k]*127)}
const e=Buffer.from(M.encodeVertexBuffer(v,p.v,16)),d=e.length-p.b[0],out=Buffer.concat([B.subarray(0,p.o),e,B.subarray(p.o+p.b[0])]);
for(const r of m.parts)if(r.g===p.g&&r.o>p.o)r.o+=d;p.b[0]=e.length;c.n=out.length;
if(en==='urethra')p.d='Kuljettaa virtsan rakosta ulos ja siemennesteen siemensyöksyssä. Kulkee eturauhasen läpi ja paisuvaisensa keskellä ja avautuu terskan kärkeen.';
const src=fs.readFileSync(dir+'/data/'+man,'utf8'),nl=src.includes(',\n');fs.writeFileSync(dir+'/'+c.f,out);const ps=m.parts;delete m.parts;fs.writeFileSync(dir+'/data/'+man,JSON.stringify(m).slice(0,-1)+(Object.keys(m).length?',':'')+'"parts":['+(nl?'\n':'')+ps.map(x=>JSON.stringify(x)).join(nl?',\n':',')+(nl?'\n':'')+']}');console.log(c.f,B.length,'->',out.length);
