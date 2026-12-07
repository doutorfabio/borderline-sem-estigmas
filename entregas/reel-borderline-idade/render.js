const {chromium}=require('/opt/node-tools/node_modules/playwright');
const path=require('path');const fs=require('fs');
const dir=__dirname, out=process.argv[2]||'out', frames=(process.argv[3]||'').split(',').filter(Boolean).map(Number);
const N=1506, P=+(process.argv[4]||4);
(async()=>{
 fs.mkdirSync(path.join(dir,out),{recursive:true});
 const b=await chromium.launch();
 const list=frames.length?frames:[...Array(N).keys()];
 const bad=[];
 await Promise.all([...Array(P).keys()].map(async w=>{
  const pg=await b.newPage({viewport:{width:1080,height:1920}});
  await pg.goto('file://'+path.join(dir,'index.html'));await pg.evaluate(()=>document.fonts.ready);
  for(let k=w;k<list.length;k+=P){const f=list[k];
   const r=await pg.evaluate(([t,s])=>setT(t,s),[f/30,'src/'+String(f).padStart(5,'0')+'.jpg']);
   if(r.length)bad.push(f+' '+r.join(' | '));
   await pg.screenshot({path:path.join(dir,out,String(f).padStart(5,'0')+'.jpg'),type:'jpeg',quality:93});
  }}));
 await b.close();
 fs.writeFileSync(path.join(dir,out+'_bad.txt'),bad.sort((a,b)=>parseInt(a)-parseInt(b)).join('\n'));
 console.log('done',list.length,'bad',bad.length);
})();
