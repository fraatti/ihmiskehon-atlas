// data/nainen.{v,i,json} -> site/data/nainen.bin + nainen.json, the same packed format as the male body (see pack.mjs). The female body is not posed: every vertex follows group 0.
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';
const R=path.dirname(path.dirname(fileURLToPath(import.meta.url)))+'/',{MeshoptEncoder:M,MeshoptSimplifier:S}=await import(R+'npm/node_modules/meshoptimizer/index.module.js');await M.ready;await S.ready;S.useExperimentalFeatures=true;
const m=JSON.parse(fs.readFileSync(R+'data/nainen.json')),V=fs.readFileSync(R+'data/nainen.v'),I=fs.readFileSync(R+'data/nainen.i'),K=+(process.argv[2]||1);const Z=fs.existsSync(R+'data/nainen.alt')?fs.readFileSync(R+'data/nainen.alt'):null;let ao=0,vo=0,io=0,len=0,t0=0,t1=0;const buf=[[],[]],off=[0,0],by={};
for(const p of m.parts){
  const v=new Uint8Array(V.subarray(vo*16,(vo+p.v)*16));let x=new Uint32Array(new Uint8Array(I.subarray(io,io+p.f*4)).buffer);vo+=p.v;io+=p.f*4;
  const u16=new Uint16Array(v.buffer),pos=new Float32Array(p.v*3);for(let i=0;i<p.v*3;i++)pos[i]=u16[(i/3|0)*8+i%3]*m.sc/65535;const s8=new Int8Array(v.buffer),nr=new Float32Array(p.v*3);for(let i=0;i<p.v*3;i++)nr[i]=s8[(i/3|0)*16+8+i%3]/127;
  let lock=null,at=nr,wt=[.25,.25,.25]; // the skin: the way from one shape to the other is an attribute too, so that both shapes keep within the allowed error
  if(p.s==='skin'&&p.alt){const a=new Uint16Array(new Uint8Array(Z.subarray(ao*16,(ao+p.v)*16)).buffer);at=new Float32Array(p.v*6);wt=[1,1,1,.3,.3,.3];const head=i=>pos[i*3+2]+m.lo[2]>1440;
    // face and neck: the surface may not turn between two points, and every point where it bends (lips, eyelids, nostrils, neck fold) is kept
    lock=new Uint8Array(p.v);const bend=(a,b)=>nr[a*3]*nr[b*3]+nr[a*3+1]*nr[b*3+1]+nr[a*3+2]*nr[b*3+2]<.9903;for(let i=0;i<x.length;i+=3)for(const [a,b] of [[x[i],x[i+1]],[x[i+1],x[i+2]],[x[i+2],x[i]]])if(head(a)&&bend(a,b))lock[a]=lock[b]=1;
    for(let i=0;i<p.v;i++)for(let k=0;k<3;k++){at[i*6+k]=head(i)?nr[i*3+k]:0;at[i*6+3+k]=(a[i*8+k]-u16[i*8+k])*m.sc/65535;}}
  let A=0,Q=0;for(let i=0;i<x.length;i+=3){const [a,b,c]=[x[i]*3,x[i+1]*3,x[i+2]*3],u=[0,1,2].map(k=>pos[b+k]-pos[a+k]),w=[0,1,2].map(k=>pos[c+k]-pos[a+k]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];A+=Math.hypot(...n)/2;Q+=(n[0]*pos[a]+n[1]*pos[a+1]+n[2]*pos[a+2])/6;}
  const r=Math.max(.3,2*Math.abs(Q)/A),simp=(x,n,e)=>S.simplifyWithAttributes(x,pos,3,at,at.length/p.v,wt,lock,Math.min(n,x.length),e,['ErrorAbsolute'])[0]; // r: thickness of thin tubes, kept well above the error
  x=simp(x,Math.max(90,Math.round(p.f*K*.1/3)*3),Math.min(p.s==='skin'?.15:.10,.08*r)*K);
  if(wt.length>3){wt=wt.map((w,i)=>i<3?.02:.05);lock=null;} // the light level is for the moving picture only
  let y=simp(x,Math.max(90,Math.round(x.length*.26/3)*3),Math.min(1.2,.3*r));if(y.length>x.length*.8)y=x;
  const all=new Uint32Array(x.length+y.length);all.set(y);all.set(x,y.length);const [remap,u]=M.reorderMesh(all,true,false),o=new Uint8Array(u*16),ow=new Uint8Array(u*8);for(let i=0;i<u;i++)ow[i*8+4]=255;
  for(let i=0;i<p.v;i++)if(remap[i]<u)o.set(v.subarray(i*16,i*16+16),remap[i]*16);
  const lv=[x,y].map(q=>{const z=new Uint32Array(q.length);for(let i=0;i<q.length;i++)z[i]=remap[q[i]];return z;}),enc=[M.encodeVertexBuffer(o,u,16),M.encodeVertexBuffer(ow,u,8),...lv.map(z=>M.encodeIndexBuffer(new Uint8Array(z.buffer),z.length,4))];
  if(p.alt){const a=Z.subarray(ao*16,(ao+p.v)*16),o2=new Uint8Array(u*16);ao+=p.v;for(let i=0;i<p.v;i++)if(remap[i]<u)o2.set(a.subarray(i*16,i*16+16),remap[i]*16);enc.push(M.encodeVertexBuffer(o2,u,16));} // the same points in the shape as scanned
  p.v=u;p.f=x.length;p.f1=y.length;p.g=/^(bone|tooth|skin)$/.test(p.s)?0:1;p.o=off[p.g];p.b=enc.map(e=>e.length);for(const e of enc){buf[p.g].push(e);off[p.g]+=e.length;len+=e.length;}t0+=x.length/3;t1+=y.length/3;const b=by[p.s]||=[0,0,0];b[0]++;b[1]+=x.length/3;b[2]+=p.b.reduce((a,b)=>a+b);
}
const F=['nainen.bin','nainen2.bin'];buf.forEach((b,i)=>fs.writeFileSync(R+'uusi/data/'+F[i],Buffer.concat(b))); // first the bones and the skin, so that there is a body to look at while the rest arrives
const src=[...new Set(m.parts.map(p=>p.src))];for(const p of m.parts)p.src=src.indexOf(p.src);
fs.writeFileSync(R+'uusi/data/nainen.json',JSON.stringify({lo:m.lo,sc:m.sc,flow:{},src,puuttuu:m.puuttuu,paa:m.paa,...(fs.existsSync(R+'data/nainen_meta.json')?JSON.parse(fs.readFileSync(R+'data/nainen_meta.json')):{}),chunks:F.map((f,i)=>({f:'data/'+f,n:off[i]}))}).slice(0,-1)+',"parts":[\n'+m.parts.map(p=>JSON.stringify(p)).join(',\n')+'\n]}');
console.log((len/1e6).toFixed(2),'Mt',m.parts.length,'osaa; kolmiot',t0,'kevyt',t1,by);
