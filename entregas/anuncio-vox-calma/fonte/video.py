# python3 video.py saida.mp4 q0 q1   |   python3 video.py --q PASTA t1 t2 ...
import sys,os,math,subprocess,numpy as np,skia
from PIL import Image
from tempo import K
AQ=os.path.dirname(os.path.abspath(__file__)); W,H,FPS,DUR=1080,1920,30,30; CX,CY=540,900
F={k:skia.Typeface.MakeFromFile(f'{AQ}/fontes/{v}') for k,v in dict(an='Anton-Regular.ttf',po='Poppins-SemiBold.ttf').items()}
OURO,OFF=(0xF6,0xCF,0x6B),(255,255,255); SO=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
C=lambda c,a=1:skia.Color(*c,max(0,min(255,round(255*a)))); BL=lambda s:skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s)
cl=lambda v:max(0.,min(1.,v)); mix=lambda a,b,p:a+(b-a)*p
def bez(x1,y1,x2,y2):
    u=np.linspace(0,1,400); xs=3*(1-u)**2*u*x1+3*(1-u)*u*u*x2+u**3; ys=3*(1-u)**2*u*y1+3*(1-u)*u*u*y2+u**3
    return lambda p:float(np.interp(cl(p),xs,ys))
CAM=bez(.6,0,.08,1); ENT=bez(.12,.85,.15,1)      # câmera: arranca e freia; entrada: chega rápido e freia
pr=lambda t,a,b:cl((t-a)/(b-a))
# ---------- sprites
def snap(w,h,f):
    s=skia.Surface(int(w),int(h)); s.getCanvas().clear(0); f(s.getCanvas()); return s.makeImageSnapshot().withDefaultMipmaps()
class Sp:   # foto recortada com sombra; h = altura lógica
    def __init__(s,n,h,borra=0,esc=1,som=True):
        a=np.asarray(Image.open(f'{AQ}/../recortes/{n}.png').convert('RGBA')).copy(); im=skia.Image.fromarray(a,colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
        k=h/im.height(); w=im.width()*k; s.asp=w/h; s.pad=pd=.09; P=h*pd; r=skia.Rect.MakeXYWH(P,P,w,h)
        def d(c):
            if som: c.drawImageRect(im,r,SO,skia.Paint(ImageFilter=skia.ImageFilters.DropShadowOnly(0,h*.010,h*.024,h*.024,C((0,0,0),.85))))
            p=skia.Paint(AntiAlias=True)
            if esc<1: p.setColorFilter(skia.ColorFilters.Matrix([esc,0,0,0,0,0,esc,0,0,0,0,0,esc,0,0,0,0,0,1,0]))
            if borra: p.setImageFilter(skia.ImageFilters.Blur(borra,borra))
            c.drawImageRect(im,r,SO,p)
        s.im=snap(w+2*P,h+2*P,d)
    def des(s,c,x,y,h,a=1,esp=False):
        if a<=.003: return
        w=h*s.asp; P=h*s.pad; r=skia.Rect.MakeXYWH(x-w/2-P,y-h-P,w+2*P,h+2*P); c.save()
        if esp: c.translate(2*x,0); c.scale(-1,1)
        c.drawImageRect(s.im,r,SO,skia.Paint(Alphaf=cl(a))); c.restore()
def tinta(s,f,t):
    ft=skia.Font(F[f],t); ft.setHinting(skia.FontHinting.kNone); ft.setSubpixel(True); p=skia.Path(); x=0; g=ft.textToGlyphs(s)
    for i,w in zip(g,ft.getWidths(g)):
        q=ft.getPath(i)
        if q: p.addPath(q,x,0)
        x+=w
    return p,p.computeTightBounds(),x
class Gig:  # palavra gigante com brilho leve
    def __init__(s,txt,larg=870,cor=OURO,brilho=1):
        _,b,_=tinta(txt,'an',100); p,b,_=tinta(txt,'an',100*larg/b.width()); s.w,s.h=b.width(),b.height(); s.P=P=170
        def d(c):
            c.translate(P-b.left(),P-b.top())
            for sg,a in ((55,.30),(17,.26)): c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(cor,a*brilho),MaskFilter=BL(sg)))
            c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(cor)))
        s.im=snap(s.w+2*P,s.h+2*P,d)
    def des(s,c,x,topo,k=1,a=1):
        if a<=.003: return
        P=s.P; cy=topo+s.h/2; c.drawImageRect(s.im,skia.Rect.MakeXYWH(x-(s.w/2+P)*k,cy-(s.h/2+P)*k,(s.w+2*P)*k,(s.h+2*P)*k),SO,skia.Paint(Alphaf=cl(a)))
print('sprites',file=sys.stderr)
MF,MC,MS=Sp('mae-frente',1560),Sp('mae-costas',1430,6,.62),Sp('mae-sentada',900)
FA,FS,PO=Sp('filha-alterada',1560),Sp('filha-sentada',980),Sp('porta',2400,esc=.88); RE,XI=Sp('relogio',900),Sp('xicara',420)
G={k:Gig(k) for k in ('22:40','GRITO','CALMA','BRIGA','BORDERLINE','AQUI','VOLTE','DIA 1')}; G['7']=Gig('7 DIAS',800); G['P']=Gig('PROTOCOLO',560,OFF,.0)
PT=snap(W+80,H+80,lambda c:[c.drawCircle(x,y,1.7,skia.Paint(AntiAlias=True,Color=C(OFF,.13))) for y in range(20,H+80,40) for x in range(20,W+80,40)])
_v=np.zeros((H,W,4),np.uint8); yy,xx=np.mgrid[0:H,0:W]; r=np.clip(1-np.hypot(xx-540,yy-780)/950,0,1)**1.6
_v[...,:3]=np.clip(np.array([7,7,8])+r[...,None]*np.array([24,20,13])+np.random.default_rng(1).uniform(0,1,(H,W,1)),0,255); _v[...,3]=255; FD=skia.Image.fromarray(_v,colorType=skia.kRGBA_8888_ColorType)
BASE=snap(W,H,lambda c:c.drawRect(skia.Rect(0,1210,W,H),skia.Paint(Dither=True,Shader=skia.GradientShader.MakeLinear([(0,1210),(0,1490)],[C((5,5,6),0),C((5,5,6),.94)]))))
# ---------- câmera: cada camada tem profundidade d (fundo > 1 > frente)
class Cam:
    def __init__(s,c,p=0,x=0,y=0,z=1,foco=(CX,CY),alvo=None,a=1): s.c,s.p,s.x,s.y,s.z,s.f,s.al,s.a=c,p,x,y,z,foco,alvo or foco,a
    def pt(s,x,y,d):
        k=d/(d-s.p); X=CX+(x-CX-s.x/d)*k; Y=CY+(y-CY-s.y/d)*k
        return s.al[0]+(X-s.f[0])*s.z,s.al[1]+(Y-s.f[1])*s.z,k*s.z
    def foto(s,sp,x,y,h,d=1,a=1,**kw): X,Y,k=s.pt(x,y,d); sp.des(s.c,X,Y,h*k,a*s.a,**kw)
    def gig(s,n,topo,d=1.7,a=1,k0=1,x=CX):
        g=G[n]; X,Y,k=s.pt(x,topo+g.h/2,d); g.des(s.c,X,Y-g.h/2,k*k0,a*s.a)
def pop(t,t0,dur=.5): p=pr(t,t0,t0+dur); return ENT(p),cl((t-t0)/.10)     # posição, opacidade
def palavra(cm,n,topo,t,t0,t1=99,d=1.7):
    if t<t0: return
    e,a=pop(t,t0,.55); s=cl((t-t1)/.16); cm.gig(n,topo+(1-e)*210-s*s*130,d,a*(1-s),.9+.1*e)
def chao(c,x,y,rx,ry=13,a=.9):
    c.drawOval(skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry),skia.Paint(Color=C((0,0,0),a),MaskFilter=BL(13)))
# ---------- transições (início, fim)
T1=(K['a_']-.22,K['a_']+.50); T2=(K['A']-.34,K['A']+.42); T3=(K['no']-.36,K['no']+.44); T4=(K['diga']-.60,K['diga']+.12); T5=(K['depois']-.05,K['depois']+.6); T6=(K['essa']-.34,K['essa']+.36)
TR=[T1,T2,T3,T4,T5,T6]
def c1(c,t):
    p=CAM(pr(t,*T1)); lz=math.exp(math.log(9)*p); d0=.05*t/T1[0]; f=(178,1150)
    q=Cam(c,min(d0,.05),z=lz,foco=f,alvo=(mix(f[0],CX,p),mix(f[1],CY,p)))
    e=ENT(pr(t+.10,0,.6)); q.gig('22:40',262+(1-e)*60,1.7,1,.95+.05*e); q.foto(MF,540,2045+(1-e)*90,1560)
    a=ENT(pr(t,.05,.65)); b=ENT(pr(t,.14,.74)); q.foto(XI,918+(1-b)*420,1365+(1-b)*160,310,.72)
    base(c,1-pr(p,0,.3)); q.foto(RE,178-(1-a)*430,1345+(1-a)*120,390,.8)
    X,Y,k=q.pt(178,1150,.8); return X,Y,195*.80*k,p
def base(c,a=1):
    if a>0: c.drawImage(BASE,0,0,SO,skia.Paint(Alphaf=cl(a)))
def c2(c,t,ze=1):
    s=CAM(pr(t,*T2)); t0=T1[1]; g1,g2=(ENT(pr(t,K[k]-.04,K[k]+.4)) for k in ('explica','prova'))      # a mãe insiste: um passo à frente a cada tentativa
    q=Cam(c,.012*(t-t0)*.6*(t>t0)+.028*g1+.03*g2,y=-1900*s,z=ze); 
    palavra(q,'GRITO',262,t,K['grito']-.05,K['v2']-.12); palavra(q,'CALMA',262,t,K['calma']-.05,T2[0]+.24)
    im=ENT(pr(t,K['grito']-.04,K['grito']+.4)); re=ENT(pr(t,K['explica'],K['explica']+.5))*.5+ENT(pr(t,K['prova'],K['prova']+.5))*.5
    q.foto(FA,700+14*re,1985,1500*(.95+.05*im)); 
    c.save(); base(c,1-s*2); c.restore()
    m=ENT(pr(t,K['v2']-.12,K['v2']+.5)); q.foto(MC,140-(1-m)*620+26*g1+26*g2,2270,1430,.62) if t>K['v2']-.12 else None
QF=[(215,745),(865,745),(1030,1392),(50,1392)]; Q0=[(140,-1500),(940,-1500),(940,-420),(140,-420)]
def planta(c,m,t):
    c.save(); c.concat(m); c.drawRect(skia.Rect(0,0,10,12),skia.Paint(Color=C((17,18,21),.97)))
    for r_,k in (((0,7,5.2,12),'cozinha'),((6,0,10,5),'quarto')): c.drawRect(skia.Rect(*r_),skia.Paint(Color=C(OURO,.13*cl((t-K[k]+.05)/.2))))
    g=skia.Paint(AntiAlias=True,Color=C(OFF,.07),StrokeWidth=.03,Style=skia.Paint.kStroke_Style)
    for i in range(1,12): c.drawLine(0,i,10,i,g)
    for i in range(1,10): c.drawLine(i,0,i,12,g)
    pa=skia.Paint(AntiAlias=True,Color=C((232,230,224)),StrokeWidth=.17,Style=skia.Paint.kStroke_Style,StrokeCap=skia.Paint.kSquare_Cap)
    for a in ((0,0,10,0),(10,0,10,12),(10,12,6.6,12),(5.2,12,0,12),(0,12,0,0),(0,7,3.2,7),(4.7,7,5.2,7),(5.2,7,5.2,12),(0,5,4.4,5),(4.4,0,4.4,5),(6,0,6,1.5),(6,3.3,6,5),(6,5,10,5),(6.6,7,10,7),(6.6,7,6.6,8.4),(6.6,9.8,6.6,12)): c.drawLine(*a,pa)
    v=CAM(pr(t,K['sai'],K['quarto']+.05))
    if v>.002:
        tr=skia.Path(); tr.moveTo(2.5,9.6); tr.cubicTo(3.9,9.0,3.95,7.6,3.95,6.9); tr.cubicTo(3.95,5.6,5.2,6.2,5.2,4.4); tr.cubicTo(5.2,2.6,5.5,2.4,6.9,2.4)
        me=skia.PathMeasure(tr,False); L=me.getLength()*v; sg=skia.Path(); me.getSegment(0,L,sg,True); po,ta=me.getPosTan(L)
        for w_,a,b in ((.9,.22,.35),(.3,1,0)):
            p=skia.Paint(AntiAlias=True,Color=C(OURO,a),StrokeWidth=w_,Style=skia.Paint.kStroke_Style,StrokeCap=skia.Paint.kRound_Cap)
            if b: p.setMaskFilter(BL(b))
            c.drawPath(sg,p)
        c.translate(po.x(),po.y()); c.rotate(math.degrees(math.atan2(ta.y(),ta.x()))); s=skia.Path(); s.addPoly([skia.Point(.7,0),skia.Point(-.15,-.6),skia.Point(-.15,.6)],True); c.drawPath(s,skia.Paint(AntiAlias=True,Color=C(OURO)))
    c.restore()
def mat(q): m=skia.Matrix(); m.setPolyToPoly([skia.Point(*p) for p in ((0,0),(10,0),(10,12),(0,12))],[skia.Point(*p) for p in q]); return m
MFIM=mat(QF); PM=lambda x,y:(lambda q:(q.x(),q.y()))(MFIM.mapPoints([skia.Point(x,y)])[0])
FX,FY=PM(8.9,3.0); FX+=6; FY+=4
def c3(c,t):
    e=CAM(pr(t,*T2)); s=CAM(pr(t,*T3)); z=math.exp(math.log(3.0)*s); al=(mix(FX,560,s),mix(FY,1400,s)); p=.035*pr(t,T2[1],T3[1])*(1-s)
    q=Cam(c,p,z=z,foco=(FX,FY),alvo=al,a=1-pr(s,.35,.85))
    palavra(q,'BRIGA',262,t,K['briga']-.05)
    if q.a>0:
        qd=[(mix(a[0],b[0],e),mix(a[1],b[1],e)) for a,b in zip(Q0,QF)]; qd=[q.pt(x,y,1)[:2] for x,y in qd]
        c.saveLayerAlpha(None,round(255*q.a)); planta(c,mat(qd),t); c.restore()
        x,y=PM(1.6,10.3); k,a=pop(t,K['da']-.02,.4); q.foto(XI,x,y+6-(1-k)*170,190,1,a)
    k,a=pop(t,K['quarto']-.06,.45)
    if t>=K['quarto']-.06 and t<T3[1]: X,Y,kk=q.pt(FX,FY,1); FS.des(c,X,Y-(1-k)*150,310*kk,a)
    for s_,x,y,k_ in (('cozinha',*PM(2.6,11.5),'cozinha'),('quarto',*PM(8.05,4.72),'quarto')): 
        X,Y,kk=q.pt(x+(10 if k_=='cozinha' else 0),y,1); txt(c,s_,X,Y,54*kk,cl((t-K[k_])/.12)*(1-pr(s,0,.3)),chk=s<.01)
def c4(c,t):   # mesma foto da filha, agora grande
    q=Cam(c,.03*pr(t,T3[1],T4[0])); r=ENT(pr(t,K['expl'],K['expl']+.55)); re=ENT(pr(t,K['ataque']-.03,K['ataque']+.45))
    palavra(q,'BORDERLINE',300,t,K['auge']+.05)
    if t>=T3[1]: chao(c,580,1392,230,14); q.foto(FS,560+30*r+45*re,1400,930*(1-.02*r-.05*re))
    if t>K['expl']-.02: q.foto(MC,95-(1-r)*640+40*re,2230,1300,.62)
    base(c,pr(t,*T3))
def c5(c,t):
    e5=CAM(pr(t,*T5)); e6=CAM(pr(t,*T6)); q=Cam(c,.03*pr(t,T4[1],T5[0])*(1-e6)+.0)
    palavra(q,'AQUI',262,t,K['aqui']-.05,K['depois']-.05); palavra(q,'VOLTE',262,t,K['volte']-.05,T6[0]+.02)
    palavra(q,'DIA 1',420,t,K['dia']-.05,K['prot']-.14); palavra(q,'P',372,t,K['prot']-.05,d=1.7); palavra(q,'7',545,t,K['sete']-.05)
    mx,mh,mb=mix(375,335,e6),mix(830,600,e6),mix(1398,1372,e6); chao(c,mx,mb-12,mh*.25); q.foto(MS,mx,mb,mh)
    if t>T5[0]:
        fx,fh=mix(mix(1500,838,e5),760,e6),mix(545,400,e6); chao(c,fx,mb-9,fh*.33); q.foto(FS,fx,mb,fh)
    return e5
def porta(c,t):
    a=CAM(pr(t,T4[0],T4[0]+.42)); b=CAM(pr(t,T4[0]+.42,T4[1]+.12)); e5=CAM(pr(t,*T5))
    x=mix(mix(2000,540,a),1035,b)+e5*620; h=mix(3050,800,b); y=mix(2490,1304,b); p=.03*pr(t,T4[1],T5[0]); X,Y,k=Cam(c,p).pt(x,y,1.15)
    if b>.5: chao(c,X,Y-4,h*.22,10,.9*b)
    if e5<1: PO.des(c,X,Y,h*k,1,esp=True)
# ---------- legendas: palavra entra quando é falada
chk=[]
def txt(c,s,x,y,tam,a=1,cor=OFF,chk=True,cen=True):
    if a<=.003: return
    p,b,_=tinta(s,'po',tam); X=x-b.centerX() if cen else x; c.save(); c.translate(X,y)
    c.drawPath(p,skia.Paint(AntiAlias=True,Color=C((0,0,0),.7*a),MaskFilter=BL(9))); c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(cor,a))); c.restore()
    if chk: globals()['chk'].append((s,X+b.left(),y+b.top(),X+b.right(),y+b.bottom()))
L=[]
def leg(y,tam,fim,*ps): L.append((y,tam,fim,ps))
Y1,Y2=1466,1540; k=K
leg(Y2,56,k['voce']-.06,('Dez',k['dez']),('e quarenta',k['dez']+.25),('da noite.',k['noite']-.15))
leg(Y1,56,k['a_']-.1,('Você',k['voce']),('pergunta',k['pergunta'])); leg(Y2,56,k['a_']-.1,('se',k['se']),('está',k['esta']),('tudo',k['tudo']),('bem.',k['bem']))
leg(Y1,56,k['v2']-.08,('A',k['a_']),('resposta',k['resposta'])); leg(Y2,56,k['v2']-.08,('vem',k['vem']),('num',k['num']),('grito.',k['grito']))
leg(Y1,56,T2[0]+.05,('Você',k['v2']),('pede',k['pede']),('calma.',k['calma'])); leg(Y2,56,T2[0]+.05,('Explica.',k['explica']),('Prova.',k['prova']))
leg(1472,56,T3[0]+.05,('A',k['A']),('briga',k['briga']),('sai',k['sai']),('da',k['da']),('cozinha',k['cozinha'])); leg(1546,56,T3[0]+.05,('e',k['e']),('chega',k['chega']),('ao',k['ao']),('quarto.',k['quarto']))
leg(Y2,56,k['a2']-.05,('No',k['no']),('auge',k['auge']),('da',k['da2']),('crise,',k['crise']))
leg(Y1,56,T4[0]+.1,('a',k['a2']),('pessoa',k['pessoa']),('pode',k['pode']),('ouvir',k['ouvir'])); leg(Y2,56,T4[0]+.1,('explicação',k['expl']),('como',k['como']),('ataque.',k['ataque']))
leg(Y2,56,k['eu']-.08,('Diga',k['diga']),('uma',k['uma']),('frase',k['frase']),('curta.',k['curta']))
leg(1482,76,k['depois']-.2,('Eu',k['eu']),('tô',k['to']),('aqui.',k['aqui'])); leg(1552,54,k['depois']-.2,('Daqui',k['daqui']),('a',k['a3']),('pouco',k['pouco']),('a',k['a4']),('gente',k['gente']),('conversa.',k['conversa']))
leg(Y2,56,T6[0]+.04,('Depois,',k['depois']),('volte',k['volte']),('e',k['e2']),('converse.',k['converse']))
leg(320,60,99,('Essa',k['essa']),('é',k['eh']),('a',k['a5']),('tarefa',k['tarefa']),('do',k['do']),('Dia',k['dia']),('1',k['um']))
f=k['fim']; leg(1456,58,99,('Curso gravado para a família',f+.05)); leg(1532,30,99,('Conteúdo educativo. Não substitui tratamento.',f+.35)); leg(1572,30,99,('Em caso de risco, ligue 192.',f+.35))
def legendas(c,t):
    for y,tam,fim,ps in L:
        if t<ps[0][1]-.05 or t>fim+.14: continue
        sp=tam*(.24 if tam==54 else .27); ws=[tinta(p,'po',tam)[2] for p,_ in ps]; x=CX-(sum(ws)+sp*(len(ws)-1))/2; o=1-cl((t-fim)/.14)
        for (p,t0),w_ in zip(ps,ws):
            q=cl((t-t0+.05)/.13); d=0 if tam==30 else 14*(1-ENT(pr(t,t0-.05,t0+.3))); txt(c,p,x,y+d*(q<1),tam,q*o*(.88 if tam==30 else 1),cen=False); x+=w_+sp
def cena(c,t):
    chk.clear(); c.drawImage(FD,0,0); s2,s4,s5=CAM(pr(t,*T2)),CAM(pr(t,*T4)),CAM(pr(t,*T5))
    c.drawImage(PT,-((t*5+s4*300+s5*160)%40),-40+((s2*420)%40))
    if t<T1[1]:
        X,Y,R,p=c1(c,t)
        if p>.12:   # a câmera atravessa o mostrador do relógio
            c.save(); pa=skia.Path(); pa.addCircle(X,Y,R); c.clipPath(pa,True); c.saveLayerAlpha(None,round(255*pr(p,.12,.5))); c.drawImage(FD,0,0); c.drawImage(PT,0,-40); c2(c,t,mix(.42,1,p)); c.restore(); c.restore()
    elif t<T2[1]: c2(c,t)
    if T2[0]<=t<T3[1]: c3(c,t)
    m=T4[0]+.42
    if T3[0]<=t<m: c4(c,t)
    if t>=m: c5(c,t)
    if t>=T4[0]: porta(c,t)
    legendas(c,t)
SF=skia.Surface(W,H)
def quadro(n):
    t=n/FPS; tr=any(a-.02<=t<=b+.05 for a,b in TR) or t<.7; N=16 if tr else 2; ac=np.zeros((H,W,4),np.float32)
    for i in range(N): cena(SF.getCanvas(),t+i/N*.5/FPS); ac+=SF.toarray(colorType=skia.kRGBA_8888_ColorType)
    return (ac/N+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='--q':
        os.makedirs(sys.argv[2],exist_ok=True)
        for v in sys.argv[3:]: Image.fromarray(quadro(round(float(v)*FPS))[...,:3]).save(f'{sys.argv[2]}/{float(v):05.2f}.png')
        sys.exit()
    A,B=int(sys.argv[2]),int(sys.argv[3])
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-preset','medium','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[1]],stdin=subprocess.PIPE); er=set()
    for n in range(A,B):
        p.stdin.write(quadro(n).tobytes())
        for s,l,tp,r_,b in chk:
            if l<89 or r_>991 or tp<249 or b>1581: er.add((s,round(l),round(tp),round(r_),round(b)))
    p.stdin.close(); assert p.wait()==0; print(A,B,'fora da área:',sorted(er))
