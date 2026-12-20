const FPS=30, BOT=1512;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const lerp=(a,b,t)=>a+(b-a)*t;
const prog=(t,s,d)=>clamp((t-s)/d);
const eoc=t=>1-Math.pow(1-clamp(t),3);
const eob=t=>{t=clamp(t);const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(t-1,3)+c1*Math.pow(t-1,2);};
const eio=t=>{t=clamp(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;};
const $=id=>document.getElementById(id);
const txt=i=>W[i].t.replace(/[.,!?]/g,'').toUpperCase();
const fr=f=>f/FPS;

// ---------- faixas de imagem ----------
const BROLL=[
  {id:'img', a:310, b:364, src:()=>'../../work/br_img1.jpg', z0:1.05, z1:1.13, ox:448, oy:770},
  {id:'br1', a:409, b:517, src:i=>`../../work/br1/${String(i-409).padStart(4,'0')}.jpg`, z0:1.0, z1:1.035, ox:540, oy:900},
  {id:'br2', a:977, b:1075, src:i=>`../../work/br2/${String(i-977).padStart(4,'0')}.jpg`, z0:1.02, z1:1.065, ox:690, oy:820},
];
const CARDB={a:593,b:801};
const ZOOMS=[{a:517,b:593,z1:1.06},{a:1075,b:1149,z1:1.06}];
for(const z of ZOOMS){let sx=0,sy=0,n=0;for(let i=z.a;i<z.b;i++){const f=FACES[i];if(f){sx+=f[0]+f[2]/2;sy+=f[1]+f[3]/2;n++;}}z.ox=sx/n;z.oy=sy/n;}
function zoomAt(i){for(const z of ZOOMS){if(i>=z.a&&i<z.b){return {z:lerp(1,z.z1,(i-z.a)/(z.b-z.a-1)),ox:z.ox,oy:z.oy};}}return {z:1,ox:540,oy:960};}
function faceAt(i){const f=FACES[i];if(!f)return null;const {z,ox,oy}=zoomAt(i);return [ox+(f[0]-ox)*z, oy+(f[1]-oy)*z, f[2]*z, f[3]*z];}
const brollAt=i=>BROLL.find(b=>i>=b.a&&i<b.b)||null;
const inCard=i=>i>=CARDB.a&&i<CARDB.b;

// ---------- zonas ----------
const ZONES={
  bottom:{cx:502,bottom:BOT,maxW:862},
  carTop:{cx:502,top:212,maxW:850},
  bedTop:{cx:502,top:226,maxW:850},
  hallTop:{cx:704,top:206,maxW:474},
  cardB:{cx:502,top:470,maxW:850},
};

// ---------- roteiro das legendas ----------
const CUES=[
 {k:'cap', w:[13]},
 {k:'mold', comp:[14,15,16], big:[[17,18,19]], end:fr(149)},
 {k:'cap', w:[21,22,23]}, {k:'cap', w:[24,25,26]}, {k:'cap', w:[27,28,29]},
 {k:'mold', comp:[30,31], big:[[32,33]], end:fr(279)},
 {k:'cap', w:[35,36], end:fr(310)},
 {k:'mold', big:[[37,38]], zone:'carTop', start:fr(310)},
 {k:'mold', comp:[39,40,41,42], big:[[43,44]], zone:'carTop', end:fr(364)},
 {k:'cap', w:[46,47,48], end:fr(409)},
 {k:'mold', comp:[49,50,51], big:[[52]], big2:[53], tail:[54,55,56,57], zone:'bedTop', start:fr(409), hold:9},
 {k:'cap', w:[58,59,60], zone:'bedTop', end:fr(517)},
 {k:'cap', w:[61,62,63]},
 {k:'mold', big:[[65,66,67]], tail:[68,69], end:fr(593)},
 // cartão B
 {k:'mold', comp:[70,71,72], big:[[73]], zone:'cardB', card:true, red:true, start:fr(593)},
 {k:'mold', comp:[74,75], big:[[76]], zone:'cardB', card:true},
 {k:'mold', comp:[77,78,79], big:[[80]], zone:'cardB', card:true},
 {k:'mold', comp:[81,82,83], big:[[84,85]], zone:'cardB', card:true, red:true, hold:9},
 {k:'mold', comp:[86,87,88], big:[[89]], zone:'cardB', card:true},
 {k:'mold', big:[[90]], zone:'cardB', card:true, red:true, end:fr(801), hold:9},
 // volta ao rosto
 {k:'mold', comp:[92,93,94,95], big:[[96,97,98]], start:fr(801)},
 {k:'cap', w:[99,100,101]}, {k:'cap', w:[102,103,104]},
 {k:'mold', comp:[105,106], big:[[107]], end:fr(947)},
 {k:'cap', w:[109,110,111], zone:'hallTop', start:fr(977)},
 {k:'mold', comp:[112], big:[[113,114],[115]], zone:'hallTop', wave:true},
 {k:'cap', w:[116,117,118], zone:'hallTop'}, {k:'cap', w:[119,120], zone:'hallTop', end:fr(1075)},
 {k:'cap', w:[124,125]},
 {k:'mold', comp:[126,127], big:[[128]], tail:[129,130], end:fr(1149)},
 {k:'cap', w:[131,132]},
 {k:'mold', comp:[133,134,135,136], big:[[137,138]], end:fr(1244)},
 {k:'mold', big:[[139]], tail:[140,141,142], plane:true},
 {k:'mold', comp:[143,144], big:[[145,146]], end:fr(NF), hold:99},
];
const PLANE='<svg class="plane" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4 20-7z"/></svg>';

function mkLine(idx,cls){const ln=document.createElement('div');ln.className='line '+(cls||'');const pill=document.createElement('div');pill.className='pill';pill.style.opacity=0;ln.appendChild(pill);const ws=idx.map(i=>{const s=document.createElement('span');s.className='w';s.textContent=txt(i);ln.appendChild(s);return {el:s,s:W[i].s,e:W[i].e};});return {el:ln,pill,ws};}
function build(){
  const host=$('caps');
  CUES.forEach((c,ci)=>{
    const el=document.createElement('div');el.className='cue'+(c.card?' card':'')+(c.red?' red':'');c.el=el;c.lines=[];c.words=[];
    const all=[];
    if(c.k==='cap'){const l=mkLine(c.w);el.appendChild(l.el);c.lines.push(l);all.push(...c.w);}
    else{
      if(c.comp){const l=mkLine(c.comp);el.appendChild(l.el);c.lines.push(l);all.push(...c.comp);
        if(c.wave){const wv=document.createElement('span');wv.className='wave';for(let q=0;q<7;q++)wv.appendChild(document.createElement('i'));l.el.appendChild(wv);c.waveEl=wv;}}
      const big=document.createElement('div');big.className='big';c.bigEl=big;c.bigWs=[];
      c.big.forEach(row=>{const r=document.createElement('div');r.className='bl';row.forEach(i=>{const s=document.createElement('span');s.className='w';s.textContent=txt(i);r.appendChild(s);c.bigWs.push({el:s,s:W[i].s});all.push(i);});big.appendChild(r);});
      if(c.plane){big.style.flexDirection='row';big.insertAdjacentHTML('beforeend',PLANE);c.planeEl=big.querySelector('.plane');}
      el.appendChild(big);c.bigS=W[c.big[0][0]].s;
      if(c.big2){const b2=document.createElement('div');b2.className='big2';c.big2Ws=c.big2.map(i=>{const s=document.createElement('span');s.className='w';s.textContent=txt(i);b2.appendChild(s);all.push(i);return {el:s,s:W[i].s};});el.appendChild(b2);}
      if(c.tail){const l=mkLine(c.tail,'tail');el.appendChild(l.el);c.lines.push(l);all.push(...c.tail);}
    }
    c.first=Math.min(...all);c.last=Math.max(...all);
    c.t0=c.start!==undefined?c.start:W[c.first].s-0.03;
    host.appendChild(el);
  });
  CUES.forEach((c,ci)=>{
    const nx=CUES[ci+1];
    let t1=W[c.last].e+0.5;
    if(nx)t1=Math.min(t1,nx.t0);
    if(c.hold)t1=nx?nx.t0:NF/FPS;
    if(c.end!==undefined)t1=c.hold?c.end:Math.min(t1,c.end);
    c.t1=t1;c.f0=Math.round(c.t0*FPS);c.f1=Math.round(c.t1*FPS);
  });
}
function layout(){
  CUES.forEach(c=>{
    const z=ZONES[c.zone||'bottom'];c.z=z;const el=c.el;
    el.style.left=z.cx+'px';
    if(z.bottom!==undefined){el.style.bottom=(1920-z.bottom)+'px';el.style.transformOrigin='50% 100%';}
    else{el.style.top=z.top+'px';el.style.transformOrigin='50% 0%';}
    const w=el.offsetWidth,h=el.offsetHeight;let s=Math.min(1,z.maxW/w);
    if(z.bottom!==undefined){let fb=0;for(let i=c.f0;i<c.f1;i++){if(brollAt(i)||inCard(i))continue;const f=faceAt(i);if(f)fb=Math.max(fb,f[1]+f[3]);}
      const avail=z.bottom-22-fb;if(avail<h*s)s=Math.max(.6,avail/h);c.faceBottom=fb;}
    c.scale=s;c.natW=w;c.natH=h;
    c.lines.forEach(l=>l.ws.forEach(wd=>{wd.x=wd.el.offsetLeft;wd.w=wd.el.offsetWidth;}));
  });
}
function updCue(c,t){
  const on=t>=c.t0-1e-6&&t<c.t1-1e-6;c.el.style.visibility=on?'visible':'hidden';if(!on)return;
  c.el.style.transform=`translateX(-50%) scale(${c.scale})`;
  for(const l of c.lines){
    let k=-1;l.ws.forEach((wd,j)=>{const p=prog(t,wd.s-0.035,0.16),e=eob(p);wd.el.style.opacity=clamp(p*3);wd.el.style.transform=`translateY(${(1-e)*16}px) scale(${lerp(.8,1,e)})`;if(t>=wd.s-0.035)k=j;});
    if(k<0){l.pill.style.opacity=0;}
    else{const cur=l.ws[k],prev=k>0?l.ws[k-1]:null;const p=eoc(prog(t,cur.s-0.035,0.13));
      const x=prev?lerp(prev.x,cur.x,p):cur.x, w=prev?lerp(prev.w,cur.w,p):cur.w;
      const done=prog(t,l.ws[l.ws.length-1].e+0.12,0.12);
      l.pill.style.left=(x-12)+'px';l.pill.style.width=(w+24)+'px';l.pill.style.opacity=(prev?1:clamp(p*2))*(k===l.ws.length-1?1-done:1);
      l.pill.style.transform=prev?'none':`scaleX(${lerp(.5,1,p)})`;}
  }
  if(c.bigEl){const p=prog(t,c.bigS-0.05,0.22),e=eob(p);c.bigEl.style.opacity=clamp(p*3.5);
    c.bigEl.style.transform=`translateY(${(1-e)*34}px) scale(${lerp(.74,1,e)}) rotate(${c.card?0:-1.4}deg)`;
    c.bigEl.style.filter=p<1?`blur(${((1-p)*9).toFixed(2)}px)`:'none';
    c.bigWs.forEach((wd,j)=>{if(j===0){wd.el.style.opacity=1;return;}const q=prog(t,wd.s-0.035,0.14),e2=eob(q);wd.el.style.opacity=clamp(q*3);wd.el.style.transform=`translateY(${(1-e2)*14}px) scale(${lerp(.85,1,e2)})`;});
    if(c.planeEl){const q=prog(t,c.bigS+0.05,0.4),e3=eoc(q);c.planeEl.style.opacity=clamp(q*3);c.planeEl.style.transform=`translate(${(1-e3)*-70}px,${(1-e3)*46}px) rotate(${(1-e3)*-18}deg) scale(${lerp(.6,1,e3)})`;}
  }
  if(c.waveEl){const stop=W[113].s,fl=eoc(prog(t,stop,0.3));[...c.waveEl.children].forEach((b,q)=>{const live=10+34*Math.abs(Math.sin(t*9+q*1.3))*(0.55+0.45*Math.sin(q*2.1+t*3));b.style.height=lerp(Math.max(8,live),6,fl).toFixed(1)+'px';b.style.opacity=lerp(1,.75,fl);});c.waveEl.style.opacity=clamp(prog(t,c.t0,0.15));}
  if(c.big2Ws){c.big2Ws.forEach(wd=>{const q=prog(t,wd.s-0.04,0.2),e2=eob(q);wd.el.style.opacity=clamp(q*3.5);wd.el.style.transform=`translateY(${(1-e2)*40}px) scale(${lerp(.8,1,e2)})`;wd.el.style.filter=q<1?`blur(${((1-q)*8).toFixed(2)}px)`:'none';});}
}

// ---------- contador ----------
const ITEMS=[
 {n:1,s:W[20].s,a:149,b:279},{n:2,s:W[34].s,a:279,b:310},{n:3,s:W[45].s,a:364,b:409},
 {n:4,s:W[108].s,a:947,b:977},{n:5,s:W[123].s-0.12,a:1078,b:1241}];
const RC=2*Math.PI*56;
function updCounter(i,t){
  const el=$('counter');const it=ITEMS.find(x=>i>=x.a&&i<x.b&&t>=x.s-0.02);
  if(!it){el.style.visibility='hidden';return;}
  el.style.visibility='visible';$('cnum').textContent=it.n;
  const p=prog(t,it.s-0.02,0.3),e=eob(p),out=clamp((it.b-i)/3);
  const late=it.n===5?clamp((it.b-i)/6):1;
  el.style.opacity=clamp(p*4)*late;el.style.transform=`scale(${lerp(.3,1,e)}) rotate(${(1-e)*-24}deg)`;
  const rp=lerp((it.n-1)/5,it.n/5,eoc(prog(t,it.s+0.08,0.55)));
  $('ring').setAttribute('stroke-dasharray',`${(RC*rp).toFixed(2)} ${RC.toFixed(2)}`);
}
// ---------- crédito ----------
function updLower(i,t){const el=$('lower');const a=fr(519),b=fr(590);if(t<a||i>=593){el.style.visibility='hidden';return;}
  el.style.visibility='visible';const p=eoc(prog(t,a,0.33)),o=clamp((b-t)/0.15);el.style.opacity=clamp(p*2)*o;el.style.transform='none';el.style.clipPath=`inset(-20px ${((1-p)*100).toFixed(2)}% -20px -20px)`;}

// ---------- cartão B ----------
let CURVE,LEN,PPEAK,PEAKPT;
const D='M 130 1245 C 240 1245, 300 1215, 360 1090 C 410 985, 440 820, 520 800 C 600 780, 640 900, 690 1010 C 750 1140, 820 1235, 900 1245';
function initCard(){
  CURVE=$('curve');CURVE.setAttribute('d',D);$('area').setAttribute('d',D+' L 900 1262 L 130 1262 Z');LEN=CURVE.getTotalLength();
  let best=1e9;for(let k=0;k<=1000;k++){const pt=CURVE.getPointAtLength(LEN*k/1000);if(pt.y<best){best=pt.y;PPEAK=k/1000;PEAKPT=pt;}}
  $('peakline').setAttribute('x1',PEAKPT.x);$('peakline').setAttribute('x2',PEAKPT.x);$('peakline').setAttribute('y1',PEAKPT.y+22);$('peakline').setAttribute('y2',1262);
  $('peaktag').setAttribute('transform',`translate(${PEAKPT.x},${PEAKPT.y-62})`);
  // grão determinístico
  const cv=$('grain'),cx=cv.getContext('2d'),im=cx.createImageData(540,960);let s=1234567;
  for(let p=0;p<im.data.length;p+=4){s=(s*1664525+1013904223)>>>0;const v=(s>>>24);im.data[p]=im.data[p+1]=im.data[p+2]=v;im.data[p+3]=255;}cx.putImageData(im,0,0);
}
const TA=fr(594), TB=W[73].e, TC=W[86].s, TD=W[90].e+0.2, TLOSE=W[76].s, TBACK=W[90].s;
function updCard(i,t){
  const el=$('cardB');if(!inCard(i)){el.style.visibility='hidden';return;}el.style.visibility='visible';
  const k=(i-CARDB.a)/(CARDB.b-CARDB.a-1);const ent=eoc(prog(t,fr(CARDB.a),0.2));
  $('cbwrap').style.transform=`scale(${lerp(1,1.045,k)*lerp(1.1,1,ent)})`;$('cbwrap').style.filter=ent<1?`blur(${((1-ent)*10).toFixed(2)}px)`:'none';
  let p;if(t<TB)p=PPEAK*eio(prog(t,TA,TB-TA));else if(t<TC)p=PPEAK+0.004*Math.sin((t-TB)*5);else p=lerp(PPEAK,0.985,eio(prog(t,TC,TD-TC)));
  CURVE.setAttribute('stroke-dasharray',`${(LEN*p).toFixed(1)} ${LEN.toFixed(1)}`);
  const pt=CURVE.getPointAtLength(LEN*p);$('dot').setAttribute('transform',`translate(${pt.x.toFixed(1)},${pt.y.toFixed(1)})`);
  $('cliprect').setAttribute('width',Math.max(0,pt.x-120).toFixed(1));
  const pulse=0.5+0.5*Math.sin(t*7);$('dothalo').setAttribute('r',(24+8*pulse).toFixed(1));
  const pk=eob(prog(t,TB-0.12,0.28));$('peak').setAttribute('opacity',clamp(prog(t,TB-0.12,0.1))*lerp(1,.45,prog(t,TC,0.4)));
  $('peaktag').setAttribute('transform',`translate(${PEAKPT.x},${PEAKPT.y-62}) scale(${lerp(.4,1,pk)})`);
  // olho
  const ap=eob(prog(t,TA+0.25,0.3));
  let v=1;if(t>=TLOSE)v=1-eoc(prog(t,TLOSE,0.28));if(t>=TBACK)v=eob(prog(t,TBACK,0.34));
  $('eye').setAttribute('opacity',clamp(prog(t,TA+0.25,0.12)));
  $('eye').setAttribute('transform',`translate(806,742) scale(${lerp(.4,1.22,ap)})`);
  $('eyeopen').setAttribute('transform',`scale(1,${Math.max(0.04,v).toFixed(3)})`);$('eyeopen').setAttribute('opacity',clamp(v*4));
  $('eyeclosed').setAttribute('opacity',clamp(1-v*4));
  $('eyelabel').setAttribute('opacity',lerp(.34,1,clamp(v)));
  const sg=$('sight');const ex=806-34,ey=742+56;sg.setAttribute('x1',ex);sg.setAttribute('y1',ey);sg.setAttribute('x2',pt.x+18);sg.setAttribute('y2',pt.y-8);
  sg.setAttribute('opacity',clamp(v)*clamp(prog(t,TA+0.5,0.2))*0.9);sg.setAttribute('stroke-dashoffset',(-t*70).toFixed(1));
  const rg=prog(t,TBACK+0.05,0.6);$('eyering').setAttribute('r',(60+70*eoc(rg)).toFixed(1));$('eyering').setAttribute('opacity',t>=TBACK?(1-rg)*0.8:0);
}

// ---------- quadro ----------
const FLASH={310:.6,311:.3,312:.1,364:.6,365:.3,366:.1};
async function setImg(img,src){if(img.dataset.src===src)return;img.dataset.src=src;img.src=src;await img.decode();}
async function setFrame(i){
  const t=i/FPS;const b=brollAt(i),card=inCard(i);
  const bg=$('bg'),br=$('br');
  if(b){await setImg(br,b.src(i));br.style.visibility='visible';const k=(i-b.a)/(b.b-b.a-1),z=lerp(b.z0,b.z1,k);br.style.transform=`translate(${b.ox}px,${b.oy}px) scale(${z}) translate(${-b.ox}px,${-b.oy}px)`;bg.style.visibility='hidden';}
  else{br.style.visibility='hidden';bg.style.visibility=card?'hidden':'visible';if(!card){await setImg(bg,`../../work/fr2/${String(i).padStart(5,'0')}.jpg`);const {z,ox,oy}=zoomAt(i);bg.style.transform=`translate(${ox}px,${oy}px) scale(${z}) translate(${-ox}px,${-oy}px)`;}}
  $('brgrad').style.visibility=b?'visible':'hidden';$('vig').style.visibility=card?'hidden':'visible';
  $('capgrad').style.visibility=(b||card||i<92)?'hidden':'visible';
  // título do gancho
  const ti=$('title');if(i<149){ti.style.visibility='visible';const p=eoc(prog(t,0,0.4));ti.style.transform=`translateX(-50%) scale(${lerp(.93,1,p)})`;}else ti.style.visibility='hidden';
  CUES.forEach(c=>updCue(c,t));updCounter(i,t);updLower(i,t);updCard(i,t);
  $('flash').style.opacity=FLASH[i]||0;
  $('fade').style.opacity=i>=NF-4?(i-(NF-5))/4:0;
  return true;
}
// ---------- conferência ----------
function qa(i){
  const out=[];const push=(id,el)=>{const r=el.getBoundingClientRect();if(r.width>0)out.push({id,x0:r.left,y0:r.top,x1:r.right,y1:r.bottom});};
  CUES.forEach((c,ci)=>{if(c.el.style.visibility!=='visible')return;
    c.el.querySelectorAll('.line .w').forEach(w=>{if(parseFloat(w.style.opacity||1)>0.3)push('cue'+ci+':'+w.textContent,w);});
    if(c.bigEl&&parseFloat(c.bigEl.style.opacity||1)>0.3)push('cue'+ci+':BIG',c.bigEl);
    if(c.big2Ws)c.big2Ws.forEach(w=>{if(parseFloat(w.el.style.opacity||1)>0.3)push('cue'+ci+':'+w.el.textContent,w.el);});});
  if($('title').style.visibility==='visible')['t1','t2','t3','t4'].forEach(k=>push('title:'+k,document.querySelector('#title .'+k)));
  if($('counter').style.visibility==='visible')push('counter',$('counter'));
  if($('lower').style.visibility==='visible')push('lower',$('lower'));
  return out;
}
window.ready=(async()=>{await document.fonts.load("800 54px 'Mont'");await document.fonts.load("400 106px 'Anton'");await document.fonts.ready;build();layout();initCard();
  window.INFO=CUES.map((c,ci)=>({ci,t0:c.t0,t1:c.t1,scale:c.scale,natW:c.natW,natH:c.natH,fb:c.faceBottom,txt:c.el.textContent}));return true;})();
