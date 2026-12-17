const {chromium}=require('playwright');
(async()=>{const [,,html,dur,out,F]=process.argv;
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+html);
await p.evaluate(F=>document.documentElement.style.setProperty("--F",F+"px"),F);
await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>document.getAnimations().forEach(a=>a.pause()));
const n=Math.round(parseFloat(dur)*30);
for(let i=0;i<n;i++){await p.evaluate(ms=>document.getAnimations().forEach(a=>a.currentTime=ms),i*1000/30);
await p.screenshot({path:`${out}/f${String(i).padStart(3,'0')}.png`,omitBackground:true});}
await b.close();})();
