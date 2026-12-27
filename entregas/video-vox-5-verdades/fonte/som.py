import subprocess,numpy as np
from scipy.io import wavfile
B='/workspace/borderline-sem-estigmas/memoria/sfx/editorpro/';R=48000;D=34.0;mix=np.zeros((int(R*D),2),np.float32)
def le(f,flt='anull'):return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-af',flt,'-ac','2','-ar',str(R),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2).copy()
def poe(n,t,db,dur=None):
    a=le(B+n+'.mp3','highpass=f=140');a/=np.abs(a).max()
    if dur:a=a[:int(dur*R)];k=int(.05*R);a[-k:]*=np.linspace(1,0,k)[:,None]
    i=max(0,int(t*R));a=a[:len(mix)-i];mix[i:i+len(a)]+=a*10**(db/20)
for t in(2.98,8.24,14.66,18.10,26.22,30.02):poe('Whoosh_Fino6',t-.30,-24);poe('Impacto_Hit6',t+.05,-30,.6)
for t in(4.0,4.4,9.04,9.32,15.44,19.02,19.32,23.5,23.97,27.12,27.82,30.1,30.5):poe('Shutter_Vintage4',t,-31,.35)
for t in(1.18,5.6,9.98,13.32,16.5,24.92,28.72,30.9):poe('Whoosh_Swipe9',t-.05,-31)
for t in(18.8,19.75,20.45):poe('HUD_Pop-Up2',t,-31)
v=le('nar.wav')
k=int(.08*R);v[-k:]*=np.linspace(1,0,k)[:,None];v/=np.abs(v).max();v*=.7;mix[:len(v)]+=v
wavfile.write('mix0.wav',R,mix)
