import {readFileSync as R,writeFileSync as W} from 'fs';import {Body,M} from './site/liike.js';const D=Math.PI/180;
const b=new Body(JSON.parse(R('site/data/luusto.json')),JSON.parse(R('site/data/lihasmalli.json')));const rig=JSON.parse(R('rig.json'));
const q={...b.rest};const c=JSON.parse(R('site/data/liikkeet.json')).klipit.find(c=>c.id=='kyykky'),n=c.k.length;const f=Math.round(c.q.length/n*.45);c.k.forEach((k,i)=>q[k]=c.q[f*n+i]/10*D);
for(const s of 'RL')['aE','aP','aR','eF','pS'].forEach((k,i)=>q[k+s]=[87,62,-76,137,-40][i]*D);
const G=b.fk(q),G0=b.fk(b.rest);const g=rig.groups.map(g=>{const j=b.ix[g.n];return Array.from(M.mul(G[j],M.inv(G0[j])))});W('g.json',JSON.stringify(g));console.log(g[0].length,rig.groups.length,JSON.stringify(b.g?.map(x=>x.n))===JSON.stringify(rig.groups.map(x=>x.n)));
