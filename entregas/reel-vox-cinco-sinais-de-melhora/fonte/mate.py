# python3 mate.py : recorte da pessoa (RVM) só nos trechos usados; salva mate.npy (quadro de saída -> alfa 720x1280) e idx.npy
import subprocess,numpy as np,onnxruntime as ort,sys
sys.path.insert(0,'.')
from corte import SEG
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','src.mp4','-vf','fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=-1).stdout,np.uint8).reshape(-1,1280,720,3)
idx=[i for a,b in SEG for i in range(round(a*30),round(b*30))]; np.save('idx.npy',idx); np.save('src.npy',raw[idx])
s=ort.InferenceSession('rvm.onnx'); st=[np.zeros((1,1,1,1),np.float32)]*4; r=np.array([.375],np.float32); out=[]
def go(f,st):
    return s.run(None,{'src':(f.transpose(2,0,1)[None]/255).astype(np.float32),'r1i':st[0],'r2i':st[1],'r3i':st[2],'r4i':st[3],'downsample_ratio':r})
for k,i in enumerate(idx):
    if k==0 or i!=idx[k-1]+1:
        for _ in range(4): st=go(raw[i],st)[2:]
    o=go(raw[i],st); st=o[2:]; out.append((o[1][0,0]*255).astype(np.uint8))
np.save('mate.npy',np.stack(out)); print(len(out))
