import subprocess, numpy as np, wave, re, sys
R='/tmp/claude-0/s/786006584486/scratchpad/work/'; SR=48000
tag=sys.argv[1] if len(sys.argv)>1 else '5'; out=sys.argv[2] if len(sys.argv)>2 else '6'; ALVO=float(sys.argv[3]) if len(sys.argv)>3 else -27.0
def load(path,af=None):
    cmd=['ffmpeg','-v','error','-i',path]+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def write(path,x):
    w=wave.open(path,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
def lufs(path):
    m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',path,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',m)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',m)[-1])
v=load(R+f'voice_n{tag}.wav'); fx=load(R+f'fx{tag}.wav'); N=len(v)
Im,_=lufs(R+f'musica{out}_raw.wav'); g=ALVO-Im
mu=load(R+f'musica{out}_raw.wav',f'highpass=f=55,volume={g:.2f}dB')[:N]
if len(mu)<N: mu=np.concatenate([mu,np.zeros((N-len(mu),2),np.float32)])
write(R+f'musica{out}.wav',mu)
mix=v+fx[:N]+mu; n=int(0.10*SR); mix[-n:]*=np.linspace(1,0,n)[:,None]
write(R+f'mix{out}.wav',mix)
print('voz',lufs(R+f'voice_n{tag}.wav'),'musica',lufs(R+f'musica{out}.wav'),'mix',lufs(R+f'mix{out}.wav'))
