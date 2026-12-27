import subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import uniform_filter1d
R=48000;N=int(34*R)
le=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','2','-ar',str(R),'-f','f32le','-'],stdout=-1).stdout,np.float32).reshape(-1,2).copy()
m=le('mus.m4a');hp=sosfiltfilt(butter(4,4000,'high',fs=R,output='sos'),m.mean(1));env=uniform_filter1d(np.abs(hp),96)
def ataque(t,w=.07):       # inicio exato da caixa
    a=int((t-w)*R);s=env[a:int((t+w)*R)];p=s.argmax();k=p
    while k>0 and s[k]>.12*s[p]:k-=1
    return a+k-int(.003*R)
P=[ataque(t) for t in(.18,1.46,2.74,4.02,5.30)];print('cortes',[round(p/R,3) for p in P])
X=int(.010*R);mus=np.zeros((N+R,2),np.float32)
def cola(a,b,pos):          # emenda com 10 ms cruzados
    s=m[max(0,a-X):b].copy();f=np.sin(np.linspace(0,np.pi/2,X))[:,None];s[:X]*=f
    if b<len(m):s[-X:]*=f[::-1]
    i=pos-X;j=max(0,-i);s=s[j:];i+=j;e=min(len(mus),i+len(s));mus[i:e]+=s[:e-i]
fim=int(26.22*R)-(P[4]-P[3]);cola(P[3],len(m),fim)     # piano no numero 5
H=[(P[0],P[1]),(P[1],P[2]),(P[2],P[3])];ordem=[2,1,0,2,1,2,1,0];pos=fim;k=0
while pos>0:
    a,b=H[ordem[k%8]];cola(a,b,pos-(b-a));pos-=b-a;k+=1
print('meios compassos',k);mus=mus[:N]
T=np.arange(N)/R
lp=sosfiltfilt(butter(2,320,'low',fs=R,output='sos'),mus,axis=0);w=np.interp(T,[14.6,14.9,17.85,18.12],[0,1,1,0])[:,None];mus=mus*(1-w)+lp*w*.95   # VAZIO: a musica abafa
v=le('nar.wav');v=v/np.abs(v).max()*.7;voz=np.zeros((N,2),np.float32);voz[:len(v)]=v
e=lambda y:np.sqrt((y**2).mean());fala=uniform_filter1d(np.abs(voz).max(1),2400)>.02
eq=sosfiltfilt(butter(1,[1200,3500],'band',fs=R,output='sos'),mus,axis=0);mus=mus-.35*eq
g=e(voz[fala])/e(mus[fala])*10**(-15/20);pres=uniform_filter1d(fala.astype(np.float32),int(.3*R))
mus=mus*g*(10**((3.5-3.5*pres)/20))[:,None]*np.interp(T,[0,.02,33.6,34],[0,1,1,0])[:,None]
_,b=wavfile.read('mix0.wav');wavfile.write('mix3.wav',R,(b+mus).astype(np.float32));wavfile.write('so_musica.wav',R,(mus/np.abs(mus).max()*.8).astype(np.float32))
print('musica abaixo da voz',round(20*np.log10(e(mus[fala])/e(voz[fala])),1))
