const {chromium}=require('/opt/node-tools/node_modules/playwright');const path=require('path');
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920}});
await pg.goto('file://'+path.join(process.argv[2],'index.html'));await pg.evaluate(()=>document.fonts.ready);
await pg.evaluate(async()=>{await document.fonts.load('900 96px Mont');await document.fonts.load('800 58px Mont');await window.setT(0.5,160);
 const h=document.getElementById('hook');h.style.top='1150px';h.querySelectorAll('.a').forEach(e=>e.style.fontSize='70px');h.querySelector('.b').style.fontSize='120px';
 document.getElementById('bg').style.transform='scale(1)';});
const r=await pg.evaluate(()=>{const b=document.getElementById('hook').getBoundingClientRect();return [b.top,b.bottom]});console.log(r);
await pg.screenshot({path:'thumb-terceira-moradora.png'});await br.close()})();
