const {chromium}=require('playwright'),fs=require('fs');(async()=>{
 const b=await chromium.launch(),a=process.argv.slice(2);const test=a[0]=='q',fr=test?a.slice(1).map(Number):[...Array(915).keys()];const W=4;
 const dir=test?'q':'fr';fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir);
 await Promise.all([...Array(W).keys()].map(async w=>{const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+__dirname+'/film.html');await p.evaluate(()=>Promise.all(['An','500 9px In','600 9px In','700 9px In'].map(f=>document.fonts.load(f=='An'?'9px An':f))));
  for(let i=w;i<fr.length;i+=W){await p.evaluate(n=>setT(n),fr[i]);await p.screenshot({path:`${dir}/${String(fr[i]).padStart(4,'0')}.jpg`,type:'jpeg',quality:96})}}));await b.close()})()
