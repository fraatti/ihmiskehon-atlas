// node ydin_muutos.mjs <folder with ydin.js and toiminnot.js> : small changes of the drawing core that belong to the new teeth
import fs from 'fs';const f=process.argv[2].replace(/\/?$/,'/')+'ydin.js';let t=fs.readFileSync(f,'utf8');
const sw=(a,b,n)=>{if(t.includes(b)){console.log('valmiina:',n);return}const k=t.split(a).length-1;if(k!==1)throw Error(n+' '+k);t=t.replace(a,()=>b);console.log('muutettu:',n)};
sw('float cr=1470.4-(q.z-142.)*.303,lo=s*5.4,z=smoothstep(127.,133.,q.z)*(1.-smoothstep(1.,4.,q.y-cr));','float yb=q.z-142.,cr=1466.8-yb*.471+yb*yb*.00505,lo=s*5.4,z=smoothstep(127.,133.,q.z)*(1.-smoothstep(3.5,6.5,q.y-cr));','luun reunan linja');
sw('const light = px*Math.sqrt(9e3/p.f) < this.lodPx*2;','const light = px*Math.sqrt(9e3/p.f) < this.lodPx*(p.ham === undefined ? 2 : .5);','hampaan kerrokset tarkkoina lähellä');
sw('if (U.uCut.value > 1.5) return layered','if (U.uCut.value > 1.5 && this.ehja?.has(p.k)) return 1; if (U.uCut.value > 1.5) return layered','naapurihampaat pysyvät ehjinä');
fs.writeFileSync(f,t);const g=f.replace(/ydin\.js$/,'toiminnot.js');t=fs.readFileSync(g,'utf8');
sw("if (h.taso) {const a = W(h.alku)","if (h.taso) {core.ehja = h.vain && new Set(P.filter(p => p.ham !== undefined && P[p.ham].id !== h.vain).map(p => p.k)); /* only the broken tooth is cut */ const a = W(h.alku)",'vain lohjennut hammas leikataan');
fs.writeFileSync(g,t);
