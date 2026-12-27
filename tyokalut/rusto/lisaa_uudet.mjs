// Adds the finger pulleys and other hand structures and the ligaments of the spine as new parts, last in the list: node lisaa_uudet.mjs <site>/   (can be run again)
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';import {MeshoptEncoder as M,MeshoptDecoder as D,MeshoptSimplifier as Q} from '../npm/node_modules/meshoptimizer/index.module.js';await M.ready;await D.ready;await Q.ready;
const HERE=path.dirname(fileURLToPath(import.meta.url))+'/',R=process.argv[2],m=JSON.parse(fs.readFileSync(R+'data/osat.json')),P=m.parts;let J=JSON.parse(fs.readFileSync(HERE+'t/uudet.json'));
J=J.filter(z=>!P.some(p=>p.id===z.id));if(!J.length){console.log('uudet osat jo lisätty');process.exit()}
const NM=JSON.parse(fs.readFileSync(HERE+'t/osalista.json')); // contacts are saved with the number of the part; the id is what counts
const data=m.chunks.map(c=>fs.readFileSync(R+c.f)),segs=P.map(p=>{let a=p.o;return p.b.map(n=>{const s=data[p.g].subarray(a,a+n);a+=n;return s})}),num=new Map(P.map((p,i)=>[p.id,i]));let T0=0,T1=0;
for(const z of J){const n=z.V.length/3,v=new Uint8Array(n*16),u=new Uint16Array(v.buffer),i8=new Int8Array(v.buffer),w=Uint8Array.from(z.W);
 for(let i=0;i<n;i++){for(let q=0;q<3;q++){u[i*8+q]=Math.round((z.V[i*3+q]-m.lo[q])/m.sc*65535);i8[i*16+8+q]=z.N[i*3+q]}v[i*16+6]=z.A[0][i];v[i*16+7]=z.A[1][i]}
 const X=Float32Array.from(z.V),long=z.id.startsWith('selka_'),e0=z.id.startsWith('holkki')?.035:/^(selka_|kelta|okaha)/.test(z.id)?.1:.06;
 // long thin sheets keep enough rows to bend with the spine
 const f=Q.simplify(Uint32Array.from(z.F),X,3,90,e0,['ErrorAbsolute'])[0],l=Q.simplify(f,X,3,60,long?.25:.2,['ErrorAbsolute'])[0],all=new Uint32Array(l.length+f.length);all.set(l);all.set(f,l.length);
 const[re,nv]=M.reorderMesh(all,true,false),a=new Uint8Array(nv*16),b=new Uint8Array(nv*8);for(let i=0;i<re.length;i++)if(re[i]<nv){a.set(v.subarray(i*16,i*16+16),re[i]*16);b.set(w.subarray(i*8,i*8+8),re[i]*8)}
 const map=q=>new Uint8Array(Uint32Array.from(q,i=>re[i]).buffer),s=[M.encodeVertexBuffer(a,nv,16),M.encodeVertexBuffer(b,nv,8),M.encodeIndexBuffer(map(f),f.length,4),M.encodeIndexBuffer(map(l),l.length,4)];T0+=f.length/3;T1+=l.length/3;
 const c=z.c.map(([i,...q])=>{const k=num.get(NM[i]);if(k===undefined)throw 'puuttuu '+NM[i];return[k,...q]}),r={id:z.id,n:z.n,l:z.l,s:z.s,d:z.d,e:z.e,v:nv,f:f.length,c,x:0,k:0,en:'',f1:l.length,g:0,o:0,b:s.map(q=>q.length)};for(const k of['mo','mi','lah'])if(z[k])r[k]=z[k];const me=P.length;P.push(r);segs.push(s);
 for(const[k,...q]of c)if(P[k].s==='bone'&&!P[k].c.some(o=>o[0]===me))P[k].c.push([me,...q])}
for(const p of P)if(/^peukalo_rysty_levy_/.test(p.id)&&p.mi)p.mi=p.mi.replace(' Levyssä olevat jänneluut puuttuvat mallista.',' Levyssä olevat jänneluut ovat omina osinaan.');
const out=m.chunks.map(()=>[]),pos=m.chunks.map(()=>0);P.forEach((p,i)=>{p.o=pos[p.g];for(const s of segs[i]){out[p.g].push(s);pos[p.g]+=s.length}});m.chunks.forEach((c,q)=>{const b=Buffer.concat(out[q]);c.n=b.length;if(!b.equals(data[q])){fs.writeFileSync(R+c.f,b);console.log(c.f,data[q].length,'->',b.length)}});
delete m.parts;fs.writeFileSync(R+'data/osat.json',JSON.stringify(m).slice(0,-1)+',"parts":[\n'+P.map(x=>JSON.stringify(x)).join(',\n')+'\n]}');console.log('osia',P.length,'uusia',J.length,'kolmioita',T0,'kevyt',T1);
