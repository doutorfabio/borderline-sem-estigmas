import onnxruntime as ort,torch,soundfile as sf,numpy as np
x,sr=sf.read('w/full.wav',dtype='float32');x=torch.from_numpy(x.T.copy())
N=7680;H=1024;DF=3072;DT=256;win=torch.hann_window(N)
s=ort.InferenceSession('w/Kim_Vocal_2.onnx');print(s.get_inputs()[0].shape)
ch=H*(DT-1);trim=N//2;gen=ch-2*trim;L=x.shape[1];pad=gen-L%gen
m=torch.cat([torch.zeros(2,trim),x,torch.zeros(2,pad+trim)],1);out=[]
for i in range(0,L+pad,gen):
    w=m[:,i:i+ch]
    if w.shape[1]<ch: w=torch.nn.functional.pad(w,(0,ch-w.shape[1]))
    X=torch.view_as_real(torch.stft(w,N,H,window=win,center=True,return_complex=True)).permute(0,3,1,2) #2,2,F,T
    X=X.reshape(1,4,N//2+1,DT)[:,:,:DF]; X[:,:,:3]=0
    Y=torch.from_numpy(s.run(None,{s.get_inputs()[0].name:X.numpy()})[0])
    Y=torch.cat([Y,torch.zeros(1,4,N//2+1-DF,DT)],2).reshape(2,2,N//2+1,DT).permute(0,2,3,1).contiguous()
    y=torch.istft(torch.view_as_complex(Y),N,H,window=win,center=True,length=ch); out.append(y[:,trim:-trim])
y=torch.cat(out,1)[:,:L].numpy().T; sf.write('w/vox.wav',y,sr); print(np.abs(y).max())
