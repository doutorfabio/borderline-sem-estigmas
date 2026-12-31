import sys,subprocess,numpy as np,cv2
cv2.setNumThreads(1)
V,out,f0,f1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); still=len(sys.argv)>5
W,H=1080,1920
rng=np.random.default_rng(7)
# fibra de papel: ruido em varias escalas + fios curtos; relevo lateral pela luz do alto esquerdo
h=np.zeros((H,W),np.float32)
for s,a in((1.2,.5),(3,.6),(9,.5)):
    n=cv2.GaussianBlur(rng.standard_normal((H,W)).astype(np.float32),(0,0),s); h+=a*n/n.std()
fib=np.zeros((H,W),np.float32)
for _ in range(5200):
    x,y=rng.integers(0,W),rng.integers(0,H);t=rng.uniform(0,np.pi);l=rng.uniform(8,34);b=t+rng.uniform(-.5,.5)
    p=np.array([[x,y],[x+l*np.cos(t),y+l*np.sin(t)],[x+l*np.cos(t)+l*np.cos(b),y+l*np.sin(t)+l*np.sin(b)]],np.int32)
    cv2.polylines(fib,[p],False,float(rng.choice([-1,1])),1,cv2.LINE_AA)
h+=1.6*cv2.GaussianBlur(fib,(0,0),.8)
K=np.array([[-1,-1,0],[-1,0,1],[0,1,1]],np.float32)
paper=cv2.filter2D(h,-1,-K);paper=np.clip(paper/paper.std(),-3,3)[...,None]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);u,v=xx/W,yy/H
key=1.09-.17*np.clip((u*.75+v*.9)/1.65,0,1)
r=np.sqrt(((u-.47)/.80)**2+((v-.46)/.82)**2);vig=1-.42*np.clip(r-.52,0,1)**1.35
light=(key*vig)[...,None]
grains=[]
for i in range(9):
    g=cv2.GaussianBlur(rng.standard_normal((H,W)).astype(np.float32),(0,0),.75);grains.append((g/g.std())[...,None])
def cap(f):  # caixa da legenda no quadro original 720x1280
    for yt,(a,b) in ((873,(864,972)),(890,(880,968))):
        row=f[yt:yt+4].astype(int).max(axis=(0,2)); 
        if row[340:381].max()>34: continue
        l=r_=360
        while l>0 and row[l-1]<=34:l-=1
        while r_<719 and row[r_+1]<=34:r_+=1
        t=f[a:b,max(l,60):min(r_,660)]
        if (t.min(axis=2)>232).sum()>150: return l,r_,a,b
    return None
def proc(f,i):
    c=cap(f)
    big=cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
    big=np.clip(big+.35*(big-cv2.GaussianBlur(big,(0,0),1.6)),0,1); o=big
    L=(o@np.array([.114,.587,.299],np.float32))[...,None]
    hsv=cv2.cvtColor(o,cv2.COLOR_BGR2HSV);H_,S,Vv=hsv[...,0],hsv[...,1],hsv[...,2]
    dh=np.minimum(H_,360-H_)
    red=(np.clip((S-.38)/.25,0,1)*np.clip((32-dh)/14,0,1)*np.clip(Vv/.25,0,1))[...,None]
    verm=np.stack([o[...,0]*.55,o[...,1]*.78+.02*o[...,2],o[...,2]*.97],-1)
    x=o*(1-red)+verm*red
    warm=(np.clip((L-.45)/.4,0,1)*(1-red))
    x=x*(1-warm*np.array([.075,.030,0.],np.float32))
    x=np.clip((x-.028)/.972,0,1); x=x+.16*(x*x*(3-2*x)-x)
    rel=cv2.filter2D(cv2.GaussianBlur(L[...,0],(0,0),1.3),-1,-K)[...,None]
    x=x+np.clip(rel,-.35,.35)*.085
    x=x*(1+paper*(.008+.034*np.clip(L*1.3,0,1)))
    x=x*light
    x=x+grains[i%9][:, ::(1 if i%2 else -1)]*(.012+.020*(4*L*(1-L)))
    if c:
        l,r_,a,b=[int(q*1.5) for q in c]
        m=np.zeros((H,W),np.float32);m[a:b,l:r_+1]=1
        # so dentro da caixa preta (texto claro + caixa), nada do fundo ao redor
        m=cv2.GaussianBlur(m,(0,0),1.2)[...,None]; x=x*(1-m)+o*m
    return (np.clip(x,0,1)*255+.5).astype(np.uint8),c
if still:
    for t in map(int,sys.argv[5].split(',')):
        cp=cv2.VideoCapture(V);cp.set(1,t);f=cp.read()[1];g,c=proc(f,t);print(t,c)
        cv2.imwrite(f'{out}_{t}.png',g);cv2.imwrite(f'{out}_{t}_o.png',cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4))
    sys.exit()
rd=subprocess.Popen(['ffmpeg','-v','error','-i',V,'-vf',f'trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-qp','14','-preset','ultrafast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
i=f0
while True:
    b=rd.stdout.read(720*1280*3)
    if len(b)<720*1280*3:break
    g,_=proc(np.frombuffer(b,np.uint8).reshape(1280,720,3),i);wr.stdin.write(g.tobytes());i+=1
wr.stdin.close();wr.wait();print(f0,f1,i-f0)
