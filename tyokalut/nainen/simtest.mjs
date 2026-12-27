import {Body,M,DOF} from './site/liike.js';import fs from 'fs';
const J=f=>JSON.parse(fs.readFileSync(f)),b=new Body(J('site/data/luusto.json'),J('site/data/lihasmalli.json')),D=Math.PI/180;
const top=n=>b.unit.filter(u=>u.s=='R'&&u.a>.03).sort((x,y)=>y.force-x.force).slice(0,n).map(u=>`${u.b} ${(u.a*100).toFixed(0)}% ${u.force.toFixed(0)}N`).join(', ');
const rep=(t,ks)=>{const t0=performance.now();b.solve();console.log('\n'+t,(performance.now()-t0).toFixed(1)+'ms','feet',b.feet.join(''),'com',b.com.map(v=>v.toFixed(0)).join(),'cop off',b.out.toFixed(0));console.log('  Nm',ks.map(k=>k+' '+b.joint[k].toFixed(1)+' res '+b.res[k].toFixed(2)).join(' | '));console.log('  ',top(9));};
const pose=o=>{Object.assign(b.q,b.rest);for(const k in o)for(const s of (DOF[k]&&['sFE','sLB','sAR','hN','hY','hT'].includes(k))?['']:['R','L'])b.set(k+s,o[k]*(k=='fF'?1:D));};
pose({});rep('rest',['hFR','kFR','nFR','sFE']);
pose({eF:90});b.load=5;rep('elbow 90, 5 kg',['eFR','aER','wFR']);const f=M.pt(b.G[b.ix.handR],[-255,-146,752]);console.log('  hand at',f.map(v=>v.toFixed(0)).join());
b.load=0;pose({aE:90,aP:0});rep('abduct 90',['aER','aPR']);console.log('  hand',M.pt(b.G[b.ix.handR],[-255,-146,752]).map(v=>v.toFixed(0)).join());
pose({aE:90,aP:90});rep('flex 90',['aER','aPR']);console.log('  hand',M.pt(b.G[b.ix.handR],[-255,-146,752]).map(v=>v.toFixed(0)).join());

const by=()=>{for(const s of 'R')console.log('   sole',b.sole[s].map(p=>M.pt(b.G[b.ix['foot'+s]],p).map(v=>v.toFixed(0)).join()).join(' | '),'nF',(b.q.nFR/D).toFixed(0),'on',b.on.join(''))};
b.at='back';
for(const l of [0,60]){b.load=l;pose({hF:95,kF:105,nF:28,sFE:-20,aE:80,aP:90});rep('squat '+l,['hFR','kFR','nFR','sFE']);by();}
b.at='hand';pose({hF:75,kF:35,nF:8,sFE:-25,aE:40,aP:90});b.load=60;rep('deadlift 60',['hFR','kFR','nFR','sFE']);by();
b.load=0;pose({nF:-25,tF:25});rep('calf raise',['nFR']);by();
Object.assign(b.q,b.rest);b.set('hFR',80*D);b.set('kFR',90*D);rep('one leg',['hAL','nFL','hFR']);by();
