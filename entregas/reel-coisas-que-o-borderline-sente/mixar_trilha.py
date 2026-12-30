import numpy as np, soundfile as sf, librosa, scipy.signal as ss, subprocess as sp, json,re
SR=48000; D=int(72.024*SR); v,_=sf.read('voz.wav'); v=v if v.ndim==1 else v.mean(1); v=np.pad(v,(0,max(0,D-len(v))))[:D]
def lufs(f):
    o=sp.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+)',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',o)[-1])
# (video ini, offset musica=video+off) ; emendas nominais ajustadas por correlacao de ataques
# ancora = trecho do meio (fixo na batida do carro)
CFG={1:dict(mid=81.19-20.56,j1=17.18,a1=16.94,j2=66.21,b2=131.90),2:dict(mid=41.09-20.56,j1=17.18,a1=17.28,j2=66.58,b2=122.88)}
for n,c in list(CFG.items())[:1]:
    m,_=sf.read(f'mus{n}.wav'); y=librosa.to_mono(m.T); on=librosa.onset.onset_strength(y=librosa.resample(y,orig_sr=SR,target_sr=22050),sr=22050,hop_length=64); on=ss.lfilter([1],[1,-.9],on); T=lambda s:int(s*22050/64)
    def align(fix,mov,w):   # acha mov (±0,24 s) cujo ritmo casa com o de fix
        best=[]
        a=on[max(0,T(fix-w)):T(fix+w)]; a=(a-a.mean())/a.std()
        for l in np.arange(-.24,.24,.003):
            b=on[max(0,T(mov+l-w)):][:len(a)]
            if len(b)<len(a): continue
            best.append((float(np.mean(a*(b-b.mean())/(b.std()+1e-6))),l))
        r=max(best); return mov+r[1],r
    fA=c['j1']+c['mid']; a1,r1=align(fA-.6,c['a1']-.6,2.4); a1+=.6
    gA=c['j2']+c['mid']; b2,r2=align(gA+.0,c['b2'],2.2)
    print(n,'emenda1',round(a1,3),r1,'emenda2',round(b2,3),r2)
    out=np.zeros((D,2)); X=int(.03*SR)
    def put(v0,v1,off):
        i0,i1=int(v0*SR)-X,int(v1*SR)+X; w=np.ones(i1-i0); w[:2*X]=np.sin(np.linspace(0,np.pi/2,2*X)); w[-2*X:]=np.cos(np.linspace(0,np.pi/2,2*X))
        s=i0+int(off*SR)
        for k in (0,1):
            idx=np.arange(i0,i1); ok=(idx>=0)&(idx<D)&(idx+int(off*SR)>=0)&(idx+int(off*SR)<len(m)); out[idx[ok],k]+=m[idx[ok]+int(off*SR),k]*w[ok]
    put(-.1,c['j1'],a1-c['j1']); put(c['j1'],c['j2'],c['mid']); put(c['j2'],72.2,b2-c['j2'])
    # abre espaço para a voz: menos 1 a 4 kHz, ducking e pequenos realces
    bp=ss.butter(2,[1000,4000],'band',fs=SR,output='sos'); out-=.38*ss.sosfiltfilt(bp,out,axis=0)
    env=np.sqrt(ss.sosfiltfilt(ss.butter(1,6,fs=SR,output='sos'),v**2).clip(0)); act=np.clip((20*np.log10(env+1e-5)+42)/14,0,1); act=ss.sosfiltfilt(ss.butter(1,2.5,fs=SR,output='sos'),act)
    t=np.arange(D)/SR; g=-9.0+3.5*(1-act)+1.8*np.clip((17.2-t)/.3,0,1)
    for a,b,db in ((20.50,21.5,4),(32.4,33.2,1.5),(60.6,61.2,1.5),(69.8,71.1,2.0)): g+=db*np.clip(np.minimum((t-a)/.04,(b-t)/.6),0,1)
    out*=(10**(g/20)*np.clip(t/.05,0,1)*np.clip((72.0-t)/.45,0,1)**.8)[:,None]
    sf.write(f'so{n}.wav',out,SR); mix=out+v[:,None]; sf.write(f'mx{n}.wav',mix,SR,subtype='FLOAT')
    L,_=lufs(f'mx{n}.wav'); G=-14-L
    for _ in range(2):
        sp.run(['ffmpeg','-v','error','-y','-i',f'mx{n}.wav','-af',f'aresample=192000,volume={G}dB,alimiter=limit=0.77:attack=4:release=80:level=0,aresample=48000','-c:a','pcm_s24le',f'fx{n}.wav'],check=True); l,p=lufs(f'fx{n}.wav'); G+=-14-l
    print(n,'musica',lufs(f'so{n}.wav'),'voz',lufs('voz.wav'),'final',l,p)
    e=lambda x,a,b:20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-6)
    print('  musica dB por trecho',{a:round(e(out,a,a+3),1) for a in range(0,72,6)},'voz',{a:round(e(v,a,a+3),1) for a in range(0,72,6)})
