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
keys=[trim(load(U+'key-press.mp3',rate=r))[:int(.13*R)] for r in(.9,.96,1,1.05,1.12)]
def typ(a,b,n,db):
    for i in range(n):put(fx,random.choice(keys),a+(b-a)*(i+.5)/n+random.uniform(-.008,.008),db+random.uniform(-3,0))
typ(.35,1.75,15,-15);typ(2.45,3.1,11,-19)
for a in(3.75,4.95,6.15):typ(a,a+.62,12,-16)
typ(15.55,15.95,8,-15);typ(16.05,16.95,13,-13)
put(fx,load(M+'editorpro/Ambiente_Sala_de_Espera2.mp3',0,2.27),0,-30,fo=.03)
put(fx,load(M+'editorpro/Ambiente_Sala_de_Espera2.mp3',4,2.4),15.25,-32,fo=.3)
put(fx,trim(load(M+'gerados/TV_CRT_desligando.mp3',0,1.2)),2.25,-14)
sw=load(M+'editorpro/Whoosh_Swipe9.mp3');fi=load(M+'editorpro/Whoosh_Fino6.mp3')
for t in(4.85,6.05):put(fx,sw,t,-20,1)
put(fx,load(M+'editorpro/Riser_Whoosh_Perfeito.mp3',0,4.5),8.05,-14,1,fo=.8)
for t in(10.42,12.22):put(fx,sw,t,-17,1)
put(fx,fi,14.15,-14,1);put(fx,fi,15.1,-16,1);put(fx,sw,17.85,-15,1)
pp=trim(load(M+'editorpro/HUD_Pop-Up2.mp3'))
for t in(8.92,10.72,12.52,12.63,12.74,18.25):put(fx,pp,t,-18)
ck=trim(load(U+'click-soft.mp3'))
for i in range(5):put(fx,ck,9.25+.15*i,-15)
put(fx,trim(load(M+'editorpro/Futurista_Click4.mp3')),13.25,-15)
# trilha por codigo: tensao, alivio, silencio, acorde final
T=np.arange(N)/R
def note(f,a,d,db,att=.4,rel=.6,h=(1,.35,.12),det=.003,pan=0):
    n=int(d*R);t=np.arange(n)/R;x=np.zeros((n,2))
    for k,g in enumerate(h,1):
        x[:,0]+=g*np.sin(2*np.pi*f*k*(1-det)*t+k);x[:,1]+=g*np.sin(2*np.pi*f*k*(1+det)*t+2*k)
    e=np.minimum(1,t/att)*np.minimum(1,(d-t)/rel);i=int(a*R);x=x*e[:,None]*10**(db/20)*np.array([1-pan,1+pan]);x=x[:N-i];mu[i:i+len(x)]+=x
def pluck(f,a,db,pan=0):
    n=int(.9*R);t=np.arange(n)/R;x=sum(g*np.sin(2*np.pi*f*k*t)*np.exp(-t*(5+3*k)) for k,g in((1,1),(2,.4),(3,.18)));x*=np.minimum(1,t/.004)*10**(db/20)
    i=int(a*R);y=np.stack([x*(1-pan),x*(1+pan)],1)[:N-i];mu[i:i+len(y)]+=y
for f,a in((220,2.4),(233.1,3.75),(329.6,4.95),(349.2,6.15)):note(f,a,8.0-a,-33,1.2,.12)
D=[(146.8,220,293.7,370),(196,246.9,293.7,392),(164.8,246.9,329.6,392),(146.8,220,293.7,440)]
for (a,b),c in zip(((8.05,10.5),(10.5,12.3),(12.3,14.05),(14.05,15.3)),D):
    for f in c:note(f,a,b-a+.25,-31,.12,.3)
g=8.7;i=0
while g<15.1:
    c=D[0 if g<10.45 else 1 if g<12.25 else 2 if g<14 else 3];pluck(c[(0,2,1,3)[i%4]]*2,g,-25 if i%4 else -22,(-.3,.3)[i%2]);g+=.225;i+=1
for f in(146.8,220,293.7,370,440):note(f,17.7,2.3,-29,.05,1.1)
for j,f in enumerate((293.7,440,587.3,740)):pluck(f*1,17.75+.09*j,-19)
d=int(.11*R)
for k in range(1,6):mu[d*k:]+=mu[:-d*k]*.0 if 0 else 0
wet=np.zeros_like(mu)
ir=rng.standard_normal((int(1.2*R),2))*np.exp(-np.arange(int(1.2*R))/R*5)[:,None]
from numpy.fft import rfft,irfft
L=2**21
for c in(0,1):wet[:,c]=irfft(rfft(mu[:,c],L)*rfft(ir[:,c],L),L)[:N]
mu=mu+wet*.012
x=fx+mu;x[-int(.12*R):]*=np.linspace(1,0,int(.12*R))[:,None]
x[int(16.0*R):][:0]
x.astype(np.float32).tofile('mix.f32')
