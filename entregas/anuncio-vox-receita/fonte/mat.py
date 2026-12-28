import sys,numpy as np,onnxruntime as ort
from PIL import Image
o=ort.SessionOptions();o.enable_cpu_mem_arena=False
s=ort.InferenceSession('bi.onnx',o);n=s.get_inputs()[0].name
for p in sys.argv[1:]:
    im=Image.open(p).convert('RGB')
    x=((np.asarray(im.resize((1024,1024),3),np.float32)/255-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    m=s.run(None,{n:x})[-1].squeeze()
    if m.min()<-.01 or m.max()>1.01:m=1/(1+np.exp(-m))
    Image.fromarray((m*255).clip(0,255).astype(np.uint8)).resize(im.size,3).save(p.replace('f_','m_'))
