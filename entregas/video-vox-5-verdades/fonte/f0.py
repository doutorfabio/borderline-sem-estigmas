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
