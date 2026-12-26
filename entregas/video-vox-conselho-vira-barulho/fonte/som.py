# python3 som.py SAIDA.wav [narracao.wav] : efeitos baixos no tempo das entradas; com narração, ela manda e os efeitos ficam por baixo
import sys,subprocess,numpy as np
from scipy.io import wavfile
B='memoria/sfx/editorpro/'; R=48000; mix=np.zeros((R*30,2),np.float32)
def le(f,filt='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-af',filt,'-ac','2','-ar',str(R),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2)
def poe(n,t,db):
    a=le(B+n+'.mp3','highpass=f=180'); a=a/np.abs(a).max(); i0=int(t*R); a=a[:len(mix)-i0]; mix[i0:i0+len(a)]+=a*10**(db/20)
for t in (3.2,8.7,10.9,14.2,19.0,23.3,26.6): poe('Whoosh_Fino6',t-.45,-15)
for t in (2.2,7.75,9.15,12.85,15.48,19.95,24.5,27.9): poe('Whoosh_Swipe9',t-.12,-17)
for t in (3.35,4.38,5.62,11.3,11.7,12.1): poe('HUD_Pop-Up2',t,-20)
# base provisória: acordes longos e macios (lá menor, fá, dó, sol), sem grave forte
from scipy.signal import butter,sosfilt
base=np.zeros_like(mix); t8=np.arange(int(8.5*R))/R
for k,ac in enumerate(((220,261.63,329.63),(174.61,261.63,349.23),(196,261.63,329.63),(196,246.94,293.66),(220,261.63,329.63))):
    env=np.clip(t8/2,0,1)*np.clip((8.5-t8)/2.2,0,1); i0=int(k*6.6*R)
    for ch in (0,1):
        o=sum(np.sin(2*np.pi*n*h*(1+d*(1-2*ch))*t8+p)*g for n in ac for h,g in ((1,1),(2,.22),(3,.07)) for d,p in ((.0012,0),(-.0017,2)))
        o=(o*env*(1+.12*np.sin(2*np.pi*.23*t8+ch)))[:max(0,len(base)-i0)]; base[i0:i0+len(o),ch]+=o
base=sosfilt(butter(2,1400,fs=R,output='sos'),base,axis=0); base/=np.abs(base).max()
T=np.arange(len(mix))/R; nivel=np.interp(T,[0,.6,15.7,17.2,28.6,30],[-60,-33,-33,-21,-21,-60])   # baixa sob a voz, sobe quando a voz acaba
if len(sys.argv)>2:
    v=le(sys.argv[2])[:len(mix)]; mix*=.6; mix[:len(v)]+=v
mix+=base*(10**(nivel/20))[:,None].astype(np.float32)
f=int(.25*R); mix[-f:]*=np.linspace(1,0,f)[:,None]
wavfile.write(sys.argv[1],R,mix)
