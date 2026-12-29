const $=i=>document.getElementById(i),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),P=(t,a,d)=>cl((t-a)/d),eo=x=>1-(1-x)**3,ei=x=>x*x*x,eio=x=>x<.5?4*x**3:1-(-2*x+2)**3/2,eb=x=>1+2.4*(x-1)**3+1.4*(x-1)**2,L=(a,b,x)=>a+(b-a)*x;
const S=(e,{x=0,y=0,s=1,r=0,o=1}={})=>{e=typeof e=='string'?$(e):e;e.style.transform=`translate(${x}px,${y}px) rotate(${r}deg) scale(${s})`;e.style.opacity=o;e.style.visibility=o>0?'visible':'hidden'};
const slap=(e,t,a,r=0,x=0,y=0)=>{const p=P(t,a,.2);S(e,{x,y,s:L(1.55,1,eo(p)),r:r+L(9,0,eo(p)),o:t>=a?1:0})};
const vem=(e,t,a,d,x0,y0,r=0)=>{const p=eb(P(t,a,d));S(e,{x:x0*(1-p),y:y0*(1-p),r:r+(1-p)*6,o:t>=a?1:0})};
const jit=(t,k,am=.5)=>Math.sin(Math.floor(t*8)*12.9898+k*7.7)*am;
const shake=(t,a,am=16,d=.35)=>t<a||t>a+d?[0,0]:[Math.sin((t-a)*95)*am*(1-(t-a)/d),Math.cos((t-a)*78)*am*(1-(t-a)/d)];
const src=(e,s)=>{e=$(e);if(e.getAttribute('src')!=s)e.src=s};
const n3=n=>String(n).padStart(3,'0');
function letras(el,txt,w,fs,C,F){[...txt].forEach((c,i)=>{const d=document.createElement('div');d.className='t';d.textContent=c;d.style.cssText=`position:absolute;left:${i*w}px;top:${Math.sin(i*4.1)*fs*.1+12}px;width:${c=='I'?w*.74:w*1.07}px;text-align:center;font-size:${fs}px;line-height:${fs*1.3}px;background:${C[i*3%4]};color:${F[i*3%4]};box-shadow:0 8px 12px #0007`;el.append(d)})}
const lt=(el,t,a,step=.045)=>[...$(el).children].forEach((d,i)=>slap(d,t,a+i*step,Math.sin(i*7.3)*7+jit(t,i,1.2)));
let CAP=[];
function legenda(W,frases){let k=0;for(const [txt,y,fim] of frases){const ws=txt.split(' ').map(w=>{const h=w.startsWith('*'),ap=w.endsWith('~');w=w.replace('*','').replace('~','');const a=W[k++];return{w,h,t:a[0]}});CAP.push({a:ws[0].t,y,ws,fim})}
 CAP.forEach((c,i)=>{const n=CAP[i+1];c.b=c.fim||(n?Math.min(n.a,c.ws.at(-1).t+1.1):1e9);const d=document.createElement('div');d.className='cap';d.style.top=c.y+'px';c.sp=c.ws.map(w=>{const s=document.createElement('span');s.textContent=w.w;if(w.h)s.className='h';d.append(s);return s});cena.append(d);c.d=d});return k}
function caps(t){for(const c of CAP){const on=t>=c.a-.03&&t<c.b-.01;c.d.style.display=on?'flex':'none';if(on)c.ws.forEach((w,i)=>{const p=P(t,w.t-.03,.13);c.sp[i].style.opacity=p>0?1:0;c.sp[i].style.transform=`translateY(${(1-eo(p))*22}px) scale(${L(w.h?1.35:1.1,1,eo(p))})`})}}
const vis=(t,l)=>l.forEach(([i,a,b])=>$(i).style.display=t>=a&&t<b?'block':'none');
