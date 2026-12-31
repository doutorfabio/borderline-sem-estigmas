import numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt
sr=48000;N=int(37.5*sr)
rd=lambda f:(lambda a:(a if a.ndim>1 else np.stack([a,a],1)).astype(float)/32768)(wavfile.read(f)[1])
def lufs(x):
    wavfile.write('_t.wav',sr,(np.clip(x,-1,1)*32767).astype(np.int16))
    import re;e=subprocess.run("ffmpeg -i _t.wav -af ebur128 -f null -".split(),capture_output=True,text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS",e)[-1])
m=rd('mub.wav');mix=rd('mixn.wav');v=rd('narn.wav')[:,0]
# (entra no video, sai no video, batida de origem na faixa): para na virada, volta com a fala
S=[(0,3.93,.08),(4.43,11.50,5.13),(11.98,18.82,12.52),(19.27,24.30,19.70),(24.72,29.68,24.45),(30.05,34.68,29.20),(35.12,37.46,56.70)]
def ataque(t): # acha o ataque real perto da batida
    a=np.abs(m[int((t-.08)*sr):int((t+.08)*sr)]).max(1) if t>.08 else np.abs(m[:int((t+.08)*sr)]).max(1)
    e=np.array([a[i:i+240].max() for i in range(0,len(a)-240,240)]);d=np.diff(e);k=int(np.argmax(d))+1
    return max(0,(max(0,t-.08))+k*240/sr-.008)
y=np.zeros((N,2))
for a,b,s in S:
    s0=s if s>56 else ataque(s);n=int((b-a)*sr);q=m[int(s0*sr):int(s0*sr)+n].copy();n=len(q)
    w=np.ones(n);w[:240]=np.linspace(0,1,240);o=int((.13 if b<37 else .25)*sr);w[-o:]=np.cos(np.linspace(0,np.pi/2,o))**2
    p=int(a*sr);y[p:p+n]+=q*w[:,None];print(f'{a:.2f}-{b:.2f} origem {s0:.3f}')
sos=butter(1,[900,3200],'band',fs=sr,output='sos');y-=.3*sosfiltfilt(sos,y,axis=0)
V=np.zeros(N);V[:min(N,len(v))]=v[:N]
en=np.sqrt(np.convolve(V**2,np.ones(4800)/4800,'same'));on=np.clip((20*np.log10(en+1e-9)+42)/12,0,1)
k=np.hanning(int(.3*sr));on=np.convolve(on,k/k.sum(),'same')
y*=10**((-22.5-lufs(y))/20);y*=10**(-4.5*on/20)[:,None]
print('voz',lufs(np.stack([V,V],1)),'musica',lufs(y))
f=mix[:N]+y;f*=10**((-14-lufs(f))/20);wavfile.write('mixt.wav',sr,(np.clip(f*.9,-1,1)*32767).astype(np.int16));wavfile.write('mus_so.wav',sr,(y*32767*2).astype(np.int16))
