import subprocess, numpy as np, wave
R='/tmp/claude-0/s/786006584486/scratchpad/'; SR=48000
def load(path,ss=None,to=None):
    cmd=['ffmpeg','-v','error']+(['-ss',str(ss),'-to',str(to)] if ss is not None else [])+['-i',path,'-f','f32le','-ac','2','-ar',str(SR),'-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
AU=[('A',0,5.4583,0.0),('B',7.2917,8.9167,-4.5),('A',9.0,11.4167,-0.5),('B',13.4167,15.4583,-2.2),('A',15.4583,18.0417,0.0),('A',20.7083,23.75,1.0),('A',23.75,30.0,-0.5)]
full={'A':load(R+'work/A_higgs.mp4'),'B':load(R+'work/B_copy.mp4')}
parts=[]
for s,a,b,g in AU:
    x=full[s][int(round(a*SR)):int(round(b*SR))].copy()*10**(g/20)
    n=int(0.012*SR); r=np.linspace(0,1,n)[:,None]; x[:n]*=r; x[-n:]*=r[::-1]
    parts.append(x)
voice=np.concatenate(parts); voice=np.concatenate([voice,np.zeros((int(0.25*SR),2),np.float32)])
T=568/24; N=int(round(T*SR))
voice=voice[:N] if len(voice)>=N else np.concatenate([voice,np.zeros((N-len(voice),2),np.float32)])
def write(path,x):
    w=wave.open(path,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
write(R+'work/voice_raw.wav',voice)
# voz em -14 LUFS com limitador suave
import re
m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',R+'work/voice_raw.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',m)[-1]); g=-13.75-I
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'work/voice_raw.wav','-af',f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled','-ar',str(SR),R+'work/voice_n.wav'],check=True)
v=load(R+'work/voice_n.wav')[:N]
S='/workspace/borderline-sem-estigmas/memoria/sfx/editorpro/'
# (arquivo, instante do evento na linha do tempo, pico alvo dBFS)
FX=[('Futurista_Click4.mp3',31/24,-23),('Futurista_Click4.mp3',77/24,-23),('Whoosh_Swipe9.mp3',109/24,-21),
    ('Futurista_Click7.mp3',15.92,-23),('Whoosh_Fino6.mp3',412/24,-21),('Whoosh_Swipe9.mp3',490/24,-22),
    ('Futurista_Click4.mp3',526/24,-23),('Futurista_Click7.mp3',23.08,-23)]
fx=np.zeros_like(v)
for f,t,pk in FX:
    x=load(S+f); m=np.abs(x).max(); ip=np.abs(x).max(axis=1).argmax()
    x=x*(10**(pk/20)/m); st=int(round(t*SR))-ip
    a=max(0,st); b=min(N,st+len(x)); fx[a:b]+=x[a-st:b-st]
write(R+'work/fx.wav',fx)
mix=v+fx; n=int(0.10*SR); mix[-n:]*=np.linspace(1,0,n)[:,None]
write(R+'work/mix.wav',mix)
m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',R+'work/mix.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
print('voz antes',I,'ganho',round(g,2)); print(re.findall(r'I:\s+-?[\d.]+ LUFS',m)[-1], re.findall(r'Peak:\s+-?[\d.]+ dBFS',m)[-1])
print('pico dos efeitos sozinhos dBFS', round(float(20*np.log10(np.abs(fx).max())),1))
