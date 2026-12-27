import {readFileSync as R} from 'fs';import {Body,M,DOF,MID} from './site/liike.js';
const body=new Body(JSON.parse(R('site/data/luusto.json')),JSON.parse(R('site/data/lihasmalli.json')));const s=R('site/toiminnot.js','utf8');
const src=s.slice(s.indexOf('  function pull(to)'),s.indexOf('\n\n',s.indexOf('  function pull(to)')));const cl=s.match(/const solve3 = [\s\S]*?;\n|function solve3[\s\S]*?\n/);
console.log(src.slice(0,120));console.log('solve3',cl?.[0].slice(0,200));Object.assign(body.q,body.rest);
const f=new Function('body','M','DOF','MID','drag','manual','clamp','solve3',src+';return pull');
