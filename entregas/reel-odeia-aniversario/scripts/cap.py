import json,re
W=json.load(open('n.json'))
W=[w for w in W if not (w['w']=='a' and w['s']>37)]
SIL=[(2.398,2.726),(3.337,3.565),(4.72,4.76),(5.579,5.891),(7.502,7.935),(9.33,9.46),(10.637,11.046),(12.356,12.669),(14.867,15.062),(15.65,16.052),(18.222,18.588),(20.453,20.821),(22.216,22.526),(23.325,23.667),(24.392,24.602),(25.54,25.869),(26.493,26.804),(27.87,28.223),(29.187,29.573),(31.541,31.931),(34.069,34.251),(36.618,37.05),(40.017,40.244),(43.585,43.934)]
# blocos: (linhas, x, y, tam, alinh, entrada)  *palavra* = tarja ; x,y = centro (ou borda esquerda)
B=[
("Tem gente que",500,655,62,'c','up'),
("odeia o próprio",500,655,62,'c','up'),
("*ANIVERSÁRIO*",500,1420,128,'c','pop'),
("Desde criança.",500,1440,80,'c','up'),
("E sempre ouviu|que era",500,1400,60,'c','up'),
("*FRESCURA*",500,1440,136,'c','pop'),
("^CRESCEU.^",500,1450,140,'c','pop'),
("O barulho|continuou o mesmo.",500,1310,62,'c','up'),
("^SOM ALTO,^",500,330,150,'c','left'),
("^LUZ FORTE,^",500,330,150,'c','right'),
("todo mundo|falando junto.",500,1450,60,'c','up'),
("O corpo entra em",500,1465,62,'c','up'),
("*PANE*",500,1462,86,'c','pop'),
("No trabalho",500,1390,62,'c','up'),
("ela sorri,",500,1390,76,'c','up'),
("concorda,",500,1390,76,'c','up'),
("responde.",500,1390,76,'c','up'),
("Embaixo da mesa,",500,1400,64,'c','up'),
("aperta as mãos",500,1400,64,'c','up'),
("^ATÉ DOER.^",500,1400,150,'c','pop'),
("Chega no carro",500,1330,62,'c','up'),
("e fica ali parada.",500,1330,62,'c','up'),
("Gastou tudo",500,1300,84,'c','left'),
("se segurando.",500,1300,62,'c','up'),
("Aí",500,520,64,'c','up'),
("^TRANSBORDA.^",500,470,158,'c','rise'),
("E alguém fala:",500,520,62,'c','up'),
("isso é",500,520,62,'c','up'),
("*BORDERLINE.*",500,520,142,'c','pop'),
("Às vezes é.",500,560,66,'c','up'),
("Às vezes é",500,560,66,'c','up'),
("*AUTISMO.*",500,560,136,'c','pop'),
("Um pede|^SILÊNCIO.^",80,660,58,'l','up'),
("O outro tem|^PAVOR^",575,520,58,'l','up'),
("de ver alguém|ir embora.",575,520,56,'l','up'),
("E tem mulher|que vive bem",500,1270,64,'c','up'),
("^NO MEIO DOS DOIS.^",500,1270,112,'c','pop'),
("Pra separar,",500,400,62,'c','up'),
("o profissional",500,400,62,'c','up'),
("volta na|^INFÂNCIA.^",500,420,64,'c','up'),
("Pergunta|pra família",500,1400,64,'c','up'),
("como ela era",500,1430,64,'c','up'),
("antes dos|*10 ANOS.*",500,1400,64,'c','up'),
("E faz diferença",500,1450,64,'c','up'),
("^PERGUNTAR^",500,1440,140,'c','pop'),
("o que está|incomodando,",500,1400,66,'c','up'),
("em vez de|mandar parar.",500,1400,60,'c','up'),
("Você já foi|chamada de",500,1400,62,'c','up'),
("*DRAMÁTICA*",500,1430,138,'c','pop'),
("por algo que|seu corpo",500,1400,62,'c','up'),
("^NÃO AGUENTAVA?^",500,1430,124,'c','up'),
]
from segs import SEG
cuts=[s[1]/24 for s in SEG if s[0]!="s11b"]+[1164/24]
def on(w):
    for a,b in SIL:
        if a-.12<=w['s']<b: return b
    return w['s']
k=0;OUT=[]
for txt,x,y,sz,al,en in B:
    L=[]
    if '^' not in txt and '*' not in txt or '|' in txt: sz=round(sz*1.12)
    for ln in txt.split('|'):
        st={'*':'tarja','^':'big'}.get(ln[0],'n'); ln=ln.strip('*^')
        ws=[]
        for t in ln.split():
            ws.append([t,on(W[k])]);
            if re.sub(r'\W','',t.lower())[:3]!=re.sub(r'\W','',W[k]['w'].lower())[:3]: print('dif',t,W[k]['w'])
            k+=1
        L.append((st,ws))
    OUT.append(dict(L=L,x=x,y=y,sz=sz,al=al,en=en,t0=L[0][1][0][1],end=W[k-1]['e']))
assert k==len(W),(k,len(W))
for i,o in enumerate(OUT):
    nx=OUT[i+1]['t0'] if i+1<len(OUT) else 48.5
    t1=min(nx,o['end']+.55) if i+1<len(OUT) else 48.5
    c=[c for c in cuts if c>o['t0']+.05]
    o['t1']=min(t1,c[0])
OUT[0]['t0']=0
for st,ws in OUT[0]['L'][:1]:
    for w in ws: w[1]=-1   # primeira linha ja no quadro 0
