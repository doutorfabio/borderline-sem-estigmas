import sys,os,math,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FPS=24;NS=1055;N=1091;W,H=1080,1920;CX=502;SL,SR,SB=54,950,1536
F="fonts/";RED=(204,0,0,255);REG,HLT=58,80
B=[ # palavras (texto,inicio,destaque), fim, linha de base
([("Algo",.26),("de",.50),("errado",.60)],.94,0),([("comigo.",.96)],1.70,0),
([("Desde",1.98),("menina",2.30)],2.80,0),([("sempre",2.84),("fui",3.16),("chamada",3.32)],3.68,0),([("de",3.70),("exagerada.",3.78,1)],4.62,0),
([("Chorava",4.74),("mais",5.14)],5.40,0),([("que",5.42),("os",5.52),("outros,",5.68)],6.0,0),
([("ria",6.42),("mais",6.64),("alto,",6.96)],7.125,1495),([("amava",7.44),("com",7.76)],7.96,0),([("toda",7.98),("a",8.20),("força.",8.32)],8.83,0),
([("E",9.20),("quando",9.30),("me",9.54)],9.64,0),([("magoavam,",9.66)],10.32,0),([("sentia",10.36),("como",10.74)],10.94,1500),([("se",10.96),("fosse",11.10),("o",11.34)],11.42,1500),([("fim",11.44),("do",11.60),("mundo.",11.74,1)],12.29,1500),
([("Meu",12.52),("coração",12.66)],13.06,0),([("nunca",13.08),("soube",13.40)],13.66,0),([("ser",13.68),("morno,",13.88)],14.45,0),([("apenas",14.58),("fervente",14.98)],15.46,0),([("ou",15.48),("congelado.",15.58,1)],16.30,0),
([("Me",16.62),("dizem",16.76),("que",17.00)],17.14,0),([("sou",17.16),("difícil,",17.32)],18.0,0),([("imprevisível,",18.12)],18.92,0),([("que",18.96),("afasto",19.08)],19.46,0),([("as",19.48),("pessoas.",19.60)],20.20,0),
([("Mas",20.52),("não",20.68)],20.80,0),([("compreendem",20.82)],21.38,0),([("que",21.40),("por",21.54),("dentro",21.72)],22.08,0),([("é",22.10),("como",22.20),("viver",22.42)],22.72,1500),([("sem pele.",22.74,1)],23.58,1500),
([("Cada",23.80),("olhar",24.02),("torto,",24.32)],24.80,0),([("cada",24.86),("silêncio",25.12,1)],25.50,0),([("me",25.70),("corta",25.86),("como",26.20)],26.42,0),([("lâmina",26.44),("afiada.",26.72)],27.29,0),
([("Às",27.76),("vezes",27.90)],28.16,0),([("desejo",28.18),("sumir,",28.64)],29.20,0),([("desaparecer",29.40)],30.04,0),([("por",30.06),("um",30.20),("tempo.",30.34)],31.0,0),
([("Mas",31.24),("se",31.42),("ninguém",31.52,1)],31.82,0),([("me",31.84),("procurar,",31.96)],32.70,0),([("ah,",32.92),("isso",33.34),("me",33.56)],33.66,0),([("destrói.",33.68,1)],34.42,0),
([("Não",34.72),("sei",34.92),("o",35.12)],35.18,0),([("que",35.18),("há",35.28),("comigo.",35.40)],36.0,0),
([("Mas",36.14),("se",36.30),("alguém",36.38)],36.60,0),([("mais",36.62),("sentir",36.88)],37.20,0),([("o",37.22),("que",37.28),("sinto,",37.46)],37.98,0),([("saiba",38.02),("que",38.32)],38.42,0),([("não",38.44),("está",38.58),("só.",38.88,1)],39.38,0),
([("Há",39.42),("outros",39.60)],39.92,0),([("como",39.94),("nós,",40.18)],40.70,0),([("perdidos",40.78),("entre",41.32)],41.52,0),([("a",41.54),("dor",41.62)],41.78,0),([("de",41.80),("amar",41.90),("demais",42.16)],42.76,1505),
([("e",42.80),("o",42.88),("medo",42.98)],43.18,1505),([("de",43.20),("ficarmos",43.32),("sós.",44.15,1)],99,1505)]
_c={}
def ft(n,s): return _c.setdefault((n,s),ImageFont.truetype(F+n+".ttf",s))
def spr(t,h):
    f=ft("Mont800" if h else "Mont700",HLT if h else REG);sw=4 if h else 3;p=26;w=int(math.ceil(f.getlength(t)))+2*p;hh=130;b=92
    s=Image.new("L",(w,hh),0);ImageDraw.Draw(s).text((p,b+3),t,font=f,fill=255,anchor="ls",stroke_width=sw+3,stroke_fill=255)
    s=s.filter(ImageFilter.GaussianBlur(7));im=Image.new("RGBA",(w,hh));im.putalpha(s.point(lambda v:int(v*.8)))
    ImageDraw.Draw(im).text((p,b),t,font=f,fill=(255,255,255,255),anchor="ls",stroke_width=sw,stroke_fill=(12,12,12,255));return im,p,b,f.getlength(t)
bl=[]
for k,(ws,end,y) in enumerate(B):
    ws=[(w+(0,))[:3] for w in ws];sp=[spr(w[0],w[2]) for w in ws];g=16;tw=sum(s[3] for s in sp)+g*(len(sp)-1);x=CX-tw/2;it=[]
    for w,s in zip(ws,sp): it.append((w,s,x));x+=s[3]+g
    bl.append(dict(it=it,a=math.ceil((ws[0][1]-.03)*FPS-1e-6),b=min(N,math.ceil(end*FPS-1e-6)),y=y or 1440,tw=tw))
for a,b in zip(bl,bl[1:]): a["b"]=min(a["b"],b["a"])
def titulo(al):
    im=Image.new("RGBA",(W,500));d=ImageDraw.Draw(im);f=ft("Mont800",84)
    for t,y in(("Se o borderline",258),("pudesse explicar",344)): d.text((CX,y),t,font=f,fill=(16,18,28,int(255*al)),anchor="ms")
    return im
T0=titulo(1)
def over(i):
    im=Image.new("RGBA",(W,H));t=i/FPS
    if i<68: im.alpha_composite(T0 if i<64 else titulo((68-i)/5))
    b=next((b for b in bl if b["a"]<=i<b["b"]),None)
    if b:
        for w,s,x in b["it"]:
            p=t-(w[1]-.03)
            if p<-1e-6: continue
            e=1-(1-min(1,(p+1/FPS)/.17))**3;al=min(1,.35+(p+1/FPS)/.1);q=s[0]
            if al<1: q=q.copy();q.putalpha(s[0].getchannel("A").point(lambda v:int(v*al)))
            im.alpha_composite(q,(int(round(x-s[1])),int(round(b["y"]-s[2]+(1-e)*22))))
            if w[2]:
                r=1-(1-min(1,max(0,(p-.04)/.22)))**3
                if r>.02:
                    y=b["y"]+15;d=ImageDraw.Draw(im);d.rounded_rectangle((x-2,y-2,x+s[3]*r+2,y+8),5,fill=(12,12,12,200));d.rounded_rectangle((x,y,x+s[3]*r,y+6),3,fill=RED)
    return im
def wmap(s,K):
    o=np.arange(H)/H;src=o+s;m=o>K;u=(o[m]-K)/(1-K);D=1-K-s;L=1-K  # hermite: inclinacao 1 em K, media D/L
    a=L;e=max(.25*L,3*D-2*L if 3*D-2*L>0 else .25*L)
    src[m]=(K+s)+(2*u**3-3*u**2+1)*0+(u**3-2*u**2+u)*a+(-2*u**3+3*u**2)*D+(u**3-u**2)*e
    return np.repeat((src*H).astype(np.float32)[:,None],W,1)
MX=np.repeat(np.arange(W,dtype=np.float32)[None],H,0);WA={(144,170):wmap(.09,.755),(252,294):wmap(.11,.755)}
def base(i):
    k=min(i+1,NS);p=f"up/{k:04d}.png"
    im=cv2.imread(p) if os.path.exists(p) else None
    if im is None:
        if "final" in sys.argv: raise SystemExit("falta "+p)
        im=cv2.resize(cv2.imread(f"src/{k:04d}.png"),(1086,1920),interpolation=cv2.INTER_LANCZOS4)[:,3:1083];im=cv2.addWeighted(im,1.55,cv2.GaussianBlur(im,(0,0),1.6),-.55,0)
    for (a,b),m in WA.items():
        if a<=i<=b: im=cv2.remap(im,MX,m,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    return im[:,:,::-1]
def quadro(i):
    o=np.asarray(over(i)).astype(np.float32);a=o[:,:,3:]/255;return (base(i)*(1-a)+o[:,:,:3]*a+.5).astype(np.uint8)
if __name__=="__main__":
    if sys.argv[1]=="folha":
        ii=[b["b"]-1 if b["b"]<N else N-1 for b in bl]+[0,50,66];ii=ii[int(sys.argv[2]):int(sys.argv[3])];R=[]
        for i in ii:
            q=cv2.resize(quadro(i)[:,:,::-1],(270,480),interpolation=cv2.INTER_AREA);cv2.putText(q,str(i),(4,20),0,.6,(0,0,255),2);R.append(q)
        while len(R)%8:R.append(np.zeros_like(R[0]))
        cv2.imwrite(sys.argv[4],np.vstack([np.hstack(R[r:r+8]) for r in range(0,len(R),8)]))
    elif sys.argv[1]=="mede":
        ruim=0
        for i in range(N):
            a=np.asarray(over(i).getchannel("A"))>90;a[:400]=0
            if a.any():
                ys,xs=np.where(a);ruim+=xs.min()<SL or xs.max()>SR or ys.max()>SB
        print("quadros fora da area segura:",ruim);print("blocos curtos:",[(" ".join(w[0][0] for w in b["it"]),round((b["b"]-b["a"])/FPS,2)) for b in bl if b["b"]-b["a"]<6])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        for i in range(a,b): sys.stdout.buffer.write(quadro(i).tobytes())
