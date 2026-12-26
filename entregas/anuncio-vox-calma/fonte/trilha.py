# python3 trilha.py mix.wav saida.wav : encaixa The Final Door (120 BPM, 22 s) e Deep Warm Hit no vídeo. Emendas só no tempo da música, sem esticar.
import sys,numpy as np
from som import le,lufs,grava,SR,N
from scipy.signal import butter,sosfilt
m=le('../audio/the-final-door.m4a','highpass=f=35'); mix=le(sys.argv[1])[:N]
# (início no vídeo, início na faixa, duração, ganho dB). Os impactos da faixa caem em 3,9 / 8,9 / 11,9 / 15,9 / 17,9 / 22,9 / 25,9
SEG=[(0,.60,.86,3),(.86,.46,1,3),(1.86,0,1.96,3),(3.86,1.96,3,0),(6.86,3.96,2,0),(8.86,9.96,2,0),(10.86,12.96,1,0),(11.86,13.96,2,-2),(13.86,7.96,2,1),
 (15.86,15.96,2,-1),(17.86,17.96,2,-3),(19.86,6.96,2,-1),(21.86,18.96,1,-1),(22.86,5.96,2,0),(24.86,18.96,1,0),(25.86,19.96,2.04,-7)]
x=int(.03*SR); t=np.zeros((N+SR,2),np.float32); r=np.sin(np.linspace(0,np.pi/2,x))[:,None]
for v,s,d,g in SEG:
    a=max(0,int(s*SR)-x); p=m[a:int((s+d)*SR)]*10**(g/20); i=int(v*SR)-(int(s*SR)-a); 
    if i<0: p=p[-i:]; i=0
    p=p.copy(); p[:x]*=r; p[-x:]*=r[::-1]; t[i:i+len(p)]+=p
t=t[:N]
# Deep Warm Hit: (instante do vídeo, ponto da faixa que cai nele, começo, fim, ganho)
sx=le('../audio/deep-warm-hit.m4a','highpass=f=35')
for v,p,a,z,g in [(3.90,1.66,.30,3.15,-3),(9.40,4.88,4.80,6.62,-5),(15.68,3.25,3.12,4.45,-4),(25.80,8.06,6.68,11.2,-1)]:
    c=sx[int(a*SR):int(z*SR)]*10**(g/20); f1=int(.04*SR); f2=int(.25*SR); c[:f1]*=np.linspace(0,1,f1)[:,None]; c[-f2:]*=np.linspace(1,0,f2)[:,None]; i=int((v-p+a)*SR); c=c[:N-i]; t[i:i+len(c)]+=c
# harmônicos dos graves, para o impacto aparecer também em alto-falante de celular
gr=sosfilt(butter(2,110,'low',fs=SR,output='sos'),t,axis=0); t=t+.30*sosfilt(butter(2,[140,900],'band',fs=SR,output='sos'),np.tanh(4*gr),axis=0).astype(np.float32)
t[-int(.6*SR):]*=np.linspace(1,0,int(.6*SR))[:,None]
b=int(.02*SR); v=mix-np.load(sys.argv[1]+'.fx.npy'); e=np.sqrt((v[:len(v)//b*b].reshape(-1,b,2)**2).mean((1,2))); al=(e>.012).astype(float)
g=np.zeros(len(al)); y=0
for k in range(len(al)):   # abaixa rápido com a voz, volta devagar na pausa
    alvo=al[min(k+4,len(al)-1)]; y+=(alvo-y)*(.35 if alvo>y else .06); g[k]=y
du=np.interp(np.arange(N),np.arange(len(g))*b,g); t*=10**((-9.5-5*du)/20)[:,None]
o=mix+t; grava(o,sys.argv[2]); G=-14-lufs(sys.argv[2])
grava(o*10**(G/20),sys.argv[2],'aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=80,aresample=48000')
np.save(sys.argv[2]+'.t.npy',t*10**(G/20)); f=al>0; R=lambda a:20*np.log10(np.sqrt((a**2).mean()))
F=np.repeat(f,b)[:N]; F=np.pad(F,(0,N-len(F))); print('ganho',round(G,1),'LUFS',lufs(sys.argv[2]),'voz-trilha durante a fala dB',round(R(v[F])-R(t[F]),1),'pico',round(20*np.log10(abs(le(sys.argv[2])).max()),1))
