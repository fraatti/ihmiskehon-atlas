import {MeshoptEncoder as M} from './npm/node_modules/meshoptimizer/index.module.js';import {MeshoptSimplifier as S} from './npm/node_modules/meshoptimizer/index.module.js';
import fs from 'fs';await M.ready;await S.ready;import {Body,M as X4} from './site/liike.js';S.useExperimentalFeatures=true;
const m=JSON.parse(fs.readFileSync('raw.json')),V=fs.readFileSync('raw.v'),I=fs.readFileSync('raw.i'),W=fs.readFileSync('raw.w');
// two strongly bent poses: simplification keeps the vertices that skinning needs, so vessels and nerves bend at the joints instead of stretching into ribbons
const rd=f=>JSON.parse(fs.readFileSync(f)),bd=new Body(rd('site/data/luusto.json'),rd('site/data/lihasmalli.json')),RG=rd('rig.json').groups,G0=bd.fk(bd.rest);
const BENT=[{hF:95,kF:105,aE:100,aP:60,eF:120,wF:45,nF:20,fF:50,pS:40},{hF:15,kF:40,aE:80,aP:-20,aR:40,eF:50,wF:-45,nF:-25,hA:25,sFE:15}].map(o=>{const q={...bd.rest};for(const k in o)for(const n of[k,k+'L',k+'R'])if(n in q)q[n]=o[k]*Math.PI/180;const G=bd.fk(q);return RG.map(g=>{const j=bd.ix[g.n];return j===undefined?X4.id():X4.mul(G[j],X4.inv(bd.R0?bd.R0[j]:G0[j]));});});
// chunks are loaded in this order; each holds whole systems. Per part: vertices (16 B), skin weights (8 B), fine index, light index
const G={luut:['bone','tooth','cart','lig'],lihakset:['muscle'],elimet:['heart','resp','digest','uro','endo','sense'],suonet:['artery','vein'],hermosto:['nerve','nervep'],iho:['skin']};
const of=s=>Object.keys(G).findIndex(k=>G[k].includes(s)),buf=Object.keys(G).map(()=>[]),len=Object.keys(G).map(()=>0);
let vo=0,io=0,t0=0,t1=0;const by={};
for(const p of m.parts){
  const v=new Uint8Array(V.subarray(vo*16,(vo+p.v)*16)),w=new Uint8Array(W.subarray(vo*8,(vo+p.v)*8));let x=new Uint32Array(new Uint8Array(I.subarray(io,io+p.f*4)).buffer);vo+=p.v;io+=p.f*4;
  const u16=new Uint16Array(v.buffer),pos=new Float32Array(p.v*3);for(let i=0;i<p.v*3;i++)pos[i]=u16[(i/3|0)*8+i%3]*m.sc/65535;
  const at=new Float32Array(p.v*6);for(let i=0;i<p.v;i++){const q=[0,1,2].map(k=>pos[i*3+k]+m.lo[k]);for(let b=0;b<2;b++)for(let k=0;k<4;k++){const c=w[i*8+4+k]/255;if(!c)continue;const y=X4.pt(BENT[b][w[i*8+k]],q);for(let a=0;a<3;a++)at[i*6+b*3+a]+=c*(y[a]-q[a]);}}
  const aw=Array(6).fill(.6/S.getScale(pos,3)),simp=(x,n,e)=>['bone','tooth'].includes(p.s)?S.simplify(x,pos,3,n,e,['ErrorAbsolute'])[0]:S.simplifyWithAttributes(x,pos,3,at,6,aw,null,n,e,['ErrorAbsolute'])[0];
  // thin tubes and cords keep an error far below their radius (2 V / A), so that they never collapse into slivers
  let R=9;if(['artery','vein','nervep','lig','digest','resp','uro','muscle'].includes(p.s)){let A=0,Q=0;for(let i=0;i<x.length;i+=3){const [a,b,c]=[x[i]*3,x[i+1]*3,x[i+2]*3],u=[0,1,2].map(k=>pos[b+k]-pos[a+k]),w=[0,1,2].map(k=>pos[c+k]-pos[a+k]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];A+=Math.hypot(...n)/2;Q+=(n[0]*pos[a]+n[1]*pos[a+1]+n[2]*pos[a+2])/6;}R=Math.max(.3,2*Math.abs(Q)/A);}
  p.idx0=x;if(p.a){x=simp(x,Math.max(60,Math.round(p.f*.3/3)*3),Math.min(.16,.1*R));}
  const tgt=Math.max(90,Math.round(x.length*.26/3)*3);let y=simp(x,tgt,Math.min(p.a?.55:.9,.3*R));if(y.length>x.length*.8)y=x;
  if(!['bone','tooth'].includes(p.s)){let b=[0,0,0];[p.idx0||new Uint32Array(0),x,y].forEach((q,l)=>{for(let i=0;i<q.length;i+=3)for(let e=0;e<3;e++){const a=q[i+e],c=q[i+(e+1)%3];for(let o=0;o<6;o+=3){let r=0,s=0;for(let k=0;k<3;k++){const d=pos[a*3+k]-pos[c*3+k];r+=d*d;s+=(d+at[a*6+o+k]-at[c*6+o+k])**2;}b[l]=Math.max(b[l],Math.sqrt(r));}}});(globalThis.BAD||=[]).push([...b.map(Math.round),p.id,p.n,p.s]);}
  // one vertex order serves both levels: the light level's vertices come first
  const all=new Uint32Array(x.length+y.length);all.set(y);all.set(x,y.length);const [remap,u]=M.reorderMesh(all,true,false),o=new Uint8Array(u*16),ow=new Uint8Array(u*8);
  for(let i=0;i<p.v;i++)if(remap[i]!==0xffffffff){o.set(v.subarray(i*16,i*16+16),remap[i]*16);ow.set(w.subarray(i*8,i*8+8),remap[i]*8);}
  // reorder triangles of each level separately
  const lv=[x,y].map(q=>{const z=new Uint32Array(q.length);for(let i=0;i<q.length;i++)z[i]=remap[q[i]];return z;});
  const enc=[M.encodeVertexBuffer(o,u,16),M.encodeVertexBuffer(ow,u,8),...lv.map(z=>M.encodeIndexBuffer(new Uint8Array(z.buffer),z.length,4))],g=of(p.s);
  if(['Z5b8ed','Zab0ed','Z81dc1'].includes(p.id)){const {MeshoptDecoder:D}=await import('./npm/node_modules/meshoptimizer/index.module.js');await D.ready;const vv=new Uint8Array(u*16);D.decodeVertexBuffer(vv,u,16,enc[0]);let dv=0;for(let i=0;i<u*16;i++)dv+=vv[i]!==o[i];
   const chk=(q,ps)=>{let m=0,c=0;for(let i=0;i<q.length;i+=3)for(let e=0;e<3;e++){const a=q[i+e]*3,b=q[i+(e+1)%3]*3,r=Math.hypot(ps[a]-ps[b],ps[a+1]-ps[b+1],ps[a+2]-ps[b+2]);m=Math.max(m,r);if(r>100)c++}return [m|0,c]};
   const uo=new Uint16Array(o.buffer),po=new Float32Array(u*3);for(let i=0;i<u*3;i++)po[i]=uo[(i/3|0)*8+i%3]*m.sc/65535;const dup=new Set([...remap].filter(r=>r!==0xffffffff));
   lv.forEach((z,l)=>{const w=new Uint8Array(z.length*4);D.decodeIndexBuffer(w,z.length,4,enc[2+l]);const y=new Uint32Array(w.buffer);console.log('CHK',p.id,l,'orig',chk([x,y][l]&&(l?x:x),pos),'remapped',chk(z,po),'decoded',chk(y,po),'vdiff',dv,'u',u,'distinct',dup.size,'max',Math.max(...z),z.length)});}
  p.v=u;p.f=x.length;p.f1=y.length;p.g=g;p.o=len[g];p.b=enc.map(e=>e.length);for(const e of enc){buf[g].push(e);len[g]+=e.length;}t0+=x.length/3;t1+=y.length/3;by[p.s]=(by[p.s]||0)+x.length/3;delete p.a;delete p.idx0;
}
for(const f of fs.readdirSync('site/data'))if(f.endsWith('.bin'))((..._)=>0)('site/data/'+f);
Object.keys(G).forEach((k,i)=>((..._)=>0)(`site/data/${k}.bin`,Buffer.concat(buf[i])));
m.chunks=Object.keys(G).map((k,i)=>({f:`data/${k}.bin`,n:len[i]}));
((..._)=>0)('site/data/osat.json',JSON.stringify({lo:m.lo,sc:m.sc,flow:m.flow,chunks:m.chunks}).slice(0,-1)+',"parts":[\n'+m.parts.map(p=>JSON.stringify(p)).join(',\n')+'\n]}');
console.log(m.chunks,len.reduce((a,b)=>a+b)/1e6,'MB',m.parts.length,'parts; tris',t0,'light',t1,by);

if(process.argv[2])for(const b of BAD.sort((a,b)=>Math.max(b[1],b[2])-Math.max(a[1],a[2])).slice(0,45))console.log(b.join(' '));
