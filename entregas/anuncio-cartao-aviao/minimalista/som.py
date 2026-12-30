# Som da versão minimalista: trilha dele (Curious Plucks, 6% mais lenta = 120 BPM) e poucos efeitos de memoria/sfx
import re,os,sys,numpy as np
aq=os.path.dirname(os.path.abspath(__file__)); src=open(aq+'/../filme/som.py').read()
src=src.replace('DUR=28.0','DUR=22.0').replace('os.path.dirname(os.path.abspath(__file__))',repr(aq+'/../filme'))
base=src[:src.index('# cabine\n')]; exec(base)                       # ev(), le(), bibliotecas
CL4='editorpro/Futurista_Click4.mp3'; CL7='editorpro/Futurista_Click7.mp3'
ev(CAR,4.0,-13,.2,.22); ev(CL4,4.12,-21,hp=300)                      # luz apaga
ev(SW,4.95,-20,hp=400); ev(PAP,5.15,-19)                            # tarja
ev(WF,8.35,-21,hp=300); ev(SW,8.75,-24,hp=400)                       # a janela vira sete
for i in range(7): ev(CL7 if i%2 else CL4,10.03+i,-17,pan=-.45+.15*i,hp=300); ev(PAP,10.12+i,-24,pan=-.2,vel=1.1+.04*i)
ev(CAR,17.0,-16,1.4,.22); ev(WF,17.35,-24,hp=300)                    # luz acende
ev(SW,18.55,-18,hp=400); ev(PAP,18.6,-14,vel=.8)                     # COMEÇAR
b=src.index('K=1.0602'); c=src.index("grava(fx_sem_ding+tr,'mix-trilha')"); bl=src[b:c]
bl=re.sub(r"trecho\(\.075.*?\n","trecho(.075,(0,0),8.2,.002,.35)\n",bl)
bl=re.sub(r"trecho\(14\.235.*?\n","trecho(14.235,(9.0,8.35),17.1,.35,.25)\n",bl)
bl=re.sub(r"trecho\(51\.10.*?\n","trecho(51.10,(18.6,16.95),22,.2,.12)\n",bl)
bl=bl.replace('ini=int(24.6*SR)','ini=int(18.5*SR)').replace('rms(fx)+3.5','rms(fx)+6')
exec(bl); g=src.index('def grava'); 
fim=np.ones(N); k=int(.5*SR); fim[-k:]=np.linspace(1,0,k)
exec(src[g:src.index("# ---------- trilha dele")]); grava(fx+tr,'mix-min')
