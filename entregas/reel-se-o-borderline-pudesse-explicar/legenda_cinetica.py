import sys,math,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
_a=sys.argv; import mont as M
FPS,N,W,H=24,1091,1080,1920
# modos: p pequena 64 | m media | t tarja Anton | g Anton grande sem tarja ; entradas: c cima, e esquerda, d direita, z estica, s some
B=[
("p",62,[[("Algo",.26),("de",.50),("errado",.60)]],.94,502,1420,"c"),("m",112,[[("comigo.",.96)]],1.70,502,1440,"z"),
("m",100,[[("Desde",1.98),("menina",2.30)]],2.83,502,1470,"e"),("p",62,[[("sempre",2.84),("fui",3.16),("chamada",3.32)]],3.68,502,1430,"c"),
("t",148,[[("de exagerada.",3.76)]],4.70,502,1500,"z"),
("m",84,[[("Chorava",4.74),("mais",5.14)]],5.40,430,1090,"e"),("m",84,[[("que",5.42),("os",5.52),("outros,",5.68)]],6.0,430,1190,"e"),
("m",92,[[("ria",6.42),("mais",6.64),("alto,",6.96)]],7.125,502,1512,"c"),
("p",64,[[("amava",7.44),("com",7.76)]],7.96,502,1190,"c"),("t",148,[[("toda a força.",7.98)]],8.83,502,1290,"z"),
("p",64,[[("E",9.20),("quando",9.30),("me",9.54)]],9.64,502,1260,"d"),("m",116,[[("magoavam,",9.66)]],10.32,502,1290,"d"),
("p",62,[[("sentia",10.36),("como",10.74)]],10.94,502,1505,"c"),("p",62,[[("se",10.96),("fosse",11.10),("o",11.34)]],11.42,502,1505,"c"),("m",96,[[("fim",11.44),("do",11.60),("mundo.",11.74)]],12.27,502,1522,"z"),
("m",92,[[("Meu",12.52),("coração",12.66)]],13.06,502,620,"e"),("m",92,[[("nunca",13.08),("soube",13.40)]],13.66,502,740,"d"),("m",124,[[("ser",13.68),("morno,",13.88)]],14.45,502,860,"e"),
("t",190,[[("fervente",14.98)]],15.46,502,800,"z","apenas",14.58),("b",176,[[("congelado.",15.58)]],16.24,502,940,"z","ou",15.48),
("p",62,[[("Me",16.62),("dizem",16.76),("que",17.0)]],17.14,502,1390,"c"),("m",76,[[("sou",17.16)],[("difícil,",17.32)]],18.0,796,720,"d"),
("m",100,[[("imprevisível,",18.12)]],18.92,502,1400,"e"),("p",64,[[("que",18.96),("afasto",19.08)]],19.46,502,1330,"d"),("m",100,[[("as",19.48),("pessoas.",19.60)]],20.0,502,1370,"d"),
("p",66,[[("Mas",20.52),("não",20.68)]],20.80,502,284,"c"),("m",86,[[("compreendem",20.82)]],21.38,502,290,"c"),("p",66,[[("que",21.40),("por",21.54),("dentro",21.72)]],21.92,502,284,"c"),
("m",80,[[("é",22.10),("como",22.20),("viver",22.42)]],22.72,470,300,"e"),("t",150,[[("sem pele.",22.74)]],23.58,430,350,"z"),
("m",84,[[("Cada",23.80),("olhar",24.02),("torto,",24.32)]],24.80,502,1110,"e"),("t",160,[[("silêncio",25.12)]],25.5,502,1230,"z","cada",24.86),
("p",62,[[("me",25.70),("corta",25.86),("como",26.20)]],26.42,502,1430,"c"),("p",62,[[("lâmina",26.44),("afiada.",26.72)]],27.29,502,1430,"c"),
("m",84,[[("Às",27.76),("vezes",27.90)]],28.16,502,1210,"c"),("m",76,[[("desejo",28.18)],[("sumir,",28.64)]],29.08,740,1010,"s"),
("m",76,[[("desaparecer",29.40)]],30.04,502,300,"s"),("m",76,[[("por",30.06),("um",30.20),("tempo.",30.34)]],31.0,502,300,"c"),
("t",170,[[("ninguém",31.52)]],31.82,502,1310,"z","Mas se",31.24),("m",104,[[("me",31.84),("procurar,",31.96)]],32.70,502,1230,"e"),
("m",80,[[("ah,",32.92),("isso",33.34),("me",33.56)]],33.66,502,300,"c"),("t",170,[[("destrói.",33.68)]],34.40,502,410,"z"),
("m",110,[[("Não",34.72),("sei",34.92)]],35.10,502,680,"e"),("m",124,[[("comigo.",35.40)]],36.0,502,830,"d","o que há",35.12),
("m",92,[[("Mas",36.14),("se",36.30),("alguém",36.38)]],36.60,502,560,"c"),("m",124,[[("mais",36.62),("sentir",36.88)]],37.20,502,690,"z"),("m",92,[[("o",37.22),("que",37.28),("sinto,",37.46)]],37.98,502,820,"c"),
("p",66,[[("saiba",38.02),("que",38.32)]],38.42,502,470,"c"),("t",230,[[("só.",38.88)]],39.38,502,640,"z","não está",38.44),
("m",96,[[("Há",39.42),("outros",39.60)]],39.92,502,680,"e"),("m",124,[[("como",39.94),("nós,",40.18)]],40.41,502,810,"d"),
("m",88,[[("perdidos",40.78),("entre",41.32)]],41.52,502,1190,"d"),("m",124,[[("a",41.54),("dor",41.62)]],41.78,502,1200,"c"),("m",100,[[("de",41.80),("amar",41.90),("demais",42.16)]],42.56,502,1230,"e"),
("p",64,[[("e",42.80),("o",42.88),("medo",42.98)]],43.18,502,1508,"c"),("m",84,[[("de",43.20),("ficarmos",43.32)]],44.08,502,1495,"c"),("t",200,[[("sós.",44.12)]],99,502,1475,"z")]
_c={}
def spr(t,mode,s):
    k=(t,mode,s)
    if k in _c: return _c[k]
    if mode in"tb":
        t=t.upper();f=M.ft("Anton",s);w=f.getlength(t);bb=f.getbbox("H",anchor="ls");h=-bb[1];px,py=int(s*.17),int(s*.13);ac=int(s*.19) if any(c in"ÁÉÍÓÚÊÃÇ" for c in t) else 0
        im=Image.new("RGBA",(int(w)+2*px,h+2*py+ac));d=ImageDraw.Draw(im);d.rectangle((0,0,im.width,im.height),fill=(204,0,0,255) if mode=="t" else (24,58,104,255))
        d.text((px,py+ac+h),t,font=f,fill=(255,255,255,255),anchor="ls");r=(im,px,py+ac+h,w)
    else:
        f=M.ft("Mont700" if mode=="p" else "Mont800",s);sw=3 if mode=="p" else 4;p=34;w=f.getlength(t);b=int(s*1.15)+p;hh=b+int(s*.35)+p
        sh=Image.new("L",(int(w)+2*p,hh),0);ImageDraw.Draw(sh).text((p,b+3),t,font=f,fill=255,anchor="ls",stroke_width=sw+3,stroke_fill=255);sh=sh.filter(ImageFilter.GaussianBlur(9))
        im=Image.new("RGBA",sh.size);im.putalpha(sh.point(lambda v:int(v*.8)));ImageDraw.Draw(im).text((p,b),t,font=f,fill=(255,255,255,255),anchor="ls",stroke_width=sw,stroke_fill=(12,12,12,255));r=(im,p,b,w)
    _c[k]=r;return r
bl=[]
for q in B:
    m,s,L,end,cx,y,an=q[:7];it=[]
    for li,ws in enumerate(L):
        sp=[spr(w[0],m,s) for w in ws];g=s*.27;tw=sum(z[3] for z in sp)+g*(len(sp)-1);x=cx-tw/2
        for w,z in zip(ws,sp): it.append((w[1],z,x,y+li*s*1.08,"c" if an=="e" and w is not ws[0] else an));x+=z[3]+g
    if len(q)>7:
        z=spr(q[7],"p",66);it.insert(0,(q[8],z,cx-z[3]/2,y-s*1.0-(s*.2 if any(c in "ê é ó".split() for c in L[0][0][0]) else 0)-22,"c"))
    bl.append(dict(it=it,a=math.ceil((min(i[0] for i in it)-.03)*FPS-1e-6),b=min(N,math.ceil(end*FPS-1e-6)),end=end))
for a,b in zip(bl,bl[1:]): a["b"]=min(a["b"],b["a"])
def eo(v): v=min(1,max(0,v));return 1-(1-v)**3
def over(i):
    im=Image.new("RGBA",(W,H));t=i/FPS
    if i<68: im.alpha_composite(M.T0 if i<64 else M.titulo((68-i)/5))
    b=next((b for b in bl if b["a"]<=i<b["b"]),None)
    if not b: return im
    for t0,(s,ox,oy,w),x,y,an in b["it"]:
        p=t-(t0-.03)
        if p<-1e-6: continue
        e=eo((p+1/FPS)/.2);al=min(1,.4+(p+1/FPS)/.1);dx=dy=0;q=s
        if an=="c": dy=(1-e)*34
        if an=="e": dx=-(1-e)*90
        if an=="d": dx=(1-e)*90
        if an=="s":
            dy=(1-e)*26;r=(t-(b["end"]-.42))/.42
            if r>0: al*=1-.85*min(1,r)
        X,Y=x-ox+dx,y-oy+dy
        if an=="z":
            z=1+.35*(1-e)+.025*min(1,p/.9);nw,nh=int(s.width*(1+.02*min(1,p/.9))*(1-.45*(1-e))),int(s.height*(1+.02*min(1,p/.9)))
            X=x-ox+(s.width-nw)/2;Y=y-oy+(s.height-nh)/2;q=s.resize((max(1,nw),nh),Image.BICUBIC)
        if al<1: q=q.copy();q.putalpha(q.getchannel("A").point(lambda v:int(v*al)))
        im.alpha_composite(q,(max(0,int(round(X))),max(0,int(round(Y)))))
    return im
M.over=over;M.bl=bl
if __name__=="__main__":
    if sys.argv[1]=="folha":
        ii=[b["b"]-1 for b in bl][int(sys.argv[2]):int(sys.argv[3])];R=[]
        for i in ii:
            q=cv2.resize(M.quadro(i)[:,:,::-1],(270,480),interpolation=cv2.INTER_AREA);cv2.putText(q,str(i),(4,20),0,.6,(0,0,255),2);R.append(q)
        while len(R)%8:R.append(np.zeros_like(R[0]))
        cv2.imwrite(sys.argv[4],np.vstack([np.hstack(R[r:r+8]) for r in range(0,len(R),8)]))
    elif sys.argv[1]=="mede":
        bad=[];
        for b in bl:
            for i in (b["a"]+4,b["b"]-1):
                a=np.asarray(over(min(i,b["b"]-1)).getchannel("A"))>150;ys,xs=np.where(a)
                if not len(xs): continue
                if xs.min()<54 or xs.max()>950 or ys.max()>1536 or ys.min()<190: bad.append((i,xs.min(),xs.max(),ys.min(),ys.max()))
        print("fora:",[tuple(map(int,x)) for x in bad]);print("curtos",[(b["a"],b["b"]-b["a"]) for b in bl if b["b"]-b["a"]<6],len(bl))
    else:
        for i in range(int(sys.argv[2]),int(sys.argv[3])): sys.stdout.buffer.write(M.quadro(i).tobytes())
