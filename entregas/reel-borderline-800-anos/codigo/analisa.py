import sys, wave, numpy as np, subprocess, os, json
os.environ['HF_HUB_DISABLE_XET']='1'
src=sys.argv[1]; name=os.path.splitext(os.path.basename(src))[0]
wav=f'work/{name}.wav'
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-ac','1','-ar','16000',wav],check=True)
print(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate,nb_frames,duration','-of','csv=p=0',src],capture_output=True,text=True).stdout)
sc=subprocess.run(['ffmpeg','-hide_banner','-i',src,'-vf',"select='gt(scene,0.30)',showinfo",'-f','null','-'],capture_output=True,text=True).stderr
import re
print('cortes de cena:',[float(x) for x in re.findall(r'pts_time:([\d.]+)',sc)])
from faster_whisper import WhisperModel
from faster_whisper.vad import get_speech_timestamps, VadOptions
w=wave.open(wav,'rb'); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768.0
ts=get_speech_timestamps(a, VadOptions(threshold=0.25,min_speech_duration_ms=60,min_silence_duration_ms=120,speech_pad_ms=0))
print('fala:',' | '.join(f"{t['start']/16000:.2f}-{t['end']/16000:.2f}" for t in ts),flush=True)
res={}
for size in ('large-v3','small'):
    m=WhisperModel(size,device='cpu',compute_type='int8',cpu_threads=4)
    segs,_=m.transcribe(a,language='pt',condition_on_previous_text=False,vad_filter=False,beam_size=5,word_timestamps=True,temperature=0.0)
    out=[]
    for x in segs:
        print(size,f"[{x.start:.2f}-{x.end:.2f}] lp {x.avg_logprob:.2f}",x.text.strip(),flush=True)
        print('   '+' '.join(f"{w.word.strip()}@{w.start:.2f}-{w.end:.2f}({w.probability:.2f})" for w in x.words),flush=True)
        out+= [dict(w=w.word.strip(),s=w.start,e=w.end,p=w.probability) for w in x.words]
    res[size]=out
json.dump(res,open(f'work/{name}.words2.json','w'),ensure_ascii=False)
