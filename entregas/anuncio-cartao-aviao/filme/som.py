# Som do filme: efeitos da biblioteca memoria/sfx + base provisória (caixinha de música e pizzicato por código)
import numpy as np, subprocess, sys, os
SR=48000; DUR=28.0; N=int(SR*DUR)
SFX=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../memoria/sfx/'); OUT=sys.argv[1]
cache={}
def le(f,hp):
    if (f,hp) not in cache:
        b=subprocess.run(['ffmpeg','-v','error','-i',SFX+f,'-af',f'highpass=f={hp},highpass=f={hp}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
        cache[(f,hp)]=np.frombuffer(b,np.float32).copy()
    return cache[(f,hp)]
fx=np.zeros((N,2))
def ev(f,t,db,a=0,d=None,pan=0,hp=150,vel=1.0):
    """põe o PICO do trecho no tempo t, com pico em db"""
    x=le(f,hp)[int(a*SR):int((a+d)*SR) if d else None].copy()
    if vel!=1: x=np.interp(np.arange(0,len(x)-1,vel),np.arange(len(x)),x)
    k=min(240,len(x)//4); x[:k]*=np.linspace(0,1,k); k=min(1800,len(x)//3); x[-k:]*=np.linspace(1,0,k)
    p=int(np.argmax(np.abs(x))); x*=10**(db/20)/np.abs(x).max(); i=int(t*SR)-p
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]; an=(pan+1)*np.pi/4; fx[i:i+len(x),0]+=x*np.cos(an)*1.2; fx[i:i+len(x),1]+=x*np.sin(an)*1.2
PAP='gerados/Papel_batendo_na_mesa.wav'; PAPG='gerados/Papel_na_mesa_grave.mp3'; SW='editorpro/Whoosh_Swipe9.mp3'; WF='editorpro/Whoosh_Fino6.mp3'
CAR='gerados/Carimbo_tipografico_papel.mp3'; COPO='gerados/Batida_na_mesa_e_copos.mp3'; POP='editorpro/HUD_Pop-Up2.mp3'; FIO='gerados/Fio_de_aco_esticando.m4a'; DING='gerados/Ding_suave_1500Hz.mp3'; RAS='gerados/Papel_rasgando_curto.wav'
def cai(t,pan=0,db=-19): ev(SW,t+.05,db-8,pan=pan,hp=400); ev(PAP,t+.2,db,pan=pan,vel=1.15)
# cabine
ev(WF,.5,-27,pan=-.4,hp=400)
cai(.8);cai(1.35,db=-17)
ev(COPO,2.1,-25,5.46,.9)
# páginas
for v in (4,12,19):
    ev(WF,v+.35,-15,hp=250); ev(PAP,v+.12,-20,vel=.85); ev(PAP,v+.84,-13,vel=.8); ev(PAPG,v+.84,-17,hp=170)
# cozinha monta
for t,p in ((4.78,0),(4.86,-.4),(4.92,.4),(4.98,.1),(5.0,-.2)): ev(PAP,t,-20,pan=p,vel=1.2+abs(p)*.4)
cai(4.95);cai(5.2,db=-15);cai(6.1,db=-17)
for t,p in ((5.35,-.4),(6.3,.4),(7.0,-.3)): ev(COPO,t,-19,5.46,.96,pan=p,hp=600,vel=1+.06*p)
ev(RAS,5.47,-21,pan=.5,hp=500)
cai(8.05)
# verbos: placa que gira e batida seca diferente em cada um
for i,(t,b) in enumerate(((8.1,.2),(9.1,1.4),(10.1,2.6),(11.1,4.75))): ev(SW,t-.02,-24,hp=400); ev(CAR,t+.03,-13 if i==2 else -16,b,.22); ev(POP,t+.12,-27,pan=.1,hp=300)
ev(COPO,10.25,-15,5.46,.96,hp=600); ev(RAS,10.06,-19,pan=.5,hp=500); ev(COPO,10.7,-22,5.6,.8,pan=.4,hp=600)
# protocolo
cai(12.95,db=-15);cai(13.3)
for i in range(7):
    t=13.5+i*.625; ev(SW,t+.1,-23,pan=(-.4,0,.4)[i%3],hp=400); ev(PAP,t+.2,-15,vel=1+i*.045,pan=(-.3,0,.3)[i%3]); ev(CAR,t+.81,-22,(.2,1.4,2.6,4.75,6.95)[i%5],.2)
ev(PAP,18.75,-18)
# mesa depois
for t,p in ((19.78,0),(19.86,-.4),(19.92,.4),(20.0,-.2)): ev(PAP,t,-21,pan=p,vel=1.2)
cai(19.95,db=-21);cai(20.7,db=-19);cai(21.2,db=-17)
ev(COPO,20.4,-26,5.46,.9,pan=.4,hp=700)
# fecha
ev(WF,24.25,-15,hp=250); ev(PAP,24.7,-9,vel=.7); ev(PAPG,24.7,-12,hp=150); fx_sem_ding=fx.copy(); ev(DING,25.2,-22,0,2.6,hp=300)
# ---------- base provisória ----------
mu=np.zeros((N,2)); rng=np.random.default_rng(3); BT=60/96
f0=lambda m:440*2**((m-69)/12)
def soma(x,t,pan):
    i=int(t*SR)
    if i>=N: return
    x=x[:N-i]; an=(pan+1)*np.pi/4; mu[i:i+len(x),0]+=x*np.cos(an); mu[i:i+len(x),1]+=x*np.sin(an)
def pizz(m,t,v=.5,pan=0):
    f=f0(m); L=int(SR/f); n=int(.7*SR); y=np.zeros(n); b=rng.uniform(-1,1,L); b=np.convolve(b,np.ones(6)/6,'same'); y[:L]=b
    for k in range(L,n,L):
        e=min(L,n-k); pv=y[k-L:k]; y[k:k+e]=(.965*(.5*pv+.5*np.roll(pv,1)))[:e]
    tt=np.arange(n)/SR; soma(y/np.abs(y).max()*np.exp(-tt*6)*v,t,pan)
def caixa(m,t,v=.3,pan=.2):
    f=f0(m); tt=np.arange(int(1.6*SR))/SR; soma(sum(a*np.sin(2*np.pi*f*r*tt)*np.exp(-tt*d) for r,a,d in ((1,1,3.2),(2.76,.32,7),(5.4,.12,14)))*v*np.minimum(1,tt*900),t,pan)
def compasso(t,ac,mel,v=1):
    for i,m in enumerate(ac): pizz(m,t+i*BT/2,(.42 if i%2==0 else .3)*v,-.25+.15*(i%3))
    for d,m in mel: caixa(m,t+d*BT,.2*v)
C=lambda b:[b,b+7,b+12,b+7]
# cabine: alegre; cozinha: menor e apertado; protocolo: sobe em degraus; fim: volta ao tema
compasso(0,C(48)+C(48)[:3],[(0,76),(1,79),(2,84),(3,83)]);compasso(2.5,C(53)[:3],[(0,81),(1,79)],.8)
for i,b in enumerate((45,45,41,44)): compasso(5.0+i*.75,[b,b+7,b+12],[(0,69+(i%2)*3)],.75)
for i,b in enumerate((45,46,47,48)): 
    for k in range(4): pizz(b+(12 if k%2 else 0),8+i+k*.25,.34+.05*i,(-.2,.2)[k%2])
    caixa((76,77,80,81)[i],8+i,.18)
esc=(72,74,76,77,79,81,84)
for i in range(7): t=13.5+i*.625; pizz((48,53,48,55,57,53,55)[i],t,.45); pizz((60,65,64,67,69,65,67)[i],t+.31,.3,.3); caixa(esc[i],t+.2,.24); caixa(esc[i]+4 if i%2 else esc[i]+3,t+.51,.1,-.3)
caixa(84,17.9,.2);caixa(88,18.2,.16);pizz(48,18.2,.5)
compasso(20.0,C(48),[(0,76),(1,79)],.75);compasso(21.25,C(53),[(0,81),(1,84)],.8);compasso(22.5,C(55)[:3],[(0,83),(1,79)],.8)
pizz(48,24.72,.6);pizz(60,24.72,.45);
for i,m in enumerate((72,76,79,84,88)): caixa(m,24.95+i*.13,.22,-.3+.15*i)
compasso(26,C(48)[:3],[(0,84)],.45)
# eco curto de sala
for d,g in ((.031,.22),(.047,.17),(.083,.11),(.127,.07)):
    k=int(d*SR); mu[k:]+=mu[:-k][:,::-1]*g
fim=np.ones(N); k=int(.6*SR); fim[-k:]=np.linspace(1,0,k)
mu*=10**(-7/20)/np.abs(mu).max()
def grava(x,nome,alvo=-14):
    raw=OUT+'/'+nome+'.f32'; (x*fim[:,None]).astype(np.float32).tofile(raw); src=['-f','f32le','-ar',str(SR),'-ac','2','-i',raw]
    def mede(g): 
        e=subprocess.run(['ffmpeg','-hide_banner',*src,'-af',f'volume={g}dB,alimiter=limit=0.66:attack=2:release=60:level=false,ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
        r=e[e.rindex('Summary'):]; return float(r.split('I:')[1].split()[0]),float(r.split('Peak:')[1].split()[0])
    g=0
    for _ in range(6): g+=alvo-mede(g)[0]
    print(nome,'ganho %.1f'%g,'LUFS/pico',mede(g))
    subprocess.run(['ffmpeg','-y','-v','error',*src,'-af',f'volume={g}dB,alimiter=limit=0.66:attack=2:release=60:level=false',OUT+'/'+nome+'.wav'],check=True); os.remove(raw)
# ---------- trilha dele (Suno, Curious Plucks) ----------
# 127 BPM tocada 6% mais devagar = 120 BPM: tempo de 0,5 s, igual ao ritmo dos verbos. Emendas só debaixo das viradas de página.
K=1.0602
T=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',os.path.dirname(os.path.abspath(__file__))+'/../trilha/Curious_Plucks.m4a','-ac','2','-ar','48000','-af',f'asetrate={round(48000/K)},aresample=48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
tr=np.zeros((N,2))
def trecho(m0,f0_,f1,fi,fo):
    """toca a trilha de modo que o instante m0 da faixa caia em f0_[0] do filme; trecho vai de f0_[1] a f1"""
    anc,ini=f0_; j=int(((m0*K)-(anc-ini))*SR); i=int(ini*SR); n=min(int((f1-ini)*SR),len(T)-j,N-i); x=T[j:j+n].copy()
    a,b=int(fi*SR),int(fo*SR); x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None]; x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]; tr[i:i+n]+=x
trecho(.075,(0,0),12.35,.002,.3)            # tema: cabine, cozinha, verbos
trecho(14.235,(13.0,12.45),19.25,.3,.3)     # volta com tudo quando o PROTOCOLO 7 DIAS desce
trecho(51.10,(24.7,19.62),28,.12,.12)       # calma na mesa depois; acorde final na batida da capa
# cauda de sala só no acorde final
ini=int(24.6*SR); imp=np.random.default_rng(5).normal(size=(int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.3)[:,None]
imp=np.apply_along_axis(lambda v:np.convolve(v,np.ones(9)/9,'same'),0,imp)
q=1<<19
for c in (0,1):
    w=np.fft.irfft(np.fft.rfft(tr[ini:,c],q)*np.fft.rfft(imp[:,c],q),q)[:N-ini]; seco=np.abs(tr[ini:,c]).max(); tr[ini:,c]+=w*(seco*.30/np.abs(w).max())
rms=lambda y:20*np.log10(np.sqrt((y**2).mean()))
tr*=10**((rms(fx)+3.5-rms(tr))/20)
grava(fx_sem_ding+tr,'mix-trilha')
grava(fx*1.0+mu*.42,'mix'); grava(fx,'so-sfx',-19)  # sem música: base para pôr a trilha dele por cima
print('fx RMS %.1f  base RMS %.1f'%tuple(20*np.log10(np.sqrt((y**2).mean())) for y in (fx,mu*.42)))
