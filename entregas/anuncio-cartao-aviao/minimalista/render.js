// node render.js <dir> quadros t1 t2.. | node render.js <dir> faixa i0 i1 passo desloc   (CTA=Responda para Stories)
const {chromium}=require('playwright'),fs=require('fs');const [dir,modo,...a]=process.argv.slice(2);fs.mkdirSync(dir,{recursive:true});
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.log('ERRO',e.message);process.exit(1)});
await p.goto('file://'+__dirname+'/filme.html?cta='+(process.env.CTA||'Comente'));await p.waitForSelector('body[data-ok]',{state:'attached'});const L=[];
if(modo==='quadros')for(const t of a)L.push([+t,`t_${(+t).toFixed(2)}.jpg`]);else{const [i,f,s,d]=a.map(Number);for(let k=i+d;k<f;k+=s)L.push([k/30,`f_${String(k).padStart(4,'0')}.jpg`])}
const t0=Date.now(),fora=new Set();for(const [t,f] of L){for(const c of await p.evaluate(t=>{window.desenha(t);return window.caixas()},t))if(c[1]<150||c[2]>930)fora.add(c.join(' '));await p.screenshot({path:dir+'/'+f,type:'jpeg',quality:97})}
console.log(L.length,((Date.now()-t0)/1000/L.length).toFixed(2),'s cada; fora da margem:',[...fora]);await b.close()})()
