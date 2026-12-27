import {readFileSync as R} from 'fs';import {Body,M} from './site/liike.js';const D=Math.PI/180;
const b=new Body(JSON.parse(R('site/data/luusto.json')),JSON.parse(R('site/data/lihasmalli.json')));
const ks=['aE','aP','aR','eF','pS'].map(k=>k+'L'),lim=[[1,145],[-70,108],[-80,57],[0,140],[-90,90]];const ch=b.ix.chest,h=b.ix.handL;
const top=[];let best=1e9;
for(let i=0;i<4000;i++){let q={...b.rest},x=lim.map(l=>l[0]+Math.random()*(l[1]-l[0])),st=20,f=x=>{ks.forEach((k,j)=>q[k]=x[j]*D);const G=b.fk(q),p=M.pt(G[h],[255,-140,752]),t=M.pt(G[ch],[330,40,1392]);const e=M.pt(G[b.ix.handL],[246,-115,815]);/*fingers up*/return Math.hypot(p[0]-t[0],p[1]-t[1],p[2]-t[2])+ (e[2]>p[2]?(e[2]-p[2]):0)*.5};
 let c=f(x);if(c>600&&i>200)continue;for(let k=0;k<160;k++){const y=x.map((v,j)=>Math.min(lim[j][1],Math.max(lim[j][0],v+(Math.random()-.5)*st)));const d=f(y);if(d<c){c=d;x=y}else st=Math.max(1,st*.97)}
 top.push([c,x.map(v=>Math.round(v))]);if(i>400&&top.length>400)break}
top.sort((a,b)=>a[0]-b[0]);console.log(top.slice(0,14).map(t=>t[0].toFixed(0)+' '+t[1]).join('\n'));
const c=JSON.parse(R('site/data/liikkeet.json')).klipit.find(c=>c.id=='kyykky'),n=c.k.length;console.log(c.k.map((k,i)=>[k,c.q[i]/10]).filter(x=>/^[aepw]/.test(x[0])).join(' '));
const q={...b.rest};c.k.forEach((k,i)=>q[k]=c.q[i]/10*D);const G=b.fk(q);for(const s of 'RL')console.log(s,M.pt(M.inv(G[ch]),M.pt(G[b.ix['hand'+s]],[s=='L'?255:-255,-140,752])).map(Math.round))
