import cv2,numpy as np,glob,functools
F=np.load('F.npy',mmap_mode='r'); W,H=1080,1920; S=1.2; X0=31
fr=lambda n:np.array(F[n-1])
SL={k:cv2.imread(glob.glob(f'src/{v}*')[0]) for k,v in dict(capa='aa368ff2',a1='b69f32b2',a2='65b9abb7',a3='3d7dcfd8',a4='3259184b',a5='0e4a7c0a',fim='626ae418').items()}
# cena: (primeiro quadro limpo, ultimo quadro limpo, y0, quadro p/ grao, caixa do grao)
SC=dict(capa=(1,89,235,3,(0,60,540,560)),a1=(101,213,215,103,(0,200,560,640)),a2=(223,374,384,226,(0,170,400,700)),a3=(385,464,240,386,(0,235,440,660)),
        a4=(476,561,384,478,(330,200,720,1100)),a5=(572,666,240,574,(0,235,430,560)),fim=(679,721,250,679,(0,1010,720,1270)))
T=dict(capa=[[.4604,.0025,-10.0287],[-.0025,.4604,18.4037]],a1=[[.4683,-.0032,-17.5095],[.0032,.4683,22.1607]],a1t=[[.47,-.008,-18.4757],[.008,.47,6.5014]],
 a2=[[.4703,.0044,-19.4896],[-.0044,.4703,.1848]],a3=[[.4682,-.0045,-5.5373],[.0045,.4682,-3.7536]],a4=[[.4662,-.003,-8.6557],[.003,.4662,-7.1761]],
 a5=[[.472,-.0039,-13.7075],[.0039,.472,-10.7354]],fim=[[.468,.0046,-15.8067],[-.0046,.468,.8448]],
 a1pavao=[[.5683,-.0012,-112.233],[.0012,.5683,-38.095]],a1mulher=[[.7298,-.0035,-435.5613],[.0035,.7298,-367.1837]],a2mulher=[[.947,-.0189,-644.1657],[.0189,.947,-719.6583]],
 a4pavao=[[1.327,-.0267,-1387.2827],[.0267,1.327,-1563.1814]],a4portao=[[1.2952,-.0097,-1355.7299],[.0097,1.2952,-1476.0211]])
PAD=60; EW=720+2*PAD+140  # tela em unidades do video, com folga; x_ext = x+PAD
# elementos: cena, transf, y0,y1, lado, quadro de entrada, quadro de referencia, dinamico
EL=[('capa','capa',70,186,'R',8,88,0),('capa','capa',168,356,'R',19,88,0),('capa','capa',462,590,'R',51,88,0),('capa','capa',606,1004,'R',1,88,0),
 ('a1','a1t',318,470,'R',115,214,0),('a1','a1',572,642,'R',154,214,0),('a1','a1mulher',900,1190,'R',1,214,0),('a1','a1pavao',800,1160,'L',106,214,0),
 ('a2','a2',140,300,'R',236,374,0),('a2','a2mulher',655,1280,'R',1,374,1),
 ('a3','a3',322,486,'R',393,464,0),('a3','a3',585,650,'R',401,464,0),
 ('a4','a4portao',545,1280,'R',493,560,2),('a4','a4pavao',560,1280,'L',503,560,1),
 ('a5','a5',150,330,'R',582,666,0),('a5','a5',560,1010,'R',1,666,3),
 ('fim','fim',345,500,'R',1,690,0),('fim','fim',470,628,'R',683,690,0)]
def warp(sl,M,dx=0,dy=0,lib=cv2.INTER_AREA):
    im=SL[sl];M=np.float64(M).copy();s=np.hypot(M[0,0],M[1,0])
    if s<.7: im=cv2.GaussianBlur(im,(0,0),.45/s)
    M[0,2]+=PAD+dx;M[1,2]+=dy
    return cv2.warpAffine(im,M,(EW,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def refine(w,f,y0,y1,side,r=6):
    a,b=(590,716) if side=='R' else (3,110)
    A=f[y0:y1,a:b]
    B=w[y0:y1,a+PAD:b+PAD]; r=min(r,40)
    t=B[r:-r,r:-r] if B.shape[0]>2*r+10 else B
    R=cv2.matchTemplate(A,t,cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(R)
    def sub(l,c,rr):
        return 0 if c<=0 or c>=len(l)-1 else .5*(l[c-1]-l[c+1])/(l[c-1]-2*l[c]+l[c+1]+1e-9)
    return p[0]-r+sub(R[p[1]],p[0],r),p[1]-r+sub(R[:,p[0]],p[1],r),v
def colorfit(w,f,y0,y1,side):
    a,b=(440,716) if side=='R' else (3,200)
    X=cv2.GaussianBlur(w[y0:y1,a+PAD:b+PAD],(0,0),1.5).reshape(-1,3).astype(float);Y=cv2.GaussianBlur(f[y0:y1,a:b],(0,0),1.5).reshape(-1,3).astype(float)
    X=np.c_[X,np.full(len(X),255.)];k=np.ones(len(X),bool)
    for _ in range(4):
        C=np.linalg.lstsq(X[k],Y[k],rcond=None)[0];e=np.abs(X@C-Y).max(1);k=e<max(12,np.percentile(e,75))
    return C
P=[]
for e in EL:
    c,t,y0,y1,sd,on,ref,dyn=e;f=fr(ref);w=warp(c,T[t]);d=refine(w,f,y0,y1,sd,8)
    w=warp(c,T[t],d[0],d[1]);C=colorfit(w,f,y0,y1,sd)
    w=np.clip(np.c_[w.reshape(-1,3),np.full(w.shape[0]*EW,255.)]@C,0,255).reshape(w.shape).astype(np.uint8)
    if __name__=='__main__': print(t,y0,'ajuste',[round(float(x),2) for x in d])
    if np.hypot(*np.array(T[t])[:,0])>.7: w=np.clip(w+.4*(w.astype(np.float32)-cv2.GaussianBlur(w,(0,0),1.4)),0,255).astype(np.uint8)
    P.append(w)
def wmed(f):  # cor do papel em baixa freq
    s=cv2.resize(f,(45,80),interpolation=cv2.INTER_AREA).astype(np.float32)
    return s
GR={}
for c,(a,b,yy,gn,(x0,y0,x1,y1)) in SC.items():
    g=cv2.resize(fr(gn)[y0:y1,x0:x1],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC).astype(np.float32)
    g=g-cv2.GaussianBlur(g,(0,0),16);g=np.clip(g,-22,22)
    g=np.vstack([g,g[::-1]]);g=np.hstack([g,g[:,::-1]])
    g=np.tile(g,(H//g.shape[0]+2,W//g.shape[1]+2,1))[:H,:W]
    pc=np.median(fr(gn)[y0:y1,x0:x1].reshape(-1,3),0);GR[c]=(g,pc)
def low(c,f):
    """campo de cor do papel, extrapolado para a tela inteira"""
    pc=GR[c][1];s=cv2.resize(f,(90,160),interpolation=cv2.INTER_AREA).astype(np.float32)
    m=(np.abs(s-pc).max(2)<16).astype(np.float32);m=cv2.erode(m,np.ones((3,3)))
    y0=SC[c][2];k=8*S
    cw,ch=int(np.ceil(W/k))+1,int(np.ceil(H/k))+1
    B=np.zeros((ch,cw,3),np.float32);Mk=np.zeros((ch,cw),np.float32)
    ox,oy=round(X0/k),round(y0/k);hh=min(160,ch-oy);ww=min(90,cw-ox)
    B[oy:oy+hh,ox:ox+ww]=s[:hh,:ww]*m[:hh,:ww,None];Mk[oy:oy+hh,ox:ox+ww]=m[:hh,:ww]
    out=np.zeros_like(B);wt=np.zeros_like(Mk)
    for sg,g in((3,1.),(9,.03),(30,.001)):
        out+=g*cv2.GaussianBlur(B,(0,0),sg);wt+=g*cv2.GaussianBlur(Mk,(0,0),sg)
    out=(out+1e-6*pc)/(wt+1e-6)[...,None]
    return cv2.resize(out.astype(np.float32),(int(cw*k),int(ch*k)),interpolation=cv2.INTER_CUBIC)[:H,:W]
def sm(x,a,b): return np.clip((x-a)/(b-a),0,1)
xx=np.arange(EW)-PAD; yy=np.arange(1280)

def ink(w,c,lo=14,hi=34):
    p=GR[c][1];d=np.abs(cv2.GaussianBlur(w,(0,0),.8)-cv2.GaussianBlur(np.where((np.abs(w-p).max(2)<26)[...,None],w,p).astype(np.float32),(0,0),12)).max(2)
    m=sm(d,lo,hi).astype(np.float32);return np.clip(cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))),(0,0),.8),0,1)
_memo={}
def shift(i,n):
    c,t,y0,y1,sd,on,ref,dyn=EL[i]
    if dyn!=1: return 0,0
    if (i,n) in _memo: return _memo[i,n]
    x=refine(P[i],fr(n),y0,y1,sd,24); r=(x[0],x[1]) if x[2]>.4 and max(abs(x[0]),abs(x[1]))<13 else (_memo.get((i,n-1),(0,0)))
    _memo[i,n]=r;return r
IM={e[1]:k for k,e in enumerate(EL)}
# ---- arma 2: vestido
def _dress():
    w=P[IM['a2mulher']].astype(np.float32);f=fr(374).astype(np.float32)
    src=np.empty_like(w);src[:]=GR['a2'][1];src[:,PAD:PAD+720]=f
    cl=np.roll(src,150,1);xv=np.arange(EW)[None]-PAD
    e2=np.interp(np.arange(1280),[1040,1085,1130,1180,1230,1280],EDGE)+1.2*np.sin(np.arange(1280)/7.)+.8*np.sin(np.arange(1280)/3.1)
    ins=sm(e2[:,None]-xv,0,1.5)[...,None];line=np.clip(1-np.abs(e2[:,None]-xv-2)/2.6,0,1)[...,None]
    g=cl*ins+np.float32(GR['a2'][1])*(1-ins);g=g*(1-line)+np.float32([38,28,62])*line
    k=sm(yy,DY-14,DY+8)[:,None,None];return w*(1-k)+g*k
EDGE=[770,828,842,850,856,862];DY=1066
_w0=P[IM['a2mulher']].astype(np.float32)
P[IM['a2mulher']]=np.clip(_dress(),0,255).astype(np.uint8)
def _halo():
    w=P[IM['a2mulher']].astype(np.float32);p=np.float32(GR['a2'][1])
    g=cv2.GaussianBlur(w,(0,0),1);d=(g-p);cor=np.abs(d[...,2]-d[...,1]);dk=-(d.mean(2))
    m=((dk>62)|(d[...,2]>25)|(cor>75)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));m[:,:PAD+640]=m[:,:PAD+640]
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)))
    _,L,st,_=cv2.connectedComponentsWithStats(m);m=(L==1+np.argmax(st[1:,4])).astype(np.uint8)
    cn,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(m,cn,-1,1,-1)
    sil=cv2.GaussianBlur(m.astype(np.float32),(0,0),.9)
    dst=cv2.distanceTransform(1-m,cv2.DIST_L2,5);h=np.exp(-(dst/46.)**2)*(1-sm(yy,1000,1090))[:,None]
    rng=np.random.default_rng(3);h=np.clip(h*(1+.35*cv2.GaussianBlur(rng.normal(size=h.shape).astype(np.float32),(0,0),.9)),0,1)
    return sil,(h*.5).astype(np.float32),np.float32([48,78,52])
SIL,HALO,HC=_halo()
# ---- capa: vidro vazio antes do reflexo
def _glass():
    w=P[3].astype(np.float32);f=fr(20).astype(np.float32);f=f.copy();f[738:802,600:645]=f[690:754,618:663]
    X=np.arange(EW)-PAD;cx,cy=674,770
    X2,Y2=np.meshgrid(np.clip(2*cx-X,0,719).astype(np.float32),(2*cy-np.arange(1280)).clip(0,1279).astype(np.float32))
    fl=cv2.remap(f,X2,Y2,cv2.INTER_LINEAR);th=np.radians(11);U=(X[None]-cx);V=(yy[:,None]-cy)
    p=U*np.cos(th)+V*np.sin(th);q=-U*np.sin(th)+V*np.cos(th);g=np.hypot(p/61.,q/107.)
    k=(1-sm(g,.95,1.0))[...,None];return (w*(1-k)+fl*k).astype(np.float32)
GLASS=_glass()
# ---- arma 1: arroba certa
_s=.45/.4683;_M=np.float64(T['a1']);_a=np.array([.05*1790+29*358/1300,.93*2237+165*358/1300])
_M=np.array([[.36,0,PAD+15-.36*_a[0]],[0,.36,1172-.36*_a[1]]])
HW=cv2.warpAffine(cv2.GaussianBlur(SL['a1'],(0,0),1.1),_M,(EW,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
HA=ink(HW,'a1',22,60);_b=np.zeros_like(HA);_b[1163:1181,PAD+8:PAD+135]=1;HA=HA*_b
# ---- arma 4: negocia
Q0=np.float32([[101.5,1812],[963,1719],[976,1824],[117,1913]]);Q1=np.float32([[27.4,825.4],[625.6,806.2],[629,867.3],[30.5,887]])
def _tag(im,al,n):
    if n<516: return im,al
    q=Q1.copy();cen=q.mean(0);k={516:.56,517:1.015,518:1.03}.get(n,1.);q=(q-cen)*k+cen+[PAD,0]
    f=im[780:905,PAD:PAD+720]
    H_=cv2.getPerspectiveTransform(Q0,q.astype(np.float32));w=cv2.warpPerspective(cv2.GaussianBlur(SL['a4'],(0,0),.7),H_,(EW,1280),flags=cv2.INTER_CUBIC).astype(np.float32)
    m=np.zeros((1280*4,EW*4),np.uint8);cv2.fillConvexPoly(m,np.int32((q+(q-q.mean(0))*[.004,.03])*4),255);m=cv2.resize(m,(EW,1280),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
    return im*(1-m)+w*m,al
# ---- portao: deslocamento por quadro
_t=cv2.cvtColor(fr(560),6)[890:1235,262:322]
for n in range(496,507):
    R=cv2.matchTemplate(cv2.cvtColor(fr(n),6)[870:1255],_t,cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(R);GATE_=globals().setdefault('GATE',{});GATE_[n]=(float(p[0]-262),float(p[1]-20),round(v,2))
GATE.update({495:(445.,0.,1),494:(501.,0.,1),493:(557.,0.,1)});GATE_RAW=dict(GATE)
# ---- arma 5: mao e pena escrevendo
_r5=cv2.cvtColor(fr(660),6)[840:945,560:690];HAND={}
def hand(n):
    if n>=622: return 0.,0.
    if n not in HAND:
        R=cv2.matchTemplate(cv2.cvtColor(fr(n),6)[822:963,440:712],_r5,cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(R);HAND[n]=(float(p[0]-120),float(p[1]-18),v)
    return HAND[n][:2]
_e5=fr(660)[625:760,652:712];EYE={}
def eye(n):
    if n>=622: return 0.,0.
    if n not in EYE:
        R=cv2.matchTemplate(fr(n)[600:785,570:720],_e5,cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(R);EYE[n]=(float(p[0]-82),float(p[1]-25),v)
    return EYE[n][:2]
# ---- fim: pavao mais devagar e pena caindo
def _pmat(t):
    f=fr(t).astype(np.float32);m=ink(f,'fim');yl=654-28*np.arange(720)/720;m=m*(np.arange(1280)[:,None]>yl[None]);m[1004:]=0
    return f,m
def _big(m):
    n_,L,st,_=cv2.connectedComponentsWithStats(cv2.dilate((m>.5).astype(np.uint8),np.ones((3,3))));i=1+np.argmax(st[1:,4]);return L==i,st[i]
_pc={}
def peacock(t):
    if t not in _pc:
        f,m=_pmat(t);b,st=_big(m);x0=st[0];k=b.copy();k[925:1004,max(0,x0-6):]=True
        kk=cv2.GaussianBlur(cv2.dilate(k.astype(np.float32),np.ones((5,5))),(0,0),1);_pc[t]=(f,m*kk)
    return _pc[t]
_f,_m=_pmat(716);_m=_m.copy();_m[:,206:]=0;_m[:840]=0;_fb,_st=_big(_m);FF=_f;FM=_m*cv2.dilate(_fb.astype(np.float32),np.ones((3,3)));FR=_m*(1-cv2.dilate(_fb.astype(np.float32),np.ones((3,3))));FC=(_st[0]+_st[2]/2,_st[1]+_st[3]/2)
def _fim(im,al,va,n):
    yl=654-28*np.arange(720)/720;b=np.zeros((1280,EW),np.float32);b[:,PAD:PAD+720]=(np.arange(1280)[:,None]>yl[None]);b[:,:PAD]=b[:,PAD:PAD+1];b[1004:]=0;b[500:654,:PAD+24]=1
    if n<683: b[500:1004]=1
    va=va*(1-b)
    u=(n-679)/42.;t=679+int(round(u*13));f,m=peacock(t);
    A=np.zeros((1280,EW),np.float32);A[:,PAD:PAD+720]=m;W_=np.zeros_like(im);W_[:,PAD:PAD+720]=f
    im=im*(1-A[...,None])+W_*A[...,None];va=np.maximum(va,A)
    q=np.clip((n-682)/28.,0,1)
    if n>=682:
        n2=682+2*((n-682)//2);q=np.clip((n2-682)/28.,0,1);e=q*q*(3-2*q)
        ang=-70*(1-e)+14*np.sin(q*9)*(1-q);dx=-190*(1-e)+26*np.sin(q*8)*(1-q);dy=-250*(1-q**1.3)
        M=cv2.getRotationMatrix2D(FC,ang,1);M[0,2]+=PAD+dx;M[1,2]+=dy
        w=cv2.warpAffine(FF,M,(EW,1280),borderMode=cv2.BORDER_REPLICATE);A=cv2.warpAffine(FM,M,(EW,1280));A=A*(np.r_[np.zeros(1),np.ones(1279)][:,None])
        A[:656]=0
        im=im*(1-A[...,None])+w*A[...,None];va=np.maximum(va,A)
    return im,al,va
def ext(c,n):
    f=fr(n);al=np.zeros((1280,EW),np.float32)
    if c=='capa' and n<8: f[50:200]=fr(3)[50:200]
    im=np.empty((1280,EW,3),np.float32);im[:]=GR[c][1];im[:,PAD:PAD+720]=f
    for i,e in enumerate(EL):
        if e[0]!=c or n<e[5]: continue
        y0,y1,sd=e[2:5];w=P[i].astype(np.float32);dx,dy=shift(i,n)
        if i==3 and n<47: w=GLASS
        if i==3 and 47<=n<50: w=GLASS*(1-sm(yy,735,750))[:,None,None]+w*sm(yy,735,750)[:,None,None]
        if e[1]=='a2mulher': w=w*SIL[...,None]+(np.float32(GR['a2'][1])*(1-HALO[...,None])+HC*HALO[...,None])*(1-SIL[...,None])
        if e[7]==3:
            hx,hy=hand(n)
            if hx or hy:
                ex,ey_=eye(n);mv=lambda q,z:cv2.warpAffine(q,np.float32([[1,0,z[0]],[0,1,z[1]]]),(EW,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
                k=(1-sm(yy,966,972))[:,None,None].astype(np.float32);k2=(1-sm(yy,808,816))[:,None,None].astype(np.float32)
                w=(mv(w,(ex,ey_))*k2+mv(w,(hx,hy))*(1-k2))*k+w*(1-k)
        if e[7]==2:
            dx,dy=GATE[n][:2] if n<507 else (0,0)
            if n<503:
                z=((xx[None]>282)&(yy[:,None]<1090)&((yy[:,None]>656)|(xx[None]>585)))|((xx[None]>205)&(yy[:,None]>=1090));w=np.where(z[...,None],w,np.float32(GR['a4'][1]))
        if dx or dy: w=cv2.warpAffine(w,np.float32([[1,0,dx],[0,1,dy]]),(EW,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        ya=sm(yy,y0,y0+6)*(1-sm(yy,y1-6,y1) if y1<1280 else 1)
        xa=sm(xx,706,713)*(1-sm(xx,EW-PAD-30,EW-PAD-4)) if sd=='R' else 1-sm(xx,4,10)
        A=(ya[:,None]*xa[None]).astype(np.float32);A=A*ink(w,c)
        if i==0 and n<19: A=A*(cv2.cvtColor(w.astype(np.uint8),6)>120)*(yy<173)[:,None]
        if e[0]=='fim' and e[2]==345 and n<683: A=A*(cv2.cvtColor(w.astype(np.uint8),6)>120)*(yy<460)[:,None]
        if e[1]=='a4portao' and n>=503: A=A*(1-sm(xx,814,820))[None]
        if e[1]=='a2mulher': A=np.maximum(A*SIL,(ya[:,None]*xa[None])*np.clip(HALO*9,0,1))
        # tinta do video na emenda sai aos poucos
        K=(ya[:,None]*(sm(xx,706,713) if sd=='R' else 1-sm(xx,4,10))[None]).astype(np.float32)[...,None]
        im=im*(1-K)+w*K;al=np.maximum(al,A)
    if c=='capa' and 5<=n<=33: im,al=_left(im,al,n)
    if c=='a4' and n<503:
        im[:,PAD-40:PAD]=im[:,PAD:PAD+40][:,::-1];al[:,PAD-40:PAD]=ink(im,c)[:,PAD-40:PAD]
    vk=np.zeros((1280,EW),np.float32);vi=ink(im,c);inside=(xx>=0)&(xx<713)
    va=np.maximum((sm(xx,0,9)*(1-sm(xx,701,713)))[None],vi*inside[None]).astype(np.float32);va=np.maximum(va,al)
    if c=='a1':
        a,b=PAD+4,PAD+106;z=im.copy();z[1158:1190,a:b]=im[1192:1224,a:b];k=np.zeros((1280,EW),np.float32);k[1161:1187,a+3:b-3]=1;k=cv2.GaussianBlur(k,(0,0),1.2)[...,None];im=im*(1-k)+z*k
        im=im*(1-HA[...,None])+HW*HA[...,None];va=np.maximum(va,HA)
    if c=='a4': im,al=_tag(im,al,n)
    if c=='fim': im,al,va=_fim(im,al,va,n)
    return im,va
def _left(im,al,n):
    a=fr(n);A=cv2.cvtColor(a,6)[640:1000,0:min(90,30+max(0,n-6)*14)]
    if n<7: 
        return im,al
    for k in (2,3):
        b=fr(n+k);R=cv2.matchTemplate(cv2.cvtColor(b,6)[630:1010,:330],A,cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(R);d,ey=p[0],p[1]-10
        if d>=28: break
    if v<.35 or d<5: return im,al
    s=np.empty((1280,40,3),np.float32);s[:]=GR['capa'][1];w=min(40,d);bb=np.roll(b,-ey,0);s[:,40-w:]=bb[:,d-w:d]
    im[640:890,PAD-40:PAD]=s[640:890];al[640:890,PAD-40:PAD]=ink(im,'capa')[640:890,PAD-40:PAD];return im,al
def compose(c,n):
    bg=low(c,fr(n))+GR[c][0];im,va=ext(c,n)
    ey=sm(yy,0,14)*(1 if SC[c][2]==384 else 1-sm(yy,1264,1279));va=(va*ey[:,None]).astype(np.float32)
    M=np.float32([[S,0,X0-PAD*S],[0,S,SC[c][2]]])
    I=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);A=np.clip(cv2.warpAffine(va,M,(W,H),flags=cv2.INTER_LINEAR),0,1)[...,None]
    I=I+.45*(I-cv2.GaussianBlur(I,(0,0),1.3))
    return np.clip(bg*(1-A)+I*A,0,255).astype(np.uint8)
