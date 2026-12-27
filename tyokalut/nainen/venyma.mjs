import {readFileSync as R} from 'fs';import {Body,M} from './site/liike.js';const D=Math.PI/180;
const b=new Body(JSON.parse(R('site/data/luusto.json')),JSON.parse(R('site/data/lihasmalli.json')));const rig=JSON.parse(R('rig.json')),m=JSON.parse(R('raw.json'));
const buf=R('raw.v'),w=R('raw.w'),ix=new Uint32Array(R('raw.i').buffer.slice(0));const v=new Uint16Array(buf.buffer,buf.byteOffset,buf.length/2);
const pose=JSON.parse(process.argv[2]);const q={...b.rest};for(const k in pose)q[k]=pose[k]*D;const G=b.fk(q),G0=b.fk(b.rest);
const Mx=rig.groups.map((g,i)=>{const j=b.ix[g.n];return j===undefined?null:M.mul(G[j],M.inv(b.R0?b.R0[j]:G0[j]))});if(Mx.some(x=>!x))console.log('missing',rig.groups.filter((g,i)=>!Mx[i]).map(g=>g.n).join());
const x=(i)=>[0,1,2].map(k=>v[i*8+k]/65535*m.sc+m.lo[k]);const I=M.mul(G[0],M.inv(G[0]));
const sk=i=>{const p=x(i),o=[0,0,0];for(let k=0;k<4;k++){const c=w[i*8+4+k]/255;if(!c)continue;const t=M.pt(Mx[w[i*8+k]]||I,p);for(let a=0;a<3;a++)o[a]+=c*t[a]}return[p,o]};
let vo=0,fo=0;const out=[];const d=(a,c)=>Math.hypot(a[0]-c[0],a[1]-c[1],a[2]-c[2]);
for(const p of m.parts){let mx=0,sum=0,c=0;for(let f=fo;f<fo+p.f;f+=3){const A=sk(ix[f]+vo),B=sk(ix[f+1]+vo),l=d(A[0],B[0]);if(l<.5)continue;const r=d(A[1],B[1])-l;if(r>mx)mx=r;sum+=r>3;c++}
 // distance of the ends from the nearest bone contact is judged by displacement spread
 out.push([mx,sum/Math.max(c,1),p.en,p.s]);vo+=p.v;fo+=p.f}
out.filter(o=>o[3]!='bone').sort((a,c)=>c[0]-a[0]).slice(0,40).forEach(o=>console.log(o[0].toFixed(0),(o[1]*100).toFixed(0)+'%',o[2],o[3]));
