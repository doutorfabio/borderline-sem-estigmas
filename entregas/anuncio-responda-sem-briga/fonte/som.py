import subprocess,numpy as np,wave
SR=48000;N=915;L=N*SR//30;R='/workspace/borderline-sem-estigmas/';A=R+'memoria/sfx/';B=R+'.claude/skills/media-use/audio/assets/sfx/'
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
T=[(96,130,43,136,144,168,182,225,240),(246,270,33,276,282,298,310,345,360),(364,408,90,414,422,438,450,483,498),(528,580,44,591,606,672,None,None,None)]
rng=np.random.default_rng(3)
for a,b,n,s,d,p,x,f,w in T:
    passo=(b-a)/min(n,(b-a)/1.8)
    for q in np.arange(a,b,passo):poe(q+rng.uniform(-.3,.3),B+'key-press.mp3',-19+rng.uniform(-3,1))
    poe(s,B+'whoosh-short.mp3',-15,.35);poe(p,B+'pop.mp3',-10)
    if x:
        poe(x,A+'gerados/Carimbo_tipografico_papel.mp3',-8,.3);poe(x,B+'error.mp3',-17,.5)
        poe(w,A+'editorpro/Whoosh_Reverso.mp3',-13,.5) if 0 else poe(f,A+'editorpro/Whoosh_Swipe9.mp3',-10,.5)
poe(0,B+'pop.mp3',-12);poe(90,A+'editorpro/Futurista_Click4.mp3',-15)
for q in (240,360,498):poe(q,A+'editorpro/Futurista_Click4.mp3',-15)
poe(690,A+'gerados/Ding_suave_1500Hz.mp3',-15,1.6);poe(760,A+'editorpro/Whoosh_Swipe9.mp3',-11)
for i in range(7):poe(774+i*7.5,A+'editorpro/Futurista_Click4.mp3',-19)
poe(841,A+'editorpro/HUD_Pop-Up2.mp3',-11)
# base provisória, 120 BPM: baixo abafado e tique; para na tentativa 4, volta clara no fecho
def nota(q,hz,d,g,dec,bri=.3,pan=0):
    t=np.arange(int(d*SR))/SR;w=sum(np.sin(2*np.pi*hz*k*t)*bri**(k-1)/k for k in range(1,6))*np.exp(-t/dec)*np.minimum(t/.004,1)*np.minimum((d-t)/.02,1)*g
    o=int(q/30*SR);e=min(L,o+len(w))
    if e>o:mu[o:e]+=w[:e-o,None]*np.array([1-pan,1+pan])
def tique(q,g):
    t=np.arange(int(.05*SR))/SR;w=np.diff(rng.normal(size=len(t)+1))*np.exp(-t/.010)*g;o=int(q/30*SR);e=min(L,o+len(w))
    if e>o:mu[o:e]+=w[:e-o,None]
def corpo(q,g):
    t=np.arange(int(.16*SR))/SR;w=np.sin(2*np.pi*(95*t+3.2*(1-np.exp(-t/.02))))*np.exp(-t/.05)*g;o=int(q/30*SR);e=min(L,o+len(w))
    if e>o:mu[o:e]+=w[:e-o,None]
m=lambda n:440*2**((n-69)/12)
for i,q in enumerate(np.arange(0,483,7.5)):
    c=[45,45,41,43][int(q//60)%4]
    if i%8 in(0,3,6):nota(q,m(c),.4,.20,.16)
    nota(q,m(c+24+[0,3 if c==45 else 4,7,12,7,3 if c==45 else 4,7,0][i%8]),.25,.055,.07,.45,.25*(-1)**i)
    tique(q,.028 if i%2 else .05)
    if q>=90 and i%4==0:corpo(q,.17)
for n in (57,64,69):nota(591,m(n),3.2,.03,1.2,.2)
for n in (48,55,60,64,67):nota(690,m(n),2.6,.055,1.1,.3)
for i,q in enumerate(np.arange(765,885,7.5)):
    c=[48,43,45,41][int((q-765)//30)%4]
    if i%4==0:nota(q,m(c),.5,.22,.22);[nota(q,m(c+24+k),.9,.05,.4,.35) for k in ((0,3,7) if c==45 else (0,4,7))]
    tique(q,.03 if i%2 else .055)
    if i%2==0:corpo(q,.17)
    nota(q,m(c+36+[0,7,4 if c!=45 else 3,7][i%4]),.3,.04,.1,.4,.25*(-1)**i)
for n in (36,48,55,60,64,67,72):nota(885,m(n),1,.07,.45,.3)
def sv(n,x):
    w=wave.open(n,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
sv('fx.wav',fx);o=mu*.9+fx*.9;k=int(.1*SR);o[-k:]*=np.linspace(1,0,k)[:,None];o/=max(1,np.abs(o).max()/.95);sv('som.wav',o);print(np.abs(mu).max(),np.abs(fx).max())
