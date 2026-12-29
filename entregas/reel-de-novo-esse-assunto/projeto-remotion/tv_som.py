# chiado de TV por codigo (24,33 a 24,83 s), sem grave; trilha some no mesmo trecho
import numpy as np,soundfile as sf,scipy.signal as sg,subprocess
S="/tmp/claude-0/s/882448605502/scratchpad/";sr=48000;N=int(40.1333*sr);r=np.random.default_rng(4)
c=lambda x:np.vstack([x,np.zeros((max(0,N-len(x)),2))])[:N]
b=c(sf.read(S+"proj/out/som.wav")[0]);o=c(sf.read("trilha.wav")[0]);a=int(730/30*sr);n=int(.5*sr)
x=sg.sosfilt(sg.butter(3,(700,7500),"bp",fs=sr,output="sos"),r.normal(0,1,(n,2)),axis=0);x/=np.abs(x).max()
k=np.arange(n)/sr;env=np.interp(k,[0,.02,.12,.22,.34,.42,.5],[0,.5,.75,1,.6,.25,0])
g=np.repeat(r.uniform(.45,1,n//960+1),960)[:n];g=np.convolve(g,np.ones(140)/140,"same")
x*=(env*g)[:,None]
for t0 in(.0,.2,.44):    # estalo do canal trocando
  i=int(t0*sr);m=int(.012*sr);x[i:i+m]+=(sg.sosfilt(sg.butter(2,1500,"hp",fs=sr,output="sos"),r.normal(0,.5,m))*np.linspace(1,0,m)**2)[:,None]
x*=10**(-19/20)/np.sqrt((x[int(.12*sr):int(.3*sr)]**2).mean())*.75
q=np.ones(N);f=int(.02*sr);q[a:a+n]=0;q[a-f:a]=np.linspace(1,0,f);q[a+n:a+n+f]=np.linspace(0,1,f)
y=b+o*q[:,None];y[a:a+n]+=x
def lufs(p):
  z=subprocess.run(["ffmpeg","-hide_banner","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr.split("Summary")[1];return [float(z.split(w)[1].split()[0]) for w in("I:","Peak:")]
sf.write("m2.wav",y,sr,subtype="FLOAT");y*=10**((-14-lufs("m2.wav")[0])/20);sf.write("m2.wav",y,sr,subtype="FLOAT")
subprocess.run(["ffmpeg","-v","error","-y","-i","m2.wav","-af","aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000","-c:a","pcm_s16le","final_tv.wav"]);print(lufs("final_tv.wav"))
v=sf.read(S+"proj/public/voz2.wav")[0];v=v if v.ndim>1 else v[:,None];d=lambda z,a,b:20*np.log10(np.sqrt((z[int(a*sr):int(b*sr)]**2).mean())+1e-6)
print("chiado pausa",d(x,.12,.3),"chiado em Quem",d(x,.34,.5),"voz Quem",d(v,24.66,24.83))
