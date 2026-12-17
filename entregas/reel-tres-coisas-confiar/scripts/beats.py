import librosa, numpy as np, json
y,sr=librosa.load('musica.mp3',sr=22050,mono=True)
tempo,beats=librosa.beat.beat_track(y=y,sr=sr,units='time')
on=librosa.onset.onset_strength(y=y,sr=sr)
rms=librosa.feature.rms(y=y)[0]; tt=librosa.times_like(rms,sr=sr)
print('tempo',tempo, 'nbeats',len(beats))
print('beats',np.round(beats[:24],3).tolist())
print('ibi med',np.median(np.diff(beats)))
for s in range(0,75,2):
    m=(tt>=s)&(tt<s+2); print(s, round(float(20*np.log10(rms[m].mean()+1e-9)),1))
json.dump({'beats':beats.tolist(),'tempo':float(np.atleast_1d(tempo)[0])},open('beats.json','w'))
