import json, numpy as np, librosa
b=np.array(json.load(open('beats.json'))['beats']); k=np.arange(len(b))
P,ph=np.polyfit(k,b,1); print('P',P,'BPM',60/P,'ph',ph,'resid',np.abs(np.polyval([P,ph],k)-b).max())
y,sr=librosa.load('musica.mp3',sr=22050)
yl=librosa.effects.preemphasis(y,coef=-0.97) # realça grave
S=np.abs(librosa.stft(y,n_fft=2048,hop_length=256)); f=librosa.fft_frequencies(sr=sr,n_fft=2048)
low=S[f<150].sum(0); t=librosa.frames_to_time(np.arange(S.shape[1]),sr=sr,hop_length=256)
grid=ph+P*np.arange(-1,int((74-ph)/P))
acc=np.zeros(4)
for i,g in enumerate(grid):
    if g<0: continue
    j=np.searchsorted(t,g); acc[i%4]+=low[max(j-2,0):j+3].max()
print('energia grave por posição',acc/acc.max())
# onde começam seções (mudança de energia por compasso)
rms=librosa.feature.rms(y=y,hop_length=256)[0]
for i in range(0,len(grid)-4,4):
    g=grid[i]; m=(t>=g)&(t<g+4*P); print(round(g,2), round(float(20*np.log10(rms[m].mean()+1e-9)),1), end=' | ')
json.dump({'P':P,'ph':ph},open('grid.json','w'))
