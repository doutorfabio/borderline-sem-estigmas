from base import *
def foto(n):
    im=cv2.imread(n,cv2.IMREAD_UNCHANGED).astype(np.float32)/255
    return im[...,:3].mean(2),im[...,3]
def cacos():
    # recupera os cacos do prato que o recorte perdeu
    im=cv2.imread('p2.png').mean(2)/255; r=cv2.imread('r2.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255
    a=np.zeros(im.shape,np.float32);a[496:2066,410:1274]=r[...,3];g=im.astype(np.float32).copy()
    fundo=cv2.GaussianBlur(im.astype(np.float32),(0,0),90)
    m=ss(im,.80,.86);m[:1690]=0;m=cv2.morphologyEx(m.astype(np.float32),cv2.MORPH_CLOSE,np.ones((9,9)));
    a=np.maximum(a,m);return g[480:2300,180:1610],a[480:2300,180:1610]
def poe(q,ga,h,cx,base,corte=None,esc=(AZ,CR)):
    g,a=ga;k=h/g.shape[0];sz=(round(g.shape[1]*k),round(h));g=cv2.resize(g,sz,interpolation=cv2.INTER_AREA);a=cv2.resize(a,sz,interpolation=cv2.INTER_AREA)
    g=np.clip((g-.03)*1.12,0,1)**.86;d,c=(np.array(x)/255 for x in esc);rgb=(d*.62)*(1-g[...,None])+c*g[...,None]
    x=round(cx-sz[0]/2);y=round(base-h);L=np.zeros((H,W,3),np.float32);A=np.zeros((H,W),np.float32)
    x0,x1,y0,y1=max(x,0),min(x+sz[0],W),max(y,0),min(y+sz[1],H)
    L[y0:y1,x0:x1]=rgb[y0-y:y1-y,x0-x:x1-x];A[y0:y1,x0:x1]=a[y0-y:y1-y,x0-x:x1-x]
    if corte:A[corte:]=0
    q.over(L,A);return x,y,k
def tit(s,w,cx,topo,cor,ey=1.0,cont=None):
    t=larg(s,'a',w);hh=alt(s,'a',t)
    def d(c):
        p,b=path(s,'a',t);p=skia.Path(p);p.transform(skia.Matrix().setScale(1,ey));b=p.computeTightBounds();c.save();c.translate(cx-b.centerX(),topo-b.top())
        if cont:c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(cont),Style=skia.Paint.kStroke_Style,StrokeWidth=14,StrokeJoin=skia.Paint.kRound_Join))
        c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(cor)));c.restore()
    print(s,round(topo),round(topo+hh*ey));return d
def curs(q,s,w,topo,cx=500,ang=-5,cor=VM,cont=CR,som=AZ):
    q.camada(texto(s,'k',larg(s,'k',w),cx,topo,cor,ang=ang,cont=cont,som=som),gasto=.25,seed=77)
MX=502
# 1 capa
q=Q(CR);q.camada(bloco(86,470,918,1500,VM,8),mult=True,gasto=.6,seed=11)
q.camada(tit('5 VERDADES',800,MX,250,AZ,1.25),mult=True,gasto=.8,seed=12)
poe(q,foto('r0.png'),1500,MX,1985)
q.camada(bloco(-30,1165,1110,1960,AZ,12))
q.camada(tit('BORDERLINE',880,MX,1130,CR,1.35,cont=AZ),gasto=.6,seed=13)
curs(q,'que ninguém te conta',760,1440,cont=CR,som=(8,12,34));q.salva('s1.png')
# 2 abandono
q=Q(VM);q.camada(bloco(60,470,944,725,CR,5),gasto=.4,seed=21)
q.camada(tit('MEDO DE',560,MX,250,AZ,1.15),mult=True,gasto=.8,seed=22)
q.camada(tit('ABANDONO',880,MX,440,AZ,1.35),mult=True,gasto=.8,seed=23)
poe(q,foto('r1.png'),1010,MX,1720)
curs(q,'até com gente perto',780,1400,cor=CR,cont=AZ,som=(8,12,34));q.salva('s2.png')
# 3 ondas
o=cv2.imread('ondas.jpg')[0:505,186:828];k=1130/505;o=cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);o=cv2.bilateralFilter(o,9,40,7)
g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;cx=int(321*k)
# tira o homem do desenho, espelhando a agua do lado
JM=np.clip((75-abs(np.arange(150)-75))/20,0,1)[None]*np.clip(np.minimum(np.arange(600),599-np.arange(600))/40,0,1)[:,None];hx=cx;seg=g[300:900,hx-240:hx-90];g[300:900,hx-75:hx+75]=g[300:900,hx-75:hx+75]*(1-JM)+seg[:,::-1]*JM
on=tintas(g,.36,.66)[:,cx-540:cx+540];q=Q(CR);L=np.ones((H,W,3),np.float32)*np.array(CR)/255;A=np.zeros((H,W),np.float32);L[790:]=on[:1130];A[790:]=np.clip(np.arange(1130)/70,0,1)[:,None]
q.camada(bloco(86,300,918,640,VM,4),mult=True,gasto=.6,seed=31)
q.camada(tit('SINTO',640,MX,250,AZ),mult=True,gasto=.8,seed=32);q.over(L,A)
q.camada(tit('DEMAIS',870,MX,555,AZ,1.0,cont=CR),gasto=.6,seed=33)
poe(q,foto('r2.png'),960,MX,1735)
curs(q,'e penso depois',640,1385+0);q.salva('s3.png')
# 4 vazio
q=Q(MD);q.camada(bloco(60,330,944,740,VM,6),mult=False,gasto=.5,seed=41)
q.camada(tit('VAZIO',850,MX,250,AZ,1.25),mult=True,gasto=.8,seed=42)
poe(q,foto('r3.png'),1002,540,1640);q.camada(bloco(-30,1475,1110,1960,AZ,43))
curs(q,'no meio da festa',680,1415,cont=CR,som=(8,12,34));q.salva('s4.png')
# 5 quem sou
q=Q(CR);q.camada(bloco(60,400,944,900,VM,7),mult=True,gasto=.6,seed=51)
q.camada(tit('QUEM',620,MX,250,AZ),mult=True,gasto=.8,seed=52)
q.camada(tit('EU SOU?',860,MX,585,AZ,1.0),mult=True,gasto=.8,seed=53)
g,a=foto('r4.png');poe(q,(g,a),1104,540,1950)
curs(q,'isso cansa',560,1400,cont=CR);q.salva('s5.png')
# 6 tratamento
q=Q(CR);q.camada(bloco(60,480,944,1480,VM,9),mult=True,gasto=.6,seed=61)
q.camada(tit('É GRAVE',560,MX,250,AZ),mult=True,gasto=.8,seed=62)
q.camada(tit('TEM TRATAMENTO',850,MX,505,AZ,1.45),mult=True,gasto=.8,seed=63)
p=cv2.imread('p5.png').mean(2).astype(np.float32)/255;f=cv2.imread('r5.png',cv2.IMREAD_UNCHANGED)[...,3].astype(np.float32)/255
a=np.zeros(p.shape,np.float32);a[584:2107,104:1741]=f
gc=np.where(a>.6,cv2.GC_FGD,np.where(p<.42,cv2.GC_PR_FGD,cv2.GC_BGD)).astype(np.uint8)
im=cv2.imread('p5.png');cv2.grabCut(im,gc,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
m=((gc==1)|(gc==3)).astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(m)
m=np.isin(lb,[i for i in range(1,n) if st[i,4]>8000]).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)))
a=np.maximum(a,cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))).astype(np.float32),(0,0),1.2))
ys,xs=np.where(a>.5);print(xs.min(),xs.max(),ys.min(),ys.max());b=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1))
poe(q,(p[b],a[b]),760,MX,1610)
curs(q,'e melhora',520,1405);q.salva('s6.png')
