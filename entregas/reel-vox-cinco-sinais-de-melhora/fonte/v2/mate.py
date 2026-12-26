import subprocess,sys,numpy as np,onnxruntime as ort
sys.path.insert(0,'v2'); from corte2 import quadros
idx=quadros(); np.save('v2/idx.npy',idx); pos={}
for k,i in enumerate(idx): pos.setdefault(i,[]).append(k)
F=np.lib.format.open_memmap('v2/src.npy','w+',np.uint8,(len(idx),1280,720,3)); M=np.lib.format.open_memmap('v2/mate.npy','w+',np.uint8,(len(idx),1280,720))
s=ort.InferenceSession('rvm.onnx'); st=[np.zeros((1,1,1,1),np.float32)]*4; r=np.array([.375],np.float32)
go=lambda f,st:s.run(None,{'src':(f.transpose(2,0,1)[None]/255).astype(np.float32),'r1i':st[0],'r2i':st[1],'r3i':st[2],'r4i':st[3],'downsample_ratio':r})
p=subprocess.Popen(['ffmpeg','-v','error','-i','src.mp4','-vf','fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=-1); ant=-9
for i in range(max(pos)+1):
    b=p.stdout.read(1280*720*3)
    if i not in pos: continue
    f=np.frombuffer(b,np.uint8).reshape(1280,720,3)
    if i!=ant+1:
        for _ in range(4): st=go(f,st)[2:]
    o=go(f,st); st=o[2:]; ant=i; m=(o[1][0,0]*255).astype(np.uint8)
    for k in pos[i]: F[k]=f; M[k]=m
p.kill(); print(len(idx))
