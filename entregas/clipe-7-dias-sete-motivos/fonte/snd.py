import numpy as np,subprocess,random
R=48000;N=20*R;M='/workspace/borderline-sem-estigmas/memoria/sfx/';U='/workspace/borderline-sem-estigmas/.claude/skills/media-use/audio/assets/sfx/'
rng=np.random.default_rng(3);random.seed(3)
def load(p,ss=0,d=None,hp=150,rate=1):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(d)] if d else [])+['-i',p,'-af',f'highpass=f={hp},asetrate=48000*{rate},aresample=48000' if 0 else f'aresample=48000,highpass=f={hp},asetrate={int(48000*rate)},aresample=48000','-ac','2','-f','f32le','-']
    return np.frombuffer(subprocess.check_output(c),np.float32).reshape(-1,2).copy()
fx=np.zeros((N,2));mu=np.zeros((N,2))
def put(b,x,t,db,peak=None,fo=.02):
    x=x/max(1e-6,abs(x).max())*10**(db/20);n=min(len(x),int(fo*R));x=x.copy();x[-n:]*=np.linspace(1,0,n)[:,None]
    i=int(t*R)
    if peak: i-=int(abs(x).sum(1).argmax())
    if i<0:x=x[-i:];i=0
    x=x[:N-i];b[i:i+len(x)]+=x
def trim(x,th=.03):
    a=abs(x).max(1);k=np.argmax(a>th*a.max());return x[max(0,k-48):]

DN=[0,2,3.5,4.75,5.75,6.6,7.75];DU=[0,.42,.4,.38,.34,.32,.75];DP=[11.3,12.02,12.68,13.34,14.02,14.7,15.38]
G=M+'gerados/';E=M+'editorpro/'
tk=trim(load(G+'Relogio_tique_seco.mp3',0,.6),.1)[:int(.09*R)]
st=[trim(load(G+'Carimbo_tipografico_papel.mp3',a,.4)) for a in(.2,1.4,2.6)]
for i in range(1,7):
    n=5 if i<6 else 6
    for k in range(n):put(fx,tk,DN[i]-DU[i]+DU[i]*(k/n)**(1 if i<6 else 1.6),-19+k*.5)
    put(fx,st[i%3],DN[i]+.13,-12 if i<6 else -9)
t=10.55;d=.035
put(fx,load(E+'Whoosh_Fino6.mp3'),10.78,-13,1)
while t<11.3:put(fx,tk,t,-17);t+=d;d*=1.1
put(fx,st[0],11.08,-11)
for i in range(7):
    if i:
        for k in range(4):put(fx,tk,DP[i]-.34+.085*k,-21)
    put(fx,trim(load(E+'Futurista_Click4.mp3')),DP[i]+.1,-16)
put(fx,load(E+'Whoosh_Swipe9.mp3'),16.3,-15,1)
for t in(16.62,17.05):put(fx,trim(load(E+'HUD_Pop-Up2.mp3')),t,-19)
T=np.arange(N)/R
def note(f,a,d,db,att=.4,rel=.6,h=(1,.35,.12),det=.003,pan=0):
    n=int(d*R);t=np.arange(n)/R;x=np.zeros((n,2))
    for k,g in enumerate(h,1):
        x[:,0]+=g*np.sin(2*np.pi*f*k*(1-det)*t+k);x[:,1]+=g*np.sin(2*np.pi*f*k*(1+det)*t+2*k)
    e=np.minimum(1,t/att)*np.minimum(1,(d-t)/rel);i=int(a*R);x=x*e[:,None]*10**(db/20)*np.array([1-pan,1+pan]);x=x[:N-i];mu[i:i+len(x)]+=x
def pluck(f,a,db,pan=0):
    n=int(.9*R);t=np.arange(n)/R;x=sum(g*np.sin(2*np.pi*f*k*t)*np.exp(-t*(5+3*k)) for k,g in((1,1),(2,.4),(3,.18)));x*=np.minimum(1,t/.004)*10**(db/20)
    i=int(a*R);y=np.stack([x*(1-pan),x*(1+pan)],1)[:N-i];mu[i:i+len(y)]+=y

for f,a in((220,0),(233.1,3.5),(329.6,5.75)):note(f,a,8.0-a,-32,1.0,.25)
note(440,8.75,1.9,-36,.5,.5,h=(1,))
D=[(146.8,220,293.7,370),(196,246.9,293.7,392),(164.8,246.9,329.6,392),(146.8,220,293.7,440)]
for (a,b_),c in zip(((10.8,12.68),(12.68,14.02),(14.02,16.3),(16.3,20)),D):
    for f in c:note(f,a,b_-a+(.25 if b_<20 else 0),-31,.15,.3 if b_<20 else 1.2)
g=11.4;i=0
while g<18.6:
    c=D[0 if g<12.6 else 1 if g<13.95 else 2 if g<16.2 else 3];pluck(c[(0,2,1,3)[i%4]]*2,g,-24 if i%4 else -21,(-.3,.3)[i%2]);g+=.2217;i+=1
for j,f in enumerate((293.7,440,587.3,740)):pluck(f,18.75+.09*j,-19)
wet=np.zeros_like(mu)
ir=rng.standard_normal((int(1.2*R),2))*np.exp(-np.arange(int(1.2*R))/R*5)[:,None]
from numpy.fft import rfft,irfft
L=2**21
for c in(0,1):wet[:,c]=irfft(rfft(mu[:,c],L)*rfft(ir[:,c],L),L)[:N]
mu=mu+wet*.012
x=fx+mu;x[-int(.12*R):]*=np.linspace(1,0,int(.12*R))[:,None]
x[int(16.0*R):][:0]
x.astype(np.float32).tofile('mix.f32')
