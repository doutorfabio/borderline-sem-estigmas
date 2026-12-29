import numpy as np,soundfile as sf,scipy.signal as sg,subprocess
S="/tmp/claude-0/s/882448605502/scratchpad/";sr=48000
m,_=sf.read("a.wav");B=np.load("a_b.npy");B[0:1]=B[1]-.515
def ataque(t):   # leva a batida estimada para o ataque real mais proximo
  i=int((t-.05)*sr);x=np.abs(m[i:i+int(.1*sr)]).mean(1);e=np.convolve(x,np.ones(96)/96,"same");d=np.diff(e[::48]);return t-.05+(d.argmax()*48)/sr-.004
at=lambda b:ataque(B[b])
N=int(40.1333*sr);o=np.zeros((N,2))
# [inicio no video, fim no video, inicio na faixa, ganho dB]
T0=6.17;P=[
 (0.0,5.15,at(1),1.5),            # riff ate FUNCIONA
 (6.17,14.93,at(17),0),           # banda entra em A pessoa para de falar
 (14.93,15.42,at(94),4),          # esvazia em So que agora; silencio em SOZINHA
 (15.98,18.02,at(96),4),          # volta quase vazia: e ainda com vergonha
 (18.02,32.97,at(40),0),          # banda: por que ela voltava no assunto
 (32.97,37.33,at(93),4),          # vazia na frase ensinada
 (37.33,40.1333,None,1.5)]        # ultimo compasso; acorde final em 39,37
fim=ataque(B[120]+.515);print("acorde final na faixa",round(fim,3))
for a,b,s,g in P:
  if s is None:s=fim-(39.375-a)
  n=int((b-a)*sr);f=int(.012*sr);i=int(s*sr);x=m[max(0,i):i+n+f].copy()
  if len(x)<n+f:x=np.vstack([x,np.zeros((n+f-len(x),2))])
  k=int(.004*sr);x[:k]*=np.linspace(0,1,k)[:,None]
  fo=int((.07 if b in(5.15,15.42) else .012)*sr);x[-fo:]*=np.linspace(1,0,fo)[:,None]
  j=int(a*sr);e=min(N,j+len(x));o[j:e]+=x[:e-j]*10**(g/20);print(f"{a:.2f}-{b:.2f} faixa {s:.2f}")
f=int(.12*sr);o[-f:]*=np.linspace(1,0,f)[:,None]**1.5
o=sg.sosfilt(sg.butter(2,55,"hp",fs=sr,output="sos"),o,axis=0)
# abre espaco para a voz entre 1 e 4 kHz
med=sg.sosfilt(sg.butter(2,(1000,4000),"bp",fs=sr,output="sos"),o,axis=0);v,_=sf.read(S+"proj/public/voz2.wav");v=np.vstack([v,np.zeros((max(0,N-len(v)),2))])[:N]
h=480;e=np.sqrt((v[:N//h*h].mean(1).reshape(-1,h)**2).mean(1));l=np.clip((20*np.log10(e+1e-6)+42)/14,0,1)
s=np.zeros_like(l);c=0
for i,x in enumerate(l):
  c+=(x-c)*(.35 if x>c else .045);s[i]=c
d=np.interp(np.arange(N)/h,np.arange(len(s))+.5,s)[:,None]
o=(o-med*.38*d)*10**(-5.5*d/20)
def lufs(x):
  sf.write("_t.wav",x,sr,subtype="FLOAT");r=subprocess.run(["ffmpeg","-hide_banner","-i","_t.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr.split("Summary")[1]
  g=lambda k:float(r.split(k)[1].split()[0]);return g("I:"),g("Peak:")
L=lufs(o)[0];o*=10**((-24.5-L)/20)
subprocess.run(["ffmpeg","-v","error","-y","-i",S+"proj/out/bruto3.mp4","-vn","-ar","48000","-ac","2","-c:a","pcm_f32le","b3.wav"]);b,_=sf.read("b3.wav");b=np.vstack([b,np.zeros((max(0,N-len(b)),2))])[:N]
sf.write("trilha.wav",o,sr,subtype="PCM_16")
x=b+o;print("mix",lufs(x));g=10**((-14-lufs(x)[0])/20)
sf.write("mix.wav",x*g,sr,subtype="FLOAT")
subprocess.run(["ffmpeg","-v","error","-y","-i","mix.wav","-af","aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000","-c:a","pcm_s16le","final.wav"])
y,_=sf.read("final.wav");print("final",lufs(y))
subprocess.run(["ffmpeg","-v","error","-y","-i",S+"v2.mp4","-i","final.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","256k","-movflags","+faststart",S+"v2t.mp4"])
r=lambda z,a,b:20*np.log10(np.sqrt((z[int(a*sr):int(b*sr)]**2).mean())+1e-6)
for a,q in ((0,1),(2,4.5),(5.2,5.8),(6.3,8),(10,12),(15.5,15.9),(16.2,17.8),(19,21),(26,28),(33.2,37),(37.4,39.3),(39.38,39.9)):print(f"{a}-{q}: voz {r(v,a,q):.0f} musica {r(o,a,q):.0f}")
