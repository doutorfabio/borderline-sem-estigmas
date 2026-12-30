// Ilustração em SVG do anúncio Cartão de segurança (Protocolo 7 Dias). 1080x1920.
const INK='#1C2B45', RED='#CC0000', W='#FFFFFF', LW=7;
const o=(d,f,w=LW,x='')=>`<path d="${d}" fill="${f}" stroke="${INK}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" ${x}/>`;
const l=(d,w=LW,c=INK,x='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" ${x}/>`;
const f=(d,c,x='')=>`<path d="${d}" fill="${c}" ${x}/>`;
const rr=(x,y,w,h,r,c,sw=LW,e='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${c}" stroke="${INK}" stroke-width="${sw}" ${e}/>`;
const c=(x,y,r,col,sw=LW,e='')=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${col}" stroke="${INK}" stroke-width="${sw}" ${e}/>`;
const g=(t,s)=>`<g transform="${t}">${s}</g>`;
// membro: traço grosso com contorno
const limb=(d,col,w=56)=>l(d,w+LW*2)+l(d,w,col);
const braco=(d,col,x)=>limb(d,col,56)+`<ellipse cx="${x}" cy="210" rx="38" ry="42" fill="${col}"/>`;
const arrow=(d,hx,hy,ang,w=16)=>l(d,w+10,W)+l(d,w,RED)+g(`translate(${hx} ${hy}) rotate(${ang})`,`<path d="M-6,-30 L42,0 L-6,30 Z" fill="${RED}" stroke="${W}" stroke-width="5" stroke-linejoin="round"/>`);

const SK={mae:['#E9B48F','#D59A73'],filha:['#EDBE9B','#DAA47E'],com:['#B97B52','#A06641']};
const mood={
  calmo:{b:['M-46,-26 Q-32,-35 -18,-28','M18,-28 Q32,-35 46,-26'],m:l('M-20,56 Q0,70 20,56',6),e:1},
  medo:{b:['M-48,-26 Q-34,-42 -16,-42','M16,-42 Q34,-42 48,-26'],m:l('M-19,66 Q0,46 19,66',6),e:1.15,w:1},
  presente:{b:['M-46,-28 Q-32,-36 -18,-32','M18,-32 Q32,-36 46,-28'],m:l('M-15,58 Q0,64 15,58',6),e:1},
  alivio:{b:['M-46,-24 Q-32,-32 -18,-30','M18,-30 Q32,-32 46,-24'],m:l('M-15,59 Q0,62 15,59',6),e:0}
};
function face(sk,m,look=[0,0]){const M=mood[m];const [a,b]=SK[sk];
  const eye=x=>M.e===0?l(`M${x-12},4 Q${x},14 ${x+12},4`,6)
    :!M.w?`<ellipse cx="${x+look[0]*7}" cy="${3+look[1]*5}" rx="8.5" ry="10.5" fill="${INK}"/><circle cx="${x+look[0]*7+3}" cy="${look[1]*5-1}" r="2.6" fill="#fff"/>`
    :`<ellipse cx="${x}" cy="2" rx="${13*M.e}" ry="${13*M.e}" fill="#fff" stroke="${INK}" stroke-width="4"/><circle cx="${x+look[0]*5}" cy="${2+look[1]*4}" r="7" fill="${INK}"/>`;
  return c(-72,10,17,a,6)+c(72,10,17,a,6)
   +o('M-70,-34 C-74,42 -44,94 0,96 C44,94 74,42 70,-34 C66,-104 -66,-104 -70,-34Z',a)
   +g(`translate(${look[0]*6} ${look[1]*3})`,eye(-31)+eye(31)+l('M0,14 Q9,32 -3,34',5,b)+M.m
   +(sk==='mae'?l('M-37,36 Q-42,52 -34,62',4,b)+l('M37,36 Q42,52 34,62',4,b):''));
}
// cabelos: [atrás, na frente]
const HAIR={
 mae:[()=>o('M-84,-20 C-108,50 -98,112 -66,120 L66,120 C98,112 108,50 84,-20 C80,-120 -80,-120 -84,-20Z','#7B4A36'),
      ()=>o('M-76,20 C-92,-60 -62,-116 6,-114 C70,-112 92,-60 76,20 C70,-14 56,-50 22,-72 C-4,-50 -58,-44 -76,20Z','#7B4A36')+l('M20,-62 C34,-78 40,-92 36,-106',9,'#D9D2CB')+l('M34,-55 C50,-70 56,-82 56,-92',6,'#D9D2CB')],
 filha:[()=>o('M-82,-20 C-104,80 -112,190 -92,236 L92,236 C112,190 104,80 82,-20 C80,-122 -80,-122 -82,-20Z','#33313F'),
      ()=>o('M-76,30 C-90,-60 -62,-118 0,-116 C62,-118 90,-60 76,30 C72,0 68,-30 60,-48 C30,-42 -30,-42 -60,-48 C-68,-30 -72,0 -76,30Z','#33313F')+l('M-22,-48 C-24,-64 -18,-78 -8,-90',5,'#5C596E')+l('M26,-48 C28,-62 24,-76 16,-88',5,'#5C596E')],
 com:[()=>c(0,-122,38,'#2A2226')+o('M-78,0 C-92,-60 -66,-112 0,-112 C66,-112 92,-60 78,0Z','#2A2226'),
      ()=>o('M-74,6 C-88,-66 -56,-114 0,-112 C56,-114 88,-66 74,6 C66,-34 40,-66 -8,-70 C-38,-64 -64,-40 -74,6Z','#2A2226')]
};
function head(sk,m,look,rot=0){return g(`rotate(${rot} 0 90)`,face(sk,m,look)+HAIR[sk][1]()+g(`translate(${look[0]*6} ${look[1]*3})`,mood[m].b.map(d=>l(d,7,sk==='filha'?'#11121C':INK)).join('')))}
function torso(sk,shirt,shade,extra=''){const [a,b]=SK[sk];
  return o('M-32,70 L-32,150 L32,150 L32,70Z',a,LW)+f('M-28,92 C-10,112 14,112 28,92 L28,112 C10,128 -12,126 -28,112Z',b)
  +o('M-38,134 C-70,150 -122,154 -138,204 C-150,260 -146,380 -142,470 L142,470 C146,380 150,260 138,204 C122,154 70,150 38,134 C22,162 -22,162 -38,134Z',shirt)
  +f('M96,240 C104,320 100,400 98,466 L138,466 C142,380 146,280 134,214Z',shade)+extra}
const hand=(x,y,sk,rot=0)=>g(`translate(${x} ${y}) rotate(${rot})`,o('M-34,14 C-40,-18 -20,-30 4,-28 C30,-28 42,-10 38,14 C34,30 -28,30 -34,14Z',SK[sk][0],6)+l('M-10,24 L-8,6',4)+l('M8,25 L9,7',4)+l('M24,22 L24,8',4));

// janela oval de avião. vista: ceu | noite | amanhecer
function janela(cx,cy,s,vista,cortina=false){
  const V={ceu:['#8CCBE6','#fff'],noite:['#33507C','#5D7BA8'],amanhecer:['#F7C98B','#FFE9C9']}[vista];
  const id='j'+vista+cx;
  let v=`<rect x="-150" y="-215" width="300" height="430" fill="${V[0]}"/>`;
  const nuvem=(x,y,k)=>g(`translate(${x} ${y}) scale(${k})`,f('M-90,30 C-110,-10 -60,-34 -40,-18 C-26,-60 34,-56 40,-16 C74,-34 108,0 88,30Z',V[1]));
  if(vista==='ceu') v+=nuvem(-60,-96,.8)+nuvem(80,20,.7)+nuvem(-80,190,1.3)+nuvem(70,205,1.3)+o('M-150,92 L70,52 L96,20 L108,22 L98,64 L-150,150Z','#E9EEF1',6)+f('M70,52 L96,20 L108,22 L98,64Z',RED);
  if(vista==='noite') v+=nuvem(-50,-70,.95)+nuvem(80,40,1.05)+nuvem(-60,150,1.1)+o('M46,-40 L2,44 L36,42 L10,128 L88,22 L48,26 L82,-40Z','#F5B82E',6);
  if(vista==='amanhecer') v+=`<circle cx="20" cy="70" r="74" fill="#F08A3C"/>`+nuvem(-80,140,1.2)+nuvem(80,165,1.2)+nuvem(-70,-90,.6);
  return g(`translate(${cx} ${cy}) scale(${s})`,
   rr(-190,-255,380,510,170,'#F7F8F7')+`<clipPath id="${id}"><rect x="-146" y="-211" width="292" height="422" rx="128"/></clipPath><g clip-path="url(#${id})">${v}</g>`
   +rr(-146,-211,292,422,128,'none')+l('M-168,-60 C-168,-170 -120,-228 -40,-232',6,'#CBD5D8'));
}
// poltrona de avião vista de frente
function poltrona(cx,y,col,shade){return g(`translate(${cx} ${y})`,
  o('M-172,60 C-180,-60 -130,-92 0,-92 C130,-92 180,-60 172,60 L196,800 L-196,800Z',col)
  +f('M128,-64 C172,-40 170,40 170,80 L190,796 L146,796Z',shade)
  +o('M-118,-90 C-60,-98 60,-98 118,-90 L112,42 C60,52 -60,52 -112,42Z',W)
  +l('M-112,20 C-60,30 60,30 112,20',4,'#CBD5D8'))}
const treme=(x,y,h,lado)=>l(`M${x},${y} q${lado*12},${h/6} 0,${h/3} q${-lado*12},${h/6} 0,${h/3} q${lado*12},${h/6} 0,${h/3}`,7,INK);
function xicara(x,y,rot,col,cafe=true){return g(`translate(${x} ${y}) rotate(${rot})`,
  o('M44,-22 C92,-34 92,34 38,26',  'none',LW+9)+l('M44,-22 C92,-34 92,34 38,26',8,col)
  +o('M-52,-46 L52,-46 C52,20 34,46 0,46 C-34,46 -52,20 -52,-46Z',col)
  +`<ellipse cx="0" cy="-46" rx="52" ry="14" fill="${cafe?'#5A3625':'#fff'}" stroke="${INK}" stroke-width="${LW}"/>`)}
const gota=(x,y,r,rot=0)=>g(`translate(${x} ${y}) rotate(${rot})`,o(`M0,${-r*1.7} C${r},${-r*.4} ${r},${r} 0,${r} C${-r},${r} ${-r},${-r*.4} 0,${-r*1.7}Z`,'#5A3625',5));

/* ---------- textos ---------- */
const _ctx=document.createElement('canvas').getContext('2d');
const larg=(t,fam,z)=>{_ctx.font=(fam==='Mont'?'800 ':'400 ')+z+'px '+fam;return _ctx.measureText(t).width};
// linhas: [texto, tamanho máximo, tipo: 'p' pequena | 'g' grande | 'r' faixa vermelha]; largura máxima 756 (margem de 15%)
function pilha(y,linhas,cor=INK,gap=26){let s='';for(const [t,max,k] of linhas){
  const fam=k==='p'?'Mont':'Anton',lim=k==='r'?700:756;let z=max;const w=larg(t,fam,100);z=Math.min(max,lim/w*100);
  const cap=z*(k==='p'?.7:.865),ac=/[ÁÉÍÓÚÂÊÔÃÕ]/.test(t)?z*(k==='p'?.2:.2):0,ced=/Ç|,/.test(t)?z*.14:0,W0=w*z/100;
  if(k==='r'){const pad=22,h=pad*2+cap+ac+ced*.6;s+=`<rect x="${540-W0/2-28}" y="${y}" width="${W0+56}" height="${h}" rx="10" fill="${RED}"/>`;
    s+=T(540,y+pad+ac+cap,t,z,W);y+=h+gap}
  else{y+=ac;s+=T(540,y+cap,t,z,cor,k==='p');y+=cap+gap+ced*.5+(k==='g'?8:0)}}
  return s}
const T=(x,y,t,z,cor,m)=>`<text x="${x}" y="${y}" text-anchor="middle" font-family="${m?'Mont':'Anton'}" font-size="${z}" fill="${cor}" class="txt">${t}</text>`;

/* ---------- quadros ---------- */
function q1(){
  let s=`<rect width="1080" height="1920" fill="#DCE8EC"/>`;
  s+=f('M0,0 H1080 V205 C760,232 320,232 0,205Z','#F3F7F8')+l('M0,205 C320,232 760,232 1080,205',LW)+l('M360,0 V222',5,'#CBD5D8')+l('M720,0 V222',5,'#CBD5D8');
  s+=f('M0,1330 H1080 V1920 H0Z','#C6D6DC')+l('M0,1330 H1080',5,'#A9BEC6');
  s+=janela(285,1035,1.0,'ceu');
  // comissária
  const P=`${HAIR.com[0]()}${torso('com','#27416B','#1D3254',
     o('M-38,134 L0,214 L38,134 L52,150 L10,258 L-10,258 L-52,150Z','#fff',6)+o('M-34,132 C-14,160 14,160 34,132 L40,154 C16,184 -16,184 -40,154Z',RED,6)+o('M22,166 L54,210 L26,222 L8,180Z',RED,6))}${head('com','calmo',[-.5,.2],-3)}`;
  s+=g('translate(748 965) scale(1.08)',P
    +braco('M-118,214 C-150,300 -148,350 -112,398','#27416B',-101)+braco('M118,214 C152,300 150,350 116,398','#27416B',101)
    +g('translate(0 380) rotate(-3)',cartaoAberto())
    +hand(-150,418,'com',70)+hand(150,404,'com',-70));
  // encostos em primeiro plano
  const enc=(x,k)=>g(`translate(${x} 1610) scale(${k})`,o('M-230,420 L-216,60 C-214,-50 -160,-78 0,-78 C160,-78 214,-50 216,60 L230,420Z','#3F6C9B')+f('M150,-62 C196,-44 200,10 204,60 L218,420 L170,420Z','#31577F')+o('M-130,-78 C-60,-86 60,-86 130,-78 L124,70 C60,80 -60,80 -124,70Z',W)+l('M-124,46 C-60,56 60,56 124,46',4,'#CBD5D8'));
  s+=enc(120,1)+enc(960,1)+enc(540,1.08);
  s+=pilha(268,[['ANTES DE DECOLAR,',60,'p'],['ALGUÉM EXPLICA',140,'g'],['O QUE FAZER NA',60,'p'],['TURBULÊNCIA',124,'r']],INK,24);
  return s;
}
function cartaoAberto(){ // frente do cartão, visto na mão da comissária
  let s=o('M-150,-104 L0,-90 L150,-104 L150,112 L0,126 L-150,112Z',W)+l('M0,-90 V126',5);
  s+=f('M-146,-100 L0,-86 L146,-100 V-62 L0,-48 L-146,-62Z',RED);
  const m=(x,y,k)=>g(`translate(${x} ${y}) scale(${k})`,c(0,0,26,'#EDBE9B',7)+o('M-50,82 C-50,34 50,34 50,82Z','#8CCBE6',7));
  s+=m(-104,0,.62)+m(-44,6,.62)+m(44,6,.62)+m(104,0,.62)+l('M-128,74 L-22,82',7,'#A9BEC6')+l('M22,82 L128,74',7,'#A9BEC6')+l('M-128,94 L-60,99',7,'#A9BEC6')+l('M22,102 L90,96',7,'#A9BEC6');
  return s;
}
function mesaBase(pal,vista){
  let s=`<rect x="-100" y="-100" width="1280" height="2120" fill="${pal.parede}"/>`;
  // azulejos
  s+=`<g opacity=".55">`; for(let y=880;y<1500;y+=104) s+=l(`M-100,${y} H1180`,5,pal.junta); for(let r=0,y=880;y<1500;y+=104,r++) for(let x=-80+(r%2)*70;x<1200;x+=140) s+=l(`M${x},${y} V${y+104}`,5,pal.junta); s+='</g>'+l('M-100,872 H1180',12,pal.faixa);
  return s;
}
function pessoasMesa(m){
  let s='';
  s+=poltrona(272,1010,'#3F6C9B','#31577F')+poltrona(808,1010,'#3F6C9B','#31577F');
  s+=m;
  return s;
}
function mesaTampo(cor,sombra){return o('M60,1470 H1020 L1180,1740 H-100Z',cor)+[1530,1600,1675].map(y=>l(`M${60-(y-1470)*.55},${y} H${1020+(y-1470)*.55}`,4,'#B27743')).join('')+o('M-100,1740 H1180 V2020 H-100Z',sombra)
  +[60,250,440,640,830,1020].map(x=>l(`M${x},1765 C${x+14},1800 ${x-10},1850 ${x+6},2000`,5,'#00000022')).join('')}
const vaso=(x,y,rot)=>g(`translate(${x} ${y}) rotate(${rot})`,l('M0,-60 C-6,-110 -34,-130 -50,-136',7,'#3E7A4E')+l('M0,-60 C4,-120 26,-146 46,-152',7,'#3E7A4E')+l('M0,-60 V-150',7,'#3E7A4E')+[[-54,-138],[48,-156],[0,-166]].map(([a,b])=>c(a,b,20,'#F5B82E',6)+c(a,b,6,'#B5651D',0)).join('')+o('M-34,-66 H34 L26,40 H-26Z','#E27D60'));

function q2(){
  let s=mesaBase({parede:'#F7DFA6',junta:'#E3C27E',faixa:'#D9A441'},'noite');
  s+=g('rotate(0)',janela(540,925,.62,'noite'));
  // quadros tortos
  const mae=g('translate(272 1130) rotate(-5) scale(1.04)',HAIR.mae[0]()+torso('mae','#D96C4F','#BC5439',o('M-36,138 C-16,166 16,166 36,138 L44,152 C18,186 -18,186 -44,152Z','#F3E3D3',6))+head('mae','medo',[.9,.1],3));
  const bmae=g('translate(272 1130) rotate(-5) scale(1.04)',braco('M-118,214 C-166,280 -168,330 -138,374','#D96C4F',-101)+braco('M118,214 C158,270 170,318 150,362','#D96C4F',101)+hand(-134,392,'mae',10)+hand(148,380,'mae',-4));
  const filha=g('translate(808 1130) rotate(5) scale(1.04)',HAIR.filha[0]()+torso('filha','#4E9C93','#3C807A',l('M-20,150 C-24,200 -18,220 -22,244',6,W)+l('M20,150 C24,200 18,220 22,250',6,W))+head('filha','medo',[-.3,.6],-4));
  const bfilha=g('translate(808 1130) rotate(5) scale(1.04)',braco('M-118,214 C-168,270 -172,320 -146,364','#4E9C93',-101)+braco('M118,214 C160,280 166,330 138,376','#4E9C93',101)+hand(-142,382,'filha',4)+hand(134,394,'filha',-10));
  s+=pessoasMesa(mae+filha);
  s+=mesaTampo('#C98B55','#F3EFE6')+bmae+bfilha;
  s+=mesaCoisas();
  s+=pilha(268,[['NA CRISE DO',62,'p'],['BORDERLINE,',190,'r'],['NINGUÉM TE EXPLICOU.',110,'g']],INK,24);
  return s;
}
const sombra=(x,y,w)=>`<ellipse cx="${x}" cy="${y}" rx="${w}" ry="13" fill="#8A5A30" opacity=".55"/>`;
function mesaCoisas(){
  return sombra(330,1690,70)+xicara(330,1610,-18,'#fff')+gota(262,1532,12,-24)+gota(312,1500,15,-8)+gota(370,1530,11,18)
   +sombra(760,1690,70)+xicara(760,1604,16,'#fff')+gota(704,1518,12,-18)+gota(762,1488,15,6)+gota(822,1524,12,26)
   +treme(222,1580,78,-1)+treme(196,1594,54,-1)+treme(872,1576,78,1)+treme(898,1590,54,1)
   +sombra(540,1700,50)+g('translate(540 1650) scale(.82)',vaso(0,0,11))+treme(620,1610,54,1);
}
function q4(){
  let s=mesaBase({parede:'#CFE6DD',junta:'#AFCFC3',faixa:'#6FA695'},'amanhecer');
  s+=janela(540,925,.62,'amanhecer');
  const mae=g('translate(292 1130) rotate(4) scale(1.04)',HAIR.mae[0]()+torso('mae','#D96C4F','#BC5439',o('M-36,138 C-16,166 16,166 36,138 L44,152 C18,186 -18,186 -44,152Z','#F3E3D3',6))+head('mae','presente',[1,.15],5));
  const bmae=g('translate(292 1130) rotate(4) scale(1.04)',braco('M-118,214 C-160,280 -140,340 -84,400','#D96C4F',-101)+braco('M118,214 C150,280 186,340 214,404','#D96C4F',101)+hand(-86,412,'mae',6)+hand(222,414,'mae',-14));
  const filha=g('translate(808 1130) rotate(-2) scale(1.04)',HAIR.filha[0]()+torso('filha','#4E9C93','#3C807A',l('M-20,150 C-24,200 -18,220 -22,244',6,W)+l('M20,150 C24,200 18,220 22,250',6,W))+head('filha','alivio',[-.6,.4],-5));
  const bfilha=g('translate(808 1130) rotate(-2) scale(1.04)',braco('M-118,214 C-156,290 -130,360 -68,424','#4E9C93',-101)+braco('M118,214 C158,290 140,360 84,424','#4E9C93',101));
  s+=pessoasMesa(mae+filha);
  s+=mesaTampo('#C98B55','#F3EFE6')+bmae+bfilha;
  s+=sombra(818,1610,66)+xicara(818,1560,0,'#fff')+hand(752,1572,'filha',74)+hand(884,1572,'filha',-74);
  s+=l('M796,1486 q-14,-20 0,-40 q14,-20 0,-40',6,'#D5EEE5')+l('M838,1486 q-14,-20 0,-40 q14,-20 0,-40',6,'#D5EEE5');
  s+=l('M752,1640 q12,-10 24,0 q12,10 24,0',6,INK)+l('M838,1640 q12,-10 24,0 q12,10 24,0',6,INK);
  s+=g('translate(326 1616) skewX(-7) scale(1 .86)',`<rect x="-112" y="-124" width="236" height="262" rx="14" fill="#8A5A30" opacity=".5"/>`+rr(-118,-132,236,262,14,W)+f('M-114,-118 a10,10 0 0 1 10,-10 H104 a10,10 0 0 1 10,10 V-62 H-114Z',RED)
     +`<text x="0" y="-78" text-anchor="middle" font-family="Anton" font-size="44" fill="#fff">PROTOCOLO</text><text x="0" y="50" text-anchor="middle" font-family="Anton" font-size="118" fill="${INK}">7</text><text x="0" y="112" text-anchor="middle" font-family="Anton" font-size="50" fill="${INK}">DIAS</text>`);
  s+=pilha(268,[['A PRÓXIMA CRISE PODE VIR.',60,'p'],['VOCÊ VAI SABER',130,'g'],['POR ONDE COMEÇAR.',130,'r']],INK,22);
  return s;
}
/* cartão com sete quadros */
function mini(sk,m,look,shirt,rot=0){const sh={'#D96C4F':'#BC5439','#4E9C93':'#3C807A'}[shirt];return HAIR[sk][0]()+torso(sk,shirt,sh)+head(sk,m,look,rot)}
const ESC=.82;
const PAINEIS=[];
function painel(n,x,y,w,h,cor,rot,art){const id='p'+n;const lab=rot;
  const svg=g(`translate(${x} ${y})`,`<clipPath id="${id}"><rect width="${w}" height="${h}" rx="22"/></clipPath><g clip-path="url(#${id})"><rect width="${w}" height="${h}" fill="${cor}"/><g transform="translate(${w*(1-ESC)/2} 0) scale(${ESC})">${art}</g><rect y="${h-lab.length*36-20}" width="${w}" height="${lab.length*36+20}" fill="#fff"/></g>`
   +l(`M0,${h-lab.length*36-20} H${w}`,5)+`<rect width="${w}" height="${h}" rx="22" fill="none" stroke="${INK}" stroke-width="${LW}"/>`
   +lab.map((t,i)=>`<text x="${w/2}" y="${h-lab.length*36+16+i*36}" text-anchor="middle" font-family="Mont" font-size="31" fill="${INK}" class="lab" data-w="${w}">${t}</text>`).join('')
   +c(36,36,28,RED,0)+`<text x="36" y="50" text-anchor="middle" font-family="Anton" font-size="38" fill="#fff">${n}</text>`);
  PAINEIS.push({n,x,y,w,h,svg});return svg;
}
function balao(x,y,w,h,px,py,col=W){return o(`M${x+20},${y} H${x+w-20} Q${x+w},${y} ${x+w},${y+20} V${y+h-20} Q${x+w},${y+h} ${x+w-20},${y+h} H${px+20} L${px},${py} L${px-14},${y+h} H${x+20} Q${x},${y+h} ${x},${y+h-20} V${y+20} Q${x},${y} ${x+20},${y}Z`,col,6)}
function relogio(x,y,r,min){const a=min/60*2*Math.PI;const ex=Math.sin(a)*r*.8,ey=-Math.cos(a)*r*.8;
  let s=c(x,y,r,W)+f(`M${x},${y} L${x},${y-r*.8} A${r*.8},${r*.8} 0 0 1 ${x+ex},${y+ey}Z`,RED);
  for(let i=0;i<12;i++){const b=i/6*Math.PI;s+=l(`M${x+Math.sin(b)*r*.84},${y-Math.cos(b)*r*.84} L${x+Math.sin(b)*r*.72},${y-Math.cos(b)*r*.72}`,4)}
  return s+l(`M${x},${y-r*.6} V${y} L${x+ex*.75},${y+ey*.75}`,6)+c(x,y,5,INK,0)}
function q3(){
  let s=`<rect width="1080" height="1920" fill="${RED}"/>`;
  s+=pilha(236,[['PROTOCOLO 7 DIAS',134,'g'],['UM PROCEDIMENTO POR DIA',60,'p']],W,22);
  // cartão
  s+=`<rect x="88" y="456" width="932" height="1094" rx="34" fill="#8E0000"/>`+rr(74,442,932,1094,34,W);
  const X=[102,398,694],PW=284,H=338,cA='#CDE6F0',cB='#FBE6B4',cC='#D5EADF';
  const M=(x,y,k,...a)=>g(`translate(${x} ${y}) scale(${k})`,mini(...a));
  const y1=470,y2=820,y3=1170;
  s+=painel(1,X[0],y1,PW,H,cA,['FRASE DE','PRESENÇA'],
     M(82,196,.46,'mae','presente',[1,0],'#D96C4F',4)+M(204,206,.46,'filha','medo',[-.8,.3],'#4E9C93',-4)+balao(92,22,150,74,112,126)+l('M118,50 H216',9)+l('M118,70 H178',9));
  s+=painel(2,X[1],y1,PW,H,cB,['LIMITE','SEM BRIGA'],
     M(138,170,.62,'mae','presente',[0,0],'#D96C4F',0)
     +g('translate(212 236)',limb('M20,90 C34,60 24,40 6,10','#D96C4F',34)+g('scale(.95)',o('M-34,10 L-34,-30 C-34,-42 -18,-42 -18,-30 L-18,-58 C-18,-70 -2,-70 -2,-58 L-2,-64 C-2,-76 14,-76 14,-62 L14,-54 C14,-66 30,-64 30,-52 L30,8 C30,34 -14,40 -34,10Z',SK.mae[0],6)+l('M-18,-30 V-14',4)+l('M-2,-50 V-16',4)+l('M14,-52 V-16',4))));
  s+=painel(3,X[2],y1,PW,H,cC,['PAUSA DE','20 MINUTOS'],
     rr(184,64,104,250,6,'#8A5A3C')+rr(198,80,76,220,4,'#A9714D',5)+c(208,190,7,'#F5B82E',4)
     +M(70,206,.46,'mae','presente',[1,0],'#D96C4F',4)+relogio(116,74,48,20)+arrow('M150,262 H206',206,262,0,14));
  s+=painel(4,X[0],y2,PW,H,cB,['PÓS-CRISE DE','10 MINUTOS'],
     M(76,196,.44,'mae','presente',[1,0],'#D96C4F',3)+M(202,196,.44,'filha','alivio',[-.6,.2],'#4E9C93',-4)+relogio(140,76,50,10)
     +o('M-60,282 H340 V330 H-60Z','#C98B55',6)+g('translate(92 284) scale(.36)',xicara(0,0,0,'#fff'))+g('translate(186 284) scale(.36)',xicara(0,0,0,'#fff')));
  s+=painel(5,X[1],y2,PW,H,cC,['DETALHE FICA','PARA DEPOIS'],
     balao(28,84,150,96,58,214)+l('M52,112 H154',8)+l('M52,132 H154',8)+l('M52,152 H116',8)+balao(112,166,140,92,214,290,'#FBE6B4')+l('M134,194 H230',8)+l('M134,212 H230',8)+l('M134,230 H190',8)
     +`<circle cx="142" cy="172" r="106" fill="none" stroke="#fff" stroke-width="32"/><circle cx="142" cy="172" r="106" fill="none" stroke="${RED}" stroke-width="22"/>`+l('M67,97 L217,247',32,W)+l('M67,97 L217,247',22,RED));
  const cal=()=>{let t=rr(36,84,204,188,14,W)+f('M40,98 a10,10 0 0 1 10,-10 H226 a10,10 0 0 1 10,10 V126 H40Z','#3F6C9B')+l('M38,128 H238',6)+l('M88,70 V98',9)+l('M188,70 V98',9);
     for(let r=0;r<3;r++)for(let k=0;k<4;k++){t+=rr(56+k*43,144+r*40,30,26,5,(r*4+k)%4===1?'#F5B82E':'#E4EDF0',4)} return t};
  s+=painel(6,X[2],y2,PW,H,cA,['SER','PREVISÍVEL'],cal());
  s+=painel(7,X[0],y3,PW*3+24,338,cB,['AUTOCUIDADO DE QUEM CUIDA'],
     g('translate(694 160) scale(.62)',janela(0,0,.78,'amanhecer'))+g('translate(172 268) scale(.95)',vaso(0,0,0))+l('M-10,300 H900',0)
     +g('translate(426 176) scale(.72)',poltrona(0,-20,'#3F6C9B','#31577F')+HAIR.mae[0]()+torso('mae','#D96C4F','#BC5439')+head('mae','alivio',[0,.3],-4)
       +braco('M-118,214 C-158,270 -120,300 -56,262','#D96C4F',-101)+braco('M118,214 C158,270 120,300 56,262','#D96C4F',101)+xicara(0,232,0,'#fff')+hand(-54,246,'mae',74)+hand(54,246,'mae',-74)+l('M-14,150 q-10,-10 0,-20',0)));
  return s;
}
const QUADROS={q1,q2,q3,q4};
