import numpy as np, wave, os, json, subprocess
os.environ['HF_HUB_DISABLE_XET']='1'
from faster_whisper import WhisperModel
R='/tmp/claude-0/s/786006584486/scratchpad/work/'
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'voice_n5.wav','-ac','1','-ar','16000',R+'voz16.wav'],check=True)
w=wave.open(R+'voz16.wav'); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
AU=[(0,5.4583),(7.2917,9.5417),(9.0,11.75),(13.2083,15.6667),(4/24,10.0),(15.0417,18.2083),(9.5,15.0),(20.7083,23.75),(23.7917,30.0)]
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=4)
t0=0; out=[]
for a,b in AU:
    d=b-a; seg=np.concatenate([x[int(t0*16000):int((t0+d)*16000)],np.zeros(8000,np.float32)])
    s,_=m.transcribe(seg,language='pt',word_timestamps=True,condition_on_previous_text=False,vad_filter=False,beam_size=5,temperature=0.0)
    ws=[(y.word.strip(),round(y.start+t0,3),round(y.end+t0,3)) for q in s for y in q.words]
    print(f"{t0:.2f}-{t0+d:.2f}",' '.join(f"{t}@{p:.2f}-{e:.2f}" for t,p,e in ws),flush=True)
    out+=ws; t0+=d
json.dump(out,open(R+'words6.json','w'))
