import json,re
W=json.load(open('/tmp/claude-0/s/412388033064/scratchpad/v/words.json'))
ws=[]
for s in W:
    for x in s['words']:
        t=x['w'].strip()
        if x['s']<4.867: continue
        if t=='só' and 39.5<x['s']<40.3: continue
        if t=='esteja' and 37<x['s']<37.4: t='seja'
        ws.append([t,x['s'],x['e']])
C="""Avisa antes|de mudar|de plano|por favor|Porque se|pra você|foi só|um jantar|que adiou|pro outro dia|pra aquela pessoa|é a certeza|irrefutável|de que ela|não merece|ter ninguém|Quando você conta|antes|e já diz|o dia novo|a pessoa|não precisa mais|ficar adivinhando|O que será|que aconteceu?|Volte naquela conversa|que você disse|que ia deixar|pro outro dia|Adiar no meio|da briga é|uma boa opção|mas você tem|que cumprir depois|Se chega|no outro dia|e você finge|que nada aconteceu|a pessoa entende|que amanhã|quer dizer nunca|Na próxima briga|pode não aceitar|esperar|Puxa o assunto|você|nem que seja|dez minutos|Procura a pessoa|quando ela|tá bem|Muita gente some|quando a crise|passa|Às vezes|tá cansada|dá pra entender|Mas se você|só chega perto|na hora ruim|fica gravado|que só|tem você|quando ela|tá mal|Chama pra|um café|num dia|que não aconteceu|nada|Pedir desculpa|ajuda|mas quem|se machucou|volta só|a confiar|quando vê que|a mesma coisa|pequena|aconteceu de novo|Manda pra quem|você queria|que fizesse|uma dessas três""".split('|')
norm=lambda s: re.sub(r'[^\wÀ-ú?]','',s.lower()).replace('?','')
k=0; groups=[]
for c in C:
    n=len(c.split()); g=ws[k:k+n]
    assert [norm(w[0]) for w in g]==[norm(x) for x in c.split()], (c,[w[0] for w in g])
    groups.append((c,g)); k+=n
assert k==len(ws), (k,len(ws))
MOT=[(32.379,32.379+44/30),(46.597,46.597+71/30),(58.762,58.762+85/30)]
L=[]
for i,(c,g) in enumerate(groups):
    a=g[0][1]; nxt=groups[i+1][1][0][1] if i+1<len(groups) else 99
    b=nxt if nxt-g[-1][2]<0.5 else g[-1][2]+0.25
    b=min(b,64.5)
    a0,b0=a,b
    for m0,m1 in MOT:
        if a<m0<b: b=m0
        if a<m1<b: a=m1
        if m0<=a and b<=m1: b=a
    if (a,b)==(a0,b0) or b-a>=0.3: L.append([round(a,3),round(b,3),c])
    else: print('fora',c,round(a,2),round(b,2))
json.dump({'leg':L,'mot':MOT},open('/tmp/claude-0/s/412388033064/scratchpad/v/legendas.json','w'),ensure_ascii=False)
print(len(L),'ok', L[-3:])
