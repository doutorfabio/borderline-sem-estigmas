# Pausas encurtadas só dentro de silêncio medido (-45 dB). nt() leva o tempo da gravação para o tempo do vídeo.
SIL=[(0,.34,.14),(1.7245,2.6485,.5),(4.0445,5.2753,.55),(6.3906,7.5851,.7),(8.3527,9.4908,.45),(9.9473,11.0774,.45),(11.4145,12.75,.6),(14.0632,14.4867,.3),
 (15.5102,17.7853,.7),(18.7312,19.1747,.32),(21.0357,22.6423,.7),(23.5663,24.6563,.6),(25.0939,25.9255,.5),(27.14,27.7082,.5),(29.8906,31.0847,.7),(32.5211,32.9589,.32)]
CORTES=[]
for a,b,n in SIL:
    r=(b-a)-n
    if r>0: k=0. if a==0 else a+n*.5; CORTES.append((k,k+r))   # sobra metade da pausa de cada lado
def nt(t): return t-sum(min(max(t-a,0),b-a) for a,b in CORTES)
w=dict(dez=.36,quarenta=.85,noite=1.44,voce=2.66,pergunta=2.86,se=3.18,esta=3.34,tudo=3.64,bem=3.92,a_=5.29,resposta=5.52,vem=5.80,num=5.98,grito=6.16,
 v2=7.60,pede=7.78,calma=8.0,explica=9.50,prova=11.09,A=12.76,briga=12.98,sai=13.22,da=13.52,cozinha=13.66,e=14.49,chega=14.72,ao=15.04,quarto=15.2,
 no=17.80,auge=18.0,da2=18.2,crise=18.42,a2=19.19,pessoa=19.4,pode=19.58,ouvir=19.8,expl=20.1,como=20.48,ataque=20.75,
 diga=22.65,uma=22.82,frase=22.98,curta=23.24,eu=24.67,to=24.78,aqui=24.88,daqui=25.94,a3=26.18,pouco=26.32,a4=26.48,gente=26.6,conversa=26.74,
 depois=27.72,volte=28.66,e2=29.1,converse=29.34,essa=31.1,eh=31.5,a5=31.7,tarefa=31.8,do=32.12,dia=32.3,um=32.45,do2=32.97,prot=33.2,sete=33.89,dias=34.2,fim=34.6)
K={k:nt(v) for k,v in w.items()}
if __name__=='__main__':
    print({k:round(v,2) for k,v in K.items()})
