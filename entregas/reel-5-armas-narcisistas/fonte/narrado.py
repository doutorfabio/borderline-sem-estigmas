import subprocess,numpy as np,os,shutil
from scipy.signal import butter,sosfiltfilt
from scipy.io import wavfile
fps=24;END=37.5;sr=48000
# (quadro do video, tempo na narracao, modo ate a proxima ancora: 'p' toca normal e segura; 'e' estica)
A=[(1,0,'e'),(19,1.05,'p'),(45,2.2,'e'),(49,2.55,'p'),(90,3.93,'p'),(113,5.36,'p'),(117,7.15,'p'),(124,9.26,'p'),(214,11.5,'p'),(236,12.98,'p'),(251,16.93,'p'),(318,17.95,'p'),
(375,18.82,'p'),(393,20.36,'p'),(408,22.05,'p'),(440,23.2,'p'),(465,24.3,'p'),(482,25.72,'p'),(493,27.05,'p'),(515,28.62,'p'),(562,29.68,'p'),(572,30.1,'e'),(582,31.06,'p'),(587,31.3,'e'),(618,33.55,'p'),(667,34.68,'p'),(722,END,'p')]
N=int(END*fps);seq=[]
for (a,t,m),(b,u,_) in zip(A,A[1:]):
    i0,i1=round(t*fps),round(u*fps);n=i1-i0
    for k in range(n): seq.append(min(b-1,a+k) if m=='p' else a+int(k*(b-a)/n))
assert len(seq)==N
raw_seq=list(seq)
def T(src):  # tempo de saida de um instante do video
    q=int(src*fps)+1;i=next(i for i,s in enumerate(seq) if s>=q);return i/fps
shutil.rmtree('outn',ignore_errors=True);os.makedirs('outn')
for i,s in enumerate(seq):
    if s==116: s=9001
    os.symlink(os.path.abspath(f'out/{s:04d}.png'),f'outn/{i:04d}.png')
raw=np.frombuffer(subprocess.run("ffmpeg -v error -i dm/htdemucs/a/no_vocals.wav -ac 2 -ar 48000 -f f32le -".split(),capture_output=True).stdout,np.float32).reshape(-1,2).T
x=sosfiltfilt(butter(4,170,'high',fs=sr,output='sos'),raw)
EV=[(.66,1.05,-14,T(.75)-.05),(3.76,4.4,-12,3.95),(5.35,6.45,-12,T(5.35)),(10.4,11.35,-14,T(10.5)-.05),(17.15,18.1,-12,T(17.15)),(19.38,19.95,-12,24.3),(20.18,21.02,-11,T(20.18)),
    (21.02,21.75,-10,T(20.85)),(23.48,24.05,-12,29.68),(27.86,28.42,-12,34.68),(28.42,28.9,-15,T(28.42)),(19.38,19.95,-12,11.5),(23.48,24.05,-12,18.82)]
y=np.zeros((2,int(END*sr)))
for s,e,d,at in EV:
    q=x[:,int(s*sr):int(e*sr)].copy();n=q.shape[1];w=np.ones(n);i,o=int(.012*sr),int(.09*sr);w[:i]=np.linspace(0,1,i);w[-o:]=np.linspace(1,0,o)**1.5
    q*=w*10**(d/20)/np.abs(q).max();p=int(at*sr);y[:,p:p+n]+=q[:,:y.shape[1]-p];print(round(s,2),'->',round(at,2))
subprocess.run("ffmpeg -v error -y -i nar.wav -af loudnorm=I=-14.6:TP=-1.5:LRA=11 -ar 48000 narn.wav".split())
_,v=wavfile.read('narn.wav');v=v.astype(float)/32768;v=v if v.ndim==1 else v[:,0]
V=np.zeros(y.shape[1]);V[:min(len(v),len(V))]=v[:len(V)]
en=np.sqrt(np.convolve(V**2,np.ones(2400)/2400,'same'));on=np.clip((20*np.log10(en+1e-9)+42)/12,0,1)
k=np.hanning(int(.16*sr));k/=k.sum();on=np.convolve(on,k,'same');y*=10**(-9*on/20)
m=y+V[None];print('pico',20*np.log10(np.abs(m).max()))
wavfile.write('mixn.wav',sr,(np.clip(m,-1,1).T*32767).astype(np.int16))
