# python3 som.py saida.wav : voz com pausas encurtadas + efeitos da biblioteca memoria/sfx
import sys,subprocess,numpy as np
from tempo import CORTES,K
SR=48000; N=SR*30; SFX='../../../memoria/sfx/editorpro/'
def le(f,af='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
def grava(x,f,af='anull'): subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',af,'-c:a','pcm_f32le',f],input=x.astype(np.float32).tobytes(),check=True)
def lufs(f): return float([l for l in subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr.split('\n') if ' I:' in l][0].split()[1])
if __name__=='__main__':
    v=le('../audio/voz-original.wav'); ps=[]; a=0; fd=int(.006*SR)
    for x,y in CORTES+[(len(v)/SR,0)]:
        if x<=a: a=y; continue
        p=v[int(a*SR):int(x*SR)].copy(); r=np.linspace(0,1,fd)[:,None]; p[:fd]*=r; p[-fd:]*=r[::-1]; ps.append(p); a=y
    v=np.concatenate(ps); voz=np.zeros((N,2),np.float32); voz[:len(v)]=v
    fx=np.zeros((N,2),np.float32)
    def poe(n,t,db,corte=1.4):
        s=le(SFX+n,'highpass=f=150')[:int(corte*SR)]; s[-2400:]*=np.linspace(1,0,2400)[:,None]; k=abs(s).max(1).argmax() if 'Whoosh' in n else 0
        s*=10**(db/20)/abs(s).max(); i=max(0,int(t*SR)-k); fx[i:i+len(s)]+=s[:N-i]
    for j,k in enumerate(('a_','A','no','diga','depois','essa')): poe(('Whoosh_Swipe9.mp3','Whoosh_Fino6.mp3')[j%2],K[k]-.02,-23)
    for k in ('grito','calma','briga','auge','aqui','volte','dia','sete'): poe('Futurista_Click4.mp3',K[k]-.04,-27,.8)
    np.save(sys.argv[1]+'.fx.npy',fx)
    g=0; grava(voz,sys.argv[1]); g=-14-lufs(sys.argv[1])
    for _ in range(3):   # ganho linear + limitador só nos picos
        grava(voz*10**(g/20),sys.argv[1],'aresample=192000,alimiter=limit=0.80:level=false:attack=3:release=80,aresample=48000'); g+=-14-lufs(sys.argv[1])
    vz=le(sys.argv[1]); grava(vz+fx,sys.argv[1]); print('ganho',round(g,1),'LUFS',lufs(sys.argv[1]),'fim da fala',round(len(v)/SR,2))
