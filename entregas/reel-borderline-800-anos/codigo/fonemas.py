import subprocess, numpy as np, json, onnxruntime as ort
R='/tmp/claude-0/s/786006584486/scratchpad/'
v={i:t for t,i in json.load(open(R+'dl_fonema/vocab.json')).items()}
o=ort.SessionOptions(); o.intra_op_num_threads=3; s=ort.InferenceSession(R+'dl_fonema/m.onnx',o,providers=['CPUExecutionProvider']); inp=s.get_inputs()[0].name
for n,f,a,b,c in (('A','A_higgs.mp4',23.75,30.0,29.55),('B (v3 a v7)','B_copy.mp4',23.79,30.0,29.5),('E1 (nova 1)','E1.mp4',3.6,7.95,7.15),('E2 (nova 2)','E2.mp4',0,7.4,6.3)):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',R+'work/'+f,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)[int(a*16000):int(b*16000)]
    x=np.concatenate([x,np.zeros(4800,np.float32)]); x=(x-x.mean())/(x.std()+1e-7)
    L=s.run(None,{inp:x[None]})[0][0]; P=np.exp(L-L.max(1,keepdims=True)); P/=P.sum(1,keepdims=True); ids=P.argmax(1); out=[]; last=None
    for i,k in enumerate(ids):
        if k!=last and v[k] not in ('<pad>','<s>','</s>','<unk>','|'): out.append((v[k],a+i*0.02,P[i,k]))
        last=k
    print(n,'frase:',' '.join(p for p,_,_ in out)); print('   final:',' '.join(f"{p}@{t:.2f}({q:.2f})" for p,t,q in out if t>=c-0.05))
