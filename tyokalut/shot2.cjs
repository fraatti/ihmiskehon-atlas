const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const R=(process.env.SITEDIR||__dirname+"/site"),N=__dirname+'/npm/node_modules/';
const srv=http.createServer((q,r)=>{const f=path.join(R,decodeURI(q.url.split(/[?#]/)[0]).replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{r.writeHead(e?404:200,{'content-type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json'}[path.extname(f)]||'application/octet-stream'});r.end(b)})}).listen(0);
(async()=>{const port=srv.address().port;
 const [,,W='1440',H='900',...steps]=process.argv;
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const c=await b.newContext({viewport:{width:+W,height:+H},reducedMotion:'reduce',hasTouch:+W<700,deviceScaleFactor:+(process.env.DPR||1)});const p=await c.newPage();
 p.on('console',m=>{if(m.type()=='error'||/THREE|ERROR/.test(m.text()))console.log('LOG',m.text().slice(0,900))});p.on('pageerror',e=>console.log('ERR',e.message,e.stack?.slice(0,300)));
 await p.route('https://cdn.jsdelivr.net/npm/**',r=>{const u=r.request().url().replace('https://cdn.jsdelivr.net/npm/','').replace(/@[\d.]+\//,'/');r.fulfill({path:N+u,contentType:'text/javascript',headers:{'access-control-allow-origin':'*'}})});
 await p.goto(`http://localhost:${port}/`);const t=Date.now();
 await p.waitForFunction(()=>window.atlas&&!atlas.busy,null,{timeout:80000});console.log('ready',Date.now()-t);
 for(const s of steps){const [n,code]=s.split('::');if(code)await p.evaluate(code);await p.waitForTimeout(400);await p.waitForFunction(()=>!atlas.busy,null,{timeout:60000});await p.waitForTimeout(+process.env.W||1500);await p.screenshot({path:`${process.env.OUT||__dirname+"/shots"}/${n}.png`,timeout:60000});console.log(n,Date.now()-t)}
 await b.close();srv.close()})().catch(e=>{console.log('FAIL',e.message);process.exit(1)});
