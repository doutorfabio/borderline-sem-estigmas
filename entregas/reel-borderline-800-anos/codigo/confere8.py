import subprocess, numpy as np, json, onnxruntime as ort
R='/tmp/claude-0/s/786006584486/scratchpad/'
v={i:t for t,i in json.load(open(R+'dl_fonema/vocab.json')).items()}
o=ort.SessionOptions(); o.intra_op_num_threads=2; s=ort.InferenceSession(R+'dl_fonema/m.onnx',o,providers=['CPUExecutionProvider']); inp=s.get_inputs()[0].name
def L(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
for n,p in (('so voz',R+'work/voice_n8.wav'),('arquivo final com musica',R+'out/reel_borderline_800_anos_v8.mp4')):
    x=L(p)[int(34.5*16000):int(42.6*16000)]; x=(x-x.mean())/(x.std()+1e-7); ids=s.run(None,{inp:x[None]})[0][0].argmax(1); last=None; out=[]
    for i,k in enumerate(ids):
        if k!=last and v[k] not in ('<pad>','<s>','</s>','<unk>','|'): out.append((v[k],34.5+i*.02))
        last=k
    print(n,' '.join(a for a,_ in out),'| fim:',' '.join(f"{a}{t:.2f}" for a,t in out if t>40.6))
x=L(R+'work/voice_n8.wav'); mu=L(R+'work/musica8.wav'); db=lambda y:round(20*np.log10(np.sqrt((y**2).mean())+1e-9),1)
print('voz por trecho',[(a,db(x[int(a*16000):int(b*16000)])) for a,b in ((0.4,4.5),(13,22.5),(31.7,34.2),(34.7,37.6),(37.8,41.3),(40.8,41.3),(41.6,42.8))],'musica fim',db(mu[int(34.6*16000):int(41.3*16000)]),'acorde',db(mu[int(41.35*16000):int(42.4*16000)]))
for c,n in ((37.708,'original>nova'),(41.458,'culpa>olhar')): print(n,' '.join(f"{d:+.2f}:{db(x[int((c+d)*16000):int((c+d)*16000)+320]):.0f}" for d in (-.3,-.2,-.1,-.04,.02,.06,.1,.2)))
