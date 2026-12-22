import numpy as np, wave, parselmouth
R='/tmp/claude-0/s/786006584486/scratchpad/work/'
def load(f):
    w=wave.open(f,'rb'); sr=w.getframerate(); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)/32768.0, sr
def tr(k,a,b,lab):
    x,sr=load(R+f'end_{k}.wav'); seg=x[int(a*sr):int(b*sr)]
    snd=parselmouth.Sound(seg,sampling_frequency=sr); fm=snd.to_formant_burg(time_step=0.01,max_number_of_formants=5,maximum_formant=5000,window_length=0.025); it=snd.to_intensity(time_step=0.01)
    print(k,lab,' '.join(f"{a+t:.2f}:{fm.get_value_at_time(1,t):.0f}/{fm.get_value_at_time(2,t):.0f}/{it.get_value(t) or 0:.0f}" for t in np.arange(0.02,b-a-0.02,0.01)))
# vogal final de drama e de continua, para comparar com a de culpa (F1/F2/intensidade)
tr('A',2.60,2.95,'drama'); tr('B',3.05,3.40,'drama'); tr('A',5.10,5.34,'continua'); tr('B',5.40,5.68,'continua')
