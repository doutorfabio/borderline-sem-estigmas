# mede uma tomada nova da fala final: palavras, vogal final de culpa x drama, volume e desenho do som
import sys, subprocess, numpy as np, wave, os, json, parselmouth
os.environ['HF_HUB_DISABLE_XET']='1'
from faster_whisper import WhisperModel
from PIL import Image, ImageDraw
R='/tmp/claude-0/s/786006584486/scratchpad/work/'
k=sys.argv[1]; p=R+f'{k}.mp4'; w=R+f'{k}.wav'
subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','1','-ar','16000',w],check=True)
f=wave.open(w); sr=16000; x=np.frombuffer(f.readframes(f.getnframes()),dtype=np.int16).astype(np.float32)/32768
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=2)
s,_=m.transcribe(x,language='pt',word_timestamps=True,condition_on_previous_text=False,vad_filter=False,beam_size=5,temperature=0.0)
ws=[(y.word.strip(),round(y.start,2),round(y.end,2),round(y.probability,2)) for q in s for y in q.words]
print(k,' '.join(f"{a}@{b}-{c}({d})" for a,b,c,d in ws)); json.dump(ws,open(R+f'{k}_words.json','w'))
def tr(a,b,lab):
    seg=x[int(a*sr):int(b*sr)].astype(np.float64); sn=parselmouth.Sound(seg,sampling_frequency=sr); fm=sn.to_formant_burg(time_step=0.01,max_number_of_formants=5,maximum_formant=5000,window_length=0.025); it=sn.to_intensity(time_step=0.01); pt=sn.to_pitch(time_step=0.01)
    print(' ',lab,' '.join(f"{a+t:.2f}:{fm.get_value_at_time(1,t):.0f}/{fm.get_value_at_time(2,t):.0f}/{it.get_value(t):.0f}{'v' if pt.get_value_at_time(t)>0 else '-'}" for t in np.arange(0.03,b-a-0.03,0.01)))
for lab in ('drama','culpa'):
    c=[q for q in ws if q[0].lower().strip('.,')==lab]
    if c: tr(c[-1][1]-0.05,min(len(x)/sr,c[-1][2]+(0.45 if lab=='culpa' else 0.12)),lab)
last=ws[-1][2]; print('  volume apos culpa',' '.join(f"{t:.2f}:{20*np.log10(np.sqrt((x[int(t*sr):int((t+.05)*sr)]**2).mean())+1e-9):.0f}" for t in np.arange(max(0,last-0.5),min(len(x)/sr-.05,last+1.2),0.05)))
