# python3 f/vox.py npy SAIDA INI FIM [t ...] : você + b-roll no mesmo espaço; tempos na linha do tempo cortada (corte.py)
import sys; sys.path.insert(0,'f'); sys.path.insert(0,'.')
import video as v, skia, numpy as np
from corte import SEG
v.DUR=44.97
SRC=np.load('src.npy',mmap_mode='r'); MAT=np.load('mate.npy',mmap_mode='r')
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
ini=[];k=0
for a,b in SEG: n=round(b*30)-round(a*30); ini.append((k,k+n)); k+=n
ZS=[1,1,1,1,1,1.06,1,1,1.07,1.07,1,1,1.06]      # zoom leve por trecho, para o corte interno não pular
_c={}
def fonte(t):
    i=min(len(SRC)-1,max(0,int(t*30+1e-6))); i=7+i//2 if i<14 else i   # primeiro quadro já com o rosto na câmera
    if _c.get('i')!=i:
        f=SRC[i]; al=MAT[i]
        A=np.dstack([f,np.full(al.shape,255,np.uint8)]); P=np.dstack([f,al])
        mk=lambda a,at:skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kRGBA_8888_ColorType,alphaType=at)
        _c.update(i=i,a=mk(A,skia.kOpaque_AlphaType),p=mk(P,skia.kUnpremul_AlphaType))
    return _c,i
def D_(cfg,t): return cfg(t) if callable(cfg) else cfg
def matriz(i,d):
    s=next(j for j,(a,b) in enumerate(ini) if a<=i<b); z=ZS[s]*1.5
    m=skia.Matrix(); m.setScale(z,z); m.postTranslate(540*(1-ZS[s]),d); return m      # zoom preso no topo do quadro
def cantos(c,t):
    s=v.FO/max(150,v.FO+_c.get('dz',0)); r=70*cl((1-s)*3)
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(0,0,W,H),r,r),skia.ClipOp.kIntersect,True)
def fundo(k,cfg,tits):
    def d(c,t,al):
        _c['dz']=k*v.D-v.camera(t); f,i=fonte(t); m=matriz(i,D_(cfg,t)); lay=al<.999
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
        k=v.out(tt-a,.22) if a>0 else 1; al2=al*(.35+.65*k); c.save(); c.translate(v.CX-bx.centerX(),y+18*(1-k))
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
        c.save(); c.translate(502,1064+180*(1-k)); u=(t-t0)/3.6
        ay,ax=np.radians(-17+26*u),np.radians(5-4*u); R=np.array([[np.cos(ay),0,np.sin(ay)],[0,1,0],[-np.sin(ay),0,np.cos(ay)]])@np.array([[1,0,0],[0,np.cos(ax),-np.sin(ax)],[0,np.sin(ax),np.cos(ax)]])
        c.concat(skia.Matrix.MakeAll(*[float(q) for q in (R[0,0],R[0,1],0,R[1,0],R[1,1],0,-R[2,0]/2600,-R[2,1]/2600,1)]))
        z=e*(.97+.05*u); c.scale(z,z)
        c.drawImage(im,-w/2,-h/2,v.SO,skia.Paint(Alphaf=a,ImageFilter=skia.ImageFilters.DropShadow(0,14,26,26,C((0,0,0),.8)))); c.restore()
    return 0,d,None
I=v.INI=[0,4.47,8.30,9.80,12.80,16.36,20.03,25.83,28.96,36.0,39.33,v.DUR]
L=v.linha
hook=215
T3=[(22.05,24.0)];T4=[(33.6,35.3)];T5=[(43.2,46)]
v.CENAS=[
 rosto(0,hook,[(-1,9)],[g0('BORDERLINE',354,-2,850,99)],[L('A melhora que passa batido no',302,0,54)]+legs(1400,[(0,'Olha aqui comigo'),(.42,'cinco coisas'),(1.26,'que o borderline'),(1.94,'começa a fazer'),(2.64,'quando o tratamento'),(3.4,'está funcionando')],9)),
 [v.gigante('3 DIAS',384,6.80,800),v.pessoa('dias',502,1400,790,4.2),L('Aquela discussão que custava',318,4.8,56),L('de relacionamento',1500,7.62,56)],
 rosto(2,110,[],[],legs(1430,[(0,'Hoje você até para,'),(9.32,'respira')],12)),
 [v.gigante('10 MIN',462,11.62,760),v.pessoa('conversa',502,1420,730,9.5),L('e consegue voltar',318,9.98,56),L('para a conversa',396,10.8,56),L('depois',1510,12.18,56)],
 rosto(4,110,[],[],legs(1430,[(0,'Segunda,'),(13.26,'você consegue falar'),(14.46,'para o outro'),(15.2,'que ficou magoado')],18)),
 [v.gigante('DOR',462,18.95,600,'cresce'),v.pessoa('dor',502,1990,1290,16.0,chao=False,vem=(0,260)),v.veu(1380,1600),L('sem precisar fazer ele entender',318,16.55,54),L('o mesmo tamanho da',396,18.35,54)],
 rosto(6,290,T3,[g0('RECONHECE',290,22.08,860,24.0)],legs(1490,[(0,'A terceira,'),(20.56,'você passa'),(21.14,'do ponto em algo,'),(22.08,''),(23.12,'e não sai'),(23.76,'dali achando'),(24.5,'que você é'),(24.94,'uma pessoa horrível')],27)),
 [v.gigante('NÃO VAI DAR',430,27.82,840),v.pessoa('mesa',502,1420,810,25.5),L('Alguém que você ama diz que',340,26.44,56),L('para te ver',1510,28.42,56)],
 rosto(8,290,T4,[g0('CRISE',290,33.64,600,35.3)],legs(1490,[(0,'Bate uma tristeza,'),(29.88,'mas logo'),(30.22,'você entende'),(30.84,'que talvez'),(31.3,'a pessoa tenha'),(31.96,'um outro compromisso'),(32.83,'E a quinta,'),(33.4,'vem uma'),(33.66,''),(34.04,'e você não'),(35.08,'pega isso')],38)),
 [v.gigante('INTEIRO',456,37.8,720),calend(35.7),L('como argumento',318,36.05,56),L('para dizer que o tratamento',396,36.8,54),L('não funcionou',1528,38.28,56)],
 rosto(10,290,T5,[g0('LUGAR',352,43.98,560,99)],[L('não saiu do',302,43.3,54)]+legs(1490,[(0,'Manda esse vídeo'),(39.86,'para quem está'),(40.32,'se esforçando muito'),(41.36,'para melhorar,'),(42.12,'mas que ainda'),(42.5,'assim acha que'),(43.3,'')],46)),
]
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
