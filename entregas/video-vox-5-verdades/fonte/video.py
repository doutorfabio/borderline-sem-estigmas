# python3 video.py parte total  |  python3 video.py q t1 t2 ... (quadros de teste)
import sys,json,subprocess,math,numpy as np,cv2,skia,glob,os
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30;DUR=34.0;N=int(DUR*FPS)
AZ,VM,CR,MD=(20,30,74),(232,54,38),(241,233,215),(126,160,200)
SO=skia.SamplingOptions(skia.FilterMode.kLinear);SC=skia.SamplingOptions(skia.CubicResampler.Mitchell())
C=lambda c,a=1:skia.Color(*c,int(255*max(0,min(1,a))))
_im={}
def im(n):
    if n not in _im:_im[n]=skia.Image.open(f'cam/{n}.png').makeRasterImage()
    return _im[n]
def arr(a):return skia.Image.fromarray(a,colorType=skia.kRGBA_8888_ColorType,copy=True)
CL={k:np.load(f'cam/v{k}.npy',mmap_mode='r') for k in (1,3)}
ON=cv2.cvtColor(cv2.imread('cam/3_ondas.png',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32);ON[...,:3]*=ON[...,3:]/255;ON=ON.astype(np.uint8)
yy,xx=np.mgrid[0:ON.shape[0],0:ON.shape[1]].astype(np.float32)
cl=lambda x:max(0.,min(1.,x))
def out(x):x=cl(x);return 1-(1-x)**3
def back(x):x=cl(x);s=1.5;return 1+(s+1)*(x-1)**3+s*(x-1)**2
def jit(t,k,a=1.3):
    r=np.random.default_rng(int(t*8)*97+k);return r.uniform(-a,a),r.uniform(-a,a)
class R:
    def __init__(s,c,z=1,al=1):s.c=c;s.z=z;s.al=al
    def lay(s,n,dep=1,sc=1,dx=0,dy=0,rot=0,al=1,mult=False,piv=(540,900),clipw=None):
        if al<=0:return
        c=s.c;k=sc*(1+(s.z-1)*dep);c.save();c.translate(piv[0]+dx,piv[1]+dy);c.rotate(rot);c.scale(k,k);c.translate(-piv[0],-piv[1])
        if clipw is not None:c.clipRect(skia.Rect(0,0,clipw,H))
        p=skia.Paint(AntiAlias=True,Alphaf=cl(al*s.al))
        if mult:p.setBlendMode(skia.BlendMode.kMultiply)
        i=im(n) if isinstance(n,str) else n;c.drawImage(i,0,0,SO,p);c.restore()
def slam(r,n,t,t0,cy,dep=1.1,mult=True,k=0,cx=502):
    if t<t0:return
    x=(t-t0)/.23;j=jit(t,k);r.lay(n,dep,sc=1.45-.45*back(x),dx=j[0],dy=j[1],rot=(1-out(x))*-2.5,al=(t-t0)/.07+.3,mult=mult,piv=(cx,cy))
def cursiva(r,n,t,t0,w,cy=1320,d=.45,t1=99):
    if t<t0 or t>=t1:return
    x=out((t-t0)/d) if d else 1;j=jit(t,77,.9);r.lay(n,1.25,dx=j[0],dy=j[1]+(1-x)*14,piv=(500,cy),clipw=500-w/2-60+x*(w+130))
def bloco(r,n,t,t0,cy,mult=True,dep=.7):
    if t<t0:return
    x=out((t-t0)/.25);r.c.save();r.c.clipRect(skia.Rect(0,0,-60+x*1200,H));r.lay(n,dep,mult=mult,piv=(502,cy));r.c.restore()
def clip(r,k,fr,x,y,esc,dep=1.0,piv=(502,1100)):
    a=np.array(CL[k][int(min(len(CL[k])-1,max(0,fr)))]);i=skia.Image.fromarray(a,colorType=skia.kRGBA_8888_ColorType) if 0 else skia.Image.fromarray(a,skia.kRGBA_8888_ColorType,skia.kPremul_AlphaType)
    c=r.c;z=1+(r.z-1)*dep;c.save();c.translate(*piv);c.scale(z,z);c.translate(-piv[0],-piv[1]);c.translate(x,y);c.scale(esc,esc);c.drawImage(i,0,0,SC,skia.Paint(Alphaf=cl(r.al)));c.restore()
def ondas(r,t,dep=.6):
    q=math.floor(t*15)/15;d=yy/ON.shape[0]
    mx=xx+(7+9*d)*np.sin(yy/95+q*2.6)+4*np.sin(yy/41-q*3.3);my=yy+9*np.sin(xx/130+q*2.2)+5*np.sin(xx/57-q*2.9)
    a=cv2.remap(ON,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);i=skia.Image.fromarray(a,skia.kRGBA_8888_ColorType,skia.kPremul_AlphaType)
    c=r.c;z=1+(r.z-1)*dep;c.save();c.translate(540,1200);c.scale(z,z);c.translate(-540,-1200);c.drawImage(i,-60+10*math.sin(q*1.1),765+6*math.sin(q*1.7),SO,skia.Paint(Alphaf=cl(r.al)));c.restore()
FD=[CR,VM,CR,MD,CR,CR,VM];IN=[0,2.98,8.24,14.66,18.10,26.22,30.02,DUR+9]
NF=[VM,VM,AZ,VM,AZ,CR,None]
def numero(r,i,t):
    t0=IN[i];v=t-t0;r.lay(f'nb{i}',.8,mult=False,sc=.8+.2*back(v/.2),piv=(505,900));r.lay(f'n{i}',1.3,sc=1.25-.25*back(v/.2),piv=(502,950))
def cena(r,i,t):
    if i==0:
        bloco(r,'1_bl',t+9,0,900);slam(r,'1_t',t+9,0,350,k=1)
        x=out(t/3);r.lay('1_f',1.6,sc=1+.045*x,dx=-6+10*x,dy=8-8*x,piv=(480,900))
        r.lay('1_az',.5,piv=(540,1700))
        j=jit(t,2);b=1+.05*math.exp(-((t-.55)/.12)**2);r.lay('1_b',1.2,sc=b,dx=j[0],dy=j[1],piv=(498,1250));cursiva(r,'1_c',t,1.18,760,1460,.55)
    if i==1:
        bloco(r,'2_bl',t,4.25,600,False);slam(r,'2_t',t,3.98,340,k=3);slam(r,'2_b',t,4.38,575,k=4)
        clip(r,1,(t-3.5)*24*.82,1084-850,1765-.985*1133,1133/960)
        cursiva(r,'2_c',t,5.6,760,1310)
    if i==2:
        bloco(r,'3_bl',t,8.8,470);slam(r,'3_t',t,9.02,390,k=5);ondas(r,t);slam(r,'3_b',t,9.3,690,mult=False,k=6)
        x=out((t-8.6)/.4);r.lay('3_f',1.3,dy=62+(1-x)*900+5*math.sin(t*1.9),rot=.9*math.sin(t*1.5),piv=(502,1700))
        cursiva(r,'3_c',t,9.98,640,1310,t1=13.3);cursiva(r,'3_d',t,13.32,760,1310)
    if i==3:
        bloco(r,'4_bl',t,15.2,535,False);slam(r,'4_t',t,15.42,480,k=7)
        clip(r,3,(t-15.1)*24+2,540-540*1.02,1680-1.53*960,1.53,piv=(540,1000));r.lay('4_az',1.1,piv=(540,1700));cursiva(r,'4_c',t,16.5,680,1460)
    if i==4:
        bloco(r,'5_bl',t,18.7,650)
        if t<23.45:slam(r,'5_m',t,19.0,360,k=8);slam(r,'5_m2',t,19.3,670,k=15)
        else:slam(r,'5_t',t,23.48,395,k=9);slam(r,'5_b',t,23.95,710,k=10)
        for n,t0,k in(('5_f2',20.45,2),('5_f1',18.8,1),('5_f3',19.75,3)):
            if t>=t0:
                x=back((t-t0)/.33);j=jit(t,20+k,.8);r.lay(n,1.2,dx=j[0],dy=62+j[1]+(1-x)*1100,piv=(540,1400))
        cursiva(r,'5_c',t,24.92,560,1310,.3)
    if i==5:
        bloco(r,'6_bl',t,26.8,980);slam(r,'6_t',t,27.1,360,k=11);slam(r,'6_b',t,27.8,590,k=12)
        x=out((t-26.78)/.35);r.lay('6_f',1.2,dy=(1-x)*700,al=x*1.6,piv=(502,1600));cursiva(r,'6_c',t,28.72,560,1440,.35)
    if i==6:
        bloco(r,'7_bl',t,30.0,900,False);slam(r,'7_t',t,30.08,400,mult=False,k=13);x=out((t-30.05)/.35);y=out((t-30)/4)
        r.lay('7_f',1.4,dy=(1-x)*500,sc=1+.03*y,al=x*2,piv=(502,900));r.lay('7_az',.6,piv=(540,1700));slam(r,'7_b',t,30.48,1230,mult=False,k=14);cursiva(r,'7_c',t,30.9,800,1430,.7);r.lay('7_s',.3,al=(t-31.3)/.3)
WD=json.load(open('w.json'))
FT=skia.Font(skia.Typeface.MakeFromFile('M800.ttf'),43)
def grupos():
    F=["o medo de abandono","aparece até","com a pessoa","do seu lado","você sente demais","e pensa depois","quando percebe","já fez","você muda","com o lugar","com as pessoas","com a emoção","e no fim do dia","não sabe quem é"];G=[];p=0
    n=lambda w:w.lower().strip(',.');T=[n(w) for *_,w in WD]
    for f in F:
        ws=f.split();p=next(k for k in range(p,len(T)) if T[k:k+len(ws)]==ws);G.append([(WD[p+j][0],WD[p+j][1],w) for j,w in enumerate(ws)]);p+=len(ws)
    return G
GR=grupos()
def legenda(c,t):
    for i,g in enumerate(GR):
        fim=min(g[-1][1]+.25,GR[i+1][0][0]-.04 if i+1<len(GR) else 99)
        if g[0][0]-.04<=t<fim:
            ws=[w.strip(',') for *_,w in g];L=[FT.measureText(w) for w in ws];sp=13;tot=sum(L)+sp*(len(ws)-1);x=502-tot/2;y=1505
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x-26,y-50,x+tot+26,y+22),14,14),skia.Paint(AntiAlias=True,Color=C((12,17,46),.94)))
            for (a,b,_),w,l in zip(g,ws,L):c.drawString(w,x,y,FT,skia.Paint(AntiAlias=True,Color=C((255,214,92) if a-.04<=t<max(b,a+.12)+.06 else CR)));x+=l+sp
TR=.30
def quadro(t):
    buf=np.zeros((H,W,4),np.uint8);sf=skia.Surface(buf);c=sf.getCanvas();i=max(k for k in range(7) if IN[k]<=t+1e-6)
    def desenha(i,t,z,al,zin=1):
        c.save()
        if zin!=1:c.translate(540,960);c.scale(zin,zin);c.translate(-540,-960)
        z=z*(1+.012*(t-IN[i]))
        if 1<=i<=5:
            v=t-IN[i];ab=.52
            if v<ab+.28:
                c.drawColor(C(FD[i]))
                if v>ab-.02:cena(R(c,z),i,t)
                if v<ab:numero(R(c,1),i,t)
                else:
                    q=(v-ab)/.28;numero(R(c,1+9*q**2.2,1-cl((q-.45)/.55)),i,t)
            else:c.drawColor(C(FD[i]));cena(R(c,z),i,t)
        else:c.drawColor(C(FD[i]));cena(R(c,z),i,t)
        c.restore()
    desenha(i,t,1,1)
    if i and t-IN[i]<TR:      # a cena anterior passa pela camera
        q=(t-IN[i])/TR;c.saveLayerAlpha(skia.Rect(0,0,W,H),int(255*(1-cl((q-.62)/.38))));c.translate(540,960);k=1+3.4*q**2;c.scale(k,k);c.rotate(2.5*q);c.translate(-540,-960)
        c.drawColor(C(FD[i-1]));cena(R(c,1+.012*(t-IN[i-1])),i-1,IN[i]-.001);c.restore()
    else:legenda(c,t)
    if i>0 and t-IN[i]<TR:pass
    a=sf.makeImageSnapshot().toarray(colorType=skia.kRGB_888x_ColorType)[...,:3]
    g=GRAO[int(t*10)%4];return cv2.multiply(a,g,scale=1/244)
GRAO=[cv2.merge([cv2.imread(f'cam/g{i}.png',0)]*3) for i in range(4)]
if __name__=='__main__':
    if sys.argv[1]=='q':
        for t in map(float,sys.argv[2:]):cv2.imwrite(f'q/{t:06.2f}.jpg',quadro(t)[...,::-1],[1,92])
    else:
        p,n=int(sys.argv[1]),int(sys.argv[2]);a,b=N*p//n,N*(p+1)//n
        f=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',f'seg{p}.mp4'],stdin=subprocess.PIPE)
        for k in range(a,b):f.stdin.write(quadro(k/FPS).tobytes())
        f.stdin.close();f.wait()
