// last step: every bone also lists the split ligaments fastened to it ("Näytä liitokset"): node viittaukset2.mjs <site>/
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';const R=process.argv[2],ID=new Set(JSON.parse(fs.readFileSync(path.dirname(fileURLToPath(import.meta.url))+'/jako_osat.json')).map(k=>k.id)),m=JSON.parse(fs.readFileSync(R+'data/osat.json')),P=m.parts;let n=0;
P.forEach((p,i)=>{if(!ID.has(p.id))return;for(const[b,...q]of p.c){const B=P[b];if(B.s==='bone'&&!B.c.some(c=>c[0]===i)){B.c.push([i,...q]);n++}}});
delete m.parts;fs.writeFileSync(R+'data/osat.json',JSON.stringify(m).slice(0,-1)+',"parts":[\n'+P.map(x=>JSON.stringify(x)).join(',\n')+'\n]}');console.log('liitoksia lisätty',n);
