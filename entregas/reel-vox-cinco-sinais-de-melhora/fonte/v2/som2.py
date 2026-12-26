import sys,subprocess,numpy as np
sys.path.insert(0,'v2')
from corte2 import *
from scipy.io import wavfile
R=48000; N=round(DUR*R)
ff=lambda f,g:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',g,'-ac','1','-ar',str(R),'-f','f32le','-'],stdout=-1,check=True).stdout,np.float32)
s=ff('src.mp4','highpass=f=70'); q=s[int(27.82*R):int(28.18*R)]; n=int(.05*R)          # som da sala, para as pausas
w=np.linspace(0,1,n); q2=q[n:].copy(); q2[-n:]=q2[-n:]*np.sqrt(1-w)+q[:n]*np.sqrt(w)
sala=np.tile(q2,N//len(q2)+2)[:N]; v=np.zeros(N); g=np.zeros(N)
for k,((a,b,p),o) in enumerate(zip(SEG,O)):
    x=s[round(a*R):round(b*R)].astype(float).copy(); e=np.ones(len(x)); i=int((.018 if k==0 else .008)*R); j=int(.02*R); e[:i]=np.sin(np.linspace(0,np.pi/2,i)); e[-j:]=np.cos(np.linspace(0,np.pi/2,j))
    z=round(o*R); v[z:z+len(x)]+=x*e; g[z:z+len(x)]=np.maximum(g[z:z+len(x)],e)
# o S final de "depois" foi cortado na gravação: continua com o S de "minutos", da mesma frase
ps=s[round(27.318*R):round(27.392*R)].astype(float); esp=ps[round(.012*R):][::-1][:round(.03*R)]      # 74 ms + cauda
x=ps.copy(); alvo=10**(-9/20); m=len(x); env=np.ones(m)*alvo; i=round(.012*R); env[:i]*=np.sin(np.linspace(0,np.pi/2,i)); env[-round(.045*R):]*=np.cos(np.linspace(0,np.pi/2,round(.045*R)))
z=round((S(27.742))*R); v[z:z+m]+=x*env
v+=sala*np.sqrt(1-g**2); wavfile.write('v2/voz.wav',R,v.astype(np.float32))
fx=np.zeros(N); w=ff(sys.argv[1]+'/Whoosh_Swipe9.mp3','highpass=f=200'); w=w/np.abs(w).max(); pk=int(np.argmax(np.abs(w)))
for t in (S(19.95),S(24.95),S(32.93),S(43.03),S(55.2)):          # só na entrada do b-roll; auge antes da fala
    z=max(0,round((t-.2)*R)-pk); x=w[:N-z]; fx[z:z+len(x)]+=x*10**(-33/20)
wavfile.write('v2/fx.wav',R,fx.astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i','v2/voz.wav','-i','v2/fx.wav','-filter_complex','[0]volume=13.4dB,alimiter=limit=0.84:attack=3:release=60:level=false[a];[a][1]amix=2:normalize=0,afade=t=out:st=%.3f:d=0.12'%(DUR-.12),'-ar','48000','-ac','2','v2/som.wav'],check=True)
