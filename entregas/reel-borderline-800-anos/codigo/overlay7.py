import json, sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R='/tmp/claude-0/s/786006584486/scratchpad/'
import importlib.util, io, contextlib
FPS=24; N=985; W,H=1080,1920; Y0,Y1=1080,1560   # faixa desenhada
SL,SR,SB=54,950,1536
faces=json.load(open(R+'work/faces_base5.json'))
BOLD=R+'assets/Montserrat-Bold.ttf'; XB=R+'assets/Montserrat-ExtraBold.ttf'; ANTON=R+'assets/Anton-Regular.ttf'
RED=(204,0,0,255); S_REG,S_HL=48,66
SHOTS=[0,109,143,185,251,310,377,415,546,622,754,827,N]
# (palavra, inicio, destaque) ; fim do bloco
BL=[([('Que',6.14,0),('roupa',6.38,0)],6.78),([('é',6.80,0),('essa?',6.90,0)],7.62),
 ([('Chora',7.86,0),('por',8.30,0),('tudo.',8.54,0)],9.10),([('É',9.34,0),('o',9.46,0),('demônio.',9.54,1)],10.36),
 ([('Isso',10.98,0),('é',11.22,0),('falta',11.50,0)],11.92),([('de',11.94,0),('oração.',12.00,1)],12.917),
 ([('Não',13.14,0),('é',13.28,0),('falta',13.42,0)],13.70),([('de',13.72,0),('oração,',13.78,0),('não,',14.20,0)],14.44),([('sua',14.46,0),('véia.',14.64,1)],15.45),
 ([('Nossa!',16.56,0)],17.50),([('Quem',17.60,0),('é',17.74,0)],17.82),([('esse',17.84,0),('cara?',18.20,0)],19.00),
 ([('Esse',19.28,0),('padrão',19.54,0)],19.86),([('já',19.88,0),('existe.',20.02,1)],20.94),
 ([('Vocês',21.02,0),('é',21.26,0),('que',21.42,0)],21.54),([('ainda',21.56,0),('não',21.74,0)],21.90),([('descobriram.',21.92,0)],22.75),
 ([('Homem',23.40,0),('que',23.86,0),('chora',24.04,0)],24.30),([('é',24.32,0),('fraco.',24.72,1)],25.70),
 ([('Ué.',28.96,0)],29.80),([('Homem',30.28,0),('não',30.58,0),('chora?',30.70,1)],31.417),
 ([('Essa',31.72,0),('frase',32.02,0)],32.36),([('ainda',32.38,0),('vai',32.58,0),('durar',32.74,0)],33.04),([('uns',33.06,0),('800 anos.',33.24,1)],34.458),
 ([('Antes',34.766,0),('chamavam',34.956,0)],35.376),([('de',35.396,0),('demônio,',35.536,1)],36.323),([('hoje',36.446,0),('chamam',36.556,0)],36.936),([('de',36.956,0),('drama,',37.076,1)],37.813),
 ([('e',37.986,0),('quem',38.086,0),('sente',38.196,0)],38.446),([('tudo',38.466,0),('mais',38.726,0),('forte',38.946,0)],39.326),([('continua',39.346,0),('levando',39.736,0)],40.176),([('a',40.196,0),('culpa.',40.276,1)],41.042)]
if len(BL[9][0])==1 and True:   # Quem e esse cara: junta em tres palavras + uma
    BL[10:12]=[([('Quem',17.60,0),('é',17.74,0),('esse',17.84,0)],18.18),([('cara?',18.20,0)],19.00)]
_f={}
def font(p,s): return _f.setdefault((p,s),ImageFont.truetype(p,s))
def spr(text,hl):
    f=font(XB if hl else BOLD,S_HL if hl else S_REG); sw=4 if hl else 3; pad=22; asc=f.getbbox('Hg')
    w=int(math.ceil(f.getlength(text)))+2*pad; h=asc[3]-asc[1]+2*pad+16
    sh=Image.new('L',(w,h),0); ImageDraw.Draw(sh).text((pad,pad-asc[1]+3),text,font=f,fill=255,stroke_width=sw+2,stroke_fill=255)
    sh=sh.filter(ImageFilter.GaussianBlur(6)); im=Image.new('RGBA',(w,h),(0,0,0,0)); im.putalpha(sh.point(lambda v:int(v*0.75)))
    ImageDraw.Draw(im).text((pad,pad-asc[1]),text,font=f,fill=(255,255,255,255),stroke_width=sw,stroke_fill=(12,12,12,255))
    cap=f.getbbox('H'); return im,pad,pad-asc[1]+cap[3],f.getlength(text)   # origem x, linha de base
def shot(i): return max(k for k,s in enumerate(SHOTS) if s<=i)
blocks=[]; prev=None
for toks,end in BL:
    a=toks[0][1]-0.03; f0=int(math.ceil(a*FPS-1e-6)); f1=min(N,int(math.ceil(end*FPS-1e-6)))-1
    sp=[spr(t[0],t[2]) for t in toks]; gap=15; tw=sum(s[3] for s in sp)+gap*(len(sp)-1); hh=S_HL if any(t[2] for t in toks) else S_REG
    k=shot(f0); f1=min(f1,SHOTS[k+1]-1); best=None
    for x in range(int(SL+22+tw/2),int(SR-22-tw/2)+1,12):
        for y in range(1180,SB-26,12):      # y = linha de base
            bx=(x-tw/2-14,y-hh*0.78-14,x+tw/2+14,y+26); ov=0
            for i in range(f0,f1+1,2):
                for (fx,fy,fw,fh,sc) in faces[i]:
                    if sc<0.7 or fw<50: continue
                    if fx<bx[2] and fx+fw>bx[0] and fy<bx[3] and fy+fh>bx[1]: ov+=1
            c=ov*50+abs(y-1370)/14+abs(x-502)/16
            if prev and prev[0]==k: c+=abs(x-prev[1])/6+abs(y-prev[2])/5
            if best is None or c<best[0]: best=(c,x,y,ov)
    _,x,y,ov=best; prev=(k,x,y); cx=x-tw/2; it=[]
    for t,s in zip(toks,sp): it.append(dict(t=t,s=s,x=cx)); cx+=s[3]+gap
    blocks.append(dict(it=it,f0=f0,f1=f1,y=y,x=x,tw=tw,ov=ov))
def title():
    argv=sys.argv; sys.argv=['x','none']
    sp=importlib.util.spec_from_file_location('o5',R+'scripts/overlay5.py'); m=importlib.util.module_from_spec(sp)
    with contextlib.redirect_stderr(io.StringIO()): sp.loader.exec_module(m)
    sys.argv=argv; return m.TITLE.crop((0,Y0,W,Y1))
TITLE=title()
BLANK=Image.new('RGBA',(W,Y1-Y0),(0,0,0,0))
def render(i):
    if i<109: return TITLE
    b=next((b for b in blocks if b['f0']<=i<=b['f1']),None)
    if b is None: return BLANK
    im=BLANK.copy(); t=i/FPS
    for w in b['it']:
        p=t-(w['t'][1]-0.03)
        if p<-1e-6: continue
        e=1-(1-min(1,(p+1/FPS)/0.17))**3; s,ox,base,lw=w['s']; dy=int(round((1-e)*22)); al=min(1,0.35+(p+1/FPS)/0.10)
        sp=s if al>=1 else s.copy()
        if al<1: sp.putalpha(s.getchannel('A').point(lambda v:int(v*al)))
        im.alpha_composite(sp,(int(round(w['x']-ox)),int(round(b['y']-base+dy-Y0))))
        if w['t'][2]:   # traco vermelho que desliza sob a palavra forte
            q=1-(1-min(1,max(0,(p-0.04)/0.22)))**3
            if q>0.02:
                y=b['y']-Y0+15; d=ImageDraw.Draw(im); d.rounded_rectangle((w['x']-2,y-2,w['x']+lw*q+2,y+8),radius=5,fill=(12,12,12,200)); d.rounded_rectangle((w['x'],y,w['x']+lw*q,y+6),radius=3,fill=RED)
    return im
if __name__=='__main__':
    m=sys.argv[1]
    if m=='test':
        for i in map(int,sys.argv[2].split(',')):
            f=Image.new('RGBA',(W,H),(0,0,0,0)); f.paste(render(i),(0,Y0)); f.save(R+f'work/ov7_{i:04d}.png')
    elif m=='check':
        for b in blocks: print(' '.join(w['t'][0] for w in b['it']).ljust(20),f"quadros {b['f0']}-{b['f1']} ({(b['f1']-b['f0']+1)/FPS:.2f}s) x {b['x']} y {b['y']} larg {b['tw']:.0f} rosto {b['ov']}")
        bs=bf=0
        for i in range(109,N):
            a=np.array(render(i).getchannel('A'))>60
            if not a.any(): continue
            ys,xs=np.where(a); ys=ys+Y0
            if xs.min()<SL or xs.max()>SR or ys.max()>SB: bs+=1
            for (x,y,w,h,s) in faces[i]:
                if s>=0.7 and w>=50 and ((xs>=x)&(xs<x+w)&(ys>=y)&(ys<y+h)).any(): bf+=1; break
        print('fora da area segura:',bs,'| quadros com texto em rosto:',bf)
    elif m=='pipe':
        a,b=int(sys.argv[2]),int(sys.argv[3]); o=sys.stdout.buffer
        for i in range(a,b): o.write(render(i).tobytes())
