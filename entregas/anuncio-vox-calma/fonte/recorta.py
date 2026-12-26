# python3 recorta.py modelo.onnx entrada.png saida.png : recorte com descontaminação da borda
import sys,numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
im=Image.open(sys.argv[2]).convert('RGB'); a=np.asarray(im,np.float32)/255
o=ort.SessionOptions(); o.intra_op_num_threads=4; o.enable_cpu_mem_arena=False
s=ort.InferenceSession(sys.argv[1],o); i=s.get_inputs()[0]
x=((np.asarray(im.resize((1024,1024),Image.LANCZOS),np.float32)/255-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None]
m=s.run(None,{i.name:x.astype(np.float16 if '16' in i.type else np.float32)})[-1].squeeze().astype(np.float32)
if m.min()<-.01 or m.max()>1.01: m=1/(1+np.exp(-m))
m=np.asarray(Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).resize(im.size,Image.LANCZOS),np.float32)/255
m=np.clip((m-.12)/.8,0,1)
bg=np.median(np.concatenate([a[:40].reshape(-1,3),a[:400,:30].reshape(-1,3)]),0)   # fundo cinza
c=np.clip((a-bg*(1-m[...,None]))/np.maximum(m[...,None],.25),0,1); c=np.where(m[...,None]>.99,a,c)
r=Image.fromarray((np.dstack([c,m])*255+.5).astype(np.uint8),'RGBA'); b=Image.fromarray(((m>.03)*255).astype(np.uint8)).getbbox(); r.crop(b).save(sys.argv[3]); print(sys.argv[3],r.size,b)
