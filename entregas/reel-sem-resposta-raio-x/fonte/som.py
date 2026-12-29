import numpy as np,soundfile as sf,subprocess,sys,io
SR=48000;B='/workspace/borderline-sem-estigmas/memoria/sfx/'
def ld(p,ar=SR):
    o=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(ar),'-'],capture_output=True).stdout;return np.frombuffer(o,np.float32).reshape(-1,2).copy()
def fx(n,db,dur=1.2):
    x=ld(B+n);a=np.abs(x).max(1);i=max(0,np.argmax(a>a.max()*.05)-200);x=x[i:i+int(dur*SR)];f=int(.12*SR);x[-f:]*=np.linspace(1,0,f)[:,None] if len(x)>f else 1
    return x/np.abs(x).max()*10**(db/20)
W='editorpro/Whoosh_Fino6.mp3';WA='editorpro/Whoosh_Abafado.mp3';SW='editorpro/Whoosh_Swipe9.mp3';C='gerados/Carimbo_tipografico_papel.mp3';PA='gerados/Papel_na_mesa_grave.mp3';HIT='editorpro/Impacto_Hit6.mp3';TV='gerados/TV_CRT_desligando.mp3';UI='editorpro/UI_Interface6.mp3';POP='editorpro/HUD_Pop-Up2.mp3';TIC='gerados/Relogio_tique_seco.mp3';SH='editorpro/Shutter_Camera2.mp3';RV='editorpro/Riser_Reverso.mp3';GL='editorpro/Glitch_01.wav';WG='editorpro/Whoosh_Abafado_Grave.mp3'
v=sys.argv[1]
if v=='1':
    m=ld('../ref2/tr.wav');T=44.5
    E=[(3.38,PA,-15),(4.45,W,-22),(5.62,PA,-15),(5.75,WA,-20),(6.9,SW,-18)]+[(7.55+i*.09,C,-24,.12) for i in range(4)]+[(8.72,HIT,-14),(9.33,W,-20)]+[(12.05+i*.09,C,-24,.12) for i in range(5)]+[(13.28,SW,-17),(14.08,HIT,-17),(15.08,W,-20),(16.8,PA,-16),(18.34,C,-15),(19.06,C,-15),(20.25,W,-21),(22.1,PA,-17),(22.95,SW,-20),(24.6,C,-12),(24.68,HIT,-17),(26,SH,-17),(26.22,PA,-19),(28.7,W,-20),(29.31,PA,-19,.3),(29.66,PA,-19,.3),(29.86,PA,-19,.3),(30.11,PA,-17,.4)]+[(33.3+i*.09,C,-24,.12) for i in range(3)]+[(33.75,SW,-19),(34.25,W,-21),(35.3,WA,-18),(36.95,WG,-18),(37.3,C,-16),(37.76,HIT,-13),(38.9,W,-21),(40.6,PA,-13),(42.1,WA,-20),(43.02,C,-15),(43.45,PA,-18)]
else:
    V=ld('../sep/voz.wav');M=ld('../sep/musica.wav');T=42.7;n=int(T*SR);a=int(17.6*SR);b=int(42.7*SR)
    f=240;V1=V[:a].copy();V2=V[b:].copy();V1[-f:]*=np.linspace(1,0,f)[:,None];V2[:f]*=np.linspace(0,1,f)[:,None]
    m=np.zeros((n,2));vv=np.concatenate([V1,V2])[:n];m[:len(vv)]+=vv;m+=M[:n]*1.15
    E=[(0.0,TV,-26,.4),(4.7,UI,-20),(5.1,POP,-20,.5),(9.46,GL,-20,.5),(10.0,HIT,-14),(10.82,UI,-22),(12.68,POP,-19,.5),(13.6,WA,-21)]+[(14.95+i*.27,TIC,-20-i*.3,.2) for i in range(9)]+[(16.58,PA,-18),(17.95,UI,-22),(19.06,WG,-17),(21.44,TV,-12,1),(23,SH,-19),(24.35,SH,-19),(25.15,SH,-19),(25.88,HIT,-15),(26.72,UI,-22),(28.18,C,-13),(29.0,SW,-16),(30.76,WG,-15),(31.92,UI,-22),(33.3,POP,-22,.3)]+[(34.28+i*.115,POP,-24+i*.35,.25) for i in range(15)]+[(36.85,SW,-17),(37.12,C,-13),(37.5,SW,-19),(38.0,WA,-20)]
n=int(T*SR);o=np.zeros((n,2));o[:min(n,len(m))]+=m[:n]
for e in E:
    x=fx(e[1],e[2],*(e[3:]));i=int(e[0]*SR);x=x[:n-i];o[i:i+len(x)]+=x
f=int((.35 if v=='1' else .7)*SR);o[-f:]*=np.linspace(1,0,f)[:,None]
sf.write(f's{v}.wav',np.clip(o,-1.5,1.5).astype(np.float32),SR,subtype='FLOAT')
