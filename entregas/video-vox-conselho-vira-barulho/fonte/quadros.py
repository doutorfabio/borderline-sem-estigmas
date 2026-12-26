# python3 quadros.py PASTA_SAIDA : 4 quadros parados, 1080x1920
import sys,os,numpy as np,skia
from PIL import Image
AQ=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920; ML,MR,YT,YB=54,950,250,1536
F={k:skia.Typeface.MakeFromFile(f'{AQ}/fontes/{v}') for k,v in dict(an='Anton-Regular.ttf',po='Poppins-SemiBold.ttf').items()}
OURO,OFF=(0xC9,0xE7,0xB0),(255,255,255); SO=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
C=lambda c,a=1:skia.Color(*c,round(255*a))
def rec(n):
    im=Image.open(f'{AQ}/../recortes/{n}.png').convert('RGBA'); return skia.Image.fromarray(np.asarray(im).copy(),colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
R={n:rec(n) for n in 'mae-sentada filha-alterada filha-sentada relogio xicara'.split()}
erros=[]
def tinta(s,f,t):
    ft=skia.Font(F[f],t); ft.setHinting(skia.FontHinting.kNone); ft.setSubpixel(True); p=skia.Path(); x=0
    for g,w in zip(ft.textToGlyphs(s),ft.getWidths(ft.textToGlyphs(s))):
        q=ft.getPath(g)
        if q: p.addPath(q,x,0)
        x+=w
    return p,p.computeTightBounds()
def fundo(c,gx=540,gy=760):
    c.clear(C((7,7,8)))
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((gx,gy),900,[C((170,215,140),.10),C((170,215,140),0)]),Dither=True))
    p=skia.Paint(AntiAlias=True,Color=C(OFF,.13))
    for y in range(20,H,40):
        for x in range(20,W,40): c.drawCircle(x,y,1.7,p)
def gigante(c,s,topo,larg=860):
    _,b=tinta(s,'an',100); t=100*larg/b.width(); p,b=tinta(s,'an',t); c.save(); c.translate(502-b.centerX(),topo-b.top())
    for sg,a in ((60,.30),(18,.28)): c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(OURO,a),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,sg)))
    c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(OURO))); c.restore(); print(s,'gigante',round(t),'de',topo,'a',round(topo+b.height())); return topo+b.height()
def foto(c,n,x,y,h,borra=0,esc=1,som=True):
    """x = centro, y = base, h = altura"""
    im=R[n]; w=h*im.width()/im.height(); r=skia.Rect.MakeXYWH(x-w/2,y-h,w,h)
    f=None
    if esc<1: f=skia.ColorFilters.Matrix([esc,0,0,0,0, 0,esc,0,0,0, 0,0,esc,0,0, 0,0,0,1,0])
    if som:
        p=skia.Paint(ImageFilter=skia.ImageFilters.DropShadowOnly(0,14,34,34,C((0,0,0),.85))); c.drawImageRect(im,r,SO,p)
    p=skia.Paint(AntiAlias=True)
    if f: p.setColorFilter(f)
    if borra: p.setImageFilter(skia.ImageFilters.Blur(borra,borra))
    c.drawImageRect(im,r,SO,p); return r
def chao(c,x,y,rx,ry=16,a=.9):
    c.drawOval(skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry),skia.Paint(Color=C((0,0,0),a),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14)))
def luzchao(c,x,y,rx,ry,a=.16):
    c.save(); c.translate(x,y); c.scale(1,ry/rx); c.drawCircle(0,0,rx,skia.Paint(Dither=True,Shader=skia.GradientShader.MakeRadial((0,0),rx,[C((255,225,170),a),C((255,225,170),0)]))); c.restore()
def base(c,y0=1180,a=.94):
    c.drawRect(skia.Rect(0,y0,W,H),skia.Paint(Dither=True,Shader=skia.GradientShader.MakeLinear([(0,y0),(0,1500)],[C((5,5,6),0),C((5,5,6),a)])))
def linha(c,s,y,t=56,cor=OFF,cx=502,f='po',a=1,chk=True):
    p,b=tinta(s,f,t); c.save(); c.translate(cx-b.centerX(),y); c.drawPath(p,skia.Paint(AntiAlias=True,Color=C((0,0,0),.7*a),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,10))); c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(cor,a))); c.restore()
    k=(cx-b.width()/2,y+b.top(),cx+b.width()/2,y+b.bottom())
    if chk and (k[0]<ML or k[2]>MR or k[1]<YT or k[3]>YB): erros.append((s,k))

def balao(c,s,x,y,ang,t=60):
    p,b=tinta(s,'po',t); w,hh=b.width()+76,t*1.75; r=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2,-hh/2,w,hh),26,26)
    c.save(); c.translate(x,y); c.rotate(ang)
    c.drawRRect(r,skia.Paint(AntiAlias=True,Color=C((0,0,0),.8),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,22)))
    c.drawRRect(r,skia.Paint(AntiAlias=True,Color=C(OFF))); c.translate(-b.centerX(),t*.35); c.drawPath(p,skia.Paint(AntiAlias=True,Color=C((15,58,58)))); c.restore()
    if x-w/2-6<ML or x+w/2+6>MR: erros.append((s,x-w/2,x+w/2))
def q1(c):
    fundo(c,502,900); linha(c,'Na crise do borderline,',318,62); linha(c,'conselho vira',396,62)
    gigante(c,'BARULHO',452); luzchao(c,470,1500,520,90); chao(c,470,1488,320,20); foto(c,'filha-sentada',432,1510,868)
def q2(c):
    fundo(c,600); linha(c,'Você falou tudo certo.',318,62); linha(c,'A crise',396,62); gigante(c,'CRESCEU',452); foto(c,'filha-alterada',650,2130,1470)
    balao(c,'Respira.',225,900,-5); balao(c,'Isso passa.',275,1090,4); base(c,1400); balao(c,'Amanhã você vê.',345,1455,-3,56)
def q3(c):
    fundo(c,502,900); linha(c,'Senta',318,62); gigante(c,'PERTO',374); luzchao(c,502,1385,540,100)
    chao(c,330,1360,215,14); foto(c,'mae-sentada',305,1374,730)
    chao(c,700,1362,190,16); c.save(); c.translate(1360,0); c.scale(-1,1); foto(c,'filha-sentada',680,1378,535); c.restore()
    linha(c,'Fala pouco e devagar.',1448,56); linha(c,'Estou aqui.',1518,56)
def q4(c):
    fundo(c,502,900); linha(c,'O conselho tem hora:',318,62); gigante(c,'DEPOIS',374); luzchao(c,502,1365,560,100)
    foto(c,'relogio',502,1245,600)
    chao(c,255,1358,185,16); foto(c,'xicara',255,1372,340)
    chao(c,749,1358,185,16); c.save(); c.translate(1498,0); c.scale(-1,1); foto(c,'xicara',749,1372,340); c.restore()
    linha(c,'Com a respiração de volta,',1452,52); linha(c,'a mesma frase chega diferente.',1520,52)
os.makedirs(sys.argv[1],exist_ok=True)
for i,q in enumerate((q1,q2,q3,q4),1):
    s=skia.Surface(W,H); q(s.getCanvas()); s.makeImageSnapshot().save(f'{sys.argv[1]}/quadro-{i}.png',skia.kPNG)
print('fora da área:',erros)
