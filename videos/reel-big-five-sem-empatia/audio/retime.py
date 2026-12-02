# Ajusta as pausas da narração (take único, sem emendar tomadas) e gera o tempo de cada palavra.
# Cortes e inserções só dentro de silêncio; nenhuma fala é acelerada.
import json, re, subprocess, sys, wave, difflib
import numpy as np

RAW = 'narr_raw.wav'
WORDS = json.load(open('words.json', encoding='utf-8'))
LINES = [
    ['L1', ['Dizem que borderline não tem empatia.', 'Olha o que um café derramado mostra.']],
    ['L2', ['Você esbarra na xícara.', 'O café vai na blusa da colega.']],
    ['L3', ['Seu rosto queima.', 'Vergonha e medo sobem juntos.']],
    ['L4', ['No Big Five, esse é o primeiro traço:', 'emoção negativa lá no alto.']],
    ['L5', ['A colega sorri e diz que está tudo bem.', 'Você não acredita.', 'Tem certeza de que agora ela te despreza.']],
    ['L6', ['Segundo traço:', 'confiança baixa nos outros.']],
    ['L7', ['Antes de pensar, você já está limpando.', 'E a mancha aumenta.']],
    ['L8', ['Terceiro traço:', 'pouco tempo entre sentir e agir.']],
    ['L9', ['Agora troque a pessoa.', 'Mesma copa, mesma colega.']],
    ['L10', ['Aqui, vergonha e medo quase não sobem.', 'E o que a colega sente não pesa.']],
    ['L11', ['O café cai igual.', 'A colega diz que está tudo bem.', 'Assunto encerrado.']],
    ['L12', ['O que separa as duas pessoas é a emoção', 'e o quanto o outro pesa.']],
    ['L13', ['Nas duas cenas, a blusa continuou manchada.']],
    ['L14', ['Quem perde o sono por uma mancha', 'se importa.']],
    ['L15', ['Manda pra quem você quer que entenda.']],
]
LONG = {'L8': 2.3, 'L11': 2.2}      # pausa longa depois destas linhas (texto na tela, sem voz)
GAP_MAX = 0.36                       # pausa máxima entre frases
KEEP_A, KEEP_B = 0.20, 0.16          # silêncio mantido depois da fala e antes da fala seguinte
LEAD = 0.07

norm = lambda w: re.sub(r'[.,:?!]', '', w.lower())

# ---- áudio
w = wave.open(RAW, 'rb'); sr = w.getframerate(); ch = w.getnchannels(); n = w.getnframes()
x = np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1, ch).astype(np.float32) / 32768.0; w.close()
dur = n / sr
out = subprocess.run(['ffmpeg', '-hide_banner', '-i', RAW, '-af', 'silencedetect=noise=-45dB:d=0.15', '-f', 'null', '-'], capture_output=True, text=True).stderr
ss = [float(v) for v in re.findall(r'silence_start: ([\d.]+)', out)]
se = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', out)]
if len(se) < len(ss): se.append(dur)
SIL = list(zip(ss, se))

# ---- alinhar palavras do roteiro com as do Whisper
script = []
for lid, sents in LINES:
    for i, s in enumerate(sents):
        for k, wd in enumerate(s.split(' ')):
            script.append({'sid': f'{lid}.{i+1}', 'lid': lid, 'k': k, 'w': wd})
a = [norm(o['w']) for o in script]; b = [norm(o[0]) for o in WORDS]
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
        for d in range(i2 - i1):
            script[i1 + d]['s'], script[i1 + d]['e'] = WORDS[j1 + d][1], WORDS[j1 + d][2]
    elif tag in ('replace', 'delete'):
        # divide o intervalo do Whisper pelas palavras do roteiro
        t0 = WORDS[j1][1] if j1 < len(WORDS) else dur
        t1 = WORDS[j2 - 1][2] if j2 > j1 else t0
        for d in range(i2 - i1):
            script[i1 + d]['s'] = t0 + (t1 - t0) * d / (i2 - i1); script[i1 + d]['e'] = t0 + (t1 - t0) * (d + 1) / (i2 - i1)
        print('AVISO alinhamento', tag, a[i1:i2], b[j1:j2])
    elif tag == 'insert':
        print('AVISO palavra a mais na fala', b[j1:j2])
assert all('s' in o for o in script), 'palavra sem tempo'
# palavra não começa nem termina dentro de silêncio
for o in script:
    for s0, s1 in SIL:
        if s0 <= o['s'] < s1 and o['e'] > s1 - 0.01: o['s'] = s1
        if s0 < o['e'] <= s1 and o['s'] < s0 + 0.01: o['e'] = s0
    if o['e'] <= o['s']: o['e'] = o['s'] + 0.08

# ---- lista de edições dentro dos silêncios
last_of_line = {}
for o in script: last_of_line[o['lid']] = o
edits = []  # (posição, delta) delta<0 corta, delta>0 insere
for s0, s1 in SIL:
    d = s1 - s0
    if s0 <= 0.001:                       # silêncio inicial
        if d > LEAD: edits.append((0.0, -(d - LEAD)))
        continue
    if s1 >= dur - 0.001: continue
    target = None
    for lid, g in LONG.items():
        if abs(last_of_line[lid]['e'] - s0) < 0.25: target = g
    if target is None:
        if d > GAP_MAX: edits.append((s0 + KEEP_A, -(d - GAP_MAX)))
    else:
        if target > d: edits.append((s0 + d / 2, target - d))
        elif d > target: edits.append((s0 + KEEP_A, -(d - target)))
edits.sort()

def newt(t):
    v = t
    for pos, dl in edits:
        if dl < 0:
            if t >= pos - dl: v += dl
            elif t > pos: v -= (t - pos)
        else:
            if t >= pos: v += dl
    return v

# ---- monta o áudio novo
parts = []; cur = 0
for pos, dl in edits:
    p = int(round(pos * sr))
    if dl < 0:
        parts.append(x[cur:p]); cur = p + int(round(-dl * sr))
    else:
        parts.append(x[cur:p]); parts.append(np.zeros((int(round(dl * sr)), ch), dtype=np.float32)); cur = p
parts.append(x[cur:])
y = np.concatenate(parts)
# rampas curtas nas emendas não são necessárias: todos os pontos ficam em silêncio abaixo de -45 dB
wv = wave.open('narr_edit.wav', 'wb'); wv.setnchannels(ch); wv.setsampwidth(2); wv.setframerate(sr)
wv.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); wv.close()

# ---- confere que nenhuma edição encosta em fala
for pos, dl in edits:
    if dl < 0:
        seg = x[int(pos * sr):int((pos - dl) * sr)]
        pk = 20 * np.log10(np.abs(seg).max() + 1e-9)
        assert pk < -40, ('corte com som', pos, dl, pk)
print('edições', [(round(p, 2), round(d, 2)) for p, d in edits])
print('duração', round(dur, 2), '->', round(len(y) / sr, 2))

T = {}
for o in script:
    T.setdefault(o['sid'], []).append([round(newt(o['s']), 3), round(newt(o['e']), 3)])
open('../build/timing.js', 'w', encoding='utf-8').write('// Tempo medido da narração (voz clonada, take único a219e5c5), depois do ajuste de pausas.\nwindow.TIMING = ' + json.dumps(T) + ';\n')
for lid, sents in LINES:
    print(lid, [(round(T[f'{lid}.{i+1}'][0][0], 2), round(T[f'{lid}.{i+1}'][-1][1], 2)) for i in range(len(sents))])
