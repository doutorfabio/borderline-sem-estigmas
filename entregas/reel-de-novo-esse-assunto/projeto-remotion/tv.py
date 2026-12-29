# meio segundo de TV falhando entre "ainda doi" e os homens
import cv2,numpy as np,os,shutil
S="/tmp/claude-0/s/882448605502/scratchpad/";c=cv2.VideoCapture(S+"proj/out/meio.mp4");F=[c.read()[1] for _ in range(20)]
A,B=1,2   # A = cena dele (ate 736), B = homens; k = quadro 730+k
D=S+"tvq/";shutil.rmtree(D,ignore_errors=True);os.makedirs(D);r=np.random.default_rng(11);H,W=1920,1080
def faixas(i,amp,n):
  o=i.copy();y=0
  while y<H:
    h=int(r.integers(18,H//n));o[y:y+h]=np.roll(i[y:y+h],int(r.normal(0,amp)),1);y+=h
  return o
def cores(i,d):
  o=i.copy();o[...,2]=np.roll(i[...,2],d,1);o[...,0]=np.roll(i[...,0],-d,1);return o
def chuvisco():
  g=r.random((H//4,W//6))**1.5;g=np.repeat(np.repeat(g,4,0),6,1);g=g[...,None];return np.array([23,29,19])*(1-g)+np.array([206,226,234])*g   # verde escuro ate creme (BGR)
lin=(.80+.20*(np.sin(np.arange(H)*2*np.pi/6)>0))[:,None,None]
#        base rola  faixa cor  chuvisco
P=[(A,0,14,10,.05),(A,0,60,22,.14),(A,-90,130,34,.30),(A,-420,160,40,.50),(A,-900,120,40,.72),(0,0,0,0,.90),(0,0,0,0,.90),(A,520,170,46,.62),(A,240,200,46,.55),(0,0,0,0,.90),(B,-760,150,44,.66),(B,-380,140,38,.46),(B,-120,90,26,.28),(B,-24,36,14,.14),(B,0,10,7,.05)]
for k,(b,rol,fa,co,ch) in enumerate(P):
  i=(F[min(5+k,11)] if b==1 else F[5+k] if b==2 else np.zeros_like(F[0])).copy()
  if rol:
    i=np.roll(i,rol,0);y=rol%H;i[max(0,y-46):y+46]=(12,14,12)   # barra preta do quadro que rola
  if fa:i=cores(faixas(i,fa,9),co)
  g=i.astype(np.float32);cz=g.mean(2,keepdims=True);g=g*(1-ch*.7)+cz*ch*.7
  o=g*(1-ch)+chuvisco()*ch
  y=int((k*.13%1)*H);o[y:y+150]=o[y:y+150]*.8+34      # faixa clara passando
  cv2.imwrite(D+f"{k:02d}.png",np.clip(o*lin*1.06,0,255).astype(np.uint8))
Q=[cv2.resize(cv2.imread(D+f"{k:02d}.png"),(240,427),interpolation=3) for k in range(15)]
Q=[cv2.resize(F[5],(240,427)),cv2.resize(F[4],(240,427))]+Q+[cv2.resize(F[19],(240,427))]
cv2.imwrite(S+"v/tv.jpg",np.vstack([np.hstack(Q[:9]),np.hstack(Q[9:])]))
