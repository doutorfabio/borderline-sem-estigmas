import subprocess, numpy as np, json
D='/tmp/claude-0/s/412388033064/scratchpad/v/'; SR=48000
P=0.4762978; ph=0.5216452
beat=lambda x: ph+round((x-ph)/P)*P
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
m=dec(D+'musica.mp3')
# tira 8 batidas (2 compassos) da parte constante: 45,77 -> 49,58 da trilha original
s0=int(beat(45.77)*SR); s1=int(beat(45.77+8*P)*SR); xf=int(0.012*SR)
r=np.linspace(0,1,xf)[:,None]
sp=np.concatenate([m[:s0-xf], m[s0-xf:s0]*(1-r)+m[s1-xf:s1]*r, m[s1:]])
# âncoras (vídeo -> trilha emendada)
A=[(4.867,beat(7.67)),(20.0,beat(22.91))]
rr=(A[1][1]-A[0][1])/(A[1][0]-A[0][0])
for t in [31.433,38.167,47.533,53.567,61.6]: A.append((t-(7/30 if t>40 else 0),beat(22.908+(t-20)*rr)))
A=[(0.0,A[0][1]-4.867*rr)]+A; A.append((64.767-7/30+0.2,A[-1][1]+(64.767+0.2-61.6)*rr))
json.dump(A,open(D+'ancoras3.json','w'))
out=[]; pre=0.03
for k,((t0,a),(t1,b)) in enumerate(zip(A,A[1:])):
    a2=a-pre if k>0 else a; b2=b-pre if k<len(A)-2 else b
    seg=sp[int(a2*SR):int(b2*SR)]; ratio=(b-a)/(t1-t0)
    seg.astype(np.float32).tofile(D+'seg.f32')
    o=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i',D+'seg.f32','-af',f'rubberband=tempo={ratio:.5f}:transients=crisp','-f','f32le','-'],capture_output=True).stdout
    o=np.frombuffer(o,np.float32).reshape(-1,2).copy()
    want=int(round(((t1-pre if k<len(A)-2 else t1)-(t0-pre if k>0 else t0))*SR))
    o=o[:want] if len(o)>=want else np.concatenate([o,np.zeros((want-len(o),2),np.float32)])
    f=int(0.004*SR); o[:f]*=np.linspace(0,1,f)[:,None]; o[-f:]*=np.linspace(1,0,f)[:,None]
    out.append(o); print(f'{t0:7.3f}->{t1:7.3f} razao {ratio:.4f}')
mus=np.concatenate(out)
mus.astype(np.float32).tofile(D+'mus.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',D+'mus.f32',D+'musica_sync3.wav'],check=True)
print('dur',len(mus)/SR)
# batidas no tempo do vídeo
inv=[]
for (t0,a),(t1,b) in zip(A,A[1:]):
    k0=int(np.ceil((a-ph)/P)); 
    while ph+k0*P<b: x=ph+k0*P; inv.append(t0+(x-a)*(t1-t0)/(b-a)); k0+=1
json.dump(inv,open(D+'batidas_video3.json','w'))
