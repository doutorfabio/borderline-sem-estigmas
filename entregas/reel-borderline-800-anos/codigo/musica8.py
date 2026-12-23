import subprocess, numpy as np, wave, sys, json, re
R='/tmp/claude-0/s/786006584486/scratchpad/work/'; SR=48000
def load(path):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def write(path,x):
    w=wave.open(path,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
g=np.load(R+'trilha_grid_ref.npy'); grid,ref=g[0],g[1]; dev=ref-grid
sm=np.array([np.median(dev[max(0,i-3):i+4]) for i in range(len(dev))])
def tb(k):
    k0=int(np.floor(k)); fr=k-k0
    a=grid[k0]+sm[k0]; b=grid[min(k0+1,len(grid)-1)]+sm[min(k0+1,len(grid)-1)]
    return a+fr*(b-a)
T=float(sys.argv[1]) if len(sys.argv)>1 else 985/24
END=float(sys.argv[2]) if len(sys.argv)>2 else 40.27   # acorde final
F=lambda n:n/24
# (batida inicial, batida final, tempo de video inicial, tempo de video final)
SEG=[(0,10,0.0,F(109)),(32,50,F(109),F(310)),(50,71,F(310),F(546)),(88,96,F(546),26.49),(103.5,110,F(754),F(827)),(116,128,F(827),END)]
if len(sys.argv)>3: SEG=json.loads(sys.argv[3])
src=load(R+'trilha.wav'); N=int(round(T*SR)); out=np.zeros((N,2),np.float32)
def stretch(x,target_n):
    f=len(x)/target_n   # tempo>1 acelera
    if abs(f-1)<0.007:  # quase igual: reamostra (muda a afinacao menos de 12 cents)
        idx=np.linspace(0,len(x)-1,target_n); i0=np.floor(idx).astype(int); fr=(idx-i0)[:,None]; i1=np.minimum(i0+1,len(x)-1)
        return (x[i0]*(1-fr)+x[i1]*fr).astype(np.float32)
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af',f'rubberband=tempo={f:.6f}:transients=crisp:pitchq=quality:channels=together','-f','f32le','-ac','2','-ar',str(SR),'-'],input=x.astype(np.float32).tobytes(),capture_output=True)
    y=np.frombuffer(p.stdout,np.float32).reshape(-1,2)
    if len(y)<target_n: y=np.concatenate([y,np.zeros((target_n-len(y),2),np.float32)])
    return y[:target_n].copy()
XF=int(0.012*SR)
for i,(b0,b1,v0,v1) in enumerate(SEG):
    last=(i==len(SEG)-1)
    a=tb(b0)-(0.02 if b0==0 else 0); b=tb(b1)
    n=int(round((v1-v0)*SR)); x=src[int(round(a*SR)):int(round(b*SR))]
    y=stretch(x,n); f=len(x)/n
    if last:  # acorde final e cauda, no mesmo andamento
        tail=src[int(round(b*SR)):]; ty=stretch(tail,int(round(len(tail)/f))); y=np.concatenate([y,ty])
    r=np.linspace(0,1,XF)[:,None]; y[:XF]*=r
    if not last: y[-XF:]*=r[::-1]
    s=int(round(v0*SR)); e=min(N,s+len(y)); out[s:e]+=y[:e-s]
    print(f"trecho {i}: batidas {b0}-{b1} ({a:.3f}-{b:.3f}s da faixa) -> video {v0:.3f}-{v1:.3f}s, andamento x{f:.4f}")
# parada seca no baque: some em 60 ms terminando no instante do baque
h=int(round(26.49*SR)); n=int(0.06*SR); out[h-n:h]*=np.linspace(1,0,n)[:,None]; out[h:int(round(F(754)*SR))]=0
# fim do video
n=int(0.35*SR); out[-n:]*=np.linspace(1,0,n)[:,None]
write(R+'musica8_raw.wav',out)
