import json,unicodedata
W=json.load(open('words.json'))
W[22]['s']=15.95  # whisper esticou o "O"; fala começa em 15,95 (RMS)
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if c.isalnum())
# (indice inicial, texto, y, tipo)
C=[(7,"*EXEMPLAR.",1368,"hero"),(8,"NUNCA FALTOU.",1368,""),
(12,"REFERÊNCIAS.",1368,""),(13,"A *TOALHA,/O PRATO/E A TORNEIRA.",1368,""),
(22,"O NOSSO/*DOMINGO?",1368,""),(25,"*INTEIRO?",1432,"hero"),
(27,"JANTA, SOFÁ/E O CONTROLE REMOTO.",1452,""),
(33,"E VOCÊS/*CONTRATAM.",1368,""),
(38,"*7 *DIAS/PARA APRENDER A/*NEGOCIAR/O CONTRATO.",1312,"")]
F=[(6,"PONTUALIDADE?",6.45),(10,"EXPERIÊNCIA ANTERIOR?",12.45),(20,"PRETENSÃO SALARIAL?",16.8667),(26,"BENEFÍCIOS.",20.73)]
alias={'7':'sete'}
chunks=[]
for i,txt,y,kind in C:
    lines=[]
    for ln in txt.split('/'):
        L=[]
        for tok in ln.split():
            hl=tok.startswith('*');t=tok.lstrip('*')
            assert alias.get(t,norm(t))==norm(W[i]['w']),(t,W[i]['w'])
            L.append({'w':t,'s':W[i]['s'],'hl':hl});i+=1
        M=[]
        for x in L:
            if M and x['hl'] and M[-1]['hl']: M[-1]['w']+='\u00a0'+x['w']
            else: M.append(x)
        lines.append(M)
    chunks.append({'lines':lines,'y':y,'hero':kind=='hero','t0':lines[0][0]['s'],'e':W[i-1]['e']})
for a,b in zip(chunks,chunks[1:]): a['t1']=min(b['t0']-0.02,a['e']+0.9)
chunks[-1]['t1']=28.2
for c in chunks:
    if c['t0']>16.9 and c['t0']<17.1: c['t1']=17.8667
    if c['t0']>18.5 and c['t0']<18.6: c['t1']=20.7333
    if c['t0']>21.9 and c['t0']<22.1: c['t1']=23.40
fields=[]
for i,txt,t1 in F:
    ws=[]
    for tok in txt.split():
        assert norm(tok)==norm(W[i]['w']);ws.append({'w':tok,'s':W[i]['s']});i+=1
    fields.append({'ws':ws,'t0':ws[0]['s']-0.05,'t1':t1})
json.dump({'chunks':chunks,'fields':fields},open('data.js','w'),ensure_ascii=False)
s=open('data.js').read();open('data.js','w').write('window.DATA='+s)
print(len(chunks),len(fields))
