import json,sys
from faster_whisper import WhisperModel
import soundfile as sf
a,sr=sf.read(sys.argv[1],dtype='float32'); assert sr==16000
m=WhisperModel('large-v3',compute_type='int8',cpu_threads=4)
s,_=m.transcribe(a,language='pt',word_timestamps=True,beam_size=5,condition_on_previous_text=False)
o=[]
for x in s:
    print(f'{x.start:.2f}-{x.end:.2f} {x.text}',flush=True); o+=[(w.start,w.end,w.word) for w in x.words]
json.dump(o,open(sys.argv[2],'w'))
