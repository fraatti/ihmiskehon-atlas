// shared measuring: node-side copy of what the page asks for. Reads the page's own frameAt/solveAsk rules.
import {readFileSync as R} from 'fs';import path from 'path';import {pathToFileURL as U} from 'url';
export const D=Math.PI/180;
export async function open(dir){dir=path.resolve(dir);const i=f=>import(U(path.join(dir,f)).href),J=f=>JSON.parse(R(path.join(dir,'data',f+'.json')));const L=await i('liike.js'),O=await i('ote.js'),T=await i('tekniikka.js');
 const b=new L.Body(J('luusto'),J('lihasmalli')),C=J('liikkeet'),V=J('virheet'),{M}=L;b.plant=()=>{};b.balance=false;
 const gs=R(path.join(dir,'toiminnot.js'),'utf8').match(/const GROUPS = (\[\[.*?\]\])\.map/)[1];const G=eval(gs).map(([n,re,deep])=>({n,re,deep}));
 const all=[];for(const c of C.klipit){c.fps0=C.fps;c.vesi=/uinti/.test(c.id);c.maassa=/^punnerrus|istumaan|jooga|karry/.test(c.id);c.noForce=c.vesi||c.maassa;all.push([c.id,c]);for(const v of V[c.id]||[])all.push([c.id+':'+v.id,T.faulty(c,{...v,pohja:Object.fromEntries(v.k.map(k=>[k,b.rest[k]/D*10]))})])}
 const X={...L,b,C,V,G,all,O,get:id=>all.find(a=>a[0]===id)[1]};
 X.frame=(c,x)=>{const n=c.k.length,N=c.f;if(c.loop)x=((x%N)+N)%N;x=Math.max(0,Math.min(N-1,x));const i=Math.floor(x),j=c.loop?(i+1)%N:Math.min(N-1,i+1),w=x-i,q={...b.rest};for(let k=0;k<n;k++)q[c.k[k]]=(c.q[i*n+k]*(1-w)+c.q[j*n+k]*w)*D/10;const r=[0,1,2,3,4,5].map(k=>c.r[i*6+k]*(1-w)+c.r[j*6+k]*w),th=Math.hypot(r[0],r[1],r[2])/1000,Q=th<1e-6?M.id():M.rot([r[0]/th/1000,r[1]/th/1000,r[2]/th/1000],th,[0,0,0]);Q[3]=r[3];Q[7]=r[4];Q[11]=r[5];return{q,root:Q}};
 X.at=c=>!c.kuorma||c.kuorma.paikka==='none'?'hand':c.kuorma.paikka;
 X.solve=(c,x,kg)=>{const at=X.at(c),load=kg??(c.kuorma&&c.kuorma.paikka!=='none'?c.kuorma.kg[0]:0),sp=c.vauhti||1,g=x=>{const s=X.frame(c,x);s.q.ote=null;if(load>0)O.hold(s.q,'muscle',at==='back'||at==='hand'?'RL':at.slice(-1),at==='back');return s};
  const h=3,s=g(x);let near={before:g(x-h),after:g(x+h),h:h/C.fps/sp,on:c.vesi||c.maassa?[]:undefined};b.load=load;b.at=c.id==='maastaveto'?'bar':at;if(b.tour&&near.on===undefined){const K=[load,sp].join();if(c.tk!==K){c.tk=K;c.tr=b.tour(i=>g(i),c.f,c.loop,sp,1/C.fps)}if(c.loop)x=((x%c.f)+c.f)%c.f;x=Math.max(0,Math.min(c.f-1,x));const i=Math.floor(x),j=c.loop?(i+1)%c.f:Math.min(c.f-1,i+1),w=x-i;near.on=c.tr.on[w<.5?i:j];if(c.tr.cop){const u=c.tr.cop[i],v=c.tr.cop[j];near.cop=Object.fromEntries(near.on.map(s=>[s,u[s]===undefined?v[s]:v[s]===undefined?u[s]:u[s]*(1-w)+v[s]*w]))}if(c.tr.fz)near.fz=near.on.length?c.tr.fz[i]*(1-w)+c.tr.fz[j]*w:0}
  Object.assign(b.q,b.rest,s.q);b.root=s.root;b.load=load;b.at=c.id==='maastaveto'?'bar':at;b.stand=!c.vesi;b.solve(near);return b};
 X.share=(re,s)=>{let F=0,a=0;for(const u of b.unit)if(re.test(u.b)&&(u.s===s||!u.s)){F+=u.F;a+=u.a*u.F}return F?a/F:0};
 return X}
