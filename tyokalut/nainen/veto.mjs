import {readFileSync as R,writeFileSync as Wr} from 'fs';import {Body,M} from './site/liike.js';const D=Math.PI/180;
const b=new Body(JSON.parse(R('site/data/luusto.json')),JSON.parse(R('site/data/lihasmalli.json')));const J=JSON.parse(R('varmuus/maasta0.json'));const c=J,n=c.k.length;
const sub=(a,b)=>a.map((v,i)=>v-b[i]),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],nz=a=>{const l=Math.hypot(...a);return a.map(v=>v/l)};
const jp=d=>b.g[b.ix[d]].j[0].p;
const at=f=>{const q={...b.rest};c.k.forEach((k,i)=>q[k]=c.q[f*n+i]/10*D);return q};
const grip=G=>{const w=p=>M.pt(G[b.ix.handL],p),a=w(jp('d2aL')),e=w(jp('d5aL')),wr=w([246,-115,815]),C=a.map((v,i)=>(v+e[i])/2),ax=nz(sub(a,e)),f=nz(sub(C,wr)),pn=cr(f,ax);return{p:C.map((v,i)=>v-10*f[i]+21*pn[i]),ax,pn}};
// feet stay where they are when standing
const fk=(q,root)=>{b.root=root;return b.fk(q)};const q0=at(108),r=c.r.slice(108*6,109*6);const I=M.id();const foot=fk(q0,I)[b.ix.footL];
const G0=fk(q0,I),AN=[80,-60,40],mid=G=>{const l=M.pt(G[b.ix.footL],AN),r=M.pt(G[b.ix.footR],[-80,-60,40]);return l.map((v,i)=>(v+r[i])/2)},M0=mid(G0),pit=G=>['footL','footR'].reduce((s,n)=>s+Math.atan2(G[b.ix[n]][6],G[b.ix[n]][10])/2,0);
const place=q=>{const G=fk(q,I),w=pit(G)-pit(G0);let R;for(const s of[1,-1]){R=M.rot([1,0,0],s*w,[0,0,0]);if(Math.abs(pit(fk(q,R))-pit(G0))<.02)break}const m=mid(fk(q,R));R[3]+=0;R[7]+=M0[1]-m[1];R[11]+=M0[2]-m[2];return R};
const pts=G=>({knee:M.pt(G[b.ix.patL]??G[b.ix.shinL],[92,-140,445]),tub:M.pt(G[b.ix.shinL],[92,-122,385]),shin:M.pt(G[b.ix.shinL],[95,-85,200]),th:M.pt(G[b.ix.thighL],[95,-165,650]),th2:M.pt(G[b.ix.thighL],[95,-165,780]),foot:M.pt(G[b.ix.footL],[110,-120,20])});
const arms=['aE','aP','aR','pS','wF','wD'],lim=[[2,120],[40,130],[-80,57],[-88,80],[-15,25],[-10,20]];
const solveArm=(q,root,x0,Y)=>{const set=x=>{arms.forEach((k,i)=>{q[k+'L']=x[i]*D;q[k+'R']=x[i]*D});q.eFL=q.eFR=2*D;return grip(fk(q,root))};
 const cost=x=>{const g=set(x);return 6*Math.abs(g.p[1]-Y)+3*Math.abs(g.p[0]-235)+260*(1-Math.abs(g.ax[0]))+120*(1-g.pn[1])+Math.abs(x[4])*.4+Math.abs(x[5])*.4+x.reduce((s,v,i)=>s+(x0?Math.abs(v-x0[i])*.05:0),0)+g.p[2]*.05};
 let best;for(let t=0;t<(x0?2:24);t++){let x=x0&&t<2?[...x0]:lim.map(l=>l[0]+Math.random()*(l[1]-l[0])),C=cost(x),st=x0?6:25;for(let i=0;i<(x0?1500:2500);i++){const y=x.map((v,j)=>Math.min(lim[j][1],Math.max(lim[j][0],v+(Math.random()-.5)*st*(Math.random()<.5)))),d=cost(y);if(d<C){C=d;x=y}else st=Math.max(.05,st*.996)}if(!best||C<best[0])best=[C,x]}
 set(best[1]);return best};
// the front of the leg at a given height, so that the bar slides along it
const clear=(G,z)=>{const p=pts(G);let y=p.foot[1]+25;const L=[p.shin,p.tub,p.knee,p.th,p.th2];for(let i=0;i<4;i++){const[a,e]=[L[i],L[i+1]].sort((u,v)=>u[2]-v[2]);const t=Math.min(1,Math.max(0,(z-a[2])/Math.max(1,e[2]-a[2])));if(z>=a[2]-45&&z<=e[2]+45)y=Math.min(y,a[1]+(e[1]-a[1])*t-28)}return y};
const S=JSON.parse(process.argv[2]||'{"hF":14,"kF":10,"nF":9,"sFE":0}');const out=[];let x=null;
for(let f=0;f<c.f;f++){const q=at(f),s=Math.min(1,Math.max(0,q.hFL/D/107.1)),w=s*s;for(const k in S)for(const e of[k+'L',k+'R',k])if(e in q)q[e]+=S[k]*D*w;const root=place(q);let G=fk(q,root);let Y=x?clear(G,out[out.length-1].z):-150,res;for(let i=0;i<3;i++){res=solveArm(q,root,x,Y);const g=grip(fk(q,root));Y=clear(fk(q,root),g.p[2])}
 res=solveArm(q,root,res[1],Y);x=res[1];const g=grip(fk(q,root));out.push({z:g.p[2],y:g.p[1],q:{...q},root,x});if(f%12==0)console.log(f,'grip',g.p.map(Math.round).join(),'ax',g.ax[0].toFixed(2),'palm',g.pn[1].toFixed(2),'C',res[0].toFixed(0),x.map(Math.round).join(),'Y',Y|0)}
if(process.argv[3]){ // smooth over time and store
 const F=c.f,sm=(a)=>a.map((_,i)=>[-3,-2,-1,0,1,2,3].reduce((s,d)=>s+a[(i+d+F)%F]*[1,3,6,7,6,3,1][d+3],0)/27);for(const k in S)for(const e of[k])0;
 const col=c.k.map(k=>sm(out.map(o=>(o.q[k]??0)/D)));for(let f=0;f<F;f++){c.k.forEach((k,i)=>c.q[f*n+i]=Math.round(col[i][f]*10));const q=at(f),m=place(q),tr=Math.acos(Math.max(-1,Math.min(1,(m[0]+m[5]+m[10]-1)/2))),v=tr<1e-6?[0,0,0]:[m[9]-m[6],m[2]-m[8],m[4]-m[1]].map(z=>z/(2*Math.sin(tr))*tr*1000);c.r.splice(f*6,6,...v.map(z=>+z.toFixed(1)),+m[3].toFixed(1),+m[7].toFixed(1),+m[11].toFixed(1))}
 const Lk=JSON.parse(R('site/data/liikkeet.json'));Lk.klipit[Lk.klipit.findIndex(k=>k.id=='maastaveto')]=c;c.t='Tanko nousee lattialta lantion tasolle lähellä sääriä, kun polvet ja lonkat ojentuvat ja selkä pysyy suorana.';Wr('site/data/liikkeet.json',JSON.stringify(Lk));console.log('saved')}
