// asennot.mjs <site> <out>: bone matrices of every ~STEP-th frame of every clip (muscle + skin grip for loaded clips), relative to the pelvis
import fs from 'fs';import path from 'path';const [,,S,O,STEP=10]=process.argv,site=path.resolve(S);
fs.writeFileSync(site+'/package.json','{"type":"module"}');
const L=await import(site+'/liike.js'),{hold}=await import(site+'/ote.js'),{Body,M}=L,rd=f=>JSON.parse(fs.readFileSync(site+'/data/'+f)),D=Math.PI/180;
const body=new Body(rd('luusto.json'),rd('lihasmalli.json')),K=rd('liikkeet.json').klipit;
const out=[],names=[];
for(const c of K)for(const v of (c.kuorma?.kg[1]>0?['muscle','skin']:['muscle'])){const n=c.k.length,st=+STEP;const at=c.kuorma?.paikka;
 const N=Math.max(4,Math.ceil(c.f/st));for(let s=0;s<N;s++){const i=Math.min(c.f-1,Math.round(s*(c.f-1)/(N-1)));const q={...body.rest,ote:null};for(let k=0;k<n;k++)q[c.k[k]]=c.q[i*n+k]*D/10;
  if(c.kuorma?.kg[1]>0)hold(q,v,at==='back'||at==='hand'?'RL':at.slice(-1),at==='back');
  body.root=M.id();const G=body.fk(q);out.push(...G.flat());names.push([c.id,i,v]);}}
fs.writeFileSync(O+'.f32',new Uint8Array(new Float32Array(out).buffer));fs.writeFileSync(O+'.json',JSON.stringify(names));console.log(names.length,'poses');
