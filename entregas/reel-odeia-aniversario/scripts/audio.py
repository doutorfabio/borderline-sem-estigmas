import numpy as np,subprocess as sp,wave
from segs import SEG
SR=48000
def load(p,extra=""):
    r=sp.run(f"ffmpeg -v error {extra} -i {p} -f f32le -ac 2 -ar {SR} -",shell=True,capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).copy()
N=int(48.5*SR); db=lambda d:10**(d/20)
v=load('n.mp3',"")[:N]; v=np.vstack([v,np.zeros((N-len(v),2),np.float32)])
# ambiente do proprio video, no mesmo tempo da imagem
G={"s01":-6,"s02":-8,"s03a":-13,"s03b":-1,"s04":0,"s05":-11,"s06":-9,"s07":10,"s08":10,"s09":6,"s10":8,"s11a":6,"s11b":-2}
amb=np.zeros((N,2),np.float32)
for n,a,b,i,o in SEG:
    L=int((b-a)/24*SR); d=(b-a)/24 if o is None else o-i; k=d/((b-a)/24)
    fl=f"atempo={k:.5f}," if abs(k-1)>1e-3 else ""
    if n=="s03b": fl+="lowpass=f=420,lowpass=f=420,"   # maos nos ouvidos: som abafado
    fl+="highpass=f=90"
    x=load('v.mp4',f"-ss {i} -t {d}") if 0 else np.frombuffer(sp.run(f"ffmpeg -v error -ss {i} -t {d} -i v.mp4 -vn -af {fl} -f f32le -ac 2 -ar {SR} -",shell=True,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
    x=x[:L]; f=int(.03*SR); w=np.ones(len(x)); w[:f]=np.linspace(0,1,f); w[-f:]=np.linspace(1,0,f)
    x=x*db(G[n]); lim=db(-17); x=np.tanh(x/lim)*lim
    s=int(a/24*SR); amb[s:s+len(x)]+=(x*w[:,None])[:N-s]
# envelope da voz: abaixa o ambiente quando ha fala
e=np.abs(v).mean(1); h=int(.02*SR); e=np.convolve(e,np.ones(h)/h,'same'); g=1-.45*np.clip(e/.05,0,1); k=int(.15*SR); g=np.convolve(g,np.ones(k)/k,'same')
amb*=g[:,None]
LIB='/workspace/borderline-sem-estigmas/memoria/sfx/'
sfx=np.zeros((N,2),np.float32)
def put(f,t,pk,a=0,d=None,hp=150,anchor='peak'):
    x=np.frombuffer(sp.run(f"ffmpeg -v error -ss {a} {'-t %s'%d if d else ''} -i {LIB}{f} -af highpass=f={hp} -f f32le -ac 2 -ar {SR} -",shell=True,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
    q=int(np.abs(x).max(1).argmax()); x*=db(pk)/np.abs(x).max(); m=int(.02*SR); x[-m:]*=np.linspace(1,0,m)[:,None]
    s=int(t*SR)-q; c=max(0,-s); x=x[c:]; s=max(0,s); x=x[:N-s]; sfx[s:s+len(x)]+=x; print(f,round(t,2),'inicio',round(s/SR,2))
W='editorpro/Whoosh_Fino6.mp3';Z='editorpro/Whoosh_Swipe9.mp3';C='gerados/Carimbo_tipografico_papel.mp3'
put(Z,113/24,-15); put(W,302/24,-18); put(W,444/24,-18); put(Z,538/24,-16); put(W,618/24,-18); put(Z,764/24,-17); put(W,820/24,-19); put(W,963/24,-19)
# carimbo nas tarjas
from cap import OUT
T={o['L'][0][1][0][0]:o['t0'] for o in OUT}
for (w,a) in (("ANIVERSÁRIO",.1),("FRESCURA",1.3),("BORDERLINE.",2.5),("AUTISMO.",4.65),("DRAMÁTICA",6.85)): put(C,T[w]+.04,-15,a,.35)
fade=np.ones(N); m=int(.5*SR); fade[-m:]=np.linspace(1,0,m)
def sv(x,p):
    w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(3);w.setframerate(SR)
    y=(np.clip(x,-1,1)*8388607).astype('<i4'); w.writeframes(y.view(np.uint8).reshape(-1,4)[:,:3].tobytes());w.close()
mix=v+(amb+sfx)*fade[:,None]
r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for n,a,b,*_ in SEG:
    s=slice(int(a/24*SR),int(b/24*SR)); print(n,'voz',round(r(v[s]),1),'amb',round(r(amb[s]),1))
sv(mix,'mix0.wav')
