# gera as camadas (png) e os clipes recortados (npy)
import sys
from f0 import *
import subprocess,os
F['m8']=skia.Typeface.MakeFromFile('M800.ttf')
os.makedirs('cam',exist_ok=True)
def sv(n,rgba): cv2.imwrite(f'cam/{n}.png',cv2.cvtColor((np.clip(rgba,0,1)*255+.5).astype(np.uint8),cv2.COLOR_RGBA2BGRA))
def camada(n,fn,gasto=0,seed=1):
    b=np.zeros((H,W,4),np.uint8);sf=skia.Surface(b);fn(sf.getCanvas())
    im=sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType).astype(np.float32)/255
    if gasto: im[...,3]*=1-gasto*desgaste(seed)
    sv(n,im)
def duo(g,a,esc=(AZ,CR)):
    g=np.clip((g-.03)*1.12,0,1)**.86;d,c=(np.array(x)/255 for x in esc)
    return np.dstack([(d*.62)*(1-g[...,None])+c*g[...,None],a]).astype(np.float32)
def fig(n,ga,h,cx,base,corta=None):
    g,a=ga;k=h/g.shape[0];sz=(round(g.shape[1]*k),round(h));r=duo(cv2.resize(g,sz,interpolation=cv2.INTER_AREA),cv2.resize(a,sz,interpolation=cv2.INTER_AREA))
    x=round(cx-sz[0]/2);y=round(base-h);L=np.zeros((H,W,4),np.float32);x0,x1,y0,y1=max(x,0),min(x+sz[0],W),max(y,0),min(y+sz[1],H)
    L[y0:y1,x0:x1]=r[y0-y:y1-y,x0-x:x1-x]; sv(n,L);return L
def cur(n,s,w,topo,cor=VM,cont=CR,som=AZ):camada(n,texto(s,'k',larg(s,'k',w),500,topo,cor,ang=-5,cont=cont,som=som),.25,77)
def A():
    camada('1_bl',bloco(86,470,918,1500,VM,8),.6,11);camada('1_t',tit('5 VERDADES',800,MX,250,AZ,1.25),.8,12);fig('1_f',foto('r0.png'),1500,MX,1985)
    camada('1_az',bloco(-60,1165,1140,2100,AZ,12));camada('1_b',tit('BORDERLINE',880,MX,1130,CR,1.35,cont=AZ),.6,13);cur('1_c','que ninguém te conta',760,1420,som=(8,12,34))
    camada('2_bl',bloco(60,470,944,725,CR,5),.4,21);camada('2_t',tit('MEDO DE',560,MX,250,AZ,1.15),.8,22);camada('2_b',tit('ABANDONO',880,MX,440,AZ,1.35),.8,23);cur('2_c','até com gente perto',760,1265,cor=CR,cont=AZ,som=(8,12,34))
def B():
    camada('3_bl',bloco(86,300,918,640,VM,4),.6,31);camada('3_t',tit('SINTO',640,MX,250,AZ),.8,32);camada('3_b',tit('DEMAIS',870,MX,555,AZ,1.0,cont=CR),.6,33)
    fig('3_f',foto('r2.png'),960,MX,1735);cur('3_c','e penso depois',640,1265);cur('3_d','depois vem a culpa',760,1265)
    o=cv2.imread('ondas.jpg')[0:505,186:828];k=1250/505;o=cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);o=cv2.bilateralFilter(o,9,40,7)
    g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;c=int(321*k);y0,y1=int(135*k),int(300*k);n=y1-y0;jm=np.clip((85-abs(np.arange(170)-85))/20,0,1)[None]*np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/40,0,1)[:,None]
    s=g[y0:y1,c-270:c-100][:,::-1].copy();g[y0:y1,c-85:c+85]=g[y0:y1,c-85:c+85]*(1-jm)+s*jm
    on=tintas(g,.36,.66);w=on.shape[1];h=on.shape[0];al=np.clip(np.arange(h)/70,0,1)[:,None]*np.ones((1,w));sv('3_ondas',np.dstack([on,al])[:,w//2-600:w//2+600])
    camada('4_bl',bloco(60,330,944,740,VM,6),.5,41);camada('4_t',tit('VAZIO',850,MX,250,AZ,1.25),.8,42);camada('4_az',bloco(-60,1475,1140,2100,AZ,43));cur('4_c','no meio da festa',680,1415,som=(8,12,34))
def Cc():
    camada('5_bl',bloco(60,400,944,900,VM,7),.6,51);camada('5_m',tit('EU MUDO',620,MX,250,AZ,1.25),.8,54);camada('5_m2',tit('TODA HORA',860,MX,540,AZ,1.25),.8,55);camada('5_t',tit('QUEM',620,MX,250,AZ),.8,52);camada('5_b',tit('EU SOU?',860,MX,585,AZ),.8,53)
    g,a=foto('r4.png');hh,ww=g.shape;yy=np.arange(hh)/hh
    e1=np.interp(yy,[0,.35,.45,1],[.350,.350,.40,.40])*ww;e2=np.interp(yy,[0,.32,.5,1],[.668,.672,.70,.70])*ww;x=np.arange(ww)[None]
    m1=np.clip(e1[:,None]-x+.5,0,1);m3=np.clip(x-e2[:,None]+.5,0,1)
    _,lb,st,_=cv2.connectedComponentsWithStats(((a*m1)>.25).astype(np.uint8));k=1+st[1:,4].argmax();m1=m1*cv2.dilate((lb==k).astype(np.uint8),np.ones((5,5)))
    for n,m in(('5_f1',m1),('5_f2',np.clip(x-e1[:,None]+18,0,1)*np.clip(e2[:,None]+18-x,0,1)),('5_f3',m3)):fig(n,(g,(a*m).astype(np.float32)),1104,540,1960)
    cur('5_c','isso cansa',560,1265)
def D():
    camada('6_bl',bloco(60,480,944,1480,VM,9),.6,61);camada('6_t',tit('É GRAVE',560,MX,250,AZ),.8,62);camada('6_b',tit('TEM TRATAMENTO',850,MX,505,AZ,1.45),.8,63);cur('6_c','e melhora',560,1390)
    im=cv2.imread('p5.png');p=im.mean(2).astype(np.float32)/255;f=cv2.imread('r5.png',-1)[...,3].astype(np.float32)/255;a=np.zeros(p.shape,np.float32);a[584:2107,104:1741]=f
    gc=np.where(a>.6,1,np.where(p<.42,3,0)).astype(np.uint8);cv2.grabCut(im,gc,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
    m=((gc==1)|(gc==3)).astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(m);m=np.isin(lb,[i for i in range(1,n) if st[i,4]>8000]).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)))
    m[1960:]=np.where(p[1960:]<.35,m[1960:],0)
    a=np.maximum(a,cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))).astype(np.float32),(0,0),1.2));ys=np.where((a>.5).any(1))[0];fig('6_f',(p[ys[0]:ys[-1]+1],a[ys[0]:ys[-1]+1]),760,MX,1610)
    camada('7_bl',bloco(86,640,918,1500,CR,8),.5,71);camada('7_t',tit('MANDA',700,MX,250,CR,1.0),.6,72);camada('7_b',tit('PRA QUEM',800,MX,1090,CR,1.0,cont=AZ),.6,73);cur('7_c','precisa entender isso',800,1370,cor=CR,cont=VM,som=(8,12,34));camada('7_s',texto('Dr. Fabio Schmidt, médico, CRM-SP 183549','m8',29,500,1508,CR));camada('7_az',bloco(-60,1190,1140,2100,AZ,75))
    fig('7_f',foto('r2.png'),1500,MX,2090)
    for i in range(1,6):
        camada(f'n{i}',tit(str(i),{1:430}.get(i,560),MX,430,[CR,AZ,CR,AZ,AZ][i-1],1.0),.8,80+i)
        camada(f'nb{i}',bloco(150,620,860,1130,[AZ,CR,VM,CR,VM][i-1],80+i),.5,90+i)
def clipe(n):
    r=subprocess.run(['ffmpeg','-loglevel','error','-i',f'v{n}.mp4','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout
    v=np.frombuffer(r,np.uint8).reshape(-1,960,720,3);out=np.empty((len(v),960,720,4),np.uint8);K=np.median(v[0,:30].reshape(-1,3),0);kk=K[1]-max(K[0],K[2])
    for i,f in enumerate(v):
        f=f.astype(np.float32);d=f[...,1]-np.maximum(f[...,0],f[...,2]);a=1-np.clip((d/kk-.08)/.7,0,1);a=np.clip((a-.15)/.8,0,1);g=np.maximum(f[...,0],f[...,2])/np.maximum(a,.35)/255
        o=duo(np.clip(g,0,1),a);o[...,:3]*=o[...,3:];out[i]=(np.clip(o,0,1)*255).astype(np.uint8)
    np.save(f'cam/v{n}.npy',out);print(n,K)
def E_():
    clipe(1);clipe(3)
    r=np.random.default_rng(9)
    for i in range(4):
        fb=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),1.6);fb/=fb.std();t=.955+.022*fb+.018*r.normal(0,1,(H,W));cv2.imwrite(f'cam/g{i}.png',(np.clip(t,0,1)*255).astype(np.uint8))
[A,B,Cc,D,E_][int(sys.argv[1])]()
