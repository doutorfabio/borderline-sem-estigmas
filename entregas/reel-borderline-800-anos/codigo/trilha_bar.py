import numpy as np, librosa
R='/tmp/claude-0/s/786006584486/scratchpad/work/'
for name in ('trilha','trilha2'):
    y,sr=librosa.load(R+name+'.wav',sr=22050,mono=True); d=len(y)/sr
    hop=256
    oenv=librosa.onset.onset_strength(y=y,sr=sr,hop_length=hop)
    S=np.abs(librosa.stft(y,n_fft=2048,hop_length=hop)); fr=librosa.fft_frequencies(sr=sr,n_fft=2048)
    lo=np.maximum(0,np.diff(np.log1p(S[fr<160].sum(0)),prepend=0))
    T=0.4644
    # ajuste fino do periodo e fase da batida por projecao do envelope de ataques
    best=None
    for per in np.arange(0.4600,0.4690,0.0001):
        for ph in np.arange(0,per,0.005):
            tt=np.arange(ph,d-1,per); idx=np.clip((tt*sr/hop).round().astype(int),0,len(oenv)-1)
            sc=np.maximum.reduce([oenv[np.clip(idx+k,0,len(oenv)-1)] for k in (-1,0,1)]).mean()
            if best is None or sc>best[0]: best=(sc,per,ph)
    sc,per,ph=best; tt=np.arange(ph,d-0.3,per)
    idx=(tt*sr/hop).round().astype(int)
    acc=np.array([oenv[max(0,i-2):i+3].max() for i in idx]); accl=np.array([lo[max(0,i-2):i+3].max() for i in idx])
    print(name,'periodo',round(per,4),'bpm',round(60/per,2),'fase',round(ph,3),'n',len(tt))
    for m in (2,3,4):
        print('  metro',m,'acento medio por fase:',[round(float(acc[k::m].mean()),2) for k in range(m)],'grave:',[round(float(accl[k::m].mean()),3) for k in range(m)])
    np.save(R+name+'_grid.npy',np.array([per,ph]))
    # tabela por compasso de 3 (fase com mais grave)
    k0=int(np.argmax([accl[k::3].mean() for k in range(3)]))
    rms=librosa.feature.rms(y=y,frame_length=2048,hop_length=hop)[0]; cen=librosa.feature.spectral_centroid(S=S,sr=sr)[0]
    hi=S[fr>2500].sum(0); mid=S[(fr>300)&(fr<2500)].sum(0); low=S[fr<160].sum(0)
    on=librosa.onset.onset_detect(onset_envelope=oenv,sr=sr,hop_length=hop,units='time')
    print('  fase do tempo forte',k0,'| compasso: inicio dB centroide grave% agudo% ataques')
    rows=[]
    for b in range(k0,len(tt)-3,3):
        a,e=tt[b],tt[b+3]; i0,i1=int(a*sr/hop),int(e*sr/hop)
        tot=S[:,i0:i1].sum()+1e-9
        rows.append(f"{(b-k0)//3}:{a:.2f}s {20*np.log10(rms[i0:i1].mean()+1e-9):.0f} {cen[i0:i1].mean()/1000:.1f}k g{100*low[i0:i1].sum()/tot:.0f} a{100*hi[i0:i1].sum()/tot:.0f} n{int(((on>=a)&(on<e)).sum())}")
    for i in range(0,len(rows),6): print('   '+' | '.join(rows[i:i+6]))
    # fim da faixa
    st=0.1; print('  fim:',' '.join(f"{t:.1f}:{20*np.log10(np.sqrt((y[int(t*sr):int((t+st)*sr)]**2).mean())+1e-9):.0f}" for t in np.arange(d-6,d-0.05,st)))
