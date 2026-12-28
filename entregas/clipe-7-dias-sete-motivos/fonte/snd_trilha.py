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

x=np.fromfile('t.f32',np.float32).reshape(-1,2).astype(float);m=x.mean(1)
def onset(a,b):
    s_=m[int(a*R):int(b*R)];e=np.convolve(np.abs(s_),np.ones(96)/96,'same');d=e[240:]-e[:-240];return a+(int(d.argmax())+120)/R
drop=onset(50.9,51.2);bass=onset(2.4,2.7);hit=onset(60.9,61.2);print('entrada',drop,'baixo',bass,'golpe',hit)
off=drop-11.08
c=int((16.3+off)*R)

from numpy.fft import rfft as F_,irfft as I_
H=48
def flux(sig):
    e=np.convolve(sig**2,np.ones(480)/480,'same')[::H];l=np.log(e+1e-5);return np.maximum(0,l[5:]-l[:-5])
def band(lo,hi):
    X=np.fft.rfft(m);f=np.fft.rfftfreq(len(m),1/R);X[(f<lo)|(f>hi)]=0;return np.fft.irfft(X,len(m))
E=[flux(band(30,150)),flux(band(150,1200)),flux(band(2000,9000))]
k=int((16.3+off)*1000);res=[]
for d in range(2450,2660):
    sc=0
    for e in E:
        u=e[k-2500:k+100];w=e[k-2500+d:k+100+d];u=u-u.mean();w=w-w.mean();sc+=u@w/np.sqrt((u@u)*(w@w))
    res.append((sc/3,d))
v,d=max(res);g0=int(d/1000*R)
# ajuste fino da fase
fin=max((float(m[c-4800:c+4800]@m[c-4800+q:c+4800+q])/np.sqrt((m[c-4800:c+4800]**2).sum()*(m[c-4800+q:c+4800+q]**2).sum()),q) for q in range(g0-240,g0+241,4))
g=fin[1];print('compasso',d,'ritmo igual',round(v,2),'salto',g/R,'fase',round(fin[0],2),'golpe no video',hit-off-g/R)
mu2=np.zeros((N,2))
def lay(v0,v1,tr,fi,fo,gain=1):
    n=int((v1-v0)*R);y=x[int(tr*R):int(tr*R)+n]*gain;a,b=max(1,int(fi*R)),max(1,int(fo*R));y=y.copy();y[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None];y[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None];i=int(v0*R);mu2[i:i+n]+=y[:N-i]
lay(0,7.93,bass-2.13,.01,.05)
lay(8.62,16.31,8.62+off,.12,.02)
i0,i1=int(8.6*R),int(10.56*R);mu2[i0:i1]*=.6
lay(16.29,20,16.29+off+g/R,.02,.9)
ir=rng.standard_normal((int(1.1*R),2))*np.exp(-np.arange(int(1.1*R))/R*6)[:,None]
seg_=mu2[int(7.5*R):int(7.93*R)];L=2**17
tail=np.stack([np.fft.irfft(np.fft.rfft(seg_[:,k],L)*np.fft.rfft(ir[:,k],L),L) for k in(0,1)],1)
q=tail[int(.43*R):int(1.5*R)];q=q/abs(q).max()*.1;q[-4800:]*=np.linspace(1,0,4800)[:,None];i=int(7.93*R);mu2[i:i+len(q)]+=q
z=fx*.8+mu2*.62
z=np.tanh(z*1.0);z.astype(np.float32).tofile('mix2.f32')
for a in np.arange(0,20,1):print(int(a),round(20*np.log10(np.sqrt((mu2[int(a*R):int((a+1)*R)]**2).mean())+1e-6),1),end=' | ')
