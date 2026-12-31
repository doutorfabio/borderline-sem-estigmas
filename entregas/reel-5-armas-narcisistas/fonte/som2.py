import subprocess,numpy as np
from scipy.signal import butter,sosfiltfilt
from scipy.io import wavfile
sr=48000
a=np.frombuffer(subprocess.run("ffmpeg -v error -i dm/htdemucs/a/no_vocals.wav -ac 2 -ar 48000 -f f32le -".split(),capture_output=True).stdout,np.float32).reshape(-1,2).T
x=sosfiltfilt(butter(4,170,'high',fs=sr,output='sos'),a)
# (inicio, fim, pico alvo dBFS, [destino])
EV=[(.66,1.05,-15),(3.0,3.4,-16),(3.76,4.4,-12),(5.35,6.45,-11),(10.4,11.35,-14),(17.15,18.1,-11),(19.38,19.95,-12),(20.18,21.02,-10),(21.02,21.75,-10),(23.48,24.05,-12),(27.86,28.42,-12),(28.42,28.9,-16)]
CP=[(19.38,19.95,-12,8.93),(23.48,24.05,-12,15.60)]
y=np.zeros((2,int(30.0416667*sr)))
def put(s,e,db,at):
    q=x[:,int(s*sr):int(e*sr)].copy();n=q.shape[1];i,o=int(.012*sr),int(.09*sr);w=np.ones(n);w[:i]=np.linspace(0,1,i);w[-o:]=np.linspace(1,0,o)**1.5
    q*=w*10**(db/20)/np.abs(q).max();p=int(at*sr);q=q[:,:y.shape[1]-p];y[:,p:p+q.shape[1]]+=q
for s,e,d in EV: put(s,e,d,s)
for s,e,d,t in CP: put(s,e,d,t)
wavfile.write('sfx.wav',sr,(y.T*32767).astype(np.int16))
