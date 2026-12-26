# corta a gravação: SEG = trechos (s) da gravação original que ficam; emenda com fade de 8 ms
import subprocess,numpy as np,json
from scipy.io import wavfile
SEG=[(0,4.45),(19.44,27.78),(29.09,32.69),(32.86,36.49),(36.80,39.86),(40.08,42.80),(42.98,46.15),(46.31,50.15),(50.52,51.05),(52.40,55.04),(55.18,58.51),(79.93,82.70),(83.23,86.10)]
if __name__=='__main__':
    R=48000
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','src.mp4','-ac','1','-ar',str(R),'-f','f32le','-'],stdout=-1,check=True).stdout,np.float32)
    o=[];t=0
    for x,y in SEG:
        x,y=round(x*30)/30,round(y*30)/30   # no quadro
        s=a[round(x*R):round(y*R)].copy();n=int(.008*R);s[:n]*=np.linspace(0,1,n);s[-n:]*=np.linspace(1,0,n)
        o.append(s);print(f'{t:6.2f}-{t+y-x:6.2f}  <- {x:.2f}-{y:.2f}');t+=y-x
    wavfile.write('voz48.wav',R,np.concatenate(o))
    print(t)
