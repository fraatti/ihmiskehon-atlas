import {readFileSync as R} from 'fs';import {Body} from './site/liike.js';
const b=new Body(JSON.parse(R('site/data/luusto.json')),JSON.parse(R('site/data/lihasmalli.json')));Object.assign(b.q,b.rest);b.load=0;b.at='hand';b.stand=true;b.balance=true;b.plant();b.solve();
const f=o=>Object.entries(o).filter(([k,v])=>Math.abs(v)>.5).map(([k,v])=>k+' '+v.toFixed(1)).join(', ');
console.log('joint',f(b.joint));console.log('res',f(b.res));console.log(b.unit.filter(u=>u.a>.12).map(u=>`${u.b}${u.s} a${u.a.toFixed(2)} F${u.F|0}`).join('; '));
console.log('PAS',b.unit.filter(u=>u.pas>8).sort((x,y)=>y.pas-x.pas).slice(0,40).map(u=>`${u.b}${u.s} p${u.pas|0} F${u.F|0} r${u.ratio.toFixed(2)}`).join('; '));
