import sys,numpy as np,onnxruntime as ort,time
F=np.memmap('w/src.raw',np.uint8,'r').reshape(-1,720,720,3);n=2170
k=int(sys.argv[1]);a,b=n*k//4,n*(k+1)//4
o=ort.SessionOptions();o.intra_op_num_threads=1
s=ort.InferenceSession('w/rvm.onnx',o);st=[np.zeros((1,1,1,1),np.float32)]*4;r=np.array([.35],np.float32)
go=lambda f,st:s.run(None,{'src':(f.transpose(2,0,1)[None]/255).astype(np.float32),'r1i':st[0],'r2i':st[1],'r3i':st[2],'r4i':st[3],'downsample_ratio':r})
M=np.lib.format.open_memmap('w/mate.npy','r+');t=time.time()
for i in range(max(0,a-12),b):
    q=go(F[i],st);st=q[2:]
    if i>=a: M[i]=(q[1][0,0]*255).astype(np.uint8)
    if i%100==0: print(i,round(time.time()-t),flush=True)
print('fim',flush=True)
