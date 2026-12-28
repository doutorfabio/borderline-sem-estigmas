import numpy as np,wave,subprocess
from film import ini,CE,FIMC,N
SR=48000
def le(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
m=le('tr.wav');s=le('som.wav')
g=subprocess.run('ffmpeg -v error -i tr.wav -af lowpass=f=140,lowpass=f=140 -ac 1 -f f32le -'.split(),stdout=-1).stdout
g=np.frombuffer(g,np.float32);k=480;e=np.sqrt((g[:len(g)//k*k].reshape(-1,k)**2).mean(1))
def sobe(a,b):
    d=np.array([e[i+1:i+5].mean()-e[i-4:i].mean() for i in range(int(a*100),int(b*100))]);return a+(int(d.argmax())+1)/100
drop=sobe(16.4,17.6);fim=sobe(21.5,22.3);baixo=sobe(3.5,4.5);pausa=sobe(14.5,15.4)
off=drop-(FIMC+1)/30
print('volta',drop,'final',fim,'offset',round(off,3))
for n,t in (('baixo',baixo),('pausa',pausa),('volta',drop),('final',fim)):print(n,'no vídeo em',round(t-off,2))
print('cenas',{c[0]:round(c[3]/30,2) for c in CE},'fecho',round(FIMC/30,2),'fim',N/30)
L=len(s);x=m[int(off*SR):int(off*SR)+L].copy();a=int(.02*SR);x[:a]*=np.linspace(0,1,a)[:,None];b=int(.55*SR);x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]
o=x*10**(-2/20)+s*10**(-6/20)
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(o*.7,-1,1)*32767).astype('<i2').tobytes());w.close()
