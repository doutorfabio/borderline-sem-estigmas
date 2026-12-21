import json, wave, numpy as np, subprocess, re
from scipy.io import wavfile
S='/tmp/claude-0/s/795019369007/scratchpad/work'; SR=44100
def rd(p):
    sr,a=wavfile.read(p)
    a=a.astype(np.float32)/32768 if a.dtype==np.int16 else a.astype(np.float32)
    return a.reshape(len(a),-1).mean(1)
def wr(p,a,ch=1):
    d=a.astype(np.float32)
    if ch==2: d=np.repeat(d[:,None],2,1)
    wavfile.write(p,SR,d)
def lufs(p):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]); P=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1]); return I,P
db=lambda x:20*np.log10(max(x,1e-9))
# ---- voz: corta 8 quadros da pausa antes do CTA ----
v=rd(S+'/a44.wav'); c0=int(round(1244/30*SR)); c1=int(round(1252/30*SR)); xf=int(0.012*SR)
print('nivel na emenda (dB rms):', db(np.sqrt(np.mean(v[c0-xf:c0+xf]**2))), db(np.sqrt(np.mean(v[c1-xf:c1+xf]**2))))
ramp=np.linspace(0,1,xf,dtype=np.float32)
join=v[c0-xf:c0]*(1-ramp)+v[c1-xf:c1]*ramp
v2=np.concatenate([v[:c0-xf],join,v[c1:]])
NF=1313; N=int(round(NF/30*SR)); v2=np.pad(v2,(0,max(0,N-len(v2))))[:N]
wr(S+'/voice_cut.wav',v2)
subprocess.run(['ffmpeg','-v','error','-y','-i',S+'/voice_cut.wav','-af','highpass=f=70,acompressor=threshold=-24dB:ratio=3:attack=3:release=120:makeup=1,equalizer=f=3200:t=q:w=1.2:g=1.5','-c:a','pcm_f32le',S+'/voice_p.wav'],check=True)
I,P=lufs(S+'/voice_p.wav'); print('voz processada',I,P)
vp=rd(S+'/voice_p.wav')[:N]; vp=np.pad(vp,(0,N-len(vp))); wr(S+'/voice_st.wav',vp,2); I,P=lufs(S+'/voice_st.wav'); print('voz estereo',I,P); vp*=10**((-14.3-I)/20)
vrms=db(np.sqrt(np.mean(vp[np.abs(vp)>0.01]**2))); print('media da voz (dB rms nos trechos falados):',round(vrms,1))
# ---- tempos ----
d=json.load(open(S+'/words.json')); words=[x for s in d for x in s['words']]
CUTN=8/30
def T(i,k='s'):
    t=words[i][k]; return t-CUTN if t>=1252/30-1e-6 else t
fx=np.zeros(N,np.float32); log=[]
SF={n:rd(f'{S}/sfx/{n}.wav') for n in ['swipe','fino','click4','click7','hud','riser','rrev','rim','carimbo','crt','ding']}
def place(name,t,peak,anchor='onset',off=0.0,dur=None,fi=0.004,fo=0.06,speed=1.0,label=''):
    a=SF[name][int(off*SR):int((off+dur)*SR) if dur else None].copy()
    if speed!=1.0:
        n=int(len(a)/speed); a=np.interp(np.arange(n)*speed,np.arange(len(a)),a).astype(np.float32)
    nfi=max(1,int(fi*SR)); nfo=max(1,int(fo*SR)); a[:nfi]*=np.linspace(0,1,nfi); a[-nfo:]*=np.linspace(1,0,nfo)
    pk=np.abs(a).max(); a*=10**(peak/20)/pk
    if anchor=='peak': st=t-np.abs(a).argmax()/SR
    elif anchor=='onset': st=t-np.argmax(np.abs(a)>0.12*np.abs(a).max())/SR
    else: st=t
    s=int(round(st*SR));
    if s<0: a=a[-s:]; s=0
    e=min(N,s+len(a)); fx[s:e]+=a[:e-s]; log.append((round(st,3),round(t,3),name,peak,label))
place('swipe',0.10,-21,'peak',label='abertura')
place('hud',T(17),-23,label='FALAR POR ELE')
for n,(i,sp) in enumerate([(20,1.0),(34,0.97),(45,1.03),(108,0.95)]): place('rim',T(i),-19,off=0,dur=0.35,speed=sp,fo=0.12,label=f'contador {n+1}')
place('rim',T(123)-0.12,-19,off=0,dur=0.35,speed=1.05,fo=0.12,label='contador 5')
place('click4',T(32),-21,label='NAO SEI')
place('swipe',310/30,-19,'peak',label='entra carro')
place('click7',T(43),-22,label='MINHA REACAO')
place('fino',364/30,-21,'peak',label='sai carro')
place('fino',409/30,-19,'peak',label='entra quarto')
place('carimbo',T(52),-17,off=0.20,dur=0.40,fo=0.15,label='VERGONHA')
place('carimbo',T(53),-19,off=1.40,dur=0.40,fo=0.15,label='ABSURDA')
place('swipe',517/30,-21,'peak',label='sai quarto')
place('hud',519/30+0.05,-23,label='credito')
place('click4',T(65),-21,label='NENHUMA DAS TRES')
place('swipe',593/30,-19,'peak',label='entra grafico')
place('riser',T(73,'e'),-21,'peak',off=1.9,dur=3.2,fi=0.25,fo=1.2,label='curva sobe')
place('crt',T(76),-20,off=0.0,dur=1.2,fo=0.6,label='olho fecha')
place('click7',T(84),-22,label='DE FORA')
place('rrev',T(90)+0.05,-20,'peak',off=0.3,dur=2.6,fi=0.2,fo=1.2,label='olho volta')
place('fino',801/30,-21,'peak',label='volta rosto')
place('click4',T(107),-21,label='ARREPENDIMENTO')
place('swipe',977/30,-19,'peak',label='entra corredor')
place('click7',T(113),-22,label='PARAM DE FALAR')
place('fino',1075/30,-21,'peak',label='sai corredor')
place('click4',T(128),-21,label='DOLOROSA')
place('ding',T(137),-23,off=0.15,dur=1.9,fi=0.01,fo=1.3,label='CONVIVER COMIGO')
place('swipe',T(139)+0.05,-20,'peak',label='MANDA')
place('click4',T(145),-21,label='CINCO COISAS')
for l in sorted(log): print(l)
print('pico dos efeitos sozinhos (dBFS):',round(db(np.abs(fx).max()),1))
mix=vp+fx
# ---------- trilha (Final_Chord, Suno): 5 compassos do trecho calmo repetidos, emenda no tempo ----------
import os
MUS=S+'/music.wav'
if os.path.exists(MUS):
    sr,m=wavfile.read(MUS); assert sr==SR; m=m.astype(np.float32)/32768
    D=0.05; X=16.20; L=14.11; XF=0.06           # começo, ponto da emenda, 5 compassos, crossfade
    a=m[int(D*SR):int((X+XF)*SR)].copy(); b=m[int((X-L)*SR):].copy()
    n=int(XF*SR); t=np.linspace(0,np.pi/2,n)[:,None]
    a[-n:]*=np.cos(t); b[:n]*=np.sin(t)
    mu=np.zeros((len(a)-n+len(b),2),np.float32); mu[:len(a)]+=a; mu[len(a)-n:]+=b
    mu=mu[:N]; mu=np.pad(mu,((0,max(0,N-len(mu))),(0,0)))
    fi=int(0.04*SR); mu[:fi]*=np.linspace(0,1,fi)[:,None]
    wavfile.write(S+'/mus_arr.wav',SR,mu)
    subprocess.run(['ffmpeg','-v','error','-y','-i',S+'/mus_arr.wav','-af','highpass=f=55','-c:a','pcm_f32le',S+'/mus_hp.wav'],check=True)
    Im,Pm=lufs(S+'/mus_hp.wav'); sr,mu=wavfile.read(S+'/mus_hp.wav'); mu=mu.astype(np.float32)[:N]
    MUS_LUFS=-28.5; mu*=10**((MUS_LUFS-Im)/20)
    seam=(X-D); print('trilha: emenda em',round(seam,2),'s; subida em',round(16.29+L-D,2),'s; acorde final em',round(27.59+L-D,2),'s; nivel',Im,'->',MUS_LUFS)
    # medida voz x trilha nos trechos falados
    w=int(.4*SR); act=[i for i in range(0,N-w,w) if np.sqrt((vp[i:i+w]**2).mean())>10**(-30/20)]
    rv=np.sqrt(np.mean([ (vp[i:i+w]**2).mean() for i in act])); rm=np.sqrt(np.mean([ (mu[i:i+w]**2).mean() for i in act]))
    print('voz x trilha nos trechos falados (dB):',round(db(rv)-db(rm),1))
    mixS=np.repeat(mix[:,None],2,1)+mu
else:
    mixS=np.repeat(mix[:,None],2,1)
nf=int(0.12*SR); mixS[-nf:]*=np.linspace(1,0,nf)[:,None]
wavfile.write(S+'/mix_pre.wav',SR,mixS.astype(np.float32)); I,P=lufs(S+'/mix_pre.wav'); print('mix antes',I,P)
g=-14.0-I
subprocess.run(['ffmpeg','-v','error','-y','-i',S+'/mix_pre.wav','-af',f'volume={g:.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=disabled','-c:a','pcm_s24le',S+'/mix.wav'],check=True)
print('mix final',lufs(S+'/mix.wav'))
wr(S+'/fx_only.wav',fx,1)
