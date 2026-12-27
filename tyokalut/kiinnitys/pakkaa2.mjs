// attachment areas -> data/kiinnitykset.muoto.json (light meshes, 16-bit, gzip + base64 like the other shapes)
import fs from 'fs';import zlib from 'zlib';import {MeshoptSimplifier as M,MeshoptEncoder as E} from '../../npm/node_modules/meshoptimizer/index.module.js';await M.ready;await E.ready;
const T='/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/',h=JSON.parse(fs.readFileSync(T+'pa.json')),vb=fs.readFileSync(T+'pa.v'),fb=fs.readFileSync(T+'pa.f'),V=new Float32Array(vb.buffer,vb.byteOffset,vb.length/4),F=new Uint32Array(fb.buffer,fb.byteOffset,fb.length/4);
const ERR=+process.argv[2]||.25,LO=[-400,-300,-50],Q=.03; let a=0,b=0,tri=0,ver=0; const L=[],P=[[],[],[]],I=[];
for(const o of h){const v=V.slice(a*3,(a+o.nv)*3),f=F.slice(b*3,(b+o.nf)*3);a+=o.nv;b+=o.nf;
 const [s]=o.old?[f]:M.simplify(f,v,3,12,ERR,['ErrorAbsolute']);const g=s.length>=12?s:f;const ix=Uint32Array.from(g);const [re,n]=E.reorderMesh(ix,true,true);const p=new Uint16Array(n*3);
 for(let i=0;i<o.nv;i++)if(re[i]<n)for(let k=0;k<3;k++)p[re[i]*3+k]=Math.round((v[i*3+k]-LO[k])/Q);
 for(let k=0;k<3;k++){let q=0;for(let i=0;i<n;i++){const d=p[i*3+k]-q&65535;q=p[i*3+k];P[k].push(d);}}
 let hi=0;for(const i of ix){I.push(hi-i);if(i===hi)hi++;}
 L.push(o.s?[o.k,o.r,o.m,n,ix.length/3,o.s]:[o.k,o.r,o.m,n,ix.length/3]);tri+=ix.length/3;ver+=n;}
// byte planes: low bytes, high bytes; indices as distance from the highest seen
const zz=x=>{x=x<<16>>16;return(x<<1^x>>31)&65535;},pl=A=>{const o=Buffer.alloc(A.length*2);A.forEach((x,i)=>{o[i]=x&255;o[A.length+i]=x>>8;});return o;};
const head=Buffer.from(JSON.stringify({lo:LO,q:Q,a:L})),n=Buffer.alloc(4);n.writeUInt32LE(head.length);const raw=Buffer.concat([n,head,...P.map(A=>pl(A.map(zz))),pl(I)]);
const gz=zlib.gzipSync(raw,{level:9}),out=JSON.stringify({selite:'Lihasten kiinnitysalueet luilla. Lähteet: Z-Anatomy (CC BY-SA 4.0), kuudes kenttä 1: Havelková ym. 2020 ja van Beesel ym. 2025 (CC BY 4.0), kuudes kenttä 2: mallinnettu tämän mallin omasta lihaksesta.',koodaus:'gzip+base64',tavut:raw.length,data:gz.toString('base64')});
fs.writeFileSync(T+'uusi/data/kiinnitykset.muoto.json',out);console.log(h.length,'alueita',tri,'kolmiota',ver,'pistettä','max idx',I.reduce((a,b)=>Math.max(a,b),0),'tavuja',out.length);
