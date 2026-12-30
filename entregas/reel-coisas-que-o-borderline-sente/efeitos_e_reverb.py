# Efeitos pontuais + reverb leve em tudo. uso: efeitos_e_reverb.py PASTA_SFX VOZ TRILHA SAIDA   (efeitos: memoria/sfx, em wav mono 48k)
import sys, re, subprocess as sp, numpy as np, soundfile as sf, scipy.signal as ss
SR=48000; B=sys.argv[1]; v,_=sf.read(sys.argv[2]); m,_=sf.read(sys.argv[3]); v=v if v.ndim==1 else v.mean(1); D=len(m); v=np.pad(v,(0,max(0,D-len(v))))[:D]
# arquivo, corte ini, corte fim, instante do pico no video, pico dBFS, pan
C='Carimbo_tipografico_papel'
FX=[('Papel_rasgando_curto',0,.35,3.16,-17,.2),(C,.18,.45,4.66,-16,-.3),(C,1.38,1.7,5.70,-16,.2),(C,2.58,2.95,6.58,-15,0),
('Ding_suave_1500Hz',0,2.2,14.50,-21,.1),('Riser_Whoosh_Perfeito',.3,2.95,20.50,-17,0),
('Papel_rasgando',0,.62,20.60,-12.5,-.2),('Whoosh_Metal_Curto',0,1.6,20.62,-14,.2),('Batida_na_mesa_e_copos',5.44,6.42,20.75,-17,.4),
(C,4.75,5.1,29.12,-15,0),('Whoosh_Gelo',.25,1.6,32.45,-16,0)]+[('Relogio_tique_seco',.05,.35,t,-19,.45) for t in (37.05,37.55,38.05)]+[
('Fio_de_aco_esticando',.05,1.6,41.75,-19,.3),('Papel_rasgando_curto',0,.35,43.10,-18,-.2),('Papel_rasgando',0,.62,52.24,-14,.1),('Whoosh_Reverso',0,1.3,55.10,-19,-.2),
('Papel_rasgando_curto',0,.35,56.40,-17,0),(C,6.93,7.3,63.94,-16,-.2),('Whoosh_Fino6',.1,1.3,70.05,-17,0),('HUD_Pop-Up2',0,.6,71.24,-17,0)]
s=np.zeros((D,2)); hp=ss.butter(2,150,'high',fs=SR,output='sos')
# ganho extra: os sons muito curtos somem debaixo da voz
EX={'Carimbo_tipografico_papel':6,'Relogio_tique_seco':5,'Papel_rasgando_curto':4,'Papel_rasgando':2.5,'Whoosh_Metal_Curto':2.5,'Batida_na_mesa_e_copos':4,'Whoosh_Gelo':4,'Whoosh_Reverso':4,'Whoosh_Fino6':4,'HUD_Pop-Up2':3,'Fio_de_aco_esticando':3}
for n,a,b,t,db,p in FX:
    db+=EX.get(n,0); x,_=sf.read(f'{B}/{n}.w.wav'); x=ss.sosfilt(hp,x)[int(a*SR):int(b*SR)].copy(); f=min(len(x)//4,int(.06*SR)); x[-f:]*=np.linspace(1,0,f); x[:96]*=np.linspace(0,1,96)
    x*=10**(db/20)/np.abs(x).max(); i=int(t*SR)-int(np.abs(x).argmax()); j=max(0,-i); i=max(0,i); x=x[j:][:D-i]
    s[i:i+len(x)]+=np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)],1)*1.41
r=np.random.default_rng(7); n=int(1.3*SR); t=np.arange(n)/SR; ir=r.normal(0,1,(n,2))*(10**(-3*t/1.15))[:,None]*np.clip(t/.012,0,1)[:,None]
ir=ss.sosfilt(ss.butter(2,[280,5200],'band',fs=SR,output='sos'),ir,axis=0); ir=np.vstack([np.zeros((int(.022*SR),2)),ir]); rms=lambda x:np.sqrt((x**2).mean())
def rv(x,db):
    w=np.stack([ss.fftconvolve(x[:,k],ir[:,k])[:D] for k in (0,1)],1); return x+w*rms(x)/rms(w)*10**(db/20)
V=rv(np.stack([v,v],1),-13.5); M=rv(m,-16); S=rv(s,-12)
mix=(V+M+S)*np.clip((72.024-np.arange(D)/SR)/.12,0,1)[:,None]; tmp=sys.argv[4]+'.tmp.wav'; sf.write(tmp,mix,SR,subtype='FLOAT')
def L(f):
    o=sp.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+)',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',o)[-1])
G=-14-L(tmp)[0]
for _ in range(2):
    sp.run(['ffmpeg','-v','error','-y','-i',tmp,'-af',f'aresample=192000,volume={G}dB,alimiter=limit=0.74:attack=4:release=80:level=0,aresample=48000','-c:a','pcm_s24le',sys.argv[4]],check=True); l,p=L(sys.argv[4]); G+=-14-l
print('LUFS',l,'pico',p); 
for n,a,b,t,db,pn in FX:
    i,j=int((t-.03)*SR),int((t+.12)*SR); d=lambda x:20*np.log10(rms(x[i:j])+1e-6); print(f'{t:6.2f} {n[:24]:24} efeito {d(S):.0f} voz {d(V):.0f} musica {d(M):.0f}')
