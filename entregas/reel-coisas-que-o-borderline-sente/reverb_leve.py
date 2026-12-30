# Reverb leve em voz + trilha. uso: reverb_leve.py VOZ TRILHA SAIDA
import sys, re, subprocess as sp, numpy as np, soundfile as sf, scipy.signal as ss
SR=48000; v,_=sf.read(sys.argv[1]); m,_=sf.read(sys.argv[2]); v=v if v.ndim==1 else v.mean(1); D=len(m); v=np.pad(v,(0,max(0,D-len(v))))[:D]
r=np.random.default_rng(7); n=int(1.3*SR); t=np.arange(n)/SR; ir=r.normal(0,1,(n,2))*(10**(-3*t/1.15))[:,None]*np.clip(t/.012,0,1)[:,None]
ir=ss.sosfilt(ss.butter(2,[280,5200],'band',fs=SR,output='sos'),ir,axis=0); ir=np.vstack([np.zeros((int(.022*SR),2)),ir]); ir/=np.sqrt((ir**2).sum(0))
wet=lambda x:np.stack([ss.fftconvolve(x if x.ndim==1 else x[:,k],ir[:,k])[:D] for k in (0,1)],1)
rms=lambda x:np.sqrt((x**2).mean()); V=np.stack([v,v],1); wv=wet(v); wm=wet(m)
wv*=rms(V)/rms(wv)*10**(-13.5/20); wm*=rms(m)/rms(wm)*10**(-16/20)
mix=V+m+wv+wm; mix*=np.clip((72.024-np.arange(D)/SR)/.12,0,1)[:,None]; sf.write('_rv.wav',mix,SR,subtype='FLOAT')
def L(f):
    o=sp.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+)',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',o)[-1])
G=-14-L('_rv.wav')[0]
for _ in range(2):
    sp.run(['ffmpeg','-v','error','-y','-i','_rv.wav','-af',f'aresample=192000,volume={G}dB,alimiter=limit=0.77:attack=4:release=80:level=0,aresample=48000','-c:a','pcm_s24le',sys.argv[3]],check=True); l,p=L(sys.argv[3]); G+=-14-l
print('LUFS',l,'pico',p)
