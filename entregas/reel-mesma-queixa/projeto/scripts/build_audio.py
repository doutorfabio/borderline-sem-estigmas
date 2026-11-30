# Monta voz + SFX em faixas separadas (48 kHz estéreo, 18,533 s), com ducking de 6 dB e master em -14 LUFS
import soundfile as sf, numpy as np, subprocess, re, json, sys
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly
W="/tmp/claude-0/-workspace-borderline-sem-estigmas/862dc1af-388f-517b-9cad-56c1c8a3efa8/scratchpad/"
SR=48000; DUR=556/30; N=int(round(DUR*SR))
CUT=[101/30,189/30,280/30,409/30]   # cortes na linha do tempo de 30 fps
T_L1=409/30; T_L2=433/30            # entradas das duas linhas finais
db=lambda x:10**(x/20)
def load(p):
    a,sr=sf.read(p,always_2d=True); assert sr==SR; 
    return a if a.shape[1]==2 else np.repeat(a,2,axis=1)
def place(dst,x,t,g=1.0):
    i=int(round(t*SR)); n=min(len(x),N-i); dst[i:i+n]+=x[:n]*g
def fade(x,fi=0.003,fo=0.003):
    x=x.copy(); a=int(fi*SR); b=int(fo*SR)
    if a: x[:a]*=np.linspace(0,1,a)[:,None]
    if b: x[-b:]*=np.linspace(1,0,b)[:,None]
    return x
pk=lambda x:20*np.log10(np.abs(x).max()+1e-12); rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-12)

# ---------- voz original ----------
o=load(W+"work/orig48.wav"); voz=np.zeros((N,2)); voz[:len(o)]=o
e=int(len(o)); voz[e-int(0.1*SR):e]*=np.linspace(1,0,int(0.1*SR))[:,None]
# passa-baixa 600 Hz só na cena do sofá (troca seca no corte, 4 ms de costura)
lp=sosfilt(butter(4,600,fs=SR,output="sos"),voz,axis=0)
i=int(CUT[3]*SR); x=int(0.004*SR); m=np.zeros(N); m[i:]=1; m[i-x:i]=np.linspace(0,1,x)
voz=voz*(1-m)[:,None]+lp*m[:,None]

# ---------- envelope de fala para o ducking ----------
mono=o.mean(axis=1); h=int(0.02*SR)
r=np.array([np.sqrt((mono[k:k+h]**2).mean()) for k in range(0,len(mono)-h,h)])
act=(20*np.log10(r+1e-9)>-34).astype(float); act[int(CUT[3]/0.02)-2:]=0     # sem fala no sofá
g=np.zeros(len(act)); cur=0.0
for k,a in enumerate(act):
    tau=0.04 if a>cur else 0.25
    cur+= (a-cur)*(1-np.exp(-0.02/tau)); g[k]=cur
duck=np.ones(N); gi=np.interp(np.arange(N)/SR,(np.arange(len(g))+0.5)*0.02,g,right=0); duck=db(-6.0*gi)
falas=[]; on=None
for k,a in enumerate(act):
    if a and on is None: on=k*0.02
    if not a and on is not None:
        if falas and on-falas[-1][1]<0.15: falas[-1][1]=k*0.02
        else: falas.append([on,k*0.02])
        on=None
print("trechos de fala:",[(round(a,2),round(b,2)) for a,b in falas if b-a>0.1])

# ---------- relógio: contínuo nas três visitas, para seco no corte da mãe ----------
rel=load(W+"sfx_dl/relogio.wav")[:int(CUT[2]*SR)]
rel=rel*db(-28-pk(rel)); rel=fade(rel,0,0.004)
T_rel=np.zeros((N,2)); place(T_rel,rel,0)
mm=np.abs(rel.mean(axis=1)); hop=int(0.01*SR); env=np.array([mm[k:k+hop].max() for k in range(0,len(mm),hop)])
ticks=[round(k*0.01,2) for k in range(1,len(env)) if env[k]>db(-40) and env[k-1]<=db(-40) and (k<5 or env[k-5:k-1].max()<=db(-40))]
print("tiques em:",ticks)

# ---------- papel: uma vez por entrega, da descida até o papel parar ----------
pap=load(W+"sfx_dl/papel.wav"); T_pap=np.zeros((N,2)); ev_pap=[]
for (t0,t1),ratio,gd in zip([(1.125,1.625),(4.375,4.750),(7.292,7.792)],[(1,1),(26,25),(24,25)],[0,-0.5,0.5]):
    x=resample_poly(pap,ratio[0],ratio[1],axis=0) if ratio!=(1,1) else pap
    ini=t0-0.05; n=int((t1+0.04-ini)*SR); x=fade(x[:n],0.002,0.09); x=x*db(-18-6+gd-pk(x))   # -18 dBFS com 6 dB de ducking fixo: as três entregas caem em cima da fala
    place(T_pap,x,ini); ev_pap.append((round(ini,2),round(ini+n/SR,2)))

# ---------- chuva: só na visita 3, entra e sai no corte ----------
ch=load(W+"sfx_dl/chuva.wav"); a=int(20*SR); n=int((CUT[2]-CUT[1])*SR); ch=ch[a:a+n]
ch=fade(ch*db(-30-rms(ch)),0.003,0.003); T_ch=np.zeros((N,2)); place(T_ch,ch,CUT[1])

# ---------- zumbido grave: do corte do sofá até o fim ----------
zu=load(W+"sfx_dl/zumbido.wav"); a=int(30*SR); n=N-int(CUT[3]*SR); zu=zu[a:a+n]
zu=fade(zu*db(-27-rms(zu)),0.003,0.20); T_zu=np.zeros((N,2)); place(T_zu,zu,CUT[3])

# ---------- impacto grave e seco: um por linha do texto final ----------
im=load(W+"sfx_dl/impacto.wav")
oit=resample_poly(im,1,2,axis=0)                       # uma oitava acima, para aparecer em alto-falante de celular
L=int(0.70*SR); y=np.zeros((L,2)); y+=im[:L]; k=min(L,len(oit)); y[:k]+=0.8*oit[:k]
y=np.tanh(2.2*y/np.abs(y).max())                        # satura de leve: cria harmônicos
t=np.arange(L)/SR; y*=np.where(t<0.30,1.0,np.exp(-(t-0.30)/0.10))[:,None]; y=fade(y,0.001,0.03)
y=sosfiltfilt(butter(2,30,btype="high",fs=SR,output="sos"),y,axis=0)
F=np.abs(np.fft.rfft(y.mean(axis=1)))**2; fr=np.fft.rfftfreq(L,1/SR)
print("impacto: energia <60 Hz %.0f%%, 60-250 Hz %.0f%%, >250 Hz %.0f%%"%tuple(100*F[(fr>=a)&(fr<b)].sum()/F.sum() for a,b in [(0,60),(60,250),(250,24000)]))
T_im=np.zeros((N,2)); place(T_im,y*db(-14-pk(y)),T_L1); place(T_im,y*db(-12-pk(y)),T_L2)

# ---------- ducking nas faixas que convivem com a fala ----------
for T in (T_rel,T_ch): T*=duck[:,None]

# ---------- ganho da voz até o master dar -14 LUFS ----------
def lufs(p):
    out=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
    s=out[out.rfind("Summary"):]; return float(re.search(r"I:\s+(-?[\d.]+)",s).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+)",s).group(1))
gv=4.8
for it in range(5):
    sf.write(W+"work/_v.wav",voz*db(gv),SR,subtype="FLOAT")
    subprocess.run(["ffmpeg","-v","error","-y","-i",W+"work/_v.wav","-af","alimiter=limit=0.76:attack=3:release=60:level=false:asc=1,aresample=48000","-c:a","pcm_f32le",W+"work/_vl.wav"],check=True)
    vl=load(W+"work/_vl.wav")[:N]
    mix=vl+T_rel+T_pap+T_ch+T_zu+T_im
    sf.write(W+"work/_mix.wav",mix,SR,subtype="PCM_24"); I,TP=lufs(W+"work/_mix.wav"); print("iter",it,"ganho voz %.2f dB -> %.2f LUFS, pico real %.2f dBTP"%(gv,I,TP))
    if abs(I+14)<0.05: break
    gv+=(-14-I)
O=W+"work/out/"
for nome,T in [("voz_original",vl),("relogio",T_rel),("papel",T_pap),("chuva",T_ch),("zumbido",T_zu),("impactos",T_im)]:
    sf.write(O+"sfx/"+nome+".wav",T,SR,subtype="PCM_24")
sf.write(O+"master.wav",mix,SR,subtype="PCM_24")
# medições
def seg(T,a,b): return T[int(a*SR):int(b*SR)]
print("voz: rms nas falas %.1f dBFS"%rms(np.concatenate([seg(vl,a,b) for a,b in falas if b-a>0.1])))
print("relógio: pico sem ducking %.1f, com ducking %.1f dBFS"%(pk(rel),pk(seg(T_rel,1.2,3.0))))
print("papel: picos %s dBFS"%[round(pk(seg(T_pap,a,b)),1) for a,b in ev_pap], ev_pap)
print("chuva: rms %.1f dBFS"%rms(seg(T_ch,CUT[1],CUT[2])))
print("zumbido: rms %.1f dBFS"%rms(seg(T_zu,CUT[3]+0.1,DUR-0.3)))
print("impactos: picos %.1f e %.1f dBFS"%(pk(seg(T_im,T_L1,T_L1+0.7)),pk(seg(T_im,T_L2,T_L2+0.7))))
print("mãe (ambiente entre as falas, 11.15-11.65): %.1f dBFS; visita 3 mesmo tipo de pausa (6.35-6.95): %.1f dBFS"%(rms(seg(mix,11.15,11.65)),rms(seg(mix,6.35,6.95))))
sob=[]
for a,b in falas:
    if b-a>0.1: sob.append(rms(seg(vl,a,b))-rms(seg(T_rel+T_pap+T_ch,a,b)))
print("voz acima dos SFX em cada fala (dB):",[round(s,1) for s in sob])
json.dump({"cortes":CUT,"linha1":T_L1,"linha2":T_L2,"tiques":ticks,"papel":ev_pap,"falas":[(round(a,2),round(b,2)) for a,b in falas if b-a>0.1],"ganho_voz_db":gv,"lufs":I,"tp":TP},open(O+"tempos_audio.json","w"))
