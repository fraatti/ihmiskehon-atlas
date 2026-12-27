// Adds the cartilage parts and the fitted menisci to a site folder: node lisaa.mjs <site>/
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';import {MeshoptEncoder as M,MeshoptDecoder as D,MeshoptSimplifier as Q} from '../npm/node_modules/meshoptimizer/index.module.js';await M.ready;await D.ready;await Q.ready;
const HERE=path.dirname(fileURLToPath(import.meta.url))+'/',R=process.argv[2],m=JSON.parse(fs.readFileSync(R+'data/osat.json')),J=JSON.parse(fs.readFileSync(HERE+'t/uudet.json')),TX=JSON.parse(fs.readFileSync(HERE+'tekstit.json')),B=new Uint8Array(fs.readFileSync(HERE+'t/uudet.bin'));
const KE=+(process.argv[3]||.05),BE=+(process.argv[4]||.09);
const data=m.chunks.map(c=>fs.readFileSync(R+c.f));let segs=m.parts.map(p=>{let a=p.o;return p.b.map(n=>{const s=data[p.g].subarray(a,a+n);a+=n;return s})});
// running it again replaces the parts it added
{const old=new Set(m.parts.map((p,i)=>p.id.startsWith('nivelrusto_')?i:-1).filter(i=>i>=0));if(old.size){if(Math.min(...old)+old.size!==m.parts.length)throw 'rustot eivät ole lopussa';segs=segs.slice(0,-old.size);m.parts=m.parts.slice(0,-old.size);for(const p of m.parts)p.c=p.c.filter(c=>c[0]<m.parts.length)}}
const W=i=>{const p=m.parts[i],w=new Uint8Array(p.v*8);D.decodeVertexBuffer(w,p.v,8,segs[i][1]);return w.slice(0,8)},bones=JSON.parse(fs.readFileSync(HERE+'t/luut.json')),ix=i=>{const k=m.parts.findIndex(p=>p.id===bones[i]);if(k<0)throw bones[i];return k}; // the bones are found by id, not by number
let at=0;const take=n=>{const r=B.slice(at,at+n);at+=n;return r},g=0,rows=[];let t0=0,t1=0,by=0;
for(const j of J){const x=new Float32Array(take(j.v*12).buffer),n=take(j.v*3),a=take(j.v),b=take(j.v),bo=new Uint16Array(take(j.v*2).buffer),f=new Uint32Array(take(j.f*4).buffer),men=j.rep!==null&&j.rep!==undefined,kasi=j.key.startsWith('kasi');
 const [fi]=Q.simplify(f,x,3,men?2100:90,men?.12:kasi?KE:BE,['ErrorAbsolute']),[li]=Q.simplify(fi,x,3,90,men?.4:kasi?.33:.5,['ErrorAbsolute']);
 const all=new Uint32Array(li.length+fi.length);all.set(li);all.set(fi,li.length);const [re,u]=M.reorderMesh(all,true,false),v=new Uint8Array(u*16),u16=new Uint16Array(v.buffer),w=new Uint8Array(u*8),wb={};
 for(let i=0;i<j.v;i++){const o=re[i];if(o>=u)continue;for(let q=0;q<3;q++){u16[o*8+q]=Math.round((x[i*3+q]-m.lo[q])/m.sc*65535);v[o*16+8+q]=n[i*3+q]}v[o*16+6]=a[i];v[o*16+7]=b[i];w.set(wb[bo[i]]||=W(ix(bo[i])),o*8)}
 const map=q=>{const z=new Uint32Array(q.length);for(let i=0;i<q.length;i++)z[i]=re[q[i]];return new Uint8Array(z.buffer)},E=[M.encodeVertexBuffer(v,u,16),M.encodeVertexBuffer(w,u,8),M.encodeIndexBuffer(map(fi),fi.length,4),M.encodeIndexBuffer(map(li),li.length,4)];
 if(men){const i=m.parts.findIndex(p=>p.id===j.key),p=m.parts[i];Object.assign(p,{v:u,f:fi.length,f1:li.length,b:E.map(q=>q.length)},TX['kierukka']);p.c=p.c.map(c=>{let k=0,d=1e9;for(let q=0;q<j.v;q++){const e=(x[q*3]-c[1])**2+(x[q*3+1]-c[2])**2+(x[q*3+2]-c[3])**2;if(e<d){d=e;k=q}}return[c[0],Math.round(x[k*3]),Math.round(x[k*3+1]),Math.round(x[k*3+2])]});segs[i]=E}
 else{const e=j.key.slice(-1),T=TX[j.key.slice(0,-1)],en=T.en.replace('*',e==='L'?'left':'right');rows.push([{id:'nivelrusto_'+T.id+'_'+e,n:T.n,l:T.l,s:'cart',d:T.d,e,v:u,f:fi.length,c:j.c.map(([i,...q])=>[ix(i),...q]),x:0,k:0,en,f1:li.length,g,o:0,b:E.map(q=>q.length),...(T.mo?{mo:T.mo}:{}),mi:T.mi,lah:T.lah},E])}
 t0+=fi.length/3;t1+=li.length/3;by+=E.reduce((q,z)=>q+z.length,0);console.log(j.key,f.length/3,'->',fi.length/3,li.length/3)}
for(const [p,e] of rows){m.parts.push(p);segs.push(e)}
const out=m.chunks.map(()=>[]),pos=m.chunks.map(()=>0);m.parts.forEach((p,i)=>{p.o=pos[p.g];for(const s of segs[i]){out[p.g].push(s);pos[p.g]+=s.length}});
m.chunks.forEach((c,q)=>{const b=Buffer.concat(out[q]);c.n=b.length;if(!b.equals(data[q])){fs.writeFileSync(R+c.f,b);console.log(c.f,data[q].length,'->',b.length)}});
const ps=m.parts;delete m.parts;fs.writeFileSync(R+'data/osat.json',JSON.stringify(m).slice(0,-1)+',"parts":[\n'+ps.map(x=>JSON.stringify(x)).join(',\n')+'\n]}');console.log('kolmioita',t0,'kevyt',t1,'tavuja',by,'osia',ps.length);
