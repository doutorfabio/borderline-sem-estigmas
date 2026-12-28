import sys,glob,os,numpy as np,onnxruntime as ort,cv2
o=ort.SessionOptions();o.intra_op_num_threads=1
s=ort.InferenceSession('rvm.onnx',o)
for n in sys.argv[1:]:
    fs=sorted(glob.glob(f'sh/{n}/*.png'));os.makedirs(f'ma/{n}',exist_ok=True)
    r=[np.zeros((1,1,1,1),np.float32)]*4
    def go(p):
        global r
        x=cv2.imread(p)[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
        q=s.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.5],np.float32)));r=q[2:];return q[1][0,0]
    for p in fs[:12][::-1]:go(p)      # aquece a memória antes do primeiro quadro
    for p in fs:cv2.imwrite(p.replace('sh/','ma/'),(go(p)*255).astype(np.uint8))
