# corte v2: (início, fim) na gravação original e pausa colocada ANTES de cada trecho. Começos sempre no silêncio.
SEG=[(.655,4.40,.12),(19.90,23.30,.22),(23.335,27.76,.08),(29.80,32.68,.22),(32.86,36.50,.05),(36.79,39.86,.22),(40.07,42.80,.06),(42.97,46.14,.22),(46.30,50.15,.10),(50.50,51.055,.22),(52.405,55.02,.10),(55.16,58.51,.02),(79.91,82.70,.22),(83.20,85.68,.10)]
FIM=.36
O=[];t=0
for a,b,p in SEG: t+=p; O.append(t); t+=b-a
DUR=round((t+FIM)*30)/30
def S(x):      # tempo da gravação -> tempo do vídeo
    for (a,b,p),o in zip(SEG,O):
        if a-.25<=x<=b: return o+x-a
    raise ValueError(x)
CENA=[4.5,6.5333,19.5333,23.3333,27.7667,29.1333,29.8,36.5333,40,42.8333,46.3,50.2667,52.4,58.6333,79.9,83,89.2]
def quadros():
    r=[]
    for i in range(round(DUR*30)):
        t=(i+.5)/30; k=max([j for j,o in enumerate(O) if t>=o] or [0]); a,b,p=SEG[k]
        if t>O[k]+b-a and k+1<len(SEG) and t>O[k+1]-SEG[k+1][2]: k+=1; a,b,p=SEG[k]
        s=a+t-O[k]; lo=max([c for c in CENA if c<=a+.01] or [0]); hi=min(c for c in CENA if c>a+.2)
        # trecho pode atravessar cortes que já existiam na gravação; só a pausa fica presa à mesma tomada
        f=int(s*30)
        if s<a: f=max(f,round(lo*30))
        if s>b: f=min(f,min(round(c*30) for c in CENA if c>b-.1)-1)
        r.append(f)
    return r
if __name__=='__main__': print(DUR,[round(o,2) for o in O])
