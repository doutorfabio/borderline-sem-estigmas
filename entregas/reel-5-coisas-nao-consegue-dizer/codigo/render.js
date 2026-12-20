const {chromium}=require('/opt/node-tools/node_modules/playwright');
const fs=require('fs');const path=require('path');
const S='/tmp/claude-0/s/795019369007/scratchpad';
const mode=process.argv[2]||'stills';
(async()=>{
  const browser=await chromium.launch({args:['--allow-file-access-from-files','--font-render-hinting=none']});
  const mk=async()=>{const p=await browser.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});p.on('console',m=>{if(m.type()==='error')console.log('ERR',m.text())});p.on('pageerror',e=>console.log('PAGEERR',e.message));await p.goto('file://'+S+'/code/comp/index.html');await p.evaluate(()=>window.ready);return p;};
  if(mode==='stills'){
    const p=await mk();const frames=process.argv.slice(3).map(Number);fs.mkdirSync(S+'/work/stills',{recursive:true});
    console.log(JSON.stringify(await p.evaluate(()=>window.INFO.map(c=>[c.ci,+c.t0.toFixed(2),+c.t1.toFixed(2),+c.scale.toFixed(2),c.natW,c.natH,Math.round(c.fb||0),c.txt]))));
    for(const f of frames){await p.evaluate(i=>setFrame(i),f);await p.screenshot({path:`${S}/work/stills/s${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:90});}
  } else if(mode==='qa'){
    const p=await mk();const NF=await p.evaluate(()=>NF);const res=[];
    for(let f=0;f<NF;f++){await p.evaluate(i=>setFrame(i),f);res.push(await p.evaluate(i=>({f:i,r:qa(i),face:(brollAt(i)||inCard(i))?null:faceAt(i),broll:brollAt(i)?brollAt(i).id:null}),f));}
    fs.writeFileSync(S+'/work/qa.json',JSON.stringify(res));console.log('qa frames',res.length);
  } else {
    const NP=4;fs.mkdirSync(S+'/work/out',{recursive:true});const pages=await Promise.all(Array.from({length:NP},mk));const NF=await pages[0].evaluate(()=>NF);
    const a=+(process.argv[3]||0),b=+(process.argv[4]||NF);const t0=Date.now();
    await Promise.all(pages.map(async(p,k)=>{for(let f=a+k;f<b;f+=NP){await p.evaluate(i=>setFrame(i),f);await p.screenshot({path:`${S}/work/out/${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:95});}}));
    console.log('rendered',b-a,'frames in',((Date.now()-t0)/1000).toFixed(1),'s');
  }
  await browser.close();
})();
