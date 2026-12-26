// builds the deadlift from published angles: node vetogen.mjs  -> writes clip into m1/data/liikkeet.json
import {load} from './evl.mjs';import{skin}from'./pinta.mjs';import{readFileSync,writeFileSync}from'fs';
const X=await load('m1'),b=X.body,M=X.M,ix=b.ix,D=Math.PI/180,V=skin(),W=process.argv[2]==='w';
const leg={shin:[],thigh:[],foot:[]};for(const v of V){if(v[0]<15||v[0]>200)continue;if(v[2]<75)leg.foot.push(v);else if(v[2]<425)leg.shin.push(v);else if(v[2]<800&&v[0]<175)leg.thigh.push(v);}
const FS=[];for(const k in leg)leg[k].filter((v,i)=>v[1]<-60&&(i%3===0)).forEach(v=>FS.push([ix[k+'L'],v]));
export const front=(G,y,z)=>{let f=1e9;for(const[i,v]of FS){const p=M.pt(G[i],v),d=p[2]-z;if(Math.abs(d)<40&&p[1]<y+200){const e=p[1]+d*d/28;/* round bar */if(e<f)f=e}}return f-(y+14)};
const J=(G,k)=>M.pt(G[ix[k]],b.g[ix[k]].j[0].p),L=(a,c)=>Math.atan2(-(c[1]-a[1]),c[2]-a[2])/D;
export function clear(G,y,z){let m=1e9,w='';for(const k in leg)for(const v of leg[k]){const p=M.pt(G[ix[k+'L']],v),d=Math.hypot(p[1]-y,p[2]-z)*(p[1]<y&&Math.abs(p[2]-z)<60?-1:1);if(d<m){m=d;w=k}}return[m-14,w]}
const keys=['px','py','pz','hF','kF','nF','hA','hR','sFE','hN','aE','aP','aR','wF','wD','pS'];
const pose=u=>{const q={...b.rest},root=M.rot([1,0,0],u.px,[0,0,0]);root[7]=u.py*1000;root[11]=u.pz*1000;for(const k of['hF','kF','nF','hA','hR','aE','aP','aR','wF','wD','pS'])for(const s of'RL')q[k+s]=u[k];for(const s of'RL'){q['eF'+s]=2*D;q['fF'+s]=.9;q['tF'+s]=0}q.sFE=u.sFE;q.hN=u.hN;b.root=root;return[q,root,b.fk(q)]};
// targets by bar height: knee flexion, shoulder ahead of the bar (mm), lumbar flexion, bar y
export const TG={knee:0,ahead:0,sp:0,yb:0,z:0};
const res=(u,T,p)=>{const[q,root,G]=pose(u),r=[],h=M.pt(G[ix.footL],b.sole.L[0]),t=M.pt(G[ix.footL],b.sole.L[1]),t2=M.pt(G[ix.footL],b.sole.L[2]),an=J(G,'footL'),kn=J(G,'shinL'),hp=J(G,'thighL'),sh=J(G,'humL'),pa=M.pt(G[ix.handL],b.palm.L);
 r.push(h[2]/1,(t[2])/1,(t2[2]-t[2])/2,(an[1]+62)/1,(an[0]-T.st)/3);
 r.push((pa[2]-T.z)/1,(pa[1]-T.yb)/(T.yw||1),(pa[0]-T.hx)/3);
 const a=M.pt(G[ix.handL],b.g[ix.d2aL].j[0].p),e=M.pt(G[ix.handL],b.g[ix.d5aL].j[0].p),n=Math.hypot(a[0]-e[0],a[1]-e[1],a[2]-e[2]);r.push((a[1]-e[1])/n*30,(a[2]-e[2])/n*30);
 // knuckles point down
 const wr=J(G,'handL'),f=[pa[1]-wr[1],pa[2]-wr[2]];
 const cl=front(G,pa[1],pa[2]);r.push(Math.max(0,T.min-cl)/.7,T.slide?(cl-T.min)/2*T.slide:0);r.push((u.kF/D-T.knee)/1,T.shank!==undefined?(-Math.atan2(kn[1]-an[1],kn[2]-an[2])/D-T.shank)/1:((pa[1]-sh[1])-T.ahead)/(T.aw||3),(u.sFE/D+T.sp)/1);
 r.push(((kn[0]-an[0])-T.ko)/5,u.hR/D/20,(u.wF/D-3)/15,(u.wD/D-8)/15,(u.pS/D-70)/25,(u.hN/D-T.hn)/2,(u.aR/D-0)/60);
 if(p)for(const k of keys)r.push((u[k]-p[k])*(k==='py'||k==='pz'?0:2));return r};
export function fit(T,u,p){u={...u};let l=1e-3,R=res(u,T,p),c=R.reduce((s,x)=>s+x*x,0);for(let it=0;it<60;it++){const Jm=keys.map(k=>{const v={...u};v[k]+=1e-5;return res(v,T,p).map((x,i)=>(x-R[i])/1e-5)}),n=keys.length,A=Jm.map(a=>Jm.map(c=>a.reduce((s,x,i)=>s+x*c[i],0))),g=Jm.map(a=>a.reduce((s,x,i)=>s+x*R[i],0));
 let ok=false;for(let t=0;t<8;t++){const B=A.map((r,i)=>r.map((x,j)=>i===j?x*(1+l)+1e-9:x).concat(-g[i]));for(let i=0;i<n;i++){let m=i;for(let j=i;j<n;j++)if(Math.abs(B[j][i])>Math.abs(B[m][i]))m=j;[B[i],B[m]]=[B[m],B[i]];for(let j=0;j<n;j++)if(j!==i){const f=B[j][i]/B[i][i];for(let k=i;k<=n;k++)B[j][k]-=f*B[i][k]}}
 const v={...u};keys.forEach((k,i)=>v[k]+=B[i][n]/B[i][i]);const R2=res(v,T,p),c2=R2.reduce((s,x)=>s+x*x,0);if(c2<c){const d=c-c2;u=v;R=R2;c=c2;l=Math.max(1e-9,l/5);ok=d>1e-7;break}l*=6}if(!ok)break}return[u,c]}
export function info(u,T){const[q,root,G]=pose(u),an=J(G,'footL'),kn=J(G,'shinL'),hp=J(G,'thighL'),sh=J(G,'humL'),pa=M.pt(G[ix.handL],b.palm.L);b.root=root;let m=0,cy=0;b.load=T.kg||0;b.at='bar';for(const[i,p,w]of b.points()){cy+=M.pt(G[i],p)[1]*w;m+=w}b.load=0;const shank=L(an,kn),thigh=-L(kn,hp),tr=L(hp,sh),[cl,w]=clear(G,pa[1],pa[2]);return{knee:shank+thigh,hip:thigh+tr,front:front(G,pa[1],pa[2]),shank,thighH:90-thigh,trunkH:90-tr,ahead:pa[1]-sh[1],y:pa[1],z:pa[2],clear:cl,w,com:cy/m,hipz:hp[2],shz:sh[2],an:an[0],kx:kn[0]}}
export{keys,pose,X,W,D,b,ix,M};
if(process.argv[1].endsWith('vetogen.mjs')){
 let u={px:50*D,py:.2,pz:.0,hF:100*D,kF:59*D,nF:14*D,hA:-6*D,hR:0,sFE:-8*D,hN:-15*D,aE:55*D,aP:80*D,aR:20*D,wF:3*D,wD:8*D,pS:70*D};

 const st=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)},tab=(P,z)=>{let i=0;while(i<P.length-2&&z>P[i+1][0])i++;const m=P.map((p,j)=>{const a=P[Math.max(0,j-1)],c=P[Math.min(P.length-1,j+1)];return(c[1]-a[1])/(c[0]-a[0])}),[z0,a]=P[i],[z1,c]=P[i+1],h=z1-z0,t=(z-z0)/h;return a*(1+2*t)*(1-t)**2+h*m[i]*t*(1-t)**2+c*t*t*(3-2*t)+h*m[i+1]*t*t*(t-1)};
 const Z0=225,Z1=766,N=60,T=z=>{const k=st(430,600,z);return{z,yb:-146+10*st(460,580,z)-34*st(620,766,z),yw:1+2*k,knee:tab([[225,70],[335,56],[445,48],[520,45],[600,40],[690,31],[730,17],[766,2]],z),ahead:tab([[225,62],[445,50],[520,65],[600,65],[680,20],[766,-100]],z),aw:3+3*k,sp:tab([[225,8],[445,6],[600,2],[752,0]],z),hn:tab([[225,-20],[445,-14],[752,-2]],z),min:3,slide:0,st:115,hx:250,ko:0,kg:+(process.argv[3]||100)}};
 const S=[];let p=null;[u]=fit(T(Z0),u);for(let i=0;i<=N;i++){const t=T(Z0+(Z1-Z0)*i/N);const[v,c]=fit(t,u,p);S.push(v);u=v;p=v;if(i%5===0||i===N){const o=info(v,t);console.log('c',c.toFixed(1),Object.entries(o).map(([k,x])=>k+' '+(x.toFixed?x.toFixed(0):x)).join(' '),'| hF',(v.hF/D).toFixed(0),'aE',(v.aE/D).toFixed(0),(v.aP/D).toFixed(0),(v.aR/D).toFixed(0),'w',(v.wF/D).toFixed(0),(v.wD/D).toFixed(0),(v.pS/D).toFixed(0),'hA',(v.hA/D).toFixed(0))}}
 if(W){const c=X.clips.klipit.find(c=>c.id==='maastaveto'),q=[],r=[],F=120;c.f=F;
  const zt=f=>{const e=x=>x*x*x*(10-15*x+6*x*x);return f<6?0:f<54?e((f-6)/48):f<64?1:f<112?1-e((f-64)/48):0};
  for(let f=0;f<F;f++){const s=zt(f)*N,i=Math.min(N-1,Math.floor(s)),w=s-i,v={};for(const k of keys)v[k]=S[i][k]*(1-w)+S[i+1][k]*w;const[Q]=pose(v);c.k.forEach(k=>q.push(k.startsWith('fF')?516:Math.round(Q[k]/D*10)));r.push(Math.round(v.px*1e4)/10,0,0,0,Math.round(v.py*1e4)/10,Math.round(v.pz*1e4)/10)}
  c.q=q;c.r=r;const J=JSON.parse(readFileSync('m0/data/liikkeet.json')),o=J.klipit.find(c=>c.id==='maastaveto');Object.assign(o,{f:F,q,r});writeFileSync('m1/data/liikkeet.json',JSON.stringify(J));console.log('kirjoitettu')}
}
