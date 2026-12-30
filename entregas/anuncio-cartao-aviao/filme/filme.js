import * as THREE from 'three';
const Q=new URLSearchParams(location.search),N=+(Q.get('n')||4),W=1080,H=1920,FINAL=Q.get('final')||'COMENTE';
await Promise.all([document.fonts.load('40px Anton'),document.fonts.load('800 40px Mont')]);
let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const BR_='#3A2820',cor=s=>s.replaceAll(INK,BR_),CR='#FBF6EA';
const U=36,wx=x=>(x-540)/U,wy=y=>9+(1545-y)/U,S=1.7;
/* ---------- tempo ---------- */
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),seg=(t,a,d)=>cl((t-a)/d),ss=x=>x*x*(3-2*x),eo=x=>1-(1-x)**3,ei=x=>x*x*x;
const back=(x,k=1.9)=>x<=0?0:x>=1?1:1+(k+1)*(x-1)**3+k*(x-1)**2,mix=(a,b,k)=>a+(b-a)*k;
const mola=(t,w=9,z=3.2)=>t<=0?0:1-Math.exp(-z*t)*Math.cos(w*t);
export const T={v1:4,s3:8,v2:12,p0:13.5,pd:.625,v3:19,fecha:23.75,fim:28};window.DUR=T.fim;
const cena=t=>t<T.v1+.38?1:t<T.v2+.38?2:t<T.v3+.38?3:4;
const tremor=t=>t<4.6?.34*seg(t,2.0,.1)*(1-seg(t,2.6,.7)):t<T.v2?(.6*seg(t,5.2,.3)*(1-.62*seg(t,7.6,.5))+.8*seg(t,10,.1)*(1-.9*seg(t,10.7,.35)))*(1-seg(t,11.86,.06)):t<20?0:.30*(1-seg(t,20.2,2.6))**1.5;
const ru=(t,k)=>Math.sin(t*41+k*7.1)*.5+Math.sin(t*67+k*3.3)*.32+Math.sin(t*23+k*1.7)*.4;
/* ---------- papel ---------- */
const grao=document.createElement('canvas');grao.width=grao.height=512;{const x=grao.getContext('2d'),d=x.createImageData(512,512);for(let i=0;i<d.data.length;i+=4){const v=128+(rnd()-.5)*70;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=26}x.putImageData(d,0,0);
 for(let i=0;i<260;i++){x.strokeStyle=rnd()>.5?'rgba(255,255,255,.10)':'rgba(70,45,30,.08)';x.lineWidth=1;const a=rnd()*512,b=rnd()*512;x.beginPath();x.moveTo(a,b);x.quadraticCurveTo(a+rnd()*20-10,b+rnd()*20-10,a+rnd()*40-20,b+rnd()*40-20);x.stroke()}}
const tex=cv=>{const t=new THREE.CanvasTexture(cv);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t};
function acaba(src,borda){const c=document.createElement('canvas');c.width=src.width;c.height=src.height;const x=c.getContext('2d');
  if(borda){const m=document.createElement('canvas');m.width=c.width;m.height=c.height;const y=m.getContext('2d');for(const r of [borda,borda*.6])for(let a=0;a<32;a++)y.drawImage(src,Math.cos(a/32*6.2832)*r*S,Math.sin(a/32*6.2832)*r*S);y.globalCompositeOperation='source-in';y.fillStyle=CR;y.fillRect(0,0,c.width,c.height);x.drawImage(m,0,0)}
  x.drawImage(src,0,0);x.globalCompositeOperation='source-atop';x.fillStyle=x.createPattern(grao,'repeat');x.fillRect(0,0,c.width,c.height);return c}
const b64=async u=>{const b=new Uint8Array(await (await fetch(u)).arrayBuffer());let s='';for(const v of b)s+=String.fromCharCode(v);return btoa(s)};
const FT=`<style>@font-face{font-family:Anton;src:url(data:font/woff2;base64,${await b64('/p/fontes/anton-latin-400-normal.woff2')})}@font-face{font-family:Mont;font-weight:800;src:url(data:font/woff2;base64,${await b64('/p/fontes/montserrat-latin-800-normal.woff2')})}text[font-family=Mont]{font-weight:800}</style>`;
async function svgC(s,x0,y0,w,h,k=S){const im=new Image();im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="${w*k}" height="${h*k}" viewBox="${x0} ${y0} ${w} ${h}">${s.includes('<text')?FT:''}${cor(s)}</svg>`);await im.decode();if(s.includes('<text'))await new Promise(r=>setTimeout(r,60));
  const c=document.createElement('canvas');c.width=w*k;c.height=h*k;c.getContext('2d').drawImage(im,0,0,c.width,c.height);return c}
/* ---------- mundo ---------- */
const scene=new THREE.Scene(),livro=new THREE.Group();scene.add(livro);
const D2=THREE.DoubleSide,mat=(c,o={})=>new THREE.MeshLambertMaterial({color:c,...o});
function cartao(cv,w,h,esp=.18){ // folha recortada com espessura; troca de pose por setTex
  const g=new THREE.Group(),t=tex(cv),geo=new THREE.PlaneGeometry(w,h),dep=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,map:t,alphaTest:.5,side:D2});
  const fr=new THREE.Mesh(geo,mat('#ffffff',{map:t,alphaTest:.5,shadowSide:D2}));const ms=[fr];
  for(let i=0;i<2;i++){const m=new THREE.Mesh(geo,mat('#ffffff',{map:t,alphaTest:.5,side:D2}));m.material.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','vec4 q=texture2D(map,vMapUv);diffuseColor=vec4(.62,.56,.48,q.a);')};m.position.z=-esp*(i+1)/2;m.receiveShadow=false;ms.push(m);g.add(m)}
  fr.castShadow=fr.receiveShadow=true;fr.customDepthMaterial=dep;g.add(fr);
  g.setTex=x=>{if(fr.material.map===x)return;for(const m of ms)m.material.map=x;dep.map=x};g.t0=t;return g}
const pecas=[];
// peça que se ergue do chão: dobradiça na base (y=0) na profundidade z
function ergue(cena,obj,x,y,z,ordem=0){const p=new THREE.Group();p.position.set(0,0,z);obj.position.set(x,y,0);p.add(obj);livro.add(p);const o={p,obj,x,y,z,cena,ordem,tipo:'ergue'};pecas.push(o);return o}
async function peca(cena,s,x0,y0,w,h,o={}){const k=o.k||1,c=cartao(acaba(await svgC(s,x0,y0,w,h),o.borda??9),w/U*k,h/U*k);if(o.rz)c.rotation.z=o.rz;return ergue(cena,c,wx(x0+w/2)+(o.dx||0),wy(y0+h/2)+(o.dy||0),o.z||0,o.ordem||0)}
const caixa=(w,h,d,m,x,y,z,pai=livro)=>{const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;pai.add(b);return b};
/* mesa real e sala */
{const c=document.createElement('canvas');c.width=c.height=2048;const x=c.getContext('2d');
 for(let p=0;p<5;p++){const x0=p*410,b=[118,74,44].map(v=>v*(.86+rnd()*.26));x.fillStyle=`rgb(${b})`;x.fillRect(x0,0,410,2048);
  for(let i=0;i<420;i++){const a=x0+rnd()*410,am=4+rnd()*14,fq=.001+rnd()*.002,ph=rnd()*6;x.strokeStyle=rnd()>.45?`rgba(48,24,10,${rnd()*.22})`:`rgba(214,158,104,${rnd()*.13})`;x.lineWidth=.6+rnd()*2.6;x.beginPath();for(let y=0;y<=2048;y+=64)x.lineTo(Math.min(x0+408,Math.max(x0+2,a+Math.sin(y*fq*6+ph)*am)),y);x.stroke()}
  x.fillStyle='rgba(20,8,2,.6)';x.fillRect(x0,0,4,2048)}
 const c2=document.createElement('canvas');c2.width=c2.height=2048;const y=c2.getContext('2d');y.filter='blur(2.2px)';y.drawImage(c,0,0);
 const m=new THREE.Mesh(new THREE.PlaneGeometry(170,170),mat('#fff',{map:tex(c2)}));m.rotation.x=-Math.PI/2;m.position.set(4,-1.9,14);m.receiveShadow=true;scene.add(m);
 const s=document.createElement('canvas');s.width=64;s.height=256;const z=s.getContext('2d'),gr=z.createLinearGradient(0,0,0,256);gr.addColorStop(0,'#31484A');gr.addColorStop(.72,'#48625F');gr.addColorStop(1,'#3A4B45');z.fillStyle=gr;z.fillRect(0,0,64,256);
 const r=new THREE.Mesh(new THREE.PlaneGeometry(420,170),new THREE.MeshBasicMaterial({map:tex(s)}));r.position.set(0,60,-71);scene.add(r)}
/* livro */
const PW=32,PH=47,PD=25,Z0=-11,capaC='#B01A1A';
const base=new THREE.Group();livro.add(base);
caixa(PW+1.6,.7,PD+1.2,mat(capaC),0,-1.5,Z0+PD/2,base);caixa(PW,1.13,PD,mat('#EFE4CC'),0,-.62,Z0+PD/2,base);for(let i=0;i<5;i++)caixa(PW+.06,.03,PD+.06,mat('#CDBD9C'),0,-1.0+i*.2,Z0+PD/2,base).castShadow=false;
const fundo=new THREE.Group();fundo.position.set(0,-1,Z0-.6);livro.add(fundo);
caixa(PW+1.6,PH+1.6,.7,mat(capaC),0,PH/2+.5,-.9,fundo);caixa(PW,PH,1.1,mat('#EFE4CC'),0,PH/2+1,0,fundo);
const papel=async(s,h)=>acaba(await svgC(s,0,0,1152,h,1.3),0);
const yb=PH*U-(1545-900)-9*U; // linha do rodapé
const parede={
 1:`<rect width="1152" height="1692" fill="#CFE0E6"/><rect y="${yb+330}" width="1152" height="900" fill="#B4CAD3"/>`+l(`M0,${yb+330} H1152`,8,'#8FAAB5')+f('M0,0 H1152 V96 C800,130 352,130 0,96Z','#EDF3F5')+l('M0,96 C352,130 800,130 1152,96',6,'#8FAAB5')+[384,768].map(x=>l(`M${x},0 V118`,4,'#A9BEC6')).join(''),
 2:azul('#F6D68E','#F9DFA4','#F2C772','#D9A64A','#C98A2B'),
 3:`<rect width="1152" height="1692" fill="#C41616"/>`+Array.from({length:12},(_,i)=>`<path d="M576,900 L${576+1700*Math.cos(i*.5236)},${900+1700*Math.sin(i*.5236)} L${576+1700*Math.cos(i*.5236+.26)},${900+1700*Math.sin(i*.5236+.26)}Z" fill="#D12424"/>`).join(''),
 4:azul('#CDE8DC','#DCF1E7','#B9DCCD','#8FC0AC','#5E9C87')};
function azul(a,b,c1,j,fx){let s=`<rect width="1152" height="1692" fill="${a}"/>`;for(let x=0;x<1152;x+=96)s+=`<rect x="${x}" width="48" height="${yb}" fill="${b}"/>`;s+=`<rect y="${yb}" width="1152" height="1692" fill="${c1}"/>`;for(let y=yb,r=0;y<1692;y+=90,r++){s+=l(`M0,${y} H1152`,4,j);for(let x=(r%2)*66;x<1152;x+=132)s+=l(`M${x},${y} V${y+90}`,4,j)}return s+l(`M0,${yb} H1152`,14,fx)}
const xad=(a,b)=>{let s=`<rect width="1152" height="900" fill="${a}"/>`;for(let y=0;y<900;y+=150)for(let x=0;x<1152;x+=144)if((x/144+y/150)%2)s+=`<rect x="${x}" y="${y}" width="144" height="150" fill="${b}"/>`;return s};
const chao={1:`<rect width="1152" height="900" fill="#6E8FA3"/><rect x="430" width="292" height="900" fill="#89A8B9"/>`,2:xad('#E9B95A','#F3CE80'),3:xad('#A81212','#C41616'),4:xad('#8CC4AE','#B4DCCB')};
const tp={},tc={};for(const k of [1,2,3,4]){tp[k]=tex(await papel(parede[k],1692));tc[k]=tex(await papel(chao[k],900))}
const pag=(w,h,m)=>{const x=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);x.receiveShadow=true;return x};
const mP=mat('#fff',{map:tp[1]}),mC=mat('#fff',{map:tc[1]});
const pFundo=pag(PW,PH,mP);pFundo.position.set(0,PH/2+1,.57);fundo.add(pFundo);
const pChao=pag(PW,PD,mC);pChao.rotation.x=-Math.PI/2;pChao.position.set(0,.01,Z0+PD/2);livro.add(pChao);
// folha que vira: parte de baixo vira o chão novo, aba de cima dobra por baixo
const folha=new THREE.Group();folha.position.set(0,.05,Z0+.1);livro.add(folha);
const cor1=(t,y0,y1)=>{const g=new THREE.PlaneGeometry(PW,(y1-y0));const u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setY(i,mix(y0/PH,y1/PH,u.getY(i)));return g};
const mF=mat('#fff',{}),mV=mat('#fff',{side:THREE.BackSide}),mCr=mat('#fff',{side:THREE.BackSide});
{const a=new THREE.Mesh(cor1(0,0,PD),mF);a.position.y=PD/2;a.castShadow=true;a.receiveShadow=true;const gv=new THREE.PlaneGeometry(PW,PD);{const u=gv.attributes.uv;for(let i=0;i<u.count;i++)u.setY(i,1-(1-u.getY(i)))}const v=new THREE.Mesh(gv,mV);v.position.y=PD/2;v.receiveShadow=true;folha.add(a,v)}
const aba=new THREE.Group();aba.position.y=PD;folha.add(aba);{const a=new THREE.Mesh(cor1(0,PD,PH),mF);a.position.y=(PH-PD)/2;a.castShadow=true;const v=new THREE.Mesh(new THREE.PlaneGeometry(PW,PH-PD),mCr);v.position.y=(PH-PD)/2;aba.add(a,v)}
/* ---------- cena 1: cabine ---------- */
await peca(1,janela(285,1070,.94,'ceu'),70,800,430,540,{z:-9.6,borda:8});
const aer=async(m,r,dy)=>tex(acaba(await svgC(comissaria(m,r,dy),500,790,500,760),9));
const comT={a:await aer('calmo',-3,380),f:await aer('fala',-1,372),p:await aer('piscaCalmo',-3,380),b:await aer('calmo',2,366)};
const com=await peca(1,comissaria('calmo',-3,380),500,790,500,760,{z:-5,ordem:1,dy:-.7});
for(const [x,k,z,o] of [[128,1,1.5,2],[952,1,1.5,2],[540,1.08,4,3]])await peca(1,g(`translate(${x} 1580) scale(${k})`,encosto),x-260,1470,520,540,{z,ordem:o,dy:.6});
/* ---------- cenas 2 e 4: cozinha ---------- */
const tapa=await papel(`<rect width="1152" height="340" fill="#C27F47"/>`+[68,136,204,272].map(y=>l(`M0,${y} H1152`,5,'#A3642F')).join(''),340);
let saia=`<path d="M10,10 H1056 V250 ${Array.from({length:12},()=>`q-43.6,58 -87.2,0`).join(' ')} Z" fill="#F7F1E3" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>`;for(let i=0;i<12;i++)saia+=c(53+i*87.2,120,15,i%2?'#CC0000':'#3F7FB0',0);saia+=l('M14,50 H1052',7,'#CC0000');
const saiaC=acaba(await svgC(saia,0,0,1066,320),5);
const mesas={};
for(const k of [2,4]){const T0=-3.6,T1=5.2,m=new THREE.Group();caixa(29.6,.35,T1-T0,mat('#B87440'),0,8.75,(T0+T1)/2,m);const p=pag(29.6,T1-T0,mat('#fff',{map:tex(tapa)}));p.rotation.x=-Math.PI/2;p.position.set(0,8.94,(T0+T1)/2);m.add(p);const s=cartao(saiaC,29.6,8.9);s.position.set(0,4.75,T1+.12);m.add(s);livro.add(m);pecas.push({p:m,cena:k,ordem:0,tipo:'mesa'});mesas[k]=m}
await peca(2,janela(540,955,.66,'noite'),380,760,320,390,{z:-9.4,dy:-.5,borda:8});await peca(4,janela(540,955,.66,'amanhecer'),380,760,320,390,{z:-9.4,dy:-.5,borda:8});
for(const k of [2,4])for(const x of [272,808])await peca(k,poltrona(x,1010,'#3F7FB0','#2F6592'),x-212,890,424,760,{z:-6.6,ordem:.5});
const PT={mae:{},filha:{}};const CX={mae:[30,960,560,660],filha:[500,960,560,660]};
for(const q of ['mae','filha'])for(const k in POSES[q])PT[q][k]=tex(acaba(await svgC(pose(q,k),...CX[q]),9));
const gente={};for(const k of [2,4])for(const q of ['mae','filha'])gente[q+k]=await peca(k,pose(q,k===2?'medo':q==='mae'?'pe':'cop2'),...CX[q],{z:-3.0,dy:.55,ordem:1});
const gotas=x=>gota(x-66,1370,13,-26)+gota(x-8,1340,18,-4)+gota(x+56,1366,13,24);
const xic=[];for(const [x,r,z,dy] of [[330,-18,-1.3,.5],[764,16,-1.5,.8]]){const a=await peca(2,xicara(x,1450,0,'#ffffff')+gotas(x),x-130,1280,280,250,{z,dy,k:1.1,borda:7,ordem:3});a.rz0=-r/57.3;a.cg=a.obj.t0;a.sg=tex(acaba(await svgC(xicara(x,1450,0,'#ffffff'),x-130,1280,280,250),7));const t=caixa(.5,2.6,.06,mat(CR),wx(x)-.1,9.9,-.35,a.p);xic.push(a)}
const vasos=[await peca(2,g('translate(545 1470) rotate(13) scale(.95)',vaso(0,0,0)),440,1290,210,240,{z:2.6,dy:-.3,borda:7,ordem:3}),await peca(4,g('translate(545 1470) scale(.95)',vaso(0,0,0)),440,1290,210,240,{z:0,dy:.2,borda:7,ordem:3})];
const cartM=await peca(4,g('translate(330 1500)',rr(-84,-104,168,208,12,'#ffffff')+f('M-80,-92 a8,8 0 0 1 8,-8 H72 a8,8 0 0 1 8,8 V-50 H-80Z',RED)+`<text x="0" y="-62" text-anchor="middle" font-family="Anton" font-size="32" fill="#fff">PROTOCOLO</text><text x="0" y="40" text-anchor="middle" font-family="Anton" font-size="88" fill="${INK}">7</text><text x="0" y="86" text-anchor="middle" font-family="Anton" font-size="38" fill="${INK}">DIAS</text>`),226,1380,208,240,{z:.6,dy:2.0,borda:5,ordem:3,rz:.05,k:1.1});
for(const o of [...xic,...vasos,cartM]){o.base=8.95;o.y-=8.95;for(const f of o.p.children)f.position.y-=8.95}
/* penduradas e soltas */
const soltas=[];const solta=(ob,o)=>{livro.add(ob);const s={ob,...o};soltas.push(s);return s};
async function solto(s,w,h,k=1,b=9){return cartao(acaba(await svgC(s,-w/2,-h/2,w,h),b),w/U*k,h/U*k)}
const nuv=[];for(const [x,y,z,k,rz] of [[128,925,-5.2,.86,.05],[958,912,-6,.82,-.06]])nuv.push(solta(await solto(nuvemP('#4A6590','#3A5078'),380,220,k),{x:wx(x),y:wy(y),z,rz}));
const rai=solta(await solto(g('translate(-20 -30)',raio),170,230,.9),{x:wx(966),y:wy(1040),z:-5.9,rz:-.08});
const nuvB=[];for(const [x,y,z,k] of [[118,930,-5.4,.74],[964,915,-6,.7]])nuvB.push(solta(await solto(nuvemP('#FFFFFF','#DDEAF0'),380,220,k),{x:wx(x),y:wy(y),z}));
const avi=solta(await solto(g('scale(1.1) rotate(8)',o('M-96,-8 L96,-40 L-34,46 L-40,14Z','#FFFFFF',6)+o('M-40,14 L96,-40 L-22,20 L-34,46Z','#DCE6EC',6)),260,150,1,7),{});
const bal={};for(const k in BAL)bal[k]=solta(await solto(BAL[k],380,270,k==='grita'?.98:.9),{});
/* letreiros */
function placa(t,fam,px,c1,fd,padx,pady){const c=document.createElement('canvas'),x=c.getContext('2d'),K=2,Fz=(fam==='Mont'?'800 ':'400 ')+px+'px '+fam;x.font=Fz;const w=x.measureText(t).width,cap=px*(fam==='Mont'?.7:.865),ac=/[ÉÊÓÃÁ]/.test(t)?px*.2:0,ced=/Ç/.test(t)?px*.17:0,CW=w+padx*2+16,CH=cap+ac+ced+pady*2+16;c.width=CW*K;c.height=CH*K;x.scale(K,K);x.font=Fz;
  x.fillStyle=fd===RED?CR:fd;x.beginPath();x.roundRect(2,2,CW-4,CH-4,11);x.fill();x.fillStyle=fd;x.beginPath();x.roundRect(8,8,CW-16,CH-16,8);x.fill();x.fillStyle=c1;x.fillText(t,8+padx,8+pady+ac+cap);return cartao(acaba(c,0),CW/U,CH/U,.16)}
const placas=[];const fioM=mat('#EFE3CB');
function pend(cv,y,z,t0,t1,rz=0){const g=new THREE.Group();g.add(cv);const w=cv.children[0].geometry.parameters.width;for(const s of [-1,1]){const f=new THREE.Mesh(new THREE.CylinderGeometry(.055,.055,30),fioM);f.position.set(s*w*.38,15,-.24);g.add(f)}livro.add(g);const p={g,cv,y,z,t0,t1,rz};placas.push(p);return p}
const M=(t,px=60)=>placa(t,'Mont',px,BR_,CR,30,20),G=(t,px)=>placa(t,'Anton',px,BR_,CR,28,20),V=(t,px)=>placa(t,'Anton',px,'#ffffff',RED,30,24);
pend(M('ANTES DE DECOLAR,',54),44.2,-8.7,-1,T.v1-.1,-.01);pend(G('ALGUÉM EXPLICA',116),40.3,-9.05,-1,T.v1-.06,.008);pend(M('O QUE FAZER NA',54),36.6,-9.4,.8,T.v1-.02,-.006);pend(V('TURBULÊNCIA',116),32.7,-9.75,1.35,T.v1+.02,.012);
pend(M('NA CRISE DO'),42.6,-8.8,4.75,7.65,-.012);pend(V('BORDERLINE,',172),37.5,-9.2,5.0,7.68,.012);pend(G('NINGUÉM TE EXPLICOU.',94),32.1,-9.65,5.9,7.7,-.008);
pend(M('VOCÊ',72),42.6,-8.9,7.85,11.95,.008);
const verbos=['EXPLICA.','PROMETE.','GRITA.','PEDE DESCULPA.'].map((v,i)=>{const p=pend(V(v,i===3?128:168),36.9,-9.45,i?99:7.95,12.0,0);p.verbo=i;return p});
pend(placa('PROTOCOLO 7 DIAS','Anton',128,RED,CR,30,22),43.2,-9.2,12.75,T.v3,.006);pend(M('UM PROCEDIMENTO POR DIA',42),39.1,-9.6,13.1,T.v3+.05,-.006);
pend(M('A PRÓXIMA CRISE PODE VIR.',44),43.0,-8.8,19.75,T.fecha,-.008);pend(G('VOCÊ VAI SABER',124),38.6,-9.2,20.5,T.fecha,.008);pend(V('POR ONDE COMEÇAR.',104),33.4,-9.65,21.0,T.fecha,-.008);
/* sete quadros */
q3();const PAIN=PAINEIS.slice();const paineis=[];
for(let i=0;i<7;i++){const p=PAIN[i],w=p.w+16,h=p.h+16;const c=cartao(acaba(await svgC(`<g transform="translate(${-p.x+8} ${-p.y+8})">${p.svg}</g>`,0,0,w,h,2.4),0),w/U,h/U,.22);livro.add(c);
  const k=1.17;paineis.push({c,w,x:wx(p.x+p.w/2)*k,y:36.6-(p.y+p.h/2-470)/U*k,k})}
/* capa */
const cap=g('translate(0 0)',`<rect width="1152" height="1692" fill="#D61F1F"/><rect x="34" y="34" width="1084" height="1624" rx="26" fill="none" stroke="#F0D9A8" stroke-width="7"/>`+g('translate(576 806) scale(.92)',janela(0,0,1,'amanhecer'))+g('translate(812 640) rotate(-6) scale(1.25)',o('M-96,-8 L96,-40 L-34,46 L-40,14Z','#FFFFFF',6)+o('M-40,14 L96,-40 L-22,20 L-34,46Z','#DCE6EC',6))+l('M250,900 C330,800 430,900 520,800 S640,700 700,664',7,'#FFFFFF','stroke-dasharray="4 26"')
 +`<text x="576" y="258" text-anchor="middle" font-family="Anton" font-size="150" fill="#fff" textLength="900" lengthAdjust="spacingAndGlyphs">PROTOCOLO 7 DIAS</text><text x="576" y="340" text-anchor="middle" font-family="Mont" font-size="43" fill="#F6E3B6">PARA QUEM CONVIVE COM BORDERLINE</text>`
 +`<text x="576" y="1160" text-anchor="middle" font-family="Mont" font-size="60" fill="#fff">${FINAL}</text><rect x="256" y="1192" width="640" height="240" rx="16" fill="${CR}"/><text x="576" y="1362" text-anchor="middle" font-family="Anton" font-size="158" fill="${RED}">COMEÇAR</text>`
 +`<text x="576" y="1506" text-anchor="middle" font-family="Mont" font-size="32" fill="#F6E3B6">Dr. Fabio Schmidt, médico, CRM-SP 183549</text>`);
{const m=pag(PW+1.4,PH+1.4,mat('#fff',{map:tex(acaba(await svgC(cap,0,0,1152,1692,1.7),0))}));m.rotation.y=Math.PI;m.rotation.z=Math.PI;m.position.set(0,PH/2+.5,-1.27);fundo.add(m)}
/* ---------- luz e câmera ---------- */
const key=new THREE.DirectionalLight('#FFE4C2',3.75),dome=new THREE.DirectionalLight('#DCE8F4',1.7),amb=new THREE.AmbientLight('#FFF1DE',.62);
for(const [L,m] of [[key,1536],[dome,768]]){L.castShadow=true;L.shadow.mapSize.set(m,m);const k=L.shadow.camera;k.left=-34;k.right=34;k.top=38;k.bottom=-30;k.near=1;k.far=200;L.shadow.bias=-.0008;L.shadow.normalBias=.03;L.shadow.radius=2.4;scene.add(L,L.target);L.target.position.set(0,18,0)}
scene.add(amb);
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setSize(W,H);document.body.appendChild(R.domElement);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.toneMapping=THREE.NoToneMapping;R.autoClear=false;
const A=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType}),AC=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,depthBuffer:false});
const cam=new THREE.PerspectiveCamera(36,W/H,4,400),alvo=new THREE.Vector3();
const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),qs=new THREE.Scene();qs.add(quad);const qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
const add=new THREE.ShaderMaterial({uniforms:{t:{value:A.texture},k:{value:1/N}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 v;uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(texture2D(t,v).rgb*k,1.);}',blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,depthTest:false,depthWrite:false});
const fimM=new THREE.ShaderMaterial({uniforms:{t:{value:AC.texture}},vertexShader:add.vertexShader,fragmentShader:'varying vec2 v;uniform sampler2D t;void main(){vec3 c=texture2D(t,v).rgb;c=c/(1.+max(vec3(0.),c-.8));float d=distance(v,vec2(.5,.52));c*=1.-.5*smoothstep(.44,.85,d);c=pow(clamp(c,0.,1.),vec3(1./2.2));c=mix(c,c*c*(3.-2.*c),.18);gl_FragColor=vec4(c,1.);}',depthTest:false});
// câmera: [t, x,y,z, alvo x,y,z]
const CAM=[[0,-4,32,91,.6,21.0,-3],[1.9,-2,33,94,.3,20.9,-3],[4,1,35,96,0,20.6,-3],[4.8,3,36,97,0,20.6,-3],[8,6,33,92,0,21.2,-3],[10,-2,32,89,0,21.4,-3],[11.9,-5,32,87,0,21.6,-3],[13,0,34,96,0,21.4,-3],[17.9,2,32,95,0,21.6,-3],[19,0,34,97,0,20.8,-3],[20,-5,34,95,0,20.6,-3],[23.6,4,34,93,0,21,-3],[24.75,0,99,42,0,0,12.2],[28,0,95,40,0,0,12.2]];
function camera(t){let i=0;while(i<CAM.length-2&&t>=CAM[i+1][0])i++;const a=CAM[i],b=CAM[i+1],k=cl((t-a[0])/(b[0]-a[0]));
  const P=j=>CAM[Math.min(CAM.length-1,Math.max(0,j))];const v=n=>{const p0=P(i-1),p3=P(i+2),h=b[0]-a[0];const m=(x,y,z)=>{if(y===a){}const d1=(y[n]-x[n])/Math.max(.01,y[0]-x[0]),d2=(z[n]-y[n])/Math.max(.01,z[0]-y[0]);return d1*d2<=0?0:2*d1*d2/(d1+d2)};const m0=i===0?0:m(p0,a,b),m1=i+2>=CAM.length?0:m(a,b,p3);const k2=k*k,k3=k2*k;return (2*k3-3*k2+1)*a[n]+(k3-2*k2+k)*h*m0+(-2*k3+3*k2)*b[n]+(k3-k2)*h*m1};
  return [1,2,3,4,5,6].map(v)}
/* ---------- estado num instante ---------- */
const VIR=[[T.v1,1,2],[T.v2,2,3],[T.v3,3,4]];const ENT={1:-.62,2:T.v1+.68,3:T.v2+.68,4:T.v3+.68},SAI={1:T.v1-.1,2:T.v2-.08,3:T.v3,4:T.fecha-.05};
function estado(t){
  const tr=tremor(t);
  livro.position.set(ru(t,1)*.22*tr,Math.abs(ru(t,2))*.18*tr,0);livro.rotation.set(0,ru(t,3)*.006*tr,ru(t,4)*.016*tr);
  // páginas
  folha.visible=false;let cn=cena(t);
  for(const [v,a,b] of VIR)if(t>=v&&t<v+.8){const k=seg(t,v+.05,.75);const e=k<.5?2*k*k:1-((-2*k+2)**2)/2;folha.visible=true;folha.rotation.x=e*Math.PI/2*.998;aba.rotation.x=ss(cl((k-.12)/.7))*Math.PI*.985;mF.map=tp[a];mV.map=tc[b];mCr.map=tc[b];mP.map=tp[b];mC.map=tc[a];mF.needsUpdate=mV.needsUpdate=mCr.needsUpdate=!mF._ok;mF._ok=1;cn=0}
  if(cn){mP.map=tp[cn];mC.map=tc[cn]}
  const fe=seg(t,T.fecha+.12,.85),fk=fe<.5?4*fe**3:1-((-2*fe+2)**3)/2;fundo.rotation.x=fk*Math.PI/2;fundo.position.y=mix(-1,.55,fk);base.scale.z=mix(1,PH/PD,ss(cl(fk*1.4-.4)));base.position.z=(1-base.scale.z)*Z0;
  // peças de pé
  for(const p of pecas){const e=ENT[p.cena]+p.ordem*.07,s=SAI[p.cena]+(3-p.ordem)*.012;let k=back(seg(t,e,.5),2.1);if(t>s)k=1-ei(seg(t,s,.24));p.p.visible=k>(t>s?.08:.1);
    if(p.tipo==='mesa'){p.p.scale.y=Math.max(.01,k)}else p.p.rotation.x=(1-k)*Math.PI/2}
  for(const o of pecas)if(o.base)o.p.position.y=8.95*mesas[o.cena].scale.y;
  // comissária
  {const f=t>.4&&t<3.4&&Math.floor(t*7)%2,pi=t>2.62&&t<2.76||t>3.7&&t<3.82;com.obj.setTex(pi?comT.p:t>1.9&&t<2.5?comT.b:f?comT.f:comT.a);com.obj.rotation.z=Math.sin(t*2.1)*.012+ru(t,9)*.02*tr}
  // mãe e filha
  {const q=Math.floor(t*6)%2,bl=(a)=>((t+a)%2.3)<.12;let m,f;
   if(t<8){m=bl(.5)?'medoP':'medo';f=bl(1.4)?'medoP':t>6.4?'medo2':'medo'}else if(t<9){m=q?'ex1':'ex2';f='medo2'}else if(t<10){m=q?'pr1':'pr2';f='medo'}else if(t<11){m=q?'gr1':'gr2';f=q?'ouv':'ouv2'}else{m=t%1<.5?'de1':'de2';f='longe'}
   gente.mae2.obj.setTex(PT.mae[m]);gente.filha2.obj.setTex(PT.filha[f]);
   const s=t>22.2;gente.mae4.obj.setTex(PT.mae[t>20.6&&t<21.7&&q?'peF':bl(.2)?'peP':s?'se':'pe']);gente.filha4.obj.setTex(PT.filha[t<21.4?'cop2':t<22.4?'cop':bl(.9)?'cop':'copS']);
   for(const [k,a,am] of [['mae2',1,1],['filha2',2,1],['mae4',1,.6],['filha4',2,1.2]]){const o=gente[k];o.obj.rotation.z=Math.sin(t*1.7+a*2)*.008+ru(t,10+a)*.024*tr*am;o.obj.position.y=o.y+Math.abs(ru(t,14+a))*.16*tr}
   if(t>=10&&t<11)gente.mae2.obj.position.x=gente.mae2.x+back(seg(t,10,.2))*.9;else gente.mae2.obj.position.x=gente.mae2.x+(t>=11&&t<12.2?.9*(1-ss(seg(t,11,.3))):0)}
  xic.forEach((o,i)=>{const j=Math.max(0,ru(t,20+i))*tr;const h=t<8?.9*back(seg(t,5.3,.25),3)*(1-ss(seg(t,7.5,.4)))+j*1.6:t>9.98&&t<11?1.7*back(seg(t,10,.16),3)*(1-ss(seg(t,10.7,.25)))+j*.8:j*.5;o.obj.setTex(h>.75?o.cg:o.sg);o.obj.position.y=o.y-1.72+Math.min(2.3,h);o.obj.rotation.z=o.rz0*cl(h*1.2)+ru(t*.6,22+i)*.14*tr});
  vasos[0].obj.rotation.z=ru(t*.7,31)*.12*tr;vasos[1].obj.rotation.z=ru(t*.7,32)*.06*tr+Math.sin(t*1.9)*.015;cartM.obj.rotation.z=.05+Math.sin(t*1.6)*.006;
  // soltas
  for(const s of soltas)s.ob.visible=false;const pos=(s,x,y,z,rz=0,k=1)=>{s.ob.visible=k>.01;s.ob.position.set(x,y,z);s.ob.rotation.set(0,0,rz);s.ob.scale.setScalar(Math.max(.01,k))};
  if(t>4.9&&t<12.08)nuv.forEach((s,i)=>{const a=back(seg(t,4.95+i*.1,.5),1.4),sa=ei(seg(t,11.8,.28));pos(s,s.x+Math.sin(t*1.3+i)*.25+ru(t,40+i)*.2*tr,s.y+(1-a)*26+sa*30,s.z,s.rz+Math.sin(t*1.6+i)*.03)});
  {const lig=t>5.45&&t<12&&(t<6.4||t>10&&t<10.9);if(lig){const a=back(seg(t,t>9?10:5.45,.14),2.5);pos(rai,rai.x,rai.y,rai.z,rai.rz+ru(t,44)*.05,a*(1-seg(t,t>9?10.75:6.25,.14)))}}
  if(t>19.5&&t<24.1)nuvB.forEach((s,i)=>{const a=back(seg(t,19.9+i*.12,.6),1.2),sa=ei(seg(t,T.fecha-.1,.28));pos(s,s.x+(i?1:-1)*eo(seg(t,20.6,3.2))*1.1,s.y+(1-a)*26+sa*30,s.z,Math.sin(t*1.2+i)*.03)});
  if(t<4.05){const k=seg(t,.2,3.8);pos(avi,mix(-14,13,k),mix(25.5,28.4,k)+Math.sin(t*2.4)*.5+ru(t,46)*.5*tr,-7.6,.06+Math.sin(t*2.4+1)*.08+ru(t,47)*.1*tr,.62*(1-seg(t,3.85,.15)))}
  const bb=[['explica',8.1,9],['promete',9.05,10],['grita',10.02,11],['desculpa',11.05,12]];for(const [k,a,b] of bb)if(t>=a&&t<b+.02)pos(bal[k],1.7+(k==='desculpa'?.2:0)+ru(t,50)*.15*tr,k==='desculpa'?26.0:26.6,-1.6,Math.sin(t*3)*.03+(k==='grita'?ru(t,51)*.06:0),back(seg(t,a,.22),2.4)*(1-seg(t,b-.12,.12)));
  if(t>20.65&&t<23.8)pos(bal.presenca,1.7,26.0,-1.6,Math.sin(t*2)*.02,back(seg(t,20.65,.3),2)*(1-seg(t,22.6,.2)));
  // letreiros
  for(const p of placas){let y,r=p.rz;const a=t-p.t0;if(p.verbo!==undefined){const i=p.verbo,t0=8+i,t1=9+i;p.g.visible=t>=(i?t0-.08:p.t0)&&t<(i<3?t1-.08:12.45);const kin=i?back(seg(t,t0-.08,.26),2.2):1,kout=i<3?seg(t,t1-.16,.08):0;p.cv.rotation.x=(1-kin)*-1.5+kout*1.5;y=p.y+(i?0:28*(1-mola(a*1.15,8,7.5)));if(t>p.t1)y+=ei(seg(t,p.t1,.4))*30;r=.012*Math.sin(t*5+i)+ru(t,60)*.02*tr;if(i===2&&t>10)p.cv.scale.setScalar(1+.12*back(seg(t,9.95,.25),3));}
    else{p.g.visible=a>0&&t<p.t1+.42;y=p.y+28*(1-(p.t0<0?1:mola(a*1.15,8,7.5)));if(t>p.t1)y+=ei(seg(t,p.t1,.4))*32;r+=Math.sin(t*2.3+p.y)*.007+Math.sin(a*8)*.03*Math.exp(-Math.max(0,a)*3)+ru(t,p.y)*.018*tr}
    p.g.position.set(ru(t,p.y+1)*.18*tr,y,p.z);p.g.rotation.z=r}
  // sete quadros: cada um cresce na frente e vai para o lugar
  paineis.forEach((p,i)=>{const a=T.p0+i*T.pd,k=t-a;p.c.visible=k>0&&t<T.v3+.08;if(!p.c.visible)return;const ent=back(seg(k,0,.24),1.6),vo=ss(seg(k,T.pd-.12,.36));const gr=i===6?1.02:2.02;
    const x0=0,y0=22.5-(1-ent)*34,z0=16,sai=ei(seg(t,T.v3-.36+.02*(6-i),.26));p.c.position.set(mix(x0,p.x,vo),mix(y0,p.y,vo)-sai*46,mix(z0,-9.7+(k<T.pd+.3?.3:0),vo)+Math.sin(vo*Math.PI)*2.5);p.c.scale.setScalar(mix(gr,p.k,vo));p.c.rotation.set(0,Math.sin(vo*Math.PI)*.25*(p.x>1?1:p.x<-1?-1:.4),mix(.05*Math.cos(k*9)*Math.exp(-k*4)*(i%2?1:-1),(i%2?1:-1)*.006,vo))});
  // luz
  const fl=(t>5.45&&t<5.53||t>5.62&&t<5.68||t>10.02&&t<10.1)?1.45:1;const manha=seg(t,20.4,2);key.intensity=3.75*fl*(1+manha*.06);
  const v=camera(t);cam.position.set(v[0]+ru(t,70)*.12*tr,v[1]+ru(t,71)*.12*tr,v[2]);alvo.set(v[3],v[4],v[5]);
}
const J=[[-.125,-.375],[.375,-.125],[.125,.375],[-.375,.125]],K=[[-6,-2],[6,2],[-2,6],[2,-6]],DM=[[-52,72,46],[56,66,40],[-14,92,34],[18,58,84]];
window.quadro=t=>{estado(t);cam.lookAt(alvo);cam.updateMatrixWorld();scene.updateMatrixWorld();
  R.setRenderTarget(AC);R.setClearColor(0,1);R.clear();
  for(let i=0;i<N;i++){key.position.set(-40+K[i][0],58+K[i][1],72);dome.position.set(...DM[i]);cam.setViewOffset(W,H,J[i][0],J[i][1],W,H);R.setRenderTarget(A);R.setClearColor('#3A4B45',1);R.clear();R.render(scene,cam);quad.material=add;add.uniforms.k.value=1/N;R.setRenderTarget(AC);R.render(qs,qc)}
  R.setRenderTarget(null);quad.material=fimM;R.clear();R.render(qs,qc)};
window.jpg=async(t,q=.95)=>{window.quadro(t);const b=await new Promise(r=>R.domElement.toBlob(r,'image/jpeg',q));const u=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));return btoa(s)};
document.body.dataset.ok=1;
// conferência: caixa em pixels de cada letreiro e quadro num instante
window.medir=t=>{estado(t);cam.lookAt(alvo);cam.updateMatrixWorld();cam.clearViewOffset();cam.updateProjectionMatrix();scene.updateMatrixWorld();const o=[];
  const cx=(m,n)=>{const p=m.children[0].geometry.parameters,v=new THREE.Vector3();let a=[1e9,1e9,-1e9,-1e9];for(const s of [-1,1])for(const u of [-1,1]){v.set(s*p.width/2,u*p.height/2,0).applyMatrix4(m.matrixWorld).project(cam);const x=(v.x+1)*540,y=(1-v.y)*960;a=[Math.min(a[0],x),Math.min(a[1],y),Math.max(a[2],x),Math.max(a[3],y)]}o.push([n,...a.map(Math.round)])};
  placas.forEach((p,i)=>p.g.visible&&cx(p.cv,'placa'+i));paineis.forEach((p,i)=>p.c.visible&&cx(p.c,'quadro'+(i+1)));return o};
