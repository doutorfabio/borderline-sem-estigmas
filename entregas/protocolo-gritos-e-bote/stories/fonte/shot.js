const { chromium } = require('playwright'); const path=require('path'), fs=require('fs');
(async()=>{ const bb=JSON.parse(fs.readFileSync(path.join(__dirname,'bbox.json'))); const H={1:740,2:740,3:500};
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 for(const n of [1,2,3]){ const cy=(bb[n][2]+bb[n][3])/2*0.8; let off=n===3?0:Math.max(0,Math.min(1536-H[n],Math.round(cy-H[n]/2)));
  await p.goto('file://'+path.join(__dirname,'story.html')+`?n=${n}&off=${off}`); const m=await p.evaluate(()=>window.ready);
  await p.screenshot({path:path.join(__dirname,`protocolo-story-${n}de3-v1.png`)}); console.log(n,'off',off,JSON.stringify(m)); }
 await b.close(); })();
