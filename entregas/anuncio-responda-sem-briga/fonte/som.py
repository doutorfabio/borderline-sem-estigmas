import subprocess,numpy as np,wave
SR=48000;N=862;L=N*SR//30;R='/workspace/borderline-sem-estigmas/';A=R+'memoria/sfx/';B=R+'.claude/skills/media-use/audio/assets/sfx/'
fx=np.zeros((L,2));mu=np.zeros((L,2));_={}
def ar(f,hp=120):
    if f not in _:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-nostdin','-i',f,'-af',f'highpass=f={hp},highpass=f={hp}','-ac','2','-ar',str(SR),'-f','f32le','-'],stdout=-1,check=True).stdout,np.float32).reshape(-1,2).astype(float)
        a=np.abs(x).max(1);x=x[max(int((a>a.max()*.05).argmax())-48,0):];_[f]=x/np.abs(x).max()
    return _[f]
def poe(q,f,db,d=None,fim=False):
    x=ar(f).copy()
    if d:x=x[:int(d*SR)]
    n=min(len(x),int(.03*SR));x[-n:]*=np.linspace(1,0,n)[:,None]
    o=int(q/30*SR)-(len(x) if fim else 0);o=max(o,0);e=min(L,o+len(x));fx[o:e]+=x[:e-o]*10**(db/20)
T=[(94,126,43,131,139,161,177,221,236),(241,263,33,267,273,285,295,339,354),(358,400,90,405,413,428,443,472,487),(510,560,44,568,578,630,None,None,None)]
rng=np.random.default_rng(3)
for a,b,n,s,d,p,x,f,w in T:
    passo=(b-a)/min(n,(b-a)/1.8)
    for q in np.arange(a,b,passo):poe(q+rng.uniform(-.3,.3),B+'key-press.mp3',-19+rng.uniform(-3,1))
    poe(s,B+'whoosh-short.mp3',-15,.35);poe(p,B+'pop.mp3',-10)
    if x:
        poe(x,A+'gerados/Carimbo_tipografico_papel.mp3',-8,.3);poe(x,B+'error.mp3',-17,.5)
        poe(w,A+'editorpro/Whoosh_Reverso.mp3',-13,.5) if 0 else poe(f,A+'editorpro/Whoosh_Swipe9.mp3',-10,.5)
poe(0,B+'pop.mp3',-12);poe(88,A+'editorpro/Futurista_Click4.mp3',-15)
for q in (236,354,487):poe(q,A+'editorpro/Futurista_Click4.mp3',-15)
poe(649,A+'gerados/Ding_suave_1500Hz.mp3',-15,1.6);poe(706,A+'editorpro/Whoosh_Swipe9.mp3',-11)
for i in range(7):poe(718+i*6,A+'editorpro/Futurista_Click4.mp3',-19)
poe(769,A+'editorpro/HUD_Pop-Up2.mp3',-11)
# trilha Final Hit (Suno), 122 BPM: compassos inteiros repetidos, sem esticar
w=wave.open('tr.wav');src=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
BT=.4918;B=4*BT;b=lambda n:.49-BT+n*B        # b(n) = início do compasso n na faixa
seq=[(-1,5),(3,5),(4,5),(5,6),(5,6),(5,6),(6,8),(7,8),(8,99)]
t0=0;f=int(.006*SR)
for a,z in seq:
    A0=max(b(a),0);Z=min(b(z),len(src)/SR);i0=int(A0*SR);n=int((Z-A0)*SR);q=max(i0-f,0);x=src[q:i0+n+f].copy();h=min(2*f,len(x)//4)
    u=np.linspace(0,np.pi/2,h)[:,None]
    if i0-f>=0:x[:h]*=np.sin(u)**2
    if z!=99:x[-h:]*=np.cos(u)**2
    o=int(t0*SR)-(i0-q);e=min(L,o+len(x));mu[o:e]+=x[:e-o];print('compasso',a,'em',round(t0,2),'s, quadro',round(t0*30,1));t0+=Z-A0
def sv(n,x):
    w=wave.open(n,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
sv('fx.wav',fx);o=mu*.8+fx*.55;k=int(.1*SR);o[-k:]*=np.linspace(1,0,k)[:,None];o/=max(1,np.abs(o).max()/.95);sv('som.wav',o);print(np.abs(mu).max(),np.abs(fx).max())
