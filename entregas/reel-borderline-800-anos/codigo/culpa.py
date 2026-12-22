import sys, subprocess, numpy as np, wave, json, os
os.environ['HF_HUB_DISABLE_XET']='1'
R='/tmp/claude-0/s/786006584486/scratchpad/work/'
from faster_whisper import WhisperModel
src={'A':(R+'A_higgs.mp4',23.75,30.0),'B':(R+'B_copy.mp4',23.4333,30.0),'V5':('/tmp/claude-0/s/786006584486/scratchpad/out/reel_borderline_800_anos_v5.mp4',34.458,41.04)}
out={}
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=4)
def load(f):
    w=wave.open(f,'rb'); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768.0
for k,(p,a,b) in src.items():
    w=R+f'end_{k}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',p,'-ac','1','-ar','16000',w],check=True)
    x=np.concatenate([load(w),np.zeros(8000,np.float32)])
    segs,_=m.transcribe(x,language='pt',word_timestamps=True,condition_on_previous_text=False,vad_filter=False,beam_size=5,temperature=0.0)
    ws=[(y.word.strip(),round(y.start,2),round(y.end,2),round(y.probability,2)) for s in segs for y in s.words]
    print(k,' '.join(f"{t}@{s}-{e}({p})" for t,s,e,p in ws),flush=True)
    out[k]={'off':a,'words':ws}
json.dump(out,open(R+'culpa_words.json','w'))
