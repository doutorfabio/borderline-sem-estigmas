# python3 quadros.py PASTA_SAIDA : 4 quadros parados, 1080x1920
import sys,os,numpy as np,skia
from PIL import Image
AQ=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920; ML,MR,YT,YB=90,990,250,1580
F={k:skia.Typeface.MakeFromFile(f'{AQ}/fontes/{v}') for k,v in dict(an='Anton-Regular.ttf',po='Poppins-SemiBold.ttf').items()}
OURO,OFF=(0xF6,0xCF,0x6B),(255,255,255); SO=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
C=lambda c,a=1:skia.Color(*c,round(255*a))
def rec(n):
    im=Image.open(f'{AQ}/../recortes/{n}.png').convert('RGBA'); return skia.Image.fromarray(np.asarray(im).copy(),colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
R={n:rec(n) for n in 'mae-frente mae-costas mae-sentada filha-alterada filha-sentada relogio xicara porta'.split()}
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
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((gx,gy),900,[C((255,214,140),.10),C((255,214,140),0)]),Dither=True))
    p=skia.Paint(AntiAlias=True,Color=C(OFF,.13))
    for y in range(20,H,40):
        for x in range(20,W,40): c.drawCircle(x,y,1.7,p)
def gigante(c,s,topo,larg=900):
    _,b=tinta(s,'an',100); t=100*larg/b.width(); p,b=tinta(s,'an',t); c.save(); c.translate(W/2-b.centerX(),topo-b.top())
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
def linha(c,s,y,t=56,cor=OFF,cx=540,f='po',a=1,chk=True):
    p,b=tinta(s,f,t); c.save(); c.translate(cx-b.centerX(),y); c.drawPath(p,skia.Paint(AntiAlias=True,Color=C((0,0,0),.7*a),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,10))); c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(cor,a))); c.restore()
    k=(cx-b.width()/2,y+b.top(),cx+b.width()/2,y+b.bottom())
    if chk and (k[0]<ML or k[2]>MR or k[1]<YT or k[3]>YB): erros.append((s,k))

def q1(c):
    fundo(c); gigante(c,'22:40',262); foto(c,'mae-frente',540,2045,1560)
    foto(c,'relogio',178,1345,390); foto(c,'xicara',918,1365,310); base(c,1230)
    linha(c,'Você pergunta',1478); linha(c,'se está tudo bem.',1552)
def q2(c):
    fundo(c,560); gigante(c,'CALMA',262); foto(c,'filha-alterada',700,1985,1500)
    foto(c,'mae-costas',140,2270,1430,borra=5,esc=.62); base(c,1230)
    linha(c,'Você pede calma.',1478); linha(c,'Explica. Prova.',1552)
def q3(c):
    fundo(c,540,1000); gigante(c,'BRIGA',262)
    # planta da casa em metros (10 x 12), deitada em perspectiva
    m=skia.Matrix(); m.setPolyToPoly([skia.Point(0,0),skia.Point(10,0),skia.Point(10,12),skia.Point(0,12)],[skia.Point(215,745),skia.Point(865,745),skia.Point(1030,1392),skia.Point(50,1392)])
    P=lambda x,y:(lambda q:(q.x(),q.y()))(m.mapPoints([skia.Point(x,y)])[0])
    c.save(); c.concat(m)
    c.drawRect(skia.Rect(0,0,10,12),skia.Paint(Color=C((17,18,21),.97)))
    for r,a in (((0,7,5.2,12),.10),((6,0,10,5),.10)): c.drawRect(skia.Rect(*r),skia.Paint(Color=C(OURO,a)))
    g=skia.Paint(AntiAlias=True,Color=C(OFF,.07),StrokeWidth=.03,Style=skia.Paint.kStroke_Style)
    for i in range(1,12): c.drawLine(0,i,10,i,g)
    for i in range(1,10): c.drawLine(i,0,i,12,g)
    pa=skia.Paint(AntiAlias=True,Color=C((232,230,224)),StrokeWidth=.17,Style=skia.Paint.kStroke_Style,StrokeCap=skia.Paint.kSquare_Cap)
    for a in ((0,0,10,0),(10,0,10,12),(10,12,6.6,12),(5.2,12,0,12),(0,12,0,0),(0,7,3.2,7),(4.7,7,5.2,7),(5.2,7,5.2,12),(0,5,4.4,5),(4.4,0,4.4,5),(6,0,6,1.5),(6,3.3,6,5),(6,5,10,5),(6.6,7,10,7),(6.6,7,6.6,8.4),(6.6,9.8,6.6,12)): c.drawLine(*a,pa)
    t=skia.Path(); t.moveTo(2.5,9.6); t.cubicTo(3.9,9.0,3.95,7.6,3.95,6.9); t.cubicTo(3.95,5.6,5.2,6.2,5.2,4.4); t.cubicTo(5.2,2.6,5.5,2.4,6.9,2.4)
    for w,a,b in ((.9,.22,.35),(.3,1,0)):
        p=skia.Paint(AntiAlias=True,Color=C(OURO,a),StrokeWidth=w,Style=skia.Paint.kStroke_Style,StrokeCap=skia.Paint.kRound_Cap)
        if b: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,b))
        c.drawPath(t,p)
    s=skia.Path(); s.addPoly([skia.Point(7.6,2.4),skia.Point(6.75,1.8),skia.Point(6.75,3.0)],True); c.drawPath(s,skia.Paint(AntiAlias=True,Color=C(OURO))); c.restore()
    x,y=P(8.9,3.0); chao(c,x,y-6,105,12); foto(c,'filha-sentada',x+6,y+4,310)
    x,y=P(1.6,10.3); chao(c,x,y-8,100,14); foto(c,'xicara',x,y+6,190)
    x,y=P(2.6,11.5); linha(c,'cozinha',y,54,cx=x+10); x,y=P(8.05,4.72); linha(c,'quarto',y,54,cx=x)
    linha(c,'A briga sai da cozinha',1484,56); linha(c,'e chega ao quarto.',1558,56)
def q4(c):
    fundo(c,420,800); gigante(c,'AQUI',262); luzchao(c,560,1340,560,120)
    chao(c,1000,1300,190,10); c.save(); c.translate(2000,0); c.scale(-1,1); foto(c,'porta',1000,1304,850,esc=.86); c.restore()   # espelhada: maçaneta à vista
    chao(c,400,1386,210,13); chao(c,490,1396,120,10); foto(c,'mae-sentada',400,1398,830)
    linha(c,'Eu tô aqui.',1492,76); linha(c,'Daqui a pouco a gente conversa.',1562,54)
os.makedirs(sys.argv[1],exist_ok=True)
for i,q in enumerate((q1,q2,q3,q4),1):
    s=skia.Surface(W,H); q(s.getCanvas()); s.makeImageSnapshot().save(f'{sys.argv[1]}/quadro-{i}.png',skia.kPNG)
print('fora da área:',erros)
