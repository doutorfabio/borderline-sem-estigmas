# python3 voz.py gravacao.mov clone.wav voz.wav : gravação dele até "senta ali perto" e o resto na voz clonada (uma tomada), pausas encurtadas sem cortar palavra
import sys,subprocess,numpy as np
from scipy.io import wavfile
R=48000; o=np.zeros(int(R*33.6),np.float32)
def le(f,af): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vn','-af',af,'-ac','1','-ar',str(R),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,np.float32)
def rms(x): e=(x[:len(x)//1440*1440].reshape(-1,1440)**2).mean(1); return np.sqrt(e[e>e.max()*.01].mean())
def poe(a,cortes,v=1):
    b=np.zeros_like(o)
    for i,f,p in cortes:      # (início na gravação, fim, lugar no vídeo)
        x=a[int(i/v*R):int(f/v*R)].copy(); n=int(.04*R); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); b[int(p*R):int(p*R)+len(x)]+=x
    return b
C=',acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160:makeup=2'
A=poe(le(sys.argv[1],'highpass=f=75,afftdn=nr=8:nf=-50'+C),((.15,3.05,0),(3.70,6.98,3.1),(8.65,11.98,6.55),(15.60,18.25,10.15),(19.14,21.05,13.05)))
V=1.06; K=poe(le(sys.argv[2],f'atempo={V},highpass=f=75,equalizer=f=700:t=o:w=1.4:g=-2.2,equalizer=f=3600:t=o:w=1.2:g=3.4,equalizer=f=7000:t=o:w=1:g=3.2'+C),
 ((.30,2.25,15.2),(2.45,3.35,17.1),(3.98,5.20,18.2),(5.60,6.60,19.42),(7.55,10.92,20.6),(11.12,13.80,24.0),(14.62,15.55,26.75),(15.82,17.62,27.7),(18.78,21.85,29.65)),V)
o=A+K*rms(A)/rms(K); wavfile.write(sys.argv[3]+'.tmp.wav',R,o)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',sys.argv[3]+'.tmp.wav','-af','loudnorm=I=-14:TP=-2:LRA=7','-ar',str(R),'-ac','2',sys.argv[3]],check=True)
