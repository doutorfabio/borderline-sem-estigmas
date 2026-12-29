const fs=require('fs'),{chromium}=require('playwright');const S='/tmp/claude-0/s/882448605502/scratchpad/';
const F="M0,-43 C16,-43 36,-57 66,-64 C120,-74 200,-78 244,-72 C258,-70 262,-60 257,-48 C250,-22 246,14 234,46 C222,80 196,97 146,99 C96,101 66,90 50,56 C40,34 38,8 28,-6 C20,-15 10,-17 0,-17";
const L="M54,-38 C58,-46 72,-48 92,-50 C140,-55 186,-57 212,-53 C225,-51 228,-44 225,-32 C220,-6 217,18 208,40 C198,66 178,79 144,81 C104,83 80,75 67,48 C57,26 50,-20 54,-38 Z";
const H=(k)=>`<path d="${F} Z" fill="url(#ar)"/><path d="${L}" fill="#000"/>`;
const lente=(id)=>`<path d="${L}" fill="url(#le)"/><g clip-path="url(#cl)"><path d="${id?'M70,90 L128,-60 L160,-60 L102,90 Z M112,90 L170,-60 L180,-60 L122,90 Z':'M205,90 L147,-60 L115,-60 L173,90 Z M163,90 L105,-60 L95,-60 L153,90 Z'}" fill="url(#rf)" filter="url(#b3)"/><ellipse cx="140" cy="84" rx="80" ry="22" fill="#c98f6a" opacity=".20" filter="url(#b8)"/></g><path d="${L}" fill="none" stroke="#000" stroke-width="3" opacity=".8"/>`;
const met=(id)=>`<path d="${F}" fill="url(#ar)"/>${lente(id)}<path d="M0,-41 C16,-41 38,-55 68,-62 C120,-72 200,-75 242,-70" fill="none" stroke="#fff" stroke-width="3" opacity="${id?.22:.5}" filter="url(#b1)" stroke-linecap="round"/><path d="M58,62 C72,88 98,96 146,94 C190,92 214,78 227,46" fill="none" stroke="#fff" stroke-width="2" opacity=".16" filter="url(#b1)"/><g transform="translate(236,-58) rotate(8)"><ellipse rx="6.5" ry="3.2" fill="#d9dadb"/><ellipse rx="6.5" ry="3.2" fill="none" stroke="#222" stroke-width="1"/><ellipse cx="-1.5" cy="-1" rx="3" ry="1" fill="#fff"/></g>`;
const img='data:image/png;base64,'+fs.readFileSync(S+'proj/out/capa.png').toString('base64');
const G='translate(559,561) rotate(-2.4) scale(.985)';
const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" style="display:block"><defs>
<linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2927"/><stop offset=".18" stop-color="#121211"/><stop offset="1" stop-color="#0a0a0a"/></linearGradient>
<linearGradient id="le" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0f0d" stop-opacity=".985"/><stop offset=".55" stop-color="#101713" stop-opacity=".95"/><stop offset="1" stop-color="#1c2620" stop-opacity=".86"/></linearGradient>
<linearGradient id="rf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dfe9e4" stop-opacity=".26"/><stop offset="1" stop-color="#dfe9e4" stop-opacity=".03"/></linearGradient>
<clipPath id="cl"><path d="${L}"/></clipPath>
<filter id="b1"><feGaussianBlur stdDeviation="1.2"/></filter><filter id="b3"><feGaussianBlur stdDeviation="2.5"/></filter><filter id="b8" x="-50%" y="-100%" width="200%" height="300%"><feGaussianBlur stdDeviation="9"/></filter><filter id="sb" x="-20%" y="-40%" width="140%" height="200%"><feGaussianBlur stdDeviation="9"/></filter><filter id="so"><feGaussianBlur stdDeviation=".7"/></filter>
<clipPath id="rosto"><path d="M300,380 H842 L836,560 L822,900 H322 L312,640 Z"/></clipPath></defs>
<image href="${img}" width="1080" height="1920"/>
<g clip-path="url(#rosto)"><g transform="${G} translate(7,15)" filter="url(#sb)" opacity=".5" fill="#2a0f08" style="mix-blend-mode:multiply"><path d="${F} Z"/><path d="${F} Z" transform="scale(-1,1)"/></g></g>
<g filter="url(#so)"><g transform="${G}">
<path d="M-248,-66 L-258,-58 L-257,-36 L-245,-40 Z" fill="#0c0c0c"/><path d="M250,-66 L270,-55 L269,-29 L247,-38 Z" fill="#080808"/>
<g transform="scale(-1,1)">${met(0)}</g><g>${met(1)}</g></g></g></svg>`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.setContent('<body style="margin:0">'+svg);await p.waitForTimeout(400);await p.screenshot({path:S+'ocu/capa_oculos.png'});await b.close()})();
