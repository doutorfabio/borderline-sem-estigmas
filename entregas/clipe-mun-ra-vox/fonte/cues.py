import json
R=json.load(open('w/al.json'));LN={}
for r in R: LN.setdefault(r['l']+1,[]).append(r)
# linha: [(n de palavras, ingles)]
EN={1:[(4,"Leblon girl, cherry red lips")],2:[(7,"Seen with Jow, training in the square")] ,3:[(5,"Sabota, Canão calls you on the sound")],
4:[(8,"Peace to every brother in every hood")],5:[(3,"Sabotage, brother Anísio")],6:[(5,"I see the evil, check it, break it down")],
7:[(6,"One white, one Black, united")],8:[(5,"An answer that shuts the fools up")],9:[(3,"I see it, I seize it"),(2,"world on its knees")],
10:[(3,"I earn it, I ease up"),(5,"peace for my kids")],11:[(3,"Keep it decent, respectfully"),(6,"I keep moving forward, like this")],
12:[(2,"Reformed outlaw"),(3,"straight outta Brooklin")],13:[(3,"I'm no Mumm-Ra"),(7,"but I got pit bulls riding for me")],
14:[(4,"Till that day comes"),(5,"freedom now for my little brothers")],15:[(1,"I held it down"),(7,"a little green on my mind, OK")],
16:[(2,"Never slipped"),(6,"put in the work, gave it my all")],17:[(3,"I know the people"),(4,"from São Paulo, Rio, Belo Horizonte"),(2,"Baixada, Porto")],
18:[(3,"I'm Gavião Fiel"),(3,"crazy from the start")],19:[(2,"Nobody's fool"),(4,"I don't fight over a game"),(4,"I'm fire against fire")],
20:[(4,"Better to have a family"),(5,"and some cash in your pocket")],21:[(3,"Fear, maybe no job"),(2,"suffering, sorrow")],
22:[(3,"It'll be too much"),(4,"a life with no peace")],23:[(2,"Paying the price"),(5,"streets full of hustles and haters")],
24:[(2,"One lighter"),(5,"the road map of a whorehouse"),(3,"that's Brazil")],25:[(3,"Brazilians slipped inside"),(4,"and the doors slammed shut")],
26:[(4,"If you rhyme, you're here"),(6,"if you don't, clap for the opponent")],27:[(3,"Like Jagunço, Chabu"),(3,"Neguim, until then")],
28:[(2,"Freedom now"),(5,"for Nu and Baiano")],29:[(5,"Catch the drift, rascals")],30:[(5,"Suckers strapped up on the hill")],
31:[(6,"Word is they'll shoot on sight")],32:[(6,"If it pops off, no one's calling for help")]}
OFF=json.load(open('w/off.json')) if __import__('os').path.exists('w/off.json') else -.05
C=[]
for l in sorted(EN):
    w=LN[l];n=sum(q for q,_ in EN[l]);k=0
    if n!=len(w): print('CONTAGEM',l,n,len(w))
    for q,en in EN[l]:
        g=w[k:k+q];k+=q
        C.append(dict(l=l,en=en,ws=[(r['w'],r['a']+OFF) for r in g],a=g[0]['a']+OFF,b=g[-1]['b']))
for i,c in enumerate(C): c['fim']=min(C[i+1]['a'],c['b']+1.0) if i+1<len(C) else 71.7
C[0]['a0']=0
if __name__=='__main__':
    for c in C:
        d=c['fim']-c['a'];s=' '.join(x for x,_ in c['ws']);print('%5.2f %.2fs %2d'%(c['a'],d,len(c['en'])),s,'|',c['en'],'  <<<' if len(c['en'])/d>24 else '')
