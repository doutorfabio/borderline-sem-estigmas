import subprocess,numpy as np,wave
from film import ini,CE,FIMC,N,TI,TP,BT
SR=48000;S='/workspace/borderline-sem-estigmas/memoria/sfx/';L=int(N/30*SR);mix=np.zeros((L,2))
_={}
def ar(f,a=0,d=None,hp=150):
    k=(f,a,d,hp)
    if k not in _:
        c=['ffmpeg','-v','error','-nostdin','-ss',str(a)]+(['-t',str(d)] if d else [])+['-i',S+f,'-af',f'highpass=f={hp},highpass=f={hp}','-ac','2','-ar',str(SR),'-f','f32le','-']
        _[k]=np.frombuffer(subprocess.run(c,stdout=-1,check=True).stdout,np.float32).reshape(-1,2).astype(float)
    return _[k]
def poe(q,x,db,pico=True,fo=.05):
    """alinha o pico do som ao quadro q"""
    x=x/np.abs(x).max()*10**(db/20);p=int(np.abs(x).max(1).argmax()) if pico else 0
    n=int(fo*SR);x=x.copy();x[-n:]*=np.linspace(1,0,n)[:,None];o=int(q/30*SR)-p
    if o<0:x=x[-o:];o=0
    e=min(L,o+len(x));mix[o:e]+=x[:e-o]
def cama(f,q0,q1,db,hp):
    x=ar(f,0,None,hp);n=int((q1-q0)/30*SR);x=np.tile(x,(n//len(x)+1,1))[:n];x=x/np.sqrt((x**2).mean())*10**(db/20)
    k=int(.35*SR);e=np.ones(n);e[:k]=np.linspace(0,1,k);e[-k:]=np.linspace(1,0,k);o=int(q0/30*SR);mix[o:o+n]+=x*e[:,None]
SW,FI,C4,C7,PO='editorpro/Whoosh_Swipe9.mp3','editorpro/Whoosh_Fino6.mp3','editorpro/Futurista_Click4.mp3','editorpro/Futurista_Click7.mp3','editorpro/HUD_Pop-Up2.mp3'
cama('editorpro/Ambiente_Sala_de_Espera2.mp3',0,ini[6]+8,-34,120)
cama('editorpro/Ambiente_Abafado.mp3',ini[6]-6,FIMC,-33,90)
CAR='gerados/Carimbo_tipografico_papel.mp3'
for n in (2,3,8,10):poe(ini[n],ar(C7),-20)
poe(ini[2]+5,ar(C4),-17)                       # E você?
poe(ini[3]+37,ar(CAR,1.35,.4),-11)             # carimbo encosta
poe(ini[4]+22,ar(FI),-17)                      # filha levanta
poe(ini[6],ar(SW),-14)
poe(ini[7],ar('gerados/Papel_na_mesa_grave.mp3',0,None,200),-15)
poe(ini[9],ar(FI),-15);poe(ini[11],ar(SW),-15)
poe(ini[11]+22,ar(C4),-19)
poe(FIMC-1,ar(SW),-12);poe(FIMC+3,ar(CAR,2.55,.4),-13)
for q in range(7):poe(FIMC+TI+q*TP,ar(C4),-18+q*.6)
poe(FIMC+BT+3,ar(PO),-13)
k=int(.12*SR);mix[-k:]*=np.linspace(1,0,k)[:,None]
mix*=10**(6/20)
print('pico',20*np.log10(np.abs(mix).max()))
w=wave.open('som.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes());w.close()
