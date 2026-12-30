const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const nomes={q1:'1-aviao',q2:'2-cozinha',q3:'3-cartao',q4:'4-mesa-depois'};
for(const q in nomes){const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log(q,e.message));
await p.goto('file://'+path.join(__dirname,'quadro.html')+'#'+q);await p.waitForSelector('body[data-ok]',{timeout:8000});
console.log(q,JSON.stringify(await p.evaluate(()=>[...document.querySelectorAll('.txt')].map(t=>{const r=t.getBBox();return [t.textContent,Math.round(r.x),Math.round(r.x+r.width)]}).concat([...document.querySelectorAll('.lab')].filter(t=>t.getBBox().width>t.dataset.w-24).map(t=>['ESTOURA',t.textContent,Math.round(t.getBBox().width)])))));
await p.screenshot({path:path.join(__dirname,`quadro-${nomes[q]}.png`)});}
await b.close()})();
