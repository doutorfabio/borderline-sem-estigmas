import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920;AM=(255,214,10);BR=(255,255,255)
FA=lambda t:ImageFont.truetype('fontes/Anton-Regular.ttf',t);FP=lambda t:ImageFont.truetype('fontes/Poppins-SemiBold.ttf',t)
def fundo():
    im=Image.new('RGB',(W,H),(9,9,10));d=ImageDraw.Draw(im)
    for y in range(20,H,40):
        for x in range(20,W,40):d.ellipse((x-1.7,y-1.7,x+1.7,y+1.7),fill=(42,42,44))
    return im
def gig(im,s,topo,larg=900,alt=None,cor=AM):
    f=FA(400);b=f.getbbox(s);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),s,255,font=f)
    h=alt or round(larg*g.height/g.width);w=larg
    if alt and g.width*alt/g.height<larg:w=round(g.width*alt/g.height)
    g=g.resize((w,h),3);l=Image.new('L',(W,H),0);l.paste(g,((W-w)//2,topo))
    im.paste((0,0,0),(0,0),l.filter(ImageFilter.GaussianBlur(26)).point(lambda v:int(v*.55)));im.paste(cor,(0,0),l);return topo+h
def txt(im,s,y,t,cor=BR,f=FP):
    ft=f(t);w=ft.getlength(s);x=(W-w)/2;assert x>=90,(s,x)
    l=Image.new('L',(W,H),0);ImageDraw.Draw(l).text((x,y),s,255,font=ft,anchor='ls')
    im.paste((0,0,0),(0,0),l.filter(ImageFilter.GaussianBlur(12)).point(lambda v:int(v*.9)));im.paste(cor,(0,0),l)
def cena(t,pal,topo,linhas,y0=330,alt=None,esc=1.0,cx=.5,cor=AM):
    a=Image.open(f'f_{t}.png').convert('RGB');m=Image.open(f'm_{t}.png')
    w=round(1080*esc);h=round(1440*esc);a=a.resize((w,h),3);m=m.resize((w,h),3).filter(ImageFilter.GaussianBlur(1.2));x=-round((w-1080)*cx)
    im=fundo();n=np.asarray(a,np.float32);g=n.mean(2,keepdims=True)
    b=Image.fromarray(((n*.25+g*.75)*.42).clip(0,255).astype(np.uint8))
    yy=np.arange(h);fade=np.clip(yy/260,0,1)*np.clip((h-yy)/420,0,1);fade=np.repeat((fade*fade*(3-2*fade))[:,None],w,1)
    im.paste(b,(x,y0),Image.fromarray((fade*255).astype(np.uint8)))
    print(pal,'até',gig(im,pal,topo,alt=alt,cor=cor))
    fb=np.clip((h-yy)/420,0,1);fb=np.repeat(fb[:,None],w,1)
    mm=Image.fromarray((np.asarray(m,np.float32)*fb).astype(np.uint8))
    p=Image.fromarray((((n-128)*1.08+132)).clip(0,255).astype(np.uint8));im.paste(p,(x,y0),mm)
    gr=np.clip((np.arange(H)-1180)/280,0,1)*.80;im=Image.fromarray((np.asarray(im,np.float32)*(1-gr[:,None,None])).astype(np.uint8))
    for l in linhas:txt(im,*l)
    return im
cena('0.1','BORDERLINE',395,[('Sua filha tem médico.',1420,66),('E você?',1512,84,AM)]).save('quadro-1.png')
cena('8.3','RECEITA',300,[('A receita veio',1430,66),('no nome da sua filha.',1512,66)],alt=400).save('quadro-2.png')
cena('6.9','VOCÊ',262,[('vai estar em casa',1430,66),('quando a crise vier.',1512,66)],alt=430,y0=540).save('quadro-3.png')
im=fundo();gig(im,'7 DIAS',300,alt=430);txt(im,'PROTOCOLO',262,64,BR,FA)
for i in range(7):
    x=90+i*130;ImageDraw.Draw(im).rounded_rectangle((x,800,x+112,912),14,fill=AM if i==0 else (34,34,37));ImageDraw.Draw(im).text((x+56,856),str(i+1),font=FA(60),fill=(9,9,10) if i==0 else BR,anchor='mm')
txt(im,'Um procedimento por dia,',1040,56);txt(im,'para quem mora com alguém',1114,56);txt(im,'com borderline.',1188,56)
d=ImageDraw.Draw(im);d.rounded_rectangle((150,1280,930,1420),20,fill=(204,0,0));d.text((540,1350),'COMENTE COMEÇAR',font=FA(76),fill=BR,anchor='mm')
txt(im,'Dr. Fabio Schmidt, médico, CRM-SP 183549',1500,34,(205,205,205));im.save('quadro-4.png')
