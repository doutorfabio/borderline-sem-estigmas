import json, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R='/tmp/claude-0/s/786006584486/scratchpad/'
FPS=24; N=568; W,H=1080,1920
SAFE_L,SAFE_R,SAFE_B=54,950,1536
faces=json.load(open(R+'work/faces_base.json'))
MONT=R+'assets/Montserrat-ExtraBold.ttf'; ANTON=R+'assets/Anton-Regular.ttf'
RED=(204,0,0,255)
LOW_Y=1292
# tokens: (text, start, hl)  '|' = quebra de linha
BL=[
 ([('QUE',5.62,0),('ROUPA',6.18,0)],6.72),
 ([('É',6.74,0),('ESSA?',6.80,0)],7.0833),
 ([('CHORA',7.32,0),'|',('POR',7.55,0),('TUDO',7.75,0)],8.45),
 ([('É',8.75,0),('O',8.80,0),('DEMÔNIO',8.88,1)],9.5),
 ([('ISSO',9.84,0),('É',10.03,0),('FALTA',10.12,0)],10.48),
 ([('DE',10.50,0),('ORAÇÃO',10.78,1)],11.5417),
 ([('HOMEM',11.80,0),'|',('QUE',12.12,0),('CHORA',12.20,0)],12.74),
 ([('É',12.76,0),('FRACO',13.08,1)],14.0),
 ([('ESSA',14.45,0),('FRASE',14.78,0)],14.96),
 ([('AINDA',14.98,0),('VAI',15.24,0),('DURAR',15.46,0)],15.76),
 ([('UNS',15.78,0),('800 ANOS',15.90,1)],17.1667),
 ([('ANTES',17.39,0),('CHAMAVAM',17.62,0)],18.0),
 ([('DE',18.02,0),('DEMÔNIO',18.14,1)],18.95),
 ([('HOJE',19.07,0),('CHAMAM',19.26,0)],19.58),
 ([('DE',19.60,0),('DRAMA',19.74,1)],20.45),
 ([('E',20.62,0),('QUEM',20.68,0),('SENTE',20.82,0)],21.10),
 ([('TUDO',21.12,0),('MAIS',21.38,0),('FORTE',21.58,0)],21.9167),
 ([('CONTINUA',22.05,0),('LEVANDO',22.42,0)],22.96),
 ([('A',22.98,0),('CULPA',23.06,1)],23.70),
]
REG=60; HL=112
_fc={}
def font(p,s):
    k=(p,int(round(s)))
    if k not in _fc: _fc[k]=ImageFont.truetype(p,k[1])
    return _fc[k]
def tok_size(text,hl,k):
    if hl:
        f=font(ANTON,HL*k); l,t,r,b=f.getbbox(text); cap=f.getbbox('H')
        px=0.20*HL*k; py=0.13*HL*k
        return (r-l)+2*px, (cap[3]-cap[1])+2*py
    f=font(MONT,REG*k); cap=f.getbbox('H')
    return f.getlength(text), (cap[3]-cap[1])
def layout(tokens,k):
    lines=[[]]
    for t in tokens:
        if t=='|': lines.append([])
        else: lines[-1].append(t)
    gap=0.30*REG*k; lgap=0.42*REG*k
    L=[]; tw=0; th=0
    for ln in lines:
        ws=[tok_size(t[0],t[2],k) for t in ln]
        w=sum(a for a,b in ws)+gap*(len(ln)-1); h=max(b for a,b in ws)
        L.append((ln,ws,w,h)); tw=max(tw,w); th+=h
    th+=lgap*(len(lines)-1)
    return L,tw,th,gap,lgap
def free_interval(f0,f1,y0,y1):
    """maior intervalo livre de rosto em x dentro da area segura, nas linhas y0..y1, em todos os quadros"""
    occ=[]
    for i in range(max(0,f0),min(N,f1+1)):
        for (x,y,w,h,s) in faces[i]:
            if s<0.8 or w<50: continue
            if y+h+18>y0 and y-18<y1: occ.append((x-14,x+w+14))
    occ.sort(); cur=SAFE_L+18; best=(0,0); SR=SAFE_R-18
    for a,b in occ:
        if a>cur and a-cur>best[1]-best[0]: best=(cur,min(a,SR))
        cur=max(cur,b)
    if SR-cur>best[1]-best[0]: best=(cur,SR)
    return best
def sprite_reg(text,k):
    f=font(MONT,REG*k); l,t,r,b=f.getbbox(text); pad=26
    w=int(r-l)+2*pad; h=int(b-t)+2*pad
    sh=Image.new('L',(w,h),0); ImageDraw.Draw(sh).text((pad-l,pad-t+3),text,font=f,fill=255,stroke_width=3,stroke_fill=255)
    sh=sh.filter(ImageFilter.GaussianBlur(5))
    im=Image.new('RGBA',(w,h),(0,0,0,0))
    im.putalpha(sh.point(lambda v:int(min(255,v*0.92))))
    ImageDraw.Draw(im).text((pad-l,pad-t),text,font=f,fill=(255,255,255,255))
    cap=f.getbbox('H')
    return im,(pad,pad+(cap[1]-t))   # origem do topo da caixa alta
def sprite_hl(text,k,size=None):
    S=(size or HL*k); f=font(ANTON,S); l,t,r,b=f.getbbox(text); cap=f.getbbox('H')
    px=0.20*S; py=0.13*S; bw=int((r-l)+2*px); bh=int((cap[3]-cap[1])+2*py); pad=24
    im=Image.new('RGBA',(bw+2*pad,bh+2*pad),(0,0,0,0))
    sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).rounded_rectangle((pad,pad+6,pad+bw,pad+bh+6),radius=6,fill=150)
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(8)))
    d=ImageDraw.Draw(im); d.rounded_rectangle((pad,pad,pad+bw,pad+bh),radius=6,fill=RED)
    d.text((pad+px-l,pad+py-cap[1]),text,font=f,fill=(255,255,255,255))
    return im,(pad,pad),(bw,bh)
def ease(p):
    p=max(0.0,min(1.0,p)); c=1.70158
    return 1+(c+1)*(p-1)**3+c*(p-1)**2
# ---- pre-calculo dos blocos
blocks=[]
for tokens,end in BL:
    end=round(end*FPS)/FPS if abs(end*FPS-round(end*FPS))<0.02 else end
    first=[t for t in tokens if t!='|'][0][1]; import math; f0=int(math.ceil((first-0.03)*FPS-1e-6)); f1=int(math.ceil(end*FPS-1e-6))-1
    k=1.0
    while True:
        L,tw,th,gap,lgap=layout(tokens,k)
        y0=LOW_Y-th/2; y1=LOW_Y+th/2
        a,b=free_interval(f0,f1,y0,y1)
        if tw<=b-a-4 or k<=0.6: break
        k-=0.02
    cx=(a+b)/2
    items=[]; y=y0
    for ln,ws,w,h in L:
        x=cx-w/2
        for t,(tw_,th_) in zip(ln,ws):
            cy=y+h/2
            if t[2]:
                im,org,(bw,bh)=sprite_hl(t[0],k); items.append(dict(t=t,im=im,cx=x+tw_/2,cy=cy,org=(org[0]+bw/2,org[1]+bh/2),box=(x,cy-bh/2,x+bw,cy+bh/2)))
            else:
                im,org=sprite_reg(t[0],k); f=font(MONT,REG*k); cap=f.getbbox('H'); ch=cap[3]-cap[1]
                items.append(dict(t=t,im=im,cx=x+tw_/2,cy=cy,org=(org[0]+tw_/2,org[1]+ch/2),box=(x,cy-ch/2,x+tw_,cy+ch/2)))
            x+=tw_+gap
        y+=h+lgap
    blocks.append(dict(items=items,start=first-0.03,end=end,k=k,zone=(a,b),tw=tw))
    print(f"bloco {' '.join(t[0] for t in tokens if t!='|'):22s} k={k:.2f} zona x {a:.0f}-{b:.0f} larg {tw:.0f} quadros {f0}-{f1}",file=sys.stderr)
# ---- titulo
def make_title():
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    sp,org,(bw,bh)=sprite_hl('BORDERLINE',1,size=168)
    cx=(SAFE_L+SAFE_R)//2; top=1140
    im.alpha_composite(sp,(int(cx-bw/2-org[0]),int(top-org[1])))
    f=font(MONT,86); txt='HÁ 800 ANOS'; l,t,r,b=f.getbbox(txt); w=r-l
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).text((cx-w/2-l,top+bh+34-t+3),txt,font=f,fill=255,stroke_width=3,stroke_fill=255)
    sh=sh.filter(ImageFilter.GaussianBlur(6)); lay=Image.new('RGBA',(W,H),(0,0,0,0)); lay.putalpha(sh.point(lambda v:int(min(255,v*0.95))))
    im=Image.alpha_composite(im,lay)
    ImageDraw.Draw(im).text((cx-w/2-l,top+bh+34-t),txt,font=f,fill=(255,255,255,255))
    return im
TITLE=make_title(); TITLE_END=109
def render(i):
    t=i/FPS
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    if i<TITLE_END: im.alpha_composite(TITLE)
    for b in blocks:
        if not (b['start']<=t<b['end']-1e-6): continue
        started=[it for it in b['items'] if t>=it['t'][1]-0.03]
        if not started: continue
        act=started[-1]
        if not act['t'][2]:
            x0,y0,x1,y1=act['box']; d=ImageDraw.Draw(im)
            d.rounded_rectangle((x0-16,y0-15,x1+16,y1+15),radius=16,fill=(10,10,10,168))
        for it in started:
            p=(t-(it['t'][1]-0.03)); s=0.80+0.20*ease(p/0.14); al=min(1.0,p/0.06+0.35)
            sp=it['im']; ox,oy=it['org']
            if abs(s-1)>0.004:
                sp=sp.resize((max(1,int(sp.width*s)),max(1,int(sp.height*s))),Image.LANCZOS); ox*=s; oy*=s
            if al<1:
                sp=sp.copy(); sp.putalpha(sp.getchannel('A').point(lambda v:int(v*al)))
            im.alpha_composite(sp,(int(round(it['cx']-ox)),int(round(it['cy']-oy))))
    return im
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='test':
        for i in [int(x) for x in sys.argv[2].split(',')]:
            render(i).save(R+f'work/ov_{i:04d}.png')
    elif mode=='check':
        bad_safe=0; bad_face=0; rep=[]
        for i in range(N):
            a=np.array(render(i).getchannel('A'))
            m=a>60
            if not m.any(): continue
            ys,xs=np.where(m)
            if xs.min()<SAFE_L or xs.max()>SAFE_R or ys.max()>SAFE_B:
                bad_safe+=1; rep.append(('safe',i,int(xs.min()),int(xs.max()),int(ys.max())))
            for (x,y,w,h,s) in faces[i]:
                if s<0.6 or w<50: continue
                sub=m[max(0,y):max(0,y+h),max(0,x):max(0,x+w)]
                if sub.any(): bad_face+=1; rep.append(('face',i,x,y,w,h,s,int(sub.sum())))
        print('quadros fora da area segura:',bad_safe,'| quadros com texto em rosto:',bad_face)
        for r in rep[:40]: print(r)
    elif mode=='pipe':
        out=sys.stdout.buffer
        for i in range(N): out.write(render(i).tobytes())
