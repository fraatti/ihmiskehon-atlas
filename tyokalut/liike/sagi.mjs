// Leg and trunk posture of the squat and the deadlift, brought to the measured joint moments. The shank leans further forward the deeper the position; knee and hip follow so that the hips stay at their height (squat) or the hands on the bar (deadlift), and the pressure point does not move.
// node sagi.mjs <dir> <clip> <degrees at the deepest point> <kg> [write]
import {open,D} from './mit.mjs';import fs from 'fs';const [,,dir,id,E,kg,wr]=process.argv;const X=await open(dir),{b,M}=X,c=X.get(id),dl=id==='maastaveto';
const pt=(G,g,p)=>M.pt(G[b.ix[g]],p??(b.g[b.ix[g]].j[0]?.p||[0,0,0])),R='RL',ks=['nF','kF','hF'].concat(dl?['aE']:[]);
const K=[];for(let f=0;f<c.f;f++)K.push((X.frame(c,f).q.kFR+X.frame(c,f).q.kFL)/2);const k0=Math.min(...K),k1=Math.max(...K);
const pose=(s,d)=>{const q={...s.q};ks.forEach((k,i)=>{for(const e of R)q[k+e]+=d[i]});b.root=s.root;const F0=b.fk(s.q)[b.ix.footR],F1=b.fk(q)[b.ix.footR];const root=M.mul(M.mul(F0,M.inv(F1)),s.root);return{q,root}}; // the foot stays where it was
const look=p=>{Object.assign(b.q,b.rest,p.q);b.q.ote=null;b.root=p.root;const G=b.fk(p.q);b.load=+kg;b.at=dl?'bar':'back';b.stand=true;b.on=['R','L'];b.solve();return{hip:pt(G,'thighR'),hand:M.pt(G[b.ix.handR],b.palm.R),com:b.com,G}};
const out=[],rep=[];let x=[0,0,0];
for(let f=0;f<c.f;f++){const s=X.frame(c,f),w=(K[f]-k0)/(k1-k0),e=E*D*w*w*(3-2*w),A=look(pose(s,ks.map(()=>0))),n=dl?3:2;x=x.slice(0,n);
 const err=x=>{const B=look(pose(s,[e,...x]));return dl?[B.hand[1]-A.hand[1],B.hand[2]-A.hand[2],B.com[1]-A.com[1]]:[B.hip[2]-A.hip[2],B.com[1]-A.com[1]]};
 for(let it=0;it<12;it++){const r=err(x);if(Math.max(...r.map(Math.abs))<.2)break;const h=1e-3,J=x.map((_,i)=>{const z=[...x];z[i]+=h;return err(z).map((v,k)=>(v-r[k])/h)});// solve J^T d = -r
  const m=r.map((v,k)=>[...J.map(j=>j[k]),-v]);for(let i=0;i<n;i++){let p=i;for(let k=i;k<n;k++)if(Math.abs(m[k][i])>Math.abs(m[p][i]))p=k;[m[i],m[p]]=[m[p],m[i]];for(let k=0;k<n;k++)if(k!==i){const t=m[k][i]/m[i][i];for(let j=i;j<=n;j++)m[k][j]-=t*m[i][j]}}x=x.map((v,i)=>v+Math.max(-.15,Math.min(.15,m[i][n]/m[i][i])))}
 const d=[e,...x],r=err(x);out.push(d);if(f%8===0)rep.push([f,'virhe',r.map(v=>v.toFixed(1)).join(),d.map((v,i)=>ks[i]+' '+(s.q[ks[i]+'L']/D).toFixed(0)+'→'+((s.q[ks[i]+'L']+v)/D).toFixed(0)).join(' ')].join(' '))}
if(!wr||wr==='v')console.log(rep.join('\n'));
const nk=c.k.length,q=[],r=[];for(let f=0;f<c.f;f++){const s=X.frame(c,f),p=pose(s,out[f]);ks.forEach((k,i)=>R.split('').forEach(e=>q.push(Math.round(out[f][i]/D*10))));const m=p.root,t=Math.acos(Math.max(-1,Math.min(1,(m[0]+m[5]+m[10]-1)/2))),z=t<1e-6?0:t/(2*Math.sin(t))*1000;r.push(Math.round((m[9]-m[6])*z),Math.round((m[2]-m[8])*z),Math.round((m[4]-m[1])*z),...[m[3],m[7],m[11]].map(v=>Math.round(v*10)/10))}
const o={id,f:c.f,k:ks.flatMap(k=>R.split('').map(e=>k+e)),q,r};
// what the moments become
const N=c.k.length;for(let f=0;f<c.f;f++)o.k.forEach((k,i)=>{c.q[f*N+c.k.indexOf(k)]+=o.q[f*o.k.length+i]});c.r=r;c.tk=null;let h=0,k=0,a=0,hi=0,kn=0,sf=0;for(let f=0;f<c.f;f++){X.solve(c,f,+kg);h=Math.max(h,-b.joint.hFL);k=Math.max(k,-b.joint.kFL);a=Math.max(a,-b.joint.nFL);hi=Math.max(hi,b.q.hFL/D);kn=Math.max(kn,b.q.kFL/D);sf=Math.max(sf,b.joint.sFE)}
console.log(id,'E',E,'kg',kg,'lonkka',(h/70).toFixed(2),'polvi',(k/70).toFixed(2),'nilkka',(a/70).toFixed(2),'Nm/kg; selkä',sf.toFixed(0),'Nm; hF max',hi.toFixed(0),'kF',kn.toFixed(0));
if(wr==='write')fs.writeFileSync('sagi_'+id+'.json',JSON.stringify(o));
