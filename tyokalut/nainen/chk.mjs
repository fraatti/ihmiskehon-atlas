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
  if(['artery','vein','nervep','lig'].includes(p.s)){const L=(q,nm)=>{let c=0,mx=0;for(let i=0;i<q.length;i+=3){let e=0;for(let k=0;k<3;k++){const a=q[i+k]*3,b=q[i+(k+1)%3]*3;e=Math.max(e,Math.hypot(pos[a]-pos[b],pos[a+1]-pos[b+1],pos[a+2]-pos[b+2]));}if(e>45)c++;mx=Math.max(mx,e);}return c?nm+' '+c+'/'+q.length/3+' max '+(mx|0):'';};const r=[L(x,'fine'),L(y,'light')].filter(Boolean);if(r.length)console.log(p.n,p.e,p.s,r.join(' | '));}
}