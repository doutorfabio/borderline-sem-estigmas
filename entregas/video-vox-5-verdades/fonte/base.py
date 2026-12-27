import cv2,numpy as np,skia
W,H=1080,1920
AZ,VM,CR,MD=(20,30,74),(232,54,38),(241,233,215),(126,160,200)
F={'a':skia.Typeface.MakeFromFile('Anton.ttf'),'k':skia.Typeface.MakeFromFile('Kaushan.ttf')}
m=skia.FontMgr(); f=skia.Typeface.MakeFromFile('Montserrat.ttf')
F['m']=f.makeClone(skia.FontArguments().setVariationDesignPosition(skia.FontArguments.VariationPosition(skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght','big'),800)]))))
C=lambda c,a=1:skia.Color(*c,int(255*a))
def path(s,f,t):
    ft=skia.Font(F[f],t);p=skia.Path();x=0;g=ft.textToGlyphs(s)
    for q,w in zip(g,ft.getWidths(g)):
        o=ft.getPath(q)
        if o:p.addPath(o,x,0)
        x+=w
    return p,p.computeTightBounds()
class Q:
    def __init__(s,papel):
        s.a=np.empty((H,W,3),np.float32);s.a[:]=np.array(papel)/255
    def multiply(s,img):s.a*=img
    def over(s,rgb,al):s.a=s.a*(1-al[...,None])+rgb*al[...,None]
    def camada(s,fn,mult=False,gasto=0.0,seed=1):
        b=np.zeros((H,W,4),np.uint8);sf=skia.Surface(b);fn(sf.getCanvas());sf.flushAndSubmit() if hasattr(sf,'flushAndSubmit') else None
        im=sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType).astype(np.float32)/255
        al=im[...,3]*(1-gasto*desgaste(seed)); c=im[...,:3]
        if mult:s.a*=1-al[...,None]*(1-c)
        else:s.over(c,al)
    def salva(s,n):
        r=np.random.default_rng(9)
        fib=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),1.6);fib/=fib.std()
        g=r.normal(0,1,(H,W)).astype(np.float32)
        a=s.a*(1+.022*fib+.018*g)[...,None]
        cv2.imwrite(n,(np.clip(a,0,1)*255).astype(np.uint8)[...,::-1])
def desgaste(seed):
    r=np.random.default_rng(seed);n=r.normal(0,1,(H,W)).astype(np.float32)
    f=cv2.GaussianBlur(n,(0,0),1.3);f/=f.std();b=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),60);b/=b.std()
    return np.clip((f+b*.45-1.75)*3,0,1)
def larg(s,f,w):
    _,b=path(s,f,100);return 100*w/b.width()
def texto(s,f,t,cx,topo,cor,ang=0,cont=None,som=None,sk=0):
    def d(c):
        p,b=path(s,f,t);c.save();c.translate(cx,topo+b.height()/2);c.rotate(ang);c.skew(sk,0);c.translate(-b.centerX(),-b.centerY())
        if som:
            c.save();c.translate(9,11);c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(som)));c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(som),Style=skia.Paint.kStroke_Style,StrokeWidth=20,StrokeJoin=skia.Paint.kRound_Join));c.restore()
        if cont:c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(cont),Style=skia.Paint.kStroke_Style,StrokeWidth=16,StrokeJoin=skia.Paint.kRound_Join))
        c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(cor)));c.restore()
    return d
def alt(s,f,t):return path(s,f,t)[1].height()
def bloco(x0,y0,x1,y1,cor,seed=3):
    r=np.random.default_rng(seed)
    def d(c):
        p=skia.Path();P=[(x,y0+r.normal(0,1.6)) for x in range(x0,x1,9)]+[(x1+r.normal(0,1.6),y) for y in range(y0,y1,9)]+[(x,y1+r.normal(0,1.6)) for x in range(x1,x0,-9)]+[(x0+r.normal(0,1.6),y) for y in range(y1,y0,-9)]
        p.addPoly([skia.Point(*q) for q in P],True);c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(cor)))
    return d
ss=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
def tintas(g,t1,t2,w=.05,claro=CR):
    n=np.array(AZ)/255;md=np.array(MD)/255;c=np.array(claro)/255
    a=ss(g,t1-w,t1+w)[...,None];b=ss(g,t2-w,t2+w)[...,None]
    return (n*(1-a)+md*a)*(1-b)+c*b
