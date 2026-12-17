const {chromium}=require('playwright');
(async()=>{const [,,html,dur,out,fs]=process.argv;
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+html);await p.evaluate(fs=>document.documentElement.style.setProperty('--fs',fs+'px'),fs);
await p.evaluate(()=>document.fonts.ready);
const info=await p.evaluate(()=>{const r=[...document.querySelectorAll('.word')].map(e=>{const s=[...e.children];const a=s[0].getBoundingClientRect(),z=s[s.length-1].getBoundingClientRect();return [a.left,z.right,a.top,a.bottom]});return r});
console.log(JSON.stringify(info));
await p.evaluate(()=>document.getAnimations().forEach(a=>a.pause()));
const n=Math.round(parseFloat(dur)*30);
for(let i=0;i<n;i++){await p.evaluate(ms=>document.getAnimations().forEach(a=>a.currentTime=ms),i*1000/30);
await p.screenshot({path:`${out}/f${String(i).padStart(3,'0')}.png`,omitBackground:true});}
await b.close();})();
