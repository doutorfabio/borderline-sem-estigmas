# Monta páginas da camada base e blocos de ênfase a partir das palavras do Whisper.
import json, re, sys, os
D = os.path.dirname(os.path.abspath(__file__))

def clean(w):
    w = w.replace('...', '')
    return re.sub(r'[.,;:!]', '', w)

def build(name, dur, pages_idx, blocks, merges={}, fix={}):
    W = json.load(open(f'{D}/words-{name}.json'))
    words = []
    for i, x in enumerate(W):
        words.append({'w': fix.get(i, clean(x['w'])), 's': x['s'], 'e': x['e']})
    for a, (b, txt) in merges.items():  # junta a..b numa palavra só
        words[a] = {'w': txt, 's': words[a]['s'], 'e': words[b]['e']}
        for k in range(a + 1, b + 1): words[k] = None
    starts_block = sorted(b['start'] for b in blocks)
    pages = []
    for lines in pages_idx:
        L = [[i for i in ln if words[i]] for ln in lines]
        flat = [i for ln in L for i in ln]
        pages.append({'lines': L, 'start': max(0, words[flat[0]]['s'] - 0.06), 'last': words[flat[-1]]['e']})
    for p in pages:
        for b in blocks:
            if b['start'] < p['start'] < b['end'] + 0.12: p['start'] = round(b['end'] + 0.12, 3)
    for k, p in enumerate(pages):
        nxt = pages[k + 1]['start'] if k + 1 < len(pages) else dur
        nb = [s for s in starts_block if s >= p['last'] - 0.05]
        if nb: nxt = min(nxt, nb[0])
        p['end'] = round(min(nxt - 0.12, p['last'] + 0.45), 3) if k + 1 < len(pages) or nb else dur + 1
        del p['last']
    for b in blocks:
        prev = -9
        for ln in b['lines']:
            ln['at'] = round(max(ln['at'], prev + 0.08), 3); prev = ln['at']
    out = {'words': [w or {'w': '', 's': 0, 'e': 0} for w in words], 'pages': pages, 'blocks': blocks, 'duration': dur}
    json.dump(out, open(f'{D}/data-{name}.json', 'w'), ensure_ascii=False, indent=1)

def wt(name, i): return json.load(open(f'{D}/words-{name}.json'))[i]['s']

# PARTE 1 (a863..., 22,4 s)
p = 'parte1'
build(p, 22.424, [
    [[0, 1, 2], [3, 4]],
    [[5, 6, 7]],
    [[8, 9, 10]],
    [[18, 19, 20], [21, 22, 23, 24, 25]],
    [[26, 27, 28], [29, 30, 31, 32, 33]],
    [[34, 35, 36, 37]],
    [[44, 45, 46], [47, 48, 49]],
    [[50, 51, 52]],
    [[54, 55]],
    [[56, 57, 58, 59, 60], [61, 62]],
    [[63, 64, 65, 66], [67, 68]],
    [[69]],
    [[70, 71]],
], [
    {'start': wt(p, 11) - 0.04, 'end': 5.74, 'lines': [
        {'text': 'isso é um', 'kind': 'apoio', 'at': wt(p, 11) - 0.04},
        {'text': 'DESCARTE', 'kind': 'principal', 'at': wt(p, 14)},
        {'text': 'NÃO É', 'kind': 'fechoBlack', 'red': True, 'at': wt(p, 16)}]},
    {'start': wt(p, 38) - 0.04, 'end': 13.3, 'lines': [
        {'text': 'uma dessas oscilações é a', 'kind': 'apoio', 'at': wt(p, 38) - 0.04},
        {'text': 'CLIVAGEM', 'kind': 'principal', 'red': True, 'spaced': True, 'at': wt(p, 43) - 0.06}]},
], merges={52: (53, 'meio-termo')})

# PARTE 2 (208c..., 31,8 s)
p = 'parte2'
build(p, 31.831, [
    [[0]],
    [[1, 2, 3], [4, 5, 6]],
    [[7, 8]],
    [[9, 10, 11], [12, 13]],
    [[14, 15, 16, 17], [18, 19]],
    [[20, 21, 22], [23, 24]],
    [[27, 28, 29], [30, 31, 32]],
    [[33, 34, 35, 36]],
    [[37, 38], [39]],
    [[40, 41], [42, 43, 44]],
    [[45, 46, 47]],
    [[48, 49], [50, 51, 52, 53]],
    [[54, 55, 56, 57]],
    [[65, 66], [67, 68]],
    [[69, 70, 71, 72], [73, 74]],
    [[75, 76, 77], [78, 79, 80, 81, 82]],
    [[83, 84, 85, 86]],
], [
    {'start': wt(p, 25) - 0.04, 'end': 10.4, 'lines': [
        {'text': 'ele', 'kind': 'apoio', 'at': wt(p, 25) - 0.04},
        {'text': 'SENTE', 'kind': 'principal', 'at': wt(p, 26)}]},
    {'start': wt(p, 58) - 0.04, 'end': 23.5, 'lines': [
        {'text': 'descarte é', 'kind': 'apoio', 'at': wt(p, 58) - 0.04},
        {'text': 'ESTRATÉGIA', 'kind': 'principal', 'at': wt(p, 60)}]},
    {'start': wt(p, 61) - 0.02, 'end': 25.56, 'lines': [
        {'text': 'cisão é', 'kind': 'apoio', 'at': wt(p, 61) - 0.02},
        {'text': 'RESPOSTA', 'kind': 'principal', 'at': wt(p, 63)},
        {'text': 'emocional', 'kind': 'fechoSerif', 'red': True, 'at': wt(p, 64)}]},
], merges={31: (32, 'mal-intencionados')})
