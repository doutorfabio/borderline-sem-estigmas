import numpy as np,subprocess
r=lambda *a:subprocess.run(['ffmpeg','-v','error',*a],capture_output=True)
x=np.frombuffer(r('-i','a.wav','-f','f32le','-').stdout,np.float32).reshape(-1,2);sr=44100
N=43;lag=round(N*sr/24);i=int(49.10*sr);F=int(.10*sr)
k=np.linspace(0,np.pi/2,F)[:,None]
mix=x[i:i+F]*np.cos(k)+x[i+lag:i+lag+F]*np.sin(k)
y=np.concatenate([x[:i],mix,x[i+lag+F:]]).astype(np.float32)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','44100','-ac','2','-i','-','-c:a','pcm_f32le','b.wav'],input=y.tobytes())
print(len(y)/sr,(1296-N)/24)
