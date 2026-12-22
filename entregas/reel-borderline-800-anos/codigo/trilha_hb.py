import numpy as np, librosa
R='/tmp/claude-0/s/786006584486/scratchpad/work/'
name='trilha'
y,sr=librosa.load(R+name+'.wav',sr=22050,mono=True); d=len(y)/sr; hop=256
oenv=librosa.onset.onset_strength(y=y,sr=sr,hop_length=hop)
tempo,beats=librosa.beat.beat_track(onset_envelope=oenv,sr=sr,hop_length=hop,start_bpm=128,tightness=100)
bt=librosa.frames_to_time(beats,sr=sr,hop_length=hop)
per,ph=0.4679,0.255
grid=ph+per*np.arange(0,int((d-ph)/per)+1)
# refino local: para cada batida da grade, pico do envelope de ataques a +-70 ms
ot=librosa.frames_to_time(np.arange(len(oenv)),sr=sr,hop_length=hop)
ref=[]
for g in grid:
    m=(ot>=g-0.07)&(ot<=g+0.07); ref.append(ot[m][np.argmax(oenv[m])] if m.any() else g)
ref=np.array(ref); dev=ref-grid
print('desvio da grade (ms) por 8 batidas:',[int(1000*np.median(dev[i:i+8])) for i in range(0,len(dev)-7,8)])
S=np.abs(librosa.stft(y,n_fft=2048,hop_length=hop)); fr=librosa.fft_frequencies(sr=sr,n_fft=2048)
rms=librosa.feature.rms(y=y,frame_length=2048,hop_length=hop)[0]; cen=librosa.feature.spectral_centroid(S=S,sr=sr)[0]
low=S[fr<160].sum(0); hi=S[fr>2500].sum(0)
print('compasso(4/4): batida inicio | por meio compasso: dB centroide grave% agudo%')
for bar in range(0,len(grid)//4):
    cells=[]
    for h in range(2):
        b=bar*4+h*2
        if b+2>=len(grid): break
        a,e=grid[b],grid[b+2]; i0,i1=int(a*sr/hop),int(e*sr/hop); tot=S[:,i0:i1].sum()+1e-9
        cells.append(f"{20*np.log10(rms[i0:i1].mean()+1e-9):.0f} {cen[i0:i1].mean()/1000:.1f}k g{100*low[i0:i1].sum()/tot:.0f} a{100*hi[i0:i1].sum()/tot:.0f}")
    print(f"  {bar:2d}: b{bar*4:3d} {grid[bar*4]:6.2f}s | "+' | '.join(cells))
np.save(R+'trilha_grid_ref.npy',np.vstack([grid,ref]))
