# confere no ARQUIVO FINAL: quadro em que cada palavra gigante surge x ataque da voz; e atraso do audio
import subprocess,numpy as np,soundfile as sf
from rend import GG
from cues import LN,OFF
subprocess.run('ffmpeg -v error -y -i w/mun-ra-vox.mp4 -ac 1 -ar 16000 w/fin16.wav',shell=True)
a,_=sf.read('w/fin16.wav');b,_=sf.read('w/full16.wav');n=min(len(a),len(b));X=np.fft.rfft(a[:n],2*n);Y=np.fft.rfft(b[:n],2*n)
c=np.fft.irfft(X*np.conj(Y));k=c.argmax();print('atraso do audio (ms)',(k if k<n else k-2*n)/16)
r=subprocess.run('ffmpeg -v error -i w/mun-ra-vox.mp4 -vf scale=54:96 -f rawvideo -pix_fmt rgb24 -',shell=True,capture_output=True).stdout
F=np.frombuffer(r,np.uint8).reshape(-1,96,54,3).astype(int)
for g in GG[1:]:
    y0,y1=int((g['base']-g['cap'])/20),int(g['base']/20);z=F[:,y0:y1]
    d=np.abs(np.diff(z,axis=0)).mean((1,2,3));f=round(g['a']*30);w=d[f-6:f+7];j=f-6+w.argmax()+1
    print(g['tx'],'voz %.3f tela %.3f dif %+.3f'%(g['a']-OFF,j/30,j/30-(g['a']-OFF)))
