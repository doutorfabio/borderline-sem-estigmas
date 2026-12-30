// node render.js quadros <dir> t1 t2 ...   |   node render.js faixa <dir> i0 i1 passo desloc  [CONSULTA=n=4]
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),os=require('os');
const P=path.join(__dirname,'..'),T3=path.join(os.homedir(),'lemo-opuscar/node_modules/three'),FPS=24;
const mime={'.html':'text/html','.js':'text/javascript','.woff2':'font/woff2'};
const s=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u.startsWith('/three/')?path.join(T3,u.slice(7)):path.join(P,u.slice(3));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
const [modo,dir,...a]=process.argv.slice(2);fs.mkdirSync(dir,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>{if(!/GL_|GPU stall/.test(m.text()))console.log(m.text().slice(0,300))});p.on('pageerror',e=>{console.log('ERRO',e.message,(e.stack||'').slice(0,300));process.exit(1)});
const t0=Date.now();await p.goto(`http://localhost:${s.address().port}/p/filme/filme.html?${process.env.CONSULTA||''}`);await p.waitForSelector('body[data-ok]',{timeout:300000,state:'attached'});console.log('carga',(Date.now()-t0)/1000);
const L=[];if(modo==='quadros')for(const t of a)L.push([+t,`t_${(+t).toFixed(2)}.jpg`]);else{const [i0,i1,ps,ds]=a.map(Number);for(let i=i0+ds;i<i1;i+=ps)L.push([i/FPS,`f_${String(i).padStart(4,'0')}.jpg`])}
let n=0;const t1=Date.now();for(const [t,f] of L){const o=path.join(dir,f);if(modo!=='quadros'&&fs.existsSync(o)&&fs.statSync(o).size>20000)continue;const d=await p.evaluate(t=>window.jpg(t),t);fs.writeFileSync(o,Buffer.from(d,'base64'));n++}
console.log(n,'quadros',((Date.now()-t1)/1000/Math.max(1,n)).toFixed(2),'s cada');await b.close();s.close()});
