import subprocess, numpy as np
SR=48000
D='/tmp/claude-0/s/412388033064/scratchpad/v/'
L='/workspace/borderline-sem-estigmas/memoria/sfx/editorpro/'
U='/root/.claude/uploads/788242c4-52a3-50e7-96e7-031b0c07d058/'
CARD=U+'2e2aeb5c-untitled-project-audio-003.mp3'; COZ=U+'79e3921c-untitled-project-audio-004.mp3'; CAFE=U+'c9337e36-untitled-project-audio-005.mp3'
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def lufs(x):
    x.astype(np.float32).tofile(D+'tmp.f32')
    e=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2','-i',D+'tmp.f32','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(e.split('Summary')[1].split('I:')[1].split('LUFS')[0])
voz=dec(D+'voz.wav')
a0,a1=int(39.993*SR),int(39.993*SR)+int(round(7/30*SR)); xf=int(0.008*SR); r=np.linspace(0,1,xf)[:,None]
voz=np.concatenate([voz[:a0],voz[a0:a0+xf]*(1-r)+voz[a1:a1+xf]*r,voz[a1+xf:]]); n=len(voz)
mus=dec(D+'musica_sync3.wav'); mus=mus[:n] if len(mus)>=n else np.concatenate([mus,np.zeros((n-len(mus),2),np.float32)])
# ducking: envelope da voz
env=np.abs(voz).max(1); w=int(0.05*SR)
env=np.convolve(env,np.ones(w)/w,'same'); act=(env>10**(-38/20)).astype(np.float32)
a=int(0.08*SR); r=int(0.35*SR)
sm=np.zeros(n,np.float32); g=0.0
for i in range(0,n,240):
    tgt=act[i]; g=g+(tgt-g)*(240/a if tgt>g else 240/r); g=min(max(g,0),1); sm[i:i+240]=g
duck=10**(-6*sm/20)  # -5 dB quando fala
mus*=duck[:,None]
mus*=10**((-31.0-lufs(mus))/20)   # cama de música bem abaixo da voz (-15 LUFS)
fx=np.zeros_like(voz)
def put(f,t,pk,al='pico',seg=None,fade=None):
    t=t-7/30 if t>40 else t
    s=dec(f)
    if seg: s=s[int(seg[0]*SR):int(seg[1]*SR)]
    if fade:
        fi,fo=int(fade[0]*SR),int(fade[1]*SR); s[:fi]*=np.linspace(0,1,fi)[:,None]; s[-fo:]*=np.linspace(1,0,fo)[:,None]
    a=np.abs(s).max(1); s*=10**(pk/20)/a.max()
    off=int(t*SR)-(int(a.argmax()) if al=='pico' else int(np.argmax(a>a.max()*0.05)))
    if off<0: s=s[-off:]; off=0
    m=min(len(s),n-off); fx[off:off+m]+=s[:m]
put(L+'HUD_Pop-Up2.mp3',0.02,-22,'inicio')
put(L+'Whoosh_Fino6.mp3',4.15,-27); put(L+'Impacto_Hit6.mp3',4.42,-24,'inicio')
put(CARD,3.92,-19,'pico')
for t in [21.033,38.167]: put(CARD,t,-20,'pico')
put(L+'Whoosh_Swipe9.mp3',11.015,-22); put(L+'Whoosh_Fino6.mp3',28.575,-23); put(L+'Whoosh_Swipe9.mp3',50.318,-22)
put(L+'Whoosh_Reverso.mp3',16.221,-25); put(L+'Whoosh_Fino6.mp3',31.433,-26); put(L+'Whoosh_Fino6.mp3',53.567,-25)
for t in [20.0,35.933,41.233]: put(L+'Futurista_Click4.mp3',t,-24,'inicio')
put(L+'Futurista_Click7.mp3',32.379,-24,'inicio'); put(L+'HUD_Pop-Up2.mp3',32.852,-23,'inicio')
for t in [46.597,46.831]: put(L+'Futurista_Click7.mp3',t,-25,'inicio')
put(L+'Whoosh_Swipe9.mp3',47.12,-25); put(L+'HUD_Pop-Up2.mp3',47.09,-24,'inicio')
for i in range(4): put(L+'Futurista_Click4.mp3',47.27+i*0.047,-30,'inicio')
put(L+'Whoosh_Swipe9.mp3',48.80,-25)
put(L+'Futurista_Click7.mp3',58.762,-25,'inicio'); put(L+'Whoosh_Fino6.mp3',59.23,-26); put(L+'HUD_Pop-Up2.mp3',59.23,-24,'inicio')
for i in range(7): put(L+'Futurista_Click4.mp3',59.70+i*0.0567,-32,'inicio')
put(L+'Whoosh_Swipe9.mp3',61.50,-25)
put(COZ,28.575,-25,'inicio',seg=(0.5,3.5),fade=(0.25,0.5))
put(CAFE,50.318,-26,'inicio',seg=(0.0,3.4),fade=(0.25,0.5))
mix=voz+mus+fx
f=int(0.25*SR); mix[-f:]*=np.linspace(1,0,f)[:,None]
g=-14.0-lufs(mix); print('ganho final dB',round(g,2))
for nm,x in [('voz',voz),('musica',mus),('fx',fx)]: print(nm,'LUFS final',round(lufs(x*10**(g/20)),1))
(mix*10**(g/20)).astype(np.float32).tofile(D+'mix6.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',D+'mix6.f32','-af','alimiter=limit=0.78:attack=3:release=60:level=disabled','-ar',str(SR),D+'mix6.wav'],check=True)
print('voz',lufs(voz),'musica',lufs(mus),'fx pico',20*np.log10(np.abs(fx).max()))
