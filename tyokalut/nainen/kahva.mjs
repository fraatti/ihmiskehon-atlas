import {readFileSync as R} from 'fs';import {Body,M} from './site/liike.js';
const b=new Body(JSON.parse(R('site/data/luusto.json')),JSON.parse(R('site/data/lihasmalli.json')));
const O=JSON.parse(R('site/data/osat.json')),rg=JSON.parse(R('site/data/luusto.json')).groups;
console.log(rg.filter(g=>/^(d.|hand)/.test(g.n)&&g.n.endsWith('L')).map(g=>g.n+':'+g.j.map(j=>[j.d,j.a.map(v=>v.toFixed(2)),j.p.map(Math.round),j.c.slice(0,2).map(v=>(+v).toFixed(2))].join('/')).join('+')).join('\n'));
const sub=(a,b)=>a.map((v,i)=>v-b[i]),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],nz=a=>{const l=Math.hypot(...a);return a.map(v=>v/l)};
const J=n=>rg[b.ix[n]].j[0]?.p;
const m2=J('d2aL'),m5=J('d5aL'),wr=[246,-115,815],ax=nz(sub(m2,m5)),c=m2.map((v,i)=>(v+m5[i])/2);let f=sub(c,wr);f=nz(f.map((v,i)=>v-dot(f,ax)*ax[i]));const pn=cr(ax,f);
for(const F of[0,.6,.8,.95,1]){const q={...b.rest,fFL:F},G=b.fk(q),inv=M.inv(G[b.ix.handL]);const out=['d2','d3','d4','d5'].map(d=>['a','b','c'].map(k=>{const p=sub(M.pt(inv,M.pt(G[b.ix[d+k+'L']],J(d+k+'L'))),c);return [dot(p,f),dot(p,pn),dot(p,ax)].map(Math.round).join()}).join(' '));console.log(F,out.join(' | '))}
console.log('c',c,'ax',ax,'f',f,'pn',pn);
