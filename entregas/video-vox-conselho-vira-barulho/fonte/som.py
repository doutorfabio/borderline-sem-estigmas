# python3 som.py SAIDA.wav [narracao.wav] : efeitos baixos no tempo das entradas; com narração, ela manda e os efeitos ficam por baixo
import sys,subprocess,numpy as np
from scipy.io import wavfile
B='memoria/sfx/editorpro/'; R=48000; mix=np.zeros((R*30,2),np.float32)
def le(f,filt='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-af',filt,'-ac','2','-ar',str(R),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2)
def poe(n,t,db):
    a=le(B+n+'.mp3','highpass=f=180'); a=a/np.abs(a).max(); i0=int(t*R); a=a[:len(mix)-i0]; mix[i0:i0+len(a)]+=a*10**(db/20)
for t in (3.3,8.1,10.8,14.3,18.6,23.0,26.3): poe('Whoosh_Fino6',t-.45,-15)
for t in (1.55,6.95,8.75,13.05,14.95,19.85,25.05,28.35): poe('Whoosh_Swipe9',t-.12,-17)
for t in (3.75,4.65,5.55,11.2,11.7,12.2): poe('HUD_Pop-Up2',t,-20)
if len(sys.argv)>2:
    v=le(sys.argv[2])[:len(mix)]; mix*=.5; mix[:len(v)]+=v
f=int(.25*R); mix[-f:]*=np.linspace(1,0,f)[:,None]
wavfile.write(sys.argv[1],R,mix)
