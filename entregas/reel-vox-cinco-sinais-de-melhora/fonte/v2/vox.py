# python3 f/vox.py npy SAIDA INI FIM [t ...] : você + b-roll no mesmo espaço; tempos na linha do tempo cortada (corte.py)
import sys; sys.path.insert(0,'v2')
import video as v, skia, numpy as np
from corte2 import S,DUR,CENA
v.DUR=DUR; IDX=np.load('v2/idx.npy')
SRC=np.load('v2/src.npy',mmap_mode='r'); MAT=np.load('v2/mate.npy',mmap_mode='r')
W,H=1080,1920; C=v.C; cl=v.cl
# ---- clipes: limite de quadros e borda macia
LIM={'dor':88}
_q=v.quadro
def quadro(n,t):
    if n not in v.CL:
        a=np.load(f'npy/{n}.npy')[:LIM.get(n)]
        if n=='dor':
            a=a.copy(); g=np.ones(a.shape[2]); g[:50]=np.linspace(0,1,50)**1.5
            a[...,3]=(a[...,3]*g).astype(np.uint8)
        v.CL[n]=a
    return _q(n,t)
v.quadro=quadro
# ---- rosto
_c={}
def fonte(t):
    i=min(len(SRC)-1,max(0,int(t*30+1e-6)))
    if _c.get('i')!=i:
        f=SRC[i]; al=MAT[i]
        A=np.dstack([f,np.full(al.shape,255,np.uint8)]); P=np.dstack([f,al])
        mk=lambda a,at:skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kRGBA_8888_ColorType,alphaType=at)
        _c.update(i=i,a=mk(A,skia.kOpaque_AlphaType),p=mk(P,skia.kUnpremul_AlphaType))
    return _c,i
def D_(cfg,t): return cfg(t) if callable(cfg) else cfg
def matriz(i,d):
    m=skia.Matrix(); m.setScale(1.5,1.5); m.postTranslate(0,d); return m      # rosto parado: sem zoom nem deslize
def cantos(c,t):
    pass
def fundo(k,cfg,tits):
    def d(c,t,al):
        f,i=fonte(t); m=matriz(i,D_(cfg,t)); lay=al<.999
        if lay: c.saveLayerAlpha(None,int(255*al))
        else: c.save()
        cantos(c,t); c.drawRect(skia.Rect(0,0,W,H),skia.Paint(Color=C((10,5,5))))
        c.save(); c.concat(m)
        p=skia.Paint(Shader=f['a'].makeShader(skia.TileMode.kClamp,skia.TileMode.kMirror,v.SO)); c.drawRect(skia.Rect(-400,-400,1120,1280),p); c.restore()
        dd=D_(cfg,t); c.save(); c.clipRect(skia.Rect(0,0,W,dd)); c.concat(m); p.setImageFilter(skia.ImageFilters.Blur(14,14)); c.drawRect(skia.Rect(-400,-400,1120,20),p); c.restore()
        e=max([cl((t-a)/.25)*cl((b-t)/.25) for a,b in tits] or [0]); 
        c.drawRect(skia.Rect(0,0,W,760),skia.Paint(Dither=True,Shader=skia.GradientShader.MakeLinear([(0,100),(0,760)],[C((8,3,3),.68+.20*e),C((8,3,3),0)])))
        c.restore()
    return 0,d,None
def frente(k,cfg,tits):
    def d(c,t,al):
        f,i=fonte(t)
        if al>.999:
          if any(a-.05<=t<=b for a,b in tits):
            c.save(); cantos(c,t); c.concat(matriz(i,D_(cfg,t))); c.drawImage(f['p'],0,0,v.SO); c.restore()
        c.save(); cantos(c,t)
        c.drawRect(skia.Rect(0,1500,W,H),skia.Paint(Dither=True,Shader=skia.GradientShader.MakeLinear([(0,1500),(0,1860)],[C((8,5,6),0),C((8,5,6),.95*al)]))); c.restore()
    return 0,d,None
def ate(cam,fim):          # camada some em .15 s
    z,d,r=cam
    return (z,lambda c,t,al:d(c,t,al*cl((fim-t)/.15)) if t<fim else None,r)
def g0(s,topo,t0,larg,fim,modo=''): z,d,r=v.gigante(s,topo,t0,larg,modo); return ate((0,d,r),fim)
def leg(s,y,a,b,t=50):
    p,bx=v.tin(s,'po',t)
    def d(c,tt,al):
        if not(a<=tt<b): return
        k=1; al2=al; c.save(); c.translate(v.CX-bx.centerX(),y+18*(1-k))
        c.drawPath(p,skia.Paint(AntiAlias=True,Color=C((0,0,0),.85*al2),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,9)))
        c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(v.OFF,al2))); c.restore()
    return 'txt',d,(v.CX-bx.width()/2,y+bx.top(),v.CX+bx.width()/2,y+bx.bottom())
def legs(y,l,fim): return [leg(s,y,a,l[i+1][0] if i+1<len(l) else fim) for i,(a,s) in enumerate(l) if s]
def rosto(k,cfg,tits,ts,ls): return [fundo(k,cfg,tits)]+ts+[frente(k,cfg,tits)]+ls
def calend(t0):
    im=v.quadro('cal',0); w,h=im.width(),im.height(); e=735/h
    def d(c,t,al):
        k=v.out(t-t0,.7); a=al*cl((t-t0)/.12)
        if a<=0: return
        c.save(); c.translate(502,1070); u=(t-t0)/3.6
        ay,ax=np.radians(-7),np.radians(2); R=np.array([[np.cos(ay),0,np.sin(ay)],[0,1,0],[-np.sin(ay),0,np.cos(ay)]])@np.array([[1,0,0],[0,np.cos(ax),-np.sin(ax)],[0,np.sin(ax),np.cos(ax)]])
        c.concat(skia.Matrix.MakeAll(*[float(q) for q in (R[0,0],R[0,1],0,R[1,0],R[1,1],0,-R[2,0]/2600,-R[2,1]/2600,1)]))
        z=e*(1+.012*u); c.scale(z,z)
        c.drawImage(im,-w/2,-h/2,v.SO,skia.Paint(Alphaf=a,ImageFilter=skia.ImageFilters.DropShadow(0,14,26,26,C((0,0,0),.8)))); c.restore()
    return 0,d,None
L=v.linha; G=v.gigante; D0=280
def P(n,x,base,alt,t0,desl=0,chao=True):      # entra já no lugar, com 2% de aproximação bem lenta
    z,d,r=v.pessoa(n,x,base,alt,t0,chao=chao,vem=(0,0),desl=desl)
    def d2(c,t,al):
        e=1+.02*cl((t-t0)/4); c.save(); c.translate(x,base); c.scale(e,e); c.translate(-x,-base); d(c,t,al); c.restore()
    return z,d2,r
T3=[(S(38.85),S(40.75))];T4=[(S(52.7),S(54.1))];T5=[(S(84.4),99)]
B=[S(19.95)-.14,S(23.36)-.10,S(24.95)-.10,S(29.84)-.14,S(32.93)-.12,S(36.85)-.14,S(43.03)-.14,S(46.35)-.10,S(55.2)-.10,S(79.96)-.14]
v.INI=[0]+B+[DUR]; A=lambda k:v.INI[k]-.3
def num(n,topo,a,b):      # número do item: mesma altura e mesmo lugar nos cinco
    _,bx=v.tin(n,'an',100); return g0(n,topo,a,180*bx.width()/bx.height(),b)
N=[(v.INI[1]+.2,S(21.70)),(v.INI[4]+.2,S(31.45)),(v.INI[6]+.2,S(38.80)),(v.INI[7]+.2,S(44.90)),(S(52.405)-.15,S(52.68))]
v.CENAS=[
 rosto(0,D0,[(-1,99)],[g0('BORDERLINE',394,-2,850,99)],[L('5 coisas que mostram',272,-1,58),L('melhora no',344,-1,58)]+legs(1480,[(-1,'Cinco coisas'),(S(1.26),'que o borderline'),(S(1.94),'começa a fazer'),(S(2.64),'quando o tratamento'),(S(3.4),'está funcionando')],99)),
 [num('1',300,*N[0]),G('3 DIAS',384,S(21.78),800),P('dias',502,1400,790,A(1)),leg('Aquela discussão que custava',1500,S(19.95),S(21.70),54),L('Aquela discussão que custava',318,S(21.70),54),L('de relacionamento',1500,S(22.55),56)],
 rosto(2,D0,[],[],legs(1480,[(v.INI[2]+.2,'Hoje você até para,'),(S(24.3),'respira')],99)),
 [G('10 MIN',462,S(26.6),760),P('conversa',502,1420,730,A(3)),L('e consegue voltar',318,S(24.95),56),L('para a conversa',396,S(25.76),56),L('depois',1510,S(27.18),56)],
 rosto(4,D0,[N[1]],[num('2',300,*N[1])],legs(1480,[(v.INI[4]+.2,'Você consegue falar'),(S(30.76),'para o outro'),(S(31.5),'que ficou magoado')],99)),
 [G('DOR',462,S(35.42),600),P('dor',502,1990,1290,A(5),chao=False),v.veu(1380,1600),L('sem precisar fazer ele entender',318,S(32.93),54),L('o mesmo tamanho da',396,S(34.84),54)],
 rosto(6,D0,[N[2]]+T3,[num('3',300,*N[2]),g0('RECONHECE',300,S(38.88),850,S(40.7))],legs(1480,[(v.INI[6]+.2,'A terceira,'),(S(37.36),'você passa'),(S(37.92),'do ponto em algo,'),(S(38.88),''),(S(40.12),'e não sai'),(S(40.72),'dali achando'),(S(41.46),'que você é'),(S(41.9),'uma pessoa horrível')],99)),
 [num('4',300,*N[3]),G('NÃO VAI DAR',430,S(44.96),840),P('mesa',502,1420,810,A(7)),leg('Alguém que você ama diz que',1500,S(43.6),S(44.90),54),L('Alguém que você ama diz que',340,S(44.90),54),L('para te ver',1510,S(45.56),56)],
 rosto(8,D0,[N[4]]+T4,[num('5',300,*N[4]),g0('CRISE',300,S(52.72),560,S(54.1))],legs(1480,[(v.INI[8]+.2,'Bate uma tristeza,'),(S(47.18),'mas logo'),(S(47.52),'você entende'),(S(48.12),'que talvez'),(S(48.6),'a pessoa tenha'),(S(49.26),'um outro compromisso'),(S(52.42)-.12,'Vem uma'),(S(52.72),''),(S(53.2),'e você não'),(S(54.12),'pega isso')],99)),
 [G('INTEIRO',456,S(56.98),720),calend(A(9)),L('como argumento',318,S(55.2),56),L('para dizer que o tratamento',396,S(55.92),54),L('não funcionou',1528,S(57.48),56)],
 rosto(10,D0,T5,[g0('LUGAR',352,S(85.16),520,99)],[L('não saiu do',302,S(84.42),54)]+legs(1480,[(v.INI[10]+.2,'Manda esse vídeo'),(S(80.46),'para quem está'),(S(80.9),'se esforçando muito'),(S(81.94),'para melhorar,'),(S(83.28),'mas que ainda'),(S(83.6),'assim acha que'),(S(84.4),'')],99)),
]
# ---- câmera calma: entra na cena com uma aproximação curta e troca suave, sem borrão
TR=.40; PT=[skia.Point(*p) for p in v.PONTOS]
def pinta(c,i,t,esc):
    c.clear(C((7,7,8)))
    c.drawPaint(skia.Paint(Dither=True,Shader=skia.GradientShader.MakeRadial((v.CX,v.CY),950,[C((255,184,60),.07),C((255,184,60),0)])))
    c.drawPoints(skia.Canvas.kPoints_PointMode,PT,skia.Paint(AntiAlias=True,Color=C(v.OFF,.12),StrokeWidth=3.4,StrokeCap=skia.Paint.kRound_Cap))
    c.save(); c.translate(v.CX,v.CY); c.scale(esc,esc); c.translate(-v.CX,-v.CY)
    for _,d,_ in v.CENAS[i]: d(c,t,1)
    c.restore()
def render(t):
    i=max(j for j in range(len(v.CENAS)) if j==0 or t>=v.INI[j]-TR/2); s=skia.Surface(W,H)
    u=1 if i==0 else cl((t-v.INI[i]+TR/2)/TR); u=u*u*(3-2*u); entra=1+(0.06 if i%2==0 else 0)*(1-u)      # ao voltar para você, assenta de 1,06 para 1
    if u>=1: pinta(s.getCanvas(),i,t,1)
    else:
        a=skia.Surface(W,H); pinta(a.getCanvas(),i-1,t,1+.10*u); b=skia.Surface(W,H); pinta(b.getCanvas(),i,t,entra if i%2==0 else .94+.06*u)
        c=s.getCanvas(); c.drawImage(b.makeImageSnapshot(),0,0); c.drawImage(a.makeImageSnapshot(),0,0,v.SO,skia.Paint(Alphaf=1-u))
    return s.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3]
v.render=render
if __name__=='__main__':
    import subprocess
    for i,cn in enumerate(v.CENAS):
        for *_,r in cn:
            if r and (r[0]<v.ML or r[2]>v.MR or r[1]<v.YT or r[3]>v.YB): print('fora',i,[round(x) for x in r])
    s=sys.argv[2]
    if len(sys.argv)>5:
        from PIL import Image
        ims=[Image.fromarray(v.render(float(q))) for q in sys.argv[5:]]
        if s.endswith('.jpg'):
            n=len(ims); S=Image.new('RGB',(360*min(n,8),640*((n+7)//8)))
            for j,m in enumerate(ims): S.paste(m.resize((360,640),Image.LANCZOS),(360*(j%8),640*(j//8)))
            S.save(s,quality=90)
        else: ims[0].save(s)
    else:
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','fast','-crf','14','-threads','1','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',s],stdin=subprocess.PIPE)
        for q in range(int(sys.argv[3]),int(sys.argv[4])): p.stdin.write(v.render(q/30).tobytes())
        p.stdin.close(); p.wait()
