# python3 voz.py gravacao.mov voz.wav : encurta as pausas da gravação dele, sem cortar palavra, e nivela. (início na gravação, fim, lugar no vídeo)
import sys,subprocess,numpy as np
from scipy.io import wavfile
R=48000; a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[1],'-vn','-af','highpass=f=75,afftdn=nr=8:nf=-50,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160:makeup=2','-ac','1','-ar',str(R),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,np.float32)
o=np.zeros(R*30,np.float32)
for i,f,p in ((.15,3.05,0),(3.70,6.98,3.2),(8.65,11.98,6.8),(15.60,18.25,10.85),(19.14,21.05,14.14)):
    x=a[int(i*R):int(f*R)].copy(); n=int(.05*R); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); o[int(p*R):int(p*R)+len(x)]+=x
wavfile.write(sys.argv[2]+'.tmp.wav',R,o)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',sys.argv[2]+'.tmp.wav','-af','loudnorm=I=-14:TP=-2:LRA=7','-ar',str(R),'-ac','2',sys.argv[2]],check=True)
