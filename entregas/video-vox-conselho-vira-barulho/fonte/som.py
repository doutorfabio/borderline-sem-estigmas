# python3 som.py SAIDA.wav narracao.wav musica.m4a : efeitos baixos no tempo das entradas; com narração, ela manda e os efeitos ficam por baixo
import sys,subprocess,numpy as np
from scipy.io import wavfile
B='memoria/sfx/editorpro/'; R=48000; mix=np.zeros((int(R*33.6),2),np.float32)
def le(f,filt='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-af',filt,'-ac','2','-ar',str(R),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2)
def poe(n,t,db):
    a=le(B+n+'.mp3','highpass=f=180'); a=a/np.abs(a).max(); i0=int(t*R); a=a[:len(mix)-i0]; mix[i0:i0+len(a)]+=a*10**(db/20)
for t in (3.1,8.45,10.2,13.1,18.05,23.85,29.5): poe('Whoosh_Fino6',t-.45,-15)
for t in (2.2,7.5,8.9,12.12,19.47,25.28,28.38,32.02): poe('Whoosh_Swipe9',t-.12,-17)
for t in (3.25,4.28,5.52,10.6,11.0,11.4): poe('HUD_Pop-Up2',t,-20)
# trilha dele (Suno, The Noise Drops Away): trecho corrido com o piano entrando em PERTO (14,39 s) e, a partir de 29 s, o final da faixa com a nota em LADO (32,02 s)
from scipy.ndimage import uniform_filter1d
v=le(sys.argv[2])[:len(mix)]; mix*=.6; voz=np.zeros_like(mix); voz[:len(v)]=v
m=le(sys.argv[3],'highpass=f=90,equalizer=f=2000:t=o:w=1.6:g=-3,acompressor=threshold=-24dB:ratio=3:attack=25:release=350'); T=np.arange(len(mix))/R
pega=lambda d:m[int(round(d*R)):][:len(mix)]
a=pega(27.78); b=np.zeros_like(mix); q=pega(54.97); b[:len(q)]=q
x=np.clip((T-28.80)/.24,0,1)[:,None]; mus=a*np.cos(x*np.pi/2)+b*np.sin(x*np.pi/2)
e=lambda y:np.sqrt((y**2).mean()); fala=np.abs(voz).max(1)>.03; mus*=e(voz[fala])/e(mus[fala])*10**(-15.5/20)      # 15,5 dB abaixo da fala
pres=uniform_filter1d((uniform_filter1d(np.abs(voz).mean(1),int(.12*R))>.012).astype(np.float32),int(.35*R))
mus*=(10**((2.5-2.5*pres)/20))[:,None]*np.interp(T,[0,.15,32.95,33.58],[0,1,1,0])[:,None]            # respira um pouco nas pausas
mix+=voz+mus.astype(np.float32)
f=int(.25*R); mix[-f:]*=np.linspace(1,0,f)[:,None]
wavfile.write(sys.argv[1],R,mix)
