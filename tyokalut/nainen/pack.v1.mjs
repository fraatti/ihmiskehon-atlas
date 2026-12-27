import {MeshoptEncoder as M} from './npm/node_modules/meshoptimizer/index.module.js';import {MeshoptSimplifier as S} from './npm/node_modules/meshoptimizer/index.module.js';
import fs from 'fs';await M.ready;await S.ready;S.useExperimentalFeatures=true;
const m=JSON.parse(fs.readFileSync('raw.json')),V=fs.readFileSync('raw.v'),I=fs.readFileSync('raw.i'),W=fs.readFileSync('raw.w');
// chunks are loaded in this order; each holds whole systems. Per part: vertices (16 B), skin weights (8 B), fine index, light index
const G={luut:['bone','tooth','cart','lig'],lihakset:['muscle'],elimet:['heart','resp','digest','uro','endo','sense'],suonet:['artery','vein'],hermosto:['nerve','nervep'],iho:['skin']};
const of=s=>Object.keys(G).findIndex(k=>G[k].includes(s)),buf=Object.keys(G).map(()=>[]),len=Object.keys(G).map(()=>0);
let vo=0,io=0,t0=0,t1=0;const by={};
for(const p of m.parts){
  const v=new Uint8Array(V.subarray(vo*16,(vo+p.v)*16)),w=new Uint8Array(W.subarray(vo*8,(vo+p.v)*8));let x=new Uint32Array(new Uint8Array(I.subarray(io,io+p.f*4)).buffer);vo+=p.v;io+=p.f*4;
  const u16=new Uint16Array(v.buffer),pos=new Float32Array(p.v*3);for(let i=0;i<p.v*3;i++)pos[i]=u16[(i/3|0)*8+i%3]*m.sc/65535;
  // thin tubes and cords keep an error far below their radius (2 V / A), so that they never collapse into slivers
  let R=9;if(['artery','vein','nervep','lig','digest','resp','uro','muscle'].includes(p.s)){let A=0,Q=0;for(let i=0;i<x.length;i+=3){const [a,b,c]=[x[i]*3,x[i+1]*3,x[i+2]*3],u=[0,1,2].map(k=>pos[b+k]-pos[a+k]),w=[0,1,2].map(k=>pos[c+k]-pos[a+k]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];A+=Math.hypot(...n)/2;Q+=(n[0]*pos[a]+n[1]*pos[a+1]+n[2]*pos[a+2])/6;}R=Math.max(.3,2*Math.abs(Q)/A);}
  if(p.a){x=S.simplify(x,pos,3,Math.max(60,Math.round(p.f*.3/3)*3),Math.min(.16,.1*R),['ErrorAbsolute'])[0];}
  const tgt=Math.max(90,Math.round(x.length*.26/3)*3);let y=S.simplify(x,pos,3,tgt,Math.min(p.a?.55:.9,.3*R),['ErrorAbsolute'])[0];if(y.length>x.length*.8)y=x;
  // one vertex order serves both levels: the light level's vertices come first
  const all=new Uint32Array(x.length+y.length);all.set(y);all.set(x,y.length);const [remap,u]=M.reorderMesh(all,true,false),o=new Uint8Array(u*16),ow=new Uint8Array(u*8);
  for(let i=0;i<p.v;i++)if(remap[i]!==0xffffffff){o.set(v.subarray(i*16,i*16+16),remap[i]*16);ow.set(w.subarray(i*8,i*8+8),remap[i]*8);}
  // reorder triangles of each level separately
  const lv=[x,y].map(q=>{const z=new Uint32Array(q.length);for(let i=0;i<q.length;i++)z[i]=remap[q[i]];return z;});
  const enc=[M.encodeVertexBuffer(o,u,16),M.encodeVertexBuffer(ow,u,8),...lv.map(z=>M.encodeIndexBuffer(new Uint8Array(z.buffer),z.length,4))],g=of(p.s);
  p.v=u;p.f=x.length;p.f1=y.length;p.g=g;p.o=len[g];p.b=enc.map(e=>e.length);for(const e of enc){buf[g].push(e);len[g]+=e.length;}t0+=x.length/3;t1+=y.length/3;by[p.s]=(by[p.s]||0)+x.length/3;delete p.a;
}
for(const f of fs.readdirSync('site/data'))if(f.endsWith('.bin'))fs.unlinkSync('site/data/'+f);
Object.keys(G).forEach((k,i)=>fs.writeFileSync(`site/data/${k}.bin`,Buffer.concat(buf[i])));
m.chunks=Object.keys(G).map((k,i)=>({f:`data/${k}.bin`,n:len[i]}));
fs.writeFileSync('site/data/osat.json',JSON.stringify({lo:m.lo,sc:m.sc,flow:m.flow,chunks:m.chunks}).slice(0,-1)+',"parts":[\n'+m.parts.map(p=>JSON.stringify(p)).join(',\n')+'\n]}');
console.log(m.chunks,len.reduce((a,b)=>a+b)/1e6,'MB',m.parts.length,'parts; tris',t0,'light',t1,by);
