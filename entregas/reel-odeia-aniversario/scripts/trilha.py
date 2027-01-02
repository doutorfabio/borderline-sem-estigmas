import numpy as np,subprocess as sp,wave
SR=48000;N=int(48.5*SR);db=lambda d:10**(d/20)
rd=lambda p,f="anull":np.frombuffer(sp.run(f"ffmpeg -v error -i {p} -af {f} -f f32le -ac 2 -ar {SR} -",shell=True,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
m=rd('m.m4a','highpass=f=80,equalizer=f=1800:t=q:w=0.8:g=-3'); raw=rd('m.m4a'); v=rd('n.mp3')[:N]; v=np.vstack([v,np.zeros((N-len(v),2),np.float32)]); base=rd('mix0.wav')[:N]
def on(t,w=.35):   # ataque exato perto de t
    a=int((t-w)*SR);y=np.abs(raw[a:a+int(2*w*SR)]).mean(1);k=480;e=np.array([np.sqrt((y[i:i+k]**2).mean()) for i in range(0,len(y)-k,k//4)])
    d=e[4:]-e[:-4];return t-w+(int(d.argmax())+3)*k/4/SR
A=22.97;Z=68.51;print("ok",end=" ")
C1,C2=538/24,963/24            # transborda ; e faz diferenca perguntar
mu=np.zeros((N,2),np.float32);off=A-C1;print('inicio na faixa',round(off,3))
s=int(off*SR);c=int(C2*SR);x=int(.02*SR);f=int(.12*SR)
a=m[s:s+c].copy();a[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None];a[:x]*=np.linspace(0,1,x)[:,None];mu[:c]+=a
p=int((Z-.03)*SR);b=m[p:];b=b[:N-(c-int(.03*SR))].copy();b[:x]*=np.linspace(0,1,x)[:,None];q=c-int(.03*SR);mu[q:q+len(b)]+=b
k=int(.35*SR);mu[-k:]*=np.linspace(1,0,k)[:,None]
# nivel estavel: metade da diferenca entre partes fica
w=int(3*SR);env=np.sqrt(np.convolve((mu**2).mean(1),np.ones(w)/w,'same')+1e-7);ref=np.sqrt((mu**2).mean());mu*=((ref/env)**.55).clip(.5,2)[:,None]
e=np.convolve(np.abs(v).mean(1),np.ones(960)/960,'same');g=np.clip(e/.04,0,1);h=int(.35*SR);g=1-.3*np.convolve(g,np.ones(h)/h,'same');mu*=g[:,None]
r=lambda y:10*np.log10((y**2).mean()+1e-12)
act=e>.02;mu*=db(r(v[act])-13.5-r(mu[act]));print('voz',round(r(v[act]),1),'musica sob a voz',round(r(mu[act]),1))
for t in range(0,48,4): print(t,round(r(mu[t*SR:(t+4)*SR]),1),end=' | ')
y=base+mu;o=wave.open('mt0.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.clip(y*.8,-1,1)*32767).astype('<i2').tobytes());o.close()
