import numpy as np, subprocess, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL
R = '/tmp/claude-0/s/761547875741/scratchpad/reel'
SR = 48000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}/musica/faixa.wav', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
X = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
mono = X.mean(axis=1)
k = int(0.004 * SR)
env = np.convolve(np.abs(mono), np.ones(k) / k, mode='same')

def snap(est, win=0.12):
    """instante da subida mais forte do envelope perto de est"""
    a = int((est - win) * SR); b = int((est + win) * SR); d = int(0.006 * SR)
    seg = env[a:b + d]
    diff = seg[d:] - seg[:-d]
    i = int(np.argmax(diff))
    return (a + i + d // 2) / SR

feat = np.load(f'{R}/musica/feat.npz'); ft = feat['t']; ch = feat['chroma']

def chroma(a, b):
    i = (ft >= a - 0.046) & (ft < b - 0.046); c = ch[i].sum(axis=0); return c / (np.linalg.norm(c) + 1e-9)

# pontos medidos
LAYER = snap(4.42, 0.15)
KICK = snap(19.22, 0.10)
BRK_IN = snap(106.57, 0.10)
CRASH = snap(122.62, 0.10)
CHORD = snap(140.05, 0.15)
print('camada %.3f  bumbo %.3f  pausa %.3f  banda %.3f  acorde %.3f' % (LAYER, KICK, BRK_IN, CRASH, CHORD))

# 1) corte de 12 tempos (3 compassos) entre a entrada da camada e a subida para a bateria
beat1 = 60 / 109.82
best = None
for a_est in np.arange(LAYER + beat1, 16.3 - 12 * beat1, beat1 / 2):
    a = snap(a_est, 0.07); a2 = snap(a + 12 * beat1, 0.07)
    s = float(chroma(a - 2 * beat1, a) @ chroma(a2 - 2 * beat1, a2) + chroma(a, a + 2 * beat1) @ chroma(a2, a2 + 2 * beat1)) / 2
    if best is None or s > best[0]: best = (s, a, a2)
sim, CUT1A, CUT1B = best
print('corte na introducao: %.3f -> %.3f (%.3f s, %.2f tempos), semelhanca %.3f' % (CUT1A, CUT1B, CUT1B - CUT1A, (CUT1B - CUT1A) / beat1, sim))

# 2) seis compassos de bateria
bar2 = 4 * 60 / 110.14
D_OUT = snap(KICK + 6 * bar2, 0.08)
# 3) pausa: 11 pulsos de violao
B_OUT = snap(BRK_IN + 11 * 0.541, 0.08)
# 4) fim da subida: 5 tempos antes da banda cheia
R_IN = snap(CRASH - 5 * 0.55, 0.08)
# 5) banda cheia: 2 compassos do começo + 2 do fim, salto de 4 compassos
barF = (CHORD - CRASH) / 8
cands = []
for nb in (1, 2, 3):
    p = snap(CRASH + nb * barF, 0.08); q = snap(CRASH + (nb + 4) * barF, 0.08)
    s = float(chroma(p - barF / 2, p) @ chroma(q - barF / 2, q) + chroma(p, p + barF / 2) @ chroma(q, q + barF / 2)) / 2
    cands.append((s, nb, p, q))
print('compasso da banda cheia %.3f s; saltos:' % barF, [(round(s, 3), nb, round(p, 3), round(q, 3)) for s, nb, p, q in cands])
simF, nbF, F_A, F_B = max(cands)

V = {k: v / TL.FPS for k, v in TL.EV.items()}      # eventos do vídeo v2, em segundos
fa_dur = (F_A - CRASH); fb_dur = (CHORD - F_B); rF = (fa_dur + fb_dur) / (V['chord'] - V['full'])
segs = [  # nome, entrada, saida, inicio no video, fim no video, nivel relativo (dB)
    ('pulso', LAYER - V['layer'], LAYER, 0.0, V['layer'], -4.0),
    ('camada_a', LAYER, CUT1A, V['layer'], None, -2.5),
    ('camada_b', CUT1B, KICK, None, V['drums'], -2.5),
    ('bateria', KICK, D_OUT, V['drums'], V['brk'], -1.5),
    ('pausa', BRK_IN, B_OUT, V['brk'], V['rise'], -5.0),
    ('subida', R_IN, CRASH, V['rise'], V['full'], -1.5),
    ('cheia_a', CRASH, F_A, V['full'], V['full'] + fa_dur / rF, 0.0),
    ('cheia_b', F_B, CHORD, V['full'] + fa_dur / rF, V['chord'], 0.0),
    ('acorde', CHORD, CHORD + (V['end'] - V['chord']), V['chord'], V['end'], -0.5),
]
# camada: uma taxa só para os dois pedaços
la = CUT1A - LAYER; lb = KICK - CUT1B; r1 = (la + lb) / (V['drums'] - V['layer'])
mid = V['layer'] + la / r1
segs[1] = ('camada_a', LAYER, CUT1A, V['layer'], mid, -2.5); segs[2] = ('camada_b', CUT1B, KICK, mid, V['drums'], -2.5)

H = 0.03
N = int(round(V['end'] * SR)); out = np.zeros((N + SR, 2), dtype=np.float64)
plan = []
for i, (name, a, b, va, vb, lvl) in enumerate(segs):
    r = (b - a) / (vb - va)
    assert 0.965 < r < 1.035, (name, r)
    ss = a - H * r; dur = (b - a) + 2 * H * r
    af = 'highpass=f=90,' + (f'atempo={r:.6f}' if abs(r - 1) > 1e-4 else 'anull')
    y = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.5f}', '-t', f'{dur:.5f}', '-i', f'{R}/musica/faixa.wav', '-af', af, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    y = np.frombuffer(y, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    core = y[int(H * SR):int(H * SR) + int((vb - va) * SR)]
    rms = 20 * np.log10(np.sqrt((core ** 2).mean()) + 1e-9)
    plan.append(dict(nome=name, entrada=round(a, 3), saida=round(b, 3), video=(round(va, 3), round(vb, 3)), taxa=round(r, 4), rms=round(float(rms), 1), nivel=lvl))
    segs[i] = (name, a, b, va, vb, lvl, y, rms)
ref = max(s[7] for s in segs if s[0].startswith('cheia'))
for i, (name, a, b, va, vb, lvl, y, rms) in enumerate(segs):
    g = 10 ** (((ref + lvl) - rms) / 20)
    g = min(g, 10 ** (8 / 20))
    n = len(y); t = np.arange(n) / SR - H          # tempo relativo ao início do trecho
    L = vb - va; xf = 0.02
    w = np.ones(n)
    if i > 0: w *= np.clip((t + 0.026) / 0.022, 0, 1)
    else: w *= np.clip((t) / 0.25, 0, 1)
    if i < len(segs) - 1: w *= np.clip((L - 0.004 - t) / 0.022, 0, 1)
    else: w *= np.clip((L - t) / 1.3, 0, 1) ** 1.5
    p0 = int(round((va - H) * SR)); s0 = max(0, -p0); p0 = max(0, p0)
    e = min(len(out), p0 + n - s0)
    out[p0:e] += (y[s0:s0 + e - p0] * (g * w[s0:s0 + e - p0])[:, None])
    plan[i]['ganho_db'] = round(float(20 * np.log10(g)), 1)
out = out[:N]
for p in plan: print(p)
json.dump(plan, open(f'{R}/musica/plano2.json', 'w'), ensure_ascii=False, indent=1)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s24le', f'{R}/work/musica_bed2.wav'], input=out.astype(np.float32).tobytes())

# conferência: subida mais forte perto de cada corte do vídeo
m2 = out.mean(axis=1); e2 = np.convolve(np.abs(m2), np.ones(k) / k, mode='same')
def snap2(est, win=0.15):
    a = int((est - win) * SR); b = int((est + win) * SR); d = int(0.006 * SR)
    seg = e2[a:b + d]; diff = seg[d:] - seg[:-d]; return (a + int(np.argmax(diff)) + d // 2) / SR
for nome in ('layer', 'drums', 'rise', 'full', 'chord'):
    s = snap2(V[nome]); print('%-6s corte %.3f  entrada na musica %.3f  diferenca %+.0f ms' % (nome, V[nome], s, (s - V[nome]) * 1000))
a = int((V['brk'] - 0.3) * SR); b = int(V['brk'] * SR); c = int((V['brk'] + 0.4) * SR)
print('pausa em %.3f: nivel antes %.1f dB, depois %.1f dB' % (V['brk'], 20 * np.log10(np.sqrt((m2[a:b] ** 2).mean())), 20 * np.log10(np.sqrt((m2[b + int(.1 * SR):c] ** 2).mean()))))
