import sys, numpy as np, librosa
R='/tmp/claude-0/s/786006584486/scratchpad/work/'
for name in ('trilha','trilha2'):
    y,sr=librosa.load(R+name+'.wav',sr=22050,mono=True)
    d=len(y)/sr
    oenv=librosa.onset.onset_strength(y=y,sr=sr,hop_length=256)
    tempo,beats=librosa.beat.beat_track(onset_envelope=oenv,sr=sr,hop_length=256,start_bpm=126,tightness=100)
    bt=librosa.frames_to_time(beats,sr=sr,hop_length=256)
    ibi=np.diff(bt)
    print(name,'dur',round(d,2),'tempo',np.round(tempo,1),'batidas',len(bt),'intervalo mediano',round(float(np.median(ibi)),4),'bpm mediano',round(60/float(np.median(ibi)),2),'desvio',round(float(ibi.std()),4))
    print('  primeiras batidas',np.round(bt[:14],2))
    # energia por segundo
    rms=librosa.feature.rms(y=y,frame_length=2048,hop_length=512)[0]; t=librosa.frames_to_time(np.arange(len(rms)),sr=sr,hop_length=512)
    S=np.abs(librosa.stft(y,n_fft=2048,hop_length=512)); fr=librosa.fft_frequencies(sr=sr,n_fft=2048)
    lo=S[fr<200].sum(0); hi=S[fr>3000].sum(0); cen=librosa.feature.spectral_centroid(S=S,sr=sr)[0]
    on=librosa.onset.onset_detect(onset_envelope=oenv,sr=sr,hop_length=256,units='time')
    line=[]
    for s in range(0,int(d)+1):
        m=(t>=s)&(t<s+1)
        if m.sum()==0: continue
        line.append(f"{s}:{20*np.log10(rms[m].mean()+1e-9):.0f}/{cen[m].mean()/1000:.1f}k/{int(((on>=s)&(on<s+1)).sum())}")
    print('  seg:dB/centroide/ataques',' '.join(line))
    np.save(R+name+'_beats.npy',bt)
