import subprocess, numpy as np, wave
R='/tmp/claude-0/s/786006584486/scratchpad/'; SR=48000
def load(path,ss=None,to=None):
    cmd=['ffmpeg','-v','error']+(['-ss',str(ss),'-to',str(to)] if ss is not None else [])+['-i',path,'-f','f32le','-ac','2','-ar',str(SR),'-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
import sys
GB=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
AU=[('A',0,5.4583,0.0),('B',7.2917,9.5417,-4.5),('A',9.0,11.75,-0.5),('B',13.2083,15.6667,-2.2),('D',4/24,10.0,0.5),('A',15.0417,18.2083,0.0),('C',9.5,15.0,0.0),('A',20.7083,23.75,1.0),('A',23.75,27.0,-0.7),('E1',4.25,8.0,1.0),('E2',7.4583,8.9167,-6.0)]
full={'A':load(R+'work/A_higgs.mp4'),'B':load(R+'work/B_copy.mp4'),'C':load(R+'work/C_cena.mp4'),'D':load(R+'work/D_senhora.mp4'),'E1':load(R+'work/E1.mp4'),'E2':load(R+'work/E2.mp4')}
# culpa cai 4 dB no fim da frase: sobe 3 dB a partir do silencio antes do c (7,32 a 7,37 s)
_n=len(full['E1']); full['E1']=full['E1']*(10**(np.interp(np.arange(_n)/SR,[7.32,7.37,7.95,8.0],[0,3.0,3.0,0])/20))[:,None].astype(np.float32)
parts=[]
for s,a,b,g in AU:
    x=full[s][int(round(a*SR)):int(round(b*SR))].copy()*10**(g/20)
    n=int(0.012*SR); r=np.linspace(0,1,n)[:,None]; x[:n]*=r; x[-n:]*=r[::-1]
    parts.append(x)

def act(x):
    m=x.mean(1); h=int(0.05*SR); r=np.array([np.sqrt((m[i:i+h]**2).mean()) for i in range(0,len(m)-h,h)]); r=r[r>10**(-35/20)]
    return 20*np.log10(np.sqrt((r**2).mean()))
print('fala ativa por trecho dB:',[round(float(act(p)),1) for p in parts])
voice=np.concatenate(parts); voice=np.concatenate([voice,np.zeros((int(0.375*SR),2),np.float32)])
T=1030/24; N=int(round(T*SR))
voice=voice[:N] if len(voice)>=N else np.concatenate([voice,np.zeros((N-len(voice),2),np.float32)])
def write(path,x):
    w=wave.open(path,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
write(R+'work/voice_raw8.wav',voice)
# voz em -14 LUFS com limitador suave
import re
m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',R+'work/voice_raw8.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',m)[-1]); g=-13.75-I
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'work/voice_raw8.wav','-af',f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled','-ar',str(SR),R+'work/voice_n8.wav'],check=True)
v=load(R+'work/voice_n8.wav')[:N]
S='/workspace/borderline-sem-estigmas/memoria/sfx/editorpro/'
# (arquivo, instante do evento na linha do tempo, pico alvo dBFS)
FX=[('Futurista_Click4.mp3',31/24,-23),('Futurista_Click4.mp3',77/24,-23),('Whoosh_Swipe9.mp3',109/24,-21),
    ('Whoosh_Fino6.mp3',827/24,-21)]
fx=np.zeros_like(v)
for f,t,pk in FX:
    x=load(S+f); m=np.abs(x).max(); ip=np.abs(x).max(axis=1).argmax()
    x=x*(10**(pk/20)/m); st=int(round(t*SR))-ip
    a=max(0,st); b=min(N,st+len(x)); fx[a:b]+=x[a-st:b-st]
write(R+'work/fx8.wav',fx)
mix=v+fx; n=int(0.10*SR); mix[-n:]*=np.linspace(1,0,n)[:,None]
write(R+'work/mix8.wav',mix)
m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',R+'work/mix8.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
print('voz antes',I,'ganho',round(g,2)); print(re.findall(r'I:\s+-?[\d.]+ LUFS',m)[-1], re.findall(r'Peak:\s+-?[\d.]+ dBFS',m)[-1])
print('pico dos efeitos sozinhos dBFS', round(float(20*np.log10(np.abs(fx).max())),1))
