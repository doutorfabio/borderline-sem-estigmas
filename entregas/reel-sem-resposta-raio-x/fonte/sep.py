import numpy as np,onnxruntime as ort,subprocess,soundfile as sf
sr=44100;N=7680;H=1024;F=3072;T=256
subprocess.run('ffmpeg -v error -y -i ../ref3/tr.wav -ar 44100 -ac 2 in.wav',shell=True)
x=sf.read('in.wav')[0].T.astype(np.float32);L=x.shape[1]
s=ort.InferenceSession('voc.onnx');nm=s.get_inputs()[0].name;print(s.get_inputs()[0].shape)
w=np.hanning(N+1)[:-1].astype(np.float32);C=H*(T-1);trim=N//2;step=C-2*trim
pad=np.pad(x,((0,0),(trim,C)));out=np.zeros_like(pad);ws=np.zeros(pad.shape[1])+1e-8;fade=np.hanning(C+2)[1:-1]
for a in range(0,L+trim,step//2*1):
    c=pad[:,a:a+C]
    if c.shape[1]<C:break
    p=np.pad(c,((0,0),(N//2,N//2)),mode='reflect')
    S=np.stack([np.fft.rfft(np.stack([p[ch,i*H:i*H+N]*w for i in range(T)]),axis=1).T for ch in(0,1)])
    q=np.stack([S[0].real,S[0].imag,S[1].real,S[1].imag])[:, :F].astype(np.float32);q[:,:3]=0
    o=s.run(None,{nm:q[None]})[0][0];Z=np.zeros((2,N//2+1,T),complex);Z[0,:F]=o[0]+1j*o[1];Z[1,:F]=o[2]+1j*o[3]
    y=np.zeros((2,p.shape[1]));e=np.zeros(p.shape[1])
    for ch in(0,1):
        fr=np.fft.irfft(Z[ch].T,n=N,axis=1)*w
        for i in range(T):y[ch,i*H:i*H+N]+=fr[i]
    for i in range(T):e[i*H:i*H+N]+=w*w
    y=(y/np.maximum(e,1e-6))[:,N//2:N//2+C];out[:,a:a+C]+=y*fade;ws[a:a+C]+=fade
v=(out/ws)[:,trim:trim+L]*1.021;sf.write('voz.wav',v.T,sr);sf.write('musica.wav',(x-v).T,sr)
def lv(z,a,b):return round(float(20*np.log10(np.sqrt((z[:,int(a*sr):int(b*sr)]**2).mean())+1e-9)),1)
for a,b in((0,4),(4.5,4.7),(17.45,17.65),(26.3,26.9),(42.55,43.05),(43.1,48),(63,67)):print(a,b,'mix',lv(x,a,b),'voz',lv(v,a,b),'mus',lv(x-v,a,b))
