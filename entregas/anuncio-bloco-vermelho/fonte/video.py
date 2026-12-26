# Uso: ver render.sh | python3 video.py --quadros PASTA 1 2.5 ...
import sys, os, math, subprocess, numpy as np, skia, uharfbuzz as hb
W,H,FPS,DUR=1080,1920,30,20
AQ=os.path.dirname(os.path.abspath(__file__))
OFF,OURO,TINTA=(0xF4,0xF1,0xEA),(0xDC,0xC1,0x88),(0x1A,0x1A,0x1A)
ML,MR,YT,YB=90,990,250,1580
def fonte(n):
    p=f'{AQ}/fontes/{n}'; f=hb.Font(hb.Face(hb.Blob.from_file_path(p))); return f,skia.Typeface.MakeFromFile(p)
AB,PO=fonte('ArchivoBlack-Regular.ttf'),fonte('Poppins-SemiBold.ttf')

class T:
    """Texto em contorno vetorial; medidas pela tinta real das letras."""
    def __init__(s,txt,f,larg=None,tam=None):
        s.txt=txt; hf,tf=f; b=hb.Buffer(); b.add_str(txt); b.guess_segment_properties(); hb.shape(hf,b)
        up=hf.face.upem; sf=skia.Font(tf,1000); sf.setHinting(skia.FontHinting.kNone); s.p=skia.Path(); x=0
        for i,g in zip(b.glyph_infos,b.glyph_positions):
            assert i.codepoint, txt
            q=sf.getPath(i.codepoint)
            if q: s.p.addPath(q,(x+g.x_offset)*1000/up,-g.y_offset*1000/up)
            x+=g.x_advance*1000/up
        r=s.p.computeTightBounds(); s.l,s.t,s.r,s.b=r.left()/1000,r.top()/1000,r.right()/1000,r.bottom()/1000
        s.tam=tam or larg/(s.r-s.l)
    def caixa(s,x,y,tam): return (x,y+s.t*tam,x+(s.r-s.l)*tam,y+s.b*tam)

log=[]
def txt(c,o,x,y,cor,a=1,tam=None,centro=False):
    if a<=0.001: return
    tam=tam or o.tam
    if centro: x=W/2-(o.r-o.l)*tam/2
    log.append((o.txt,tam,o.caixa(x,y,tam),a))
    c.save(); c.translate(x-o.l*tam,y); c.scale(tam/1000,tam/1000)
    c.drawPath(o.p,skia.Paint(AntiAlias=True,Color=skia.Color(*cor,round(255*min(1,a))))); c.restore()

cl=lambda v:max(0.,min(1.,v))
sm=lambda v:(lambda u:u*u*(3-2*u))(cl(v))
oc=lambda v:1-(1-cl(v))**3
def ent(t,t0): p=(t-t0)/.25; return cl(p),30*(1-oc(p))     # opacidade, deslocamento
def sai(t,t0,d=.2): return 1-cl((t-t0)/d)

# ---- bloco
Y=lambda f:H*(1-f)
SALTOS=[(1.5,.12,.25),(3,.25,.38),(4.5,.38,.50),(6,.50,.62),(8,.62,.70)]
def salto(p):
    if p<=0: return 0,0
    if p<.6: return oc(p/.6),14*sm(p/.6)
    return 1,14*(1-sm((p-.6)/.4))
_u=np.linspace(0,1,2001); _v=np.minimum(1,_u/.05)*(np.cos(np.pi/2*_u)*.8+.2)*np.minimum(1,(1-_u)/.12); _c=np.cumsum(_v); _c/=_c[-1]
LINHA=14
def topo(t):
    if t<11.5:
        y=Y(.12)
        for t0,a,b in SALTOS:
            e,o=salto((t-t0)/.35)
            if t>=t0: y=Y(a)+(Y(b)-Y(a))*e-o
        return y
    if t<16.5: return Y(.70)+(Y(.20)-Y(.70))*float(np.interp((t-11.5)/5,_u,_c))
    return Y(.20)+(H-LINHA-Y(.20))*sm((t-16.5)/1.1)
def tremor(t):
    if not 8.35<t<11: return 0,0
    a=1.2+1.9*sm((t-8.35)/2.4)
    return a*math.sin(t*61+1),a*math.sin(t*83)

# ---- texturas
rng=np.random.default_rng(7)
def borra(a,k):
    for ax in (0,1):   # média móvel circular via FFT
        ker=np.zeros(a.shape[ax]); ker[:k]=1/k; F=np.fft.rfft(ker); F=F[:,None] if ax==0 else F[None]
        a=np.fft.irfft(np.fft.rfft(a,axis=ax)*F,a.shape[ax],axis=ax)
    return a
def n(k,h=1960,w=1120):
    a=rng.standard_normal((h,w)); a=borra(a,k) if k>1 else a; return a/a.std()
fib=np.zeros((1960,1120))
for _ in range(2600):
    x,y,an,L=rng.uniform(0,1120),rng.uniform(0,1960),rng.uniform(0,math.pi),rng.uniform(12,46); s=rng.choice([-1,1]); cv=rng.uniform(-.03,.03)
    for i in range(int(L)):
        an+=cv; x+=math.cos(an); y+=math.sin(an); fib[int(y)%1960,int(x)%1120]+=s
papel=1+.022*n(1)+.014*n(5)+.007*n(61)+.05*np.clip(borra(fib,3)*2.2,-1,1)
def img(rgb):
    a=np.empty(rgb.shape[:2]+(4,),np.uint8); a[...,:3]=np.clip(rgb+rng.uniform(0,1,rgb.shape[:2])[...,None],0,255); a[...,3]=255
    return skia.Image.fromarray(a,colorType=skia.kRGBA_8888_ColorType)
VERM=img(papel[...,None]*np.array([0xA6,0x2B,0x24])); DOUR=img(papel[...,None]*np.array(OURO))
yy,xx=np.mgrid[0:H,0:W]
g=np.exp(-(((xx-540)/760)**2+((yy+140)/760)**2))[...,None]
FUNDO=img(13+g*.13*(np.array(OURO)-13)+.55*rng.standard_normal((H,W))[...,None])

# ---- textos
c1a,c1b=T('Para quem convive',PO,tam=76),T('com borderline',PO,tam=76)
c1c,c1d=T('Você pediu',AB,tam=146),T('calma.',AB,tam=146); c1e=T('Piorou.',AB,larg=900)
EX,PR,PD=T('Explicou.',AB,larg=880),T('Provou.',AB,larg=880),T('Pediu desculpa.',AB,larg=900)
TO=T('soa como ordem.',AB,larg=898).tam
c3a=T('Na crise, pedir calma',AB,larg=900); c3b,c3c=T('soa como ',AB,tam=TO),T('ordem.',AB,tam=TO)
c4a=T('Diga só isto',PO,tam=58); c4b=T('Eu tô aqui.',AB,larg=760); c4c,c4d=T('Eu volto a conversar',PO,larg=760),None
c4d=T('quando baixar.',PO,tam=c4c.tam)
c5a=T('Essa é a tarefa do Dia 1',PO,tam=66); c5b,c5c=T('Protocolo',AB,larg=860),T('7 Dias',AB,tam=1); c5c.tam=c5b.tam
c5d=T('Curso gravado para a família',PO,tam=58)
c5e,c5f=T('Conteúdo educativo. Não substitui tratamento.',PO,tam=30),T('Em caso de risco, ligue 192.',PO,tam=30)

def pilha(k):
    """Posição e tamanho das palavras na etapa k, apoiadas no topo do bloco."""
    T_=Y([.38,.50,.62][k]); tams=[[EX.tam],[112,PR.tam],[78,104,PD.tam]][k]; al=[[1],[.55,1],[.42,.6,1]][k]
    base=T_-78; r=[]
    for i in range(k,-1,-1):
        o=(EX,PR,PD)[i]; tm=tams[i]; y=base-o.b*tm; r.append((o,tm,y,al[i])); base=y+o.t*tm-[0,60,42][k]
    return r[::-1]
PIL=[pilha(k) for k in range(3)]
CT,CH=350,470

def quadro(t):
    log.clear(); s=skia.Surface(W,H); c=s.getCanvas(); c.drawImage(FUNDO,0,0)
    tp=topo(t); dx,dy=tremor(t); tp+=dy; o=skia.SamplingOptions(skia.FilterMode.kLinear)
    c.save(); c.clipRect(skia.Rect(0,tp,W,H),True); c.drawImage(VERM,-20+dx,tp,o)
    ou=sm((t-16.8)/.8)
    if ou>0: c.drawImage(DOUR,-20,tp,o,skia.Paint(Alphaf=ou))
    c.restore()
    if t<3:
        a=sai(t,2.8)
        txt(c,c1a,ML,320,OFF,a); txt(c,c1b,ML,412,OFF,a); txt(c,c1c,ML,622,OFF,a); txt(c,c1d,ML,776,OFF,a)
        if t>=1.5: e,d=ent(t,1.5); txt(c,c1e,ML,1040+d,OURO,a*e)
    elif t<8:
        k=0 if t<4.5 else 1 if t<6 else 2; t0=[3,4.5,6][k]; a=sai(t,7.8); p=oc((t-t0)/.3)
        for i,(ob,tm,y,al) in enumerate(PIL[k]):
            if i==k: e,d=ent(t,t0+(.1 if k else 0)); txt(c,ob,ML,y+d,OFF,a*e,tm)
            else:
                _,tm0,y0,al0=PIL[k-1][i]; txt(c,ob,ML,y0+(y-y0)*p,OFF,a*(al0+(al-al0)*p),tm0+(tm-tm0)*p)
    elif t<11.7:
        a=sai(t,11.5,.15); e,d=ent(t,8.1); e2,d2=ent(t,8.35)
        txt(c,c3a,ML,360+d,OFF,a*e); txt(c,c3b,ML,482+d2,OFF,a*e2); txt(c,c3c,ML+esp,482+d2,OURO,a*e2)
    if 11.6<=t<16.8:
        a=sai(t,16.5,.25); e,d=ent(t,11.65); txt(c,c4a,ML,300+d*.3,OURO,a*e)
        livre=tp-34-CT; m=26; h=-m*math.log(math.exp(-(livre-CH)/m)+1)+CH if livre<CH+400 else CH   # mínimo suave
        ab=oc((t-11.65)/.35); h*=.35+.65*ab
        r=skia.RRect.MakeRectXY(skia.Rect(ML,CT,MR,CT+h),40,40)
        c.save(); c.saveLayerAlpha(None,round(255*a*cl((t-11.65)/.2))); c.drawRRect(r,skia.Paint(AntiAlias=True,Color=skia.Color(*OFF))); c.clipRRect(r,True)
        e,d=ent(t,11.8); txt(c,c4b,ML+66,CT+153+d*.6,TINTA,e)
        e,d=ent(t,12.8); txt(c,c4c,ML+66,CT+298+d,TINTA,e); txt(c,c4d,ML+66,CT+298+c4c.tam*1.27+d,TINTA,e)
        c.restore(); c.restore(); cartao.append((t,CT+h,tp))
    if t>=16.75:
        for ob,y,cor,t0 in ((c5a,640,OFF,16.8),(c5b,850,OURO,17.0),(c5c,1030,OURO,17.0),(c5d,1150,OFF,17.3),(c5e,1532,OFF,17.6),(c5f,1572,OFF,17.6)):
            e,d=ent(t,t0); d=0 if ob.tam==30 else d   # aviso só com fade, para não sair da área
            txt(c,ob,0,y+d,cor,e*(.85 if ob.tam==30 else 1),centro=True)
    return s,tp
cartao=[]; 
_o=T('soa como ordem.',AB,tam=TO); esp=(_o.r-_o.l-(c3c.r-c3c.l))*TO

def confere(t,tp):
    e=[]
    for s,tam,(l,tt,r,b),a in log:
        # entrada (subida de 30 px) conta também
        if l<ML-.5 or r>MR+.5 or tt<YT-.5 or b>YB+.5: e.append((round(t,2),s,'margem',[round(v) for v in (l,tt,r,b)]))
        if b>tp-1: e.append((round(t,2),s,'bloco',round(b),round(tp)))
        if tam<54 and tam!=30: e.append((round(t,2),s,'tamanho',round(tam)))
    return e
if __name__=='__main__':
    if sys.argv[1]=='--quadros':
        os.makedirs(sys.argv[2],exist_ok=True)
        for v in sys.argv[3:]:
            s,_=quadro(float(v)); s.makeImageSnapshot().save(f'{sys.argv[2]}/q{float(v):05.2f}.png',skia.kPNG)
        sys.exit()
    A,B=int(sys.argv[2]),int(sys.argv[3])   # trecho de quadros [A,B)
    ff=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-preset','medium','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[1]]
    p=subprocess.Popen(ff,stdin=subprocess.PIPE); er=[]
    for f in range(A,B):
        s,tp=quadro(f/FPS); er+=confere(f/FPS,tp); p.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close(); assert p.wait()==0
    print(A,B,'erros de área:',len(er),*er[:12],sep='\n  ')
    if cartao: print('  folga mínima cartão/bloco:',round(min(b-a for _,a,b in cartao)))
