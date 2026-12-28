import cv2,glob,sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30;AM=(255,214,10);BR=(255,255,255)
font=lambda n,t:ImageFont.truetype(f'fontes/{n}.ttf',t)
AN='Anton-Regular';PO='Poppins-SemiBold'
# cena: palavra, altura, topo, linhas [(texto,y,tam,cor,quadro)]; planos: (n, y0, na_frente, topo)
def cnt(n):return len(glob.glob(f'sh/{n}/*.png'))
CARIMBO=37
PL=[(1,330),(2,560),(3,480),(4,420),(5,480),(6,515),(7,150),(8,400),(9,600),(10,400),(11,380)]
ini={};t=0
for n,_ in PL:ini[n]=t;t+=cnt(n)
FIMC=t;N=FIMC+174
a4=ini[3]+CARIMBO
CE=[('BORDERLINE',290,400,0,a4,[('Sua filha tem médico.',1420,66,BR,-20),('E você?',1512,84,AM,ini[2]+3)]),
 ('ENTROU',400,290,a4,ini[6],[('Você ficou esperando.',1470,72,BR,a4+7)]),
 ('RECEITA',400,250,ini[6],ini[9],[('A receita veio',1430,66,BR,ini[7]+2),('no nome da sua filha.',1512,66,BR,ini[7]+11)]),
 ('VOCÊ',430,262,ini[9],ini[11],[('vai estar em casa',1430,66,BR,ini[9]+8),('quando a crise vier.',1512,66,BR,ini[9]+20)]),
 ('FALA O QUÊ?',400,270,ini[11],FIMC,[('E o que você',1430,66,BR,ini[11]+18),('faz depois?',1512,66,BR,ini[11]+26)])]
eo=lambda x:1-(1-min(max(x,0),1))**3
def back(x):
    x=min(max(x,0),1)-1;return x*x*(2.2*x+1.2)+1
_c={}
def palavra(s,h,larg=900):
    k=(s,h)
    if k not in _c:
        f=font(AN,400);b=f.getbbox(s);g=Image.new('L',(b[2]-b[0],b[3]-b[1]));ImageDraw.Draw(g).text((-b[0],-b[1]),s,255,font=f)
        _c[k]=np.asarray(g.resize((min(larg,round(g.width*h/g.height)),h),3))
    return _c[k]
def letra(s,t,n):
    k=(s,t,n)
    if k not in _c:
        f=font(n,t);w=int(f.getlength(s))+8;g=Image.new('L',(w,int(t*1.7)));ImageDraw.Draw(g).text((4,int(t*1.2)),s,255,font=f,anchor='ls');_c[k]=np.asarray(g)
    return _c[k]
def tinta(s,t,n):
    g=letra(s,t,n);ys,xs=np.where(g>40);return g[ys.min():ys.max()+1,xs.min():xs.max()+1]
def cola(im,g,cx,cy,cor,a=1,sc=1,sombra=0,caixas=None):
    """cola máscara g centrada em cx,cy"""
    if a<=0:return
    h,w=g.shape;M=np.float32([[sc,0,cx-w*sc/2],[0,sc,cy-h*sc/2]])
    p=60;x0=max(int(cx-w*sc/2)-p,0);y0=max(int(cy-h*sc/2)-p,0);x1=min(int(cx+w*sc/2)+p,W);y1=min(int(cy+h*sc/2)+p,H)
    if x1<=x0 or y1<=y0:return
    M[0,2]-=x0;M[1,2]-=y0;l=cv2.warpAffine(g,M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR).astype(np.float32)/255
    r=im[y0:y1,x0:x1]
    if sombra:r*=1-(cv2.GaussianBlur(l,(0,0),16)*sombra*a)[...,None]
    m=(l*a)[...,None];r[:]=r*(1-m)+np.float32(cor)*m
    if caixas is not None:
        ys,xs=np.where(l>.3)
        if len(xs):caixas.append((x0+xs.min(),y0+ys.min(),x0+xs.max(),y0+ys.max()))
def frase(im,s,y,t,cor,k,cx=540,passo=3,cx_=None):
    f=font(PO,t);tot=f.getlength(s);assert tot<=900,s
    x=cx-tot/2;esp=f.getlength(' ')
    for i,p in enumerate(s.split()):
        w=f.getlength(p);u=eo((k-i*passo)/6)
        if k-i*passo>=0:cola(im,letra(p,t,PO),x+w/2,y+int(t*1.7)/2-int(t*1.2)+12*(1-u),cor,u if u<1 else 1,1,.8,cx_)
        x+=w+esp
PT=np.zeros((H+80,W+80,3),np.float32);PT[:]=(9,9,10)
for y in range(20,H+80,40):
    for x in range(20,W+80,40):cv2.circle(PT,(x,y),2,(44,44,46),-1,cv2.LINE_AA)
def fundo(i):
    o=(i*.35)%40;M=np.float32([[1,0,-o],[0,1,-o]]);return cv2.warpAffine(PT,M,(W,H),flags=cv2.INTER_LINEAR)
yy=np.arange(1440,dtype=np.float32)
s3=lambda v:(lambda q:q*q*(3-2*q))(np.clip(v,0,1))
FB=s3((1440-yy)/420);FT=s3(yy/260)*FB
GR=(1-np.clip((np.arange(H)-1160)/280,0,1)*.80)[:,None,None].astype(np.float32)
def sceneframe(i,box=None):
    n,y0=[p for p in PL if ini[p[0]]<=i][-1];k=i-ini[n];d=cnt(n)
    a=cv2.cvtColor(cv2.imread(f'sh/{n}/{k+1:03d}.png'),cv2.COLOR_BGR2RGB);m=cv2.imread(f'ma/{n}/{k+1:03d}.png',0)
    u=k/d;z=1+.05*(u if n%2 else 1-u)+(.07*(1-min(k/7,1))**3 if i else 0)
    e=1.5*z;M=np.float32([[e,0,540-540*z],[0,e,y0+500-500*z]])
    w=lambda q,s=1:cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_CUBIC)
    A=w(a).astype(np.float32);Fb=w(np.repeat((FB*255)[::2,None],720,1).astype(np.uint8)[:720].repeat(1,0) if 0 else cv2.resize((FB*255)[:,None].repeat(8,1).astype(np.uint8),(720,960)))/255.
    Ft=w(cv2.resize((FT*255)[:,None].repeat(8,1).astype(np.uint8),(720,960)))/255.
    mm=cv2.GaussianBlur(w(m),(0,0),1)/255.
    im=fundo(i);g=A.mean(2,keepdims=True);b=(A*.25+g*.75)*.42;f=Ft[...,None].astype(np.float32);im=im*(1-f)+b*f
    c=[c for c in CE if c[3]<=i<c[4]][0];pal,h,top,t0,t1,lin=c;j=i-t0
    frente=n==7;ty=(500 if frente else top)+h/2
    ent=99 if t0==0 else j;s=(.84+.16*back(ent/8))*(1+.0009*j)*(1+.035*(1-min(k/6,1))**3*(i>0));al=eo((ent+1)/4)
    P=palavra(pal,h);dy=90*(1-eo(ent/7))
    s=min(s,960/P.shape[1])
    ff=(mm*(Ft if frente else Fb))[...,None].astype(np.float32);pe=np.clip((A-128)*1.08+132,0,255)
    if frente:im=im*(1-ff)+pe*ff;cola(im,P,540,ty+dy,AM,al,s,.6,box)
    else:cola(im,P,540,ty+dy,AM,al,s,.6,box);im=im*(1-ff)+pe*ff
    im*=GR
    for q in lin:
        if i>=q[4]:frase(im,q[0],q[1],q[2],q[3],i-q[4],cx_=box)
    return im
def rr(im,x0,y0,x1,y1,r,cor,sc=1):
    cx,cy=(x0+x1)/2,(y0+y1)/2;g=Image.new('L',(x1-x0,y1-y0));ImageDraw.Draw(g).rounded_rectangle((0,0,x1-x0-1,y1-y0-1),r,255)
    if sc>0:cola(im,np.asarray(g),cx,cy,cor,1,sc)
def fim(j,box=None):
    im=fundo(FIMC+j)
    s=min((.84+.16*back(j/9))*(1+.0002*j),960/900)
    if j>=0:cola(im,palavra('7 DIAS',430),540,515,AM,1,s,0,box)
    if j>=12:cola(im,letra('PROTOCOLO',64,AN),540,235+30*(1-eo((j-12)/7)),BR,eo((j-12)/7),1,0,box)
    for q in range(7):
        k=j-14-q*2
        if k<0:continue
        x=90+q*130;on=j>=TI+q*TP;sc=back(k/9)*(1+(.16*(1-min((j-TI-q*TP)/7,1))**2 if on else 0))
        rr(im,x,800,x+112,912,14,AM if on else (38,38,42),max(sc,.02))
        cola(im,tinta(str(q+1),60,AN),x+56,856,(9,9,10) if on else BR,1,max(sc,.02))
    for q in (('Um procedimento por dia,',1040,56,BR,36),('para quem mora com alguém',1114,56,BR,48),('com borderline.',1188,56,BR,60)):
        if j>=q[4]:frase(im,q[0],q[1],q[2],q[3],j-q[4],passo=2,cx_=box)
    if j>=BT:
        k=j-BT;sc=back(k/10)*(1+.018*np.sin(max(k-12,0)/30*2*np.pi*1.1))+(.07*(1-min((j-146)/9,1))**2 if j>=146 else 0);rr(im,150,1260,930,1400,20,(204,0,0),max(sc,.02));cola(im,tinta('COMENTE COMEÇAR',76,AN),540,1334,BR,1,max(sc,.02),0,box)
    if j>=BT+14:
        u=eo((j-BT-14)/8);cola(im,letra('Dr. Fabio Schmidt, médico, CRM-SP 183549',34,PO),540,1462,(215,215,215),u,1,0,box);cola(im,letra('Conteúdo educativo. Não substitui tratamento.',30,PO),540,1512,(165,165,165),u,1,0,box)
    return im
TI,TP,BT=29,4.7,76
def quadro(i,box=None):
    # cortina amarela inclinada cobre a troca da última cena para o fecho
    k=i-(FIMC-7)
    im=sceneframe(i,box) if i<FIMC else fim(i-FIMC,box)
    if 0<=k<=15:
        x=np.arange(W)[None];y=np.arange(H)[:,None];b=y+x*.35
        a=2350*(1-eo((k+1)/8)) ;z=2350-2700*eo((k-7)/8) if k>7 else 1e9
        m=(b>=a)&(b<=z);im[m]=AM
    if i>=N-3:im*=(N-1-i)/3
    return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='q':
        for i in map(int,sys.argv[2:]):Image.fromarray(quadro(i)).save(f'v_{i:03d}.png')
    elif sys.argv[1]=='info':print(ini,'carimbo',a4,'fecho',FIMC,'total',N,N/30)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);b=min(b,N)
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p {sys.argv[1]}'.split(),stdin=subprocess.PIPE)
        fora=[]
        for i in range(a,b):
            bx=[];p.stdin.write(quadro(i,bx).tobytes())
            for c in bx:
                if c[0]<54 or c[2]>1026 or c[1]<190 or c[3]>1540:fora.append((i,c))
        p.stdin.close();p.wait();print(sys.argv[1],'fora da área:',len(fora),fora[:4])
