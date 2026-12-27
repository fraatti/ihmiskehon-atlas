// last step: every bone also lists the ligaments and cartilages fastened to it ("Näytä liitokset"): node viittaukset.mjs <site>/
import fs from 'fs';const R=process.argv[2],m=JSON.parse(fs.readFileSync(R+'data/osat.json')),P=m.parts;let n=0;
P.forEach((p,i)=>{if(!/^(nivelrusto|ranne|sormi\d|peukalo)_|^(Z230d6|Zd0db5|Z601a6|Z93cc5)$/.test(p.id))return;for(const[b,...q]of p.c){const B=P[b];if(B.s==='bone'&&!B.c.some(c=>c[0]===i)){B.c.push([i,...q]);n++}}});
delete m.parts;fs.writeFileSync(R+'data/osat.json',JSON.stringify(m).slice(0,-1)+',"parts":[\n'+P.map(x=>JSON.stringify(x)).join(',\n')+'\n]}');console.log('liitoksia lisätty',n);
