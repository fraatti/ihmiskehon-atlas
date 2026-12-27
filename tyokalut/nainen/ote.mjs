import {readFileSync as R} from 'fs';import {Body,M} from './site/liike.js';const D=Math.PI/180;
const b=new Body(JSON.parse(R('site/data/luusto.json')),JSON.parse(R('site/data/lihasmalli.json')));
const ks=['aE','aP','aR','eF','pS','wF','wD'].map(k=>k+'L'),lim=[[1,145],[-85,108],[-80,57],[0,132],[-88,80],[-45,45],[-10,25]];const I=n=>b.ix[n];
const sc=b.rest;const q={...sc};
const ev=x=>{ks.forEach((k,j)=>q[k]=x[j]*D);const G=b.fk(q),inv=M.inv(G[I('chest')]),w=(n,p)=>M.pt(inv,M.pt(G[I(n)],p));
 return {g:w('handL',[255,-150,752]),e:w('ulnaL',[211,-67,1052]),wr:w('handL',[246,-115,815]),i:w('handL',[284,-132,731]),l:w('handL',[230,-135,744])}};
const cost=x=>{const o=ev(x),n=(a,t)=>Math.hypot(...a.map((v,i)=>v-t[i]));const ax=o.l.map((v,i)=>(v-o.i[i]));const L=Math.hypot(...ax);const kn=o.i.map((v,i)=>(v+o.l[i])/2-o.wr[i]),K=Math.hypot(...kn);
 return n(o.g,T.g)*3+n(o.e,T.e)*.5+60*(1-ax[0]/L)+40*(1-(kn[2]*.8+kn[1]*.0)/K)+Math.abs(x[5])*.1+Math.abs(x[2])*.1+Math.max(0,o.e[1]-90)*0};
const GX=+process.argv[2];const T={g:[GX,38,1385],e:[330,70,1130]};
const all=[];for(let i=0;i<60;i++){let x=lim.map(l=>l[0]+Math.random()*(l[1]-l[0])),c=cost(x),st=25;for(let k=0;k<2500;k++){const y=x.map((v,j)=>Math.min(lim[j][1],Math.max(lim[j][0],v+(Math.random()-.5)*st*(Math.random()<.5))));const d=cost(y);if(d<c){c=d;x=y}else st=Math.max(.4,st*.997)}all.push([c,x])}
all.sort((a,b)=>a[0]-b[0]);for(const[c,x]of all.slice(0,6)){const o=ev(x);console.log(c.toFixed(0),x.map(Math.round).join(),Object.entries(o).map(([k,v])=>k+':'+v.map(Math.round)).join(' '))}
