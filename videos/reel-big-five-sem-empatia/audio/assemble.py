# Junta a fala gravada por ele (gancho e virada) com a narração clonada (take único), cortando só em silêncio.
import json, re, wave, numpy as np
SR = 48000
def rd(p):
    w = wave.open(p); assert w.getframerate() == SR and w.getnchannels() == 2
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32768; w.close(); return x
clone = rd('voice.wav'); hook = rd('hook_proc.wav'); vir = rd('vir_proc.wav')
T = json.loads(re.search(r'window\.TIMING = (\{.*\});', open('../build/timing_v1.js', encoding='utf-8').read(), re.S).group(1))
def s_of(sid): return T[sid][0][0]
def e_of(sid): return T[sid][-1][1]
def quiet(a, b):
    # ponto mais silencioso (janela de 20 ms) entre a e b
    i0, i1 = int(a * SR), int(b * SR); win = int(0.02 * SR); best = None
    for i in range(i0, max(i0 + 1, i1 - win), int(0.005 * SR)):
        v = float(np.abs(clone[i:i + win]).max())
        if best is None or v < best[0]: best = (v, i)
    return (best[1] + win // 2) / SR, 20 * np.log10(best[0] + 1e-9)
cutA0, dbA0 = quiet(e_of('L1.2') + 0.05, s_of('L2.1') - 0.03)
cutA1, dbA1 = quiet(e_of('L8.2') + 0.10, e_of('L8.2') + 0.45)
cutB0, dbB0 = quiet(e_of('L9.2') + 0.05, s_of('L10.1') - 0.03)
cutB1, dbB1 = quiet(e_of('L11.3') + 0.10, e_of('L11.3') + 0.45)
cutC0, dbC0 = quiet(s_of('L12.1') - 0.30, s_of('L12.1') - 0.03)
print('cortes (s, dB):', [(round(a, 2), round(b, 1)) for a, b in [(cutA0, dbA0), (cutA1, dbA1), (cutB0, dbB0), (cutB1, dbB1), (cutC0, dbC0)]])
assert max(dbA0, dbA1, dbB0, dbB1, dbC0) < -38, 'corte encostando em fala'
HOOK = len(hook) / SR; VIR = len(vir) / SR; P = 2.0
tA = HOOK + 0.02; lenA = cutA1 - cutA0
V0 = tA + lenA + P; tB = V0 + VIR + 0.02; lenB = cutB1 - cutB0
tC = tB + lenB + P; lenC = len(clone) / SR - cutC0
total = tC + lenC
y = np.zeros((int(total * SR) + SR, 2), dtype=np.float32)
def put(x, t):
    i = int(round(t * SR)); y[i:i + len(x)] += x
def seg(a, b):
    s = clone[int(a * SR):int(b * SR)].copy(); f = int(0.008 * SR)
    s[:f] *= np.linspace(0, 1, f)[:, None]; s[-f:] *= np.linspace(1, 0, f)[:, None]; return s
put(hook, 0.0); put(seg(cutA0, cutA1), tA); put(vir, V0); put(seg(cutB0, cutB1), tB); put(seg(cutC0, len(clone) / SR), tC)
y = y[:int(total * SR)]
w = wave.open('narr2.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
N = {}
# fala dele: tempos do Whisper (take 9096 menos 3,25 s; take 9105 menos 2,58 s), início preso ao começo real do som
N['L1.1'] = [[0.14, 0.27], [0.27, 0.43], [0.43, 0.55], [0.55, 0.91], [0.91, 1.09], [1.09, 1.23], [1.23, 1.81]]
N['L1.2'] = [[1.81, 2.21], [2.21, 2.45], [2.45, 2.81], [2.81, 3.23], [3.23, 3.67], [3.67, 3.85], [3.85, 4.05], [4.05, 4.19], [4.19, 4.50]]
v = [[0.15, 0.44], [0.44, 0.94], [0.94, 1.16], [1.16, 1.60]]; N['L9.1'] = [[round(V0 + a, 3), round(V0 + b, 3)] for a, b in v]
v = [[1.90, 2.16], [2.16, 2.72], [2.94, 3.10], [3.10, 3.36]]; N['L9.2'] = [[round(V0 + a, 3), round(V0 + b, 3)] for a, b in v]
for sid, ws in T.items():
    L = int(sid[1:].split('.')[0])
    if L in (1, 9): continue
    off = (tA - cutA0) if L <= 8 else (tB - cutB0) if L <= 11 else (tC - cutC0)
    N[sid] = [[round(a + off, 3), round(b + off, 3)] for a, b in ws]
N['HOOK'] = round(HOOK, 3); N['VIR'] = [round(V0, 3), round(VIR, 3)]
open('../build/timing.js', 'w', encoding='utf-8').write('// Tempo medido: gancho e virada gravados por ele (IMG_9096 e IMG_9105), resto na voz clonada (take a219e5c5).\nwindow.TIMING = ' + json.dumps(N) + ';\n')
print('gancho', round(HOOK, 2), 'virada em', round(V0, 2), 'dur', round(VIR, 2), 'total', round(total, 2))
