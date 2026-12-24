import numpy as np, sys
from scipy.io import wavfile
from scipy import signal
from scipy.ndimage import minimum_filter1d
import pyloudnorm as pyln
P="/tmp/claude-0/s/168890529034/scratchpad/natal/audio/"
SR=48000
def load(n):
    sr,x=wavfile.read(P+n); assert sr==SR
    return x.astype(np.float64)/32768
def limit(x,thr):
    env=np.max(np.abs(x),axis=1)
    g=np.minimum(1.0,thr/np.maximum(env,1e-9))
    look=int(0.005*SR)
    g=minimum_filter1d(g,size=2*look+1)
    # ataque instantaneo, soltura de 80 ms
    a=np.exp(-1/(0.08*SR)); out=np.empty_like(g); c=1.0
    for i in range(len(g)):
        c=g[i] if g[i]<c else a*c+(1-a)*g[i]
        out[i]=c
    return x*out[:,None]
m=load("trilha.wav"); meter=pyln.Meter(SR)
thr=10**(-1.6/20)
for _ in range(4):
    l=meter.integrated_loudness(m); m=m*10**((-14.0-l)/20); m=limit(m,thr)
print("musica", round(meter.integrated_loudness(m),2), round(20*np.log10(np.abs(m).max()),2))
def add(name,t_peak,peak_db,hp=None,dur=None):
    s=load(name)
    if hp:
        b,a=signal.butter(2,hp/(SR/2),"high"); s=signal.lfilter(b,a,s,axis=0)
    env=np.max(np.abs(s),axis=1); ip=int(np.argmax(env))
    if dur:
        e=min(len(s),ip+int(dur*SR)); s=s[:e].copy(); n=int(0.08*SR); s[-n:]*=np.linspace(1,0,n)[:,None]
    s=s*(10**(peak_db/20)/env.max())
    i0=int(round(t_peak*SR))-ip
    a0=max(0,i0); b0=min(len(m),i0+len(s))
    m[a0:b0]+=s[a0-i0:b0-i0]
    print(name,"pico em",t_peak,"s, inicio",round(i0/SR,2),"dur",round(len(s)/SR,2))
add("Whoosh_Swipe9.wav",7.12,-27,hp=150)
add("Futurista_Click4.wav",17.6,-26,hp=200,dur=0.5)
add("Whoosh_Fino6.wav",28.02,-27,hp=150)
print("final", round(meter.integrated_loudness(m),2), "pico", round(20*np.log10(np.abs(m).max()),2))
wavfile.write("/tmp/claude-0/s/168890529034/scratchpad/natal/hf/assets/audio/mix.wav",SR,(m*32767).astype(np.int16))
