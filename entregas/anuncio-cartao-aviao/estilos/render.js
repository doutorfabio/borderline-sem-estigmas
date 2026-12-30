// node render.js pagina saida.png [consulta]
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),os=require('os');
const P=path.join(__dirname,'..'),T=path.join(os.homedir(),'lemo-opuscar/node_modules/three');
const mime={'.html':'text/html','.js':'text/javascript','.woff2':'font/woff2','.json':'application/json'};
const s=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u.startsWith('/three/')?path.join(T,u.slice(7)):path.join(P,u.slice(3));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log(m.text().slice(0,400)));p.on('pageerror',e=>console.log('ERRO',e.message));
const t=Date.now();await p.goto(`http://localhost:${s.address().port}/p/estilos/${process.argv[2]}?${process.argv[4]||''}`);await p.waitForSelector('body[data-ok]',{timeout:560000,state:'attached'});console.log((Date.now()-t)/1000,'s');
await p.locator('canvas').first().screenshot({path:process.argv[3]});await b.close();s.close()});
