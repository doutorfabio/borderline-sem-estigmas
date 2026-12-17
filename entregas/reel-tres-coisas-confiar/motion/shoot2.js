const {chromium}=require('playwright');
(async()=>{const [,,html,dur,out,F,y1,y2,y3]=process.argv;
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+html);
await p.evaluate(([F,y1,y2,y3])=>{const s=document.documentElement.style;s.setProperty('--F',F+'px');s.setProperty('--y1',y1+'px');s.setProperty('--y2',y2+'px');s.setProperty('--y3',y3+'px')},[F,y1,y2,y3]);
await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>document.getAnimations().forEach(a=>a.pause()));
const n=Math.round(parseFloat(dur)*30);
for(let i=0;i<n;i++){await p.evaluate(ms=>document.getAnimations().forEach(a=>a.currentTime=ms),i*1000/30);
await p.screenshot({path:`${out}/f${String(i).padStart(3,'0')}.png`,omitBackground:true});}
await b.close();})();
