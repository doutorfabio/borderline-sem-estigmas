# python3 f/som.py PASTA_SFX SAIDA.wav : voz original (voz48.wav) + efeitos baixos; a voz manda
import sys,subprocess,numpy as np
from scipy.io import wavfile
B=sys.argv[1]+'/'; R=48000; N=int(44.97*R)
def ff(f,filt): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',filt,'-ac','1','-ar',str(R),'-f','f32le','-'],stdout=-1,check=True).stdout,np.float32)
vz=ff('voz48.wav','highpass=f=75,acompressor=threshold=-30dB:ratio=2.5:attack=8:release=140:knee=6,loudnorm=I=-15:TP=-2:LRA=7')[:N]
mix=np.zeros(N,np.float32); mix[:len(vz)]=vz; fx=np.zeros(N,np.float32)
def poe(n,t,db):
    a=ff(B+n+'.mp3','highpass=f=180'); a=a/np.abs(a).max(); i=max(0,int(t*R)); a=a[:N-i]; fx[i:i+len(a)]+=a*10**(db/20)
for k,t in enumerate((4.47,8.30,9.80,12.80,16.36,20.03,25.83,28.96,36.0,39.33)): poe(('Whoosh_Fino6','Whoosh_Swipe9')[k%2],t-(.45 if k%2==0 else .15),-24)
for t in (6.80,11.62,18.95,22.08,27.82,33.64,37.8,43.98): poe('Futurista_Click4',t,-27)
wavfile.write('fx.wav',R,fx); wavfile.write('mix.wav',R,mix+fx)
subprocess.run(['ffmpeg','-v','error','-y','-i','mix.wav','-af','loudnorm=I=-14:TP=-1.3:LRA=9,afade=t=out:st=44.85:d=0.12','-ar','48000','-ac','2',sys.argv[2]],check=True)
