"""Áudio v2 do Reel Tijolos e muro: voz nos cortes novos, som dos B-rolls, efeitos da biblioteca e trilha com ducking."""
import subprocess, re, json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL
R = '/tmp/claude-0/s/761547875741/scratchpad/reel'; S = '/workspace/borderline-sem-estigmas/memoria/sfx/editorpro'
FPS = TL.FPS; DUR = TL.NOUT / FPS
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)
def meas(path, af=''):
    o = run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', af + 'ebur128=peak=true', '-f', 'null', '-']).stderr
    M = [float(x) for x in re.findall(r' M:\s*(-?[\d.]+)', o)]
    return dict(I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), peak=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1]), LRA=float(re.findall(r'LRA:\s+(-?[\d.]+) LU', o)[-1]), Mmax=max(M))
def pcm(path, af='anull', sr=48000):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', af, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True).stdout, dtype=np.float32)

# 1) voz: só os trechos mantidos, emenda com 8 ms de rampa, redução leve de ruído, compressor leve
db = np.load(f'{R}/work/rms_db.npy')
def lvl(t): return float(db[int(round((t - 0.010) / 0.005))])
parts = []; labs = []
for n, (a, b) in enumerate(TL.KEEP):
    ta, tb = a / FPS, b / FPS; f = f"[0:a]atrim={ta:.5f}:{tb:.5f},asetpts=N/SR/TB"
    if n > 0: f += ",afade=t=in:st=0:d=0.008"
    if n < len(TL.KEEP) - 1: f += f",afade=t=out:st={tb - ta - 0.008:.5f}:d=0.008"
    parts.append(f + f"[k{n}]"); labs.append(f"[k{n}]")
    if n > 0: print('emenda %2d em %.3f s da saida: fim do trecho anterior %.1f dB, comeco do seguinte %.1f dB' % (n, TL.out_frame(a) / FPS, lvl(TL.KEEP[n - 1][1] / FPS - 0.010), lvl(ta + 0.010)))
fc = ';'.join(parts) + ';' + ''.join(labs) + f"concat=n={len(labs)}:v=0:a=1,aresample=48000,highpass=f=75,afftdn=nr=7:nf=-50,acompressor=threshold=-26dB:ratio=3:attack=8:release=120:knee=6:makeup=1,aformat=channel_layouts=stereo[v]"
r = run(['ffmpeg', '-v', 'error', '-y', '-i', f'{R}/src/fala.mp4', '-filter_complex', fc, '-map', '[v]', '-c:a', 'pcm_s24le', f'{R}/work/voz2_pre.wav']); print(r.stderr[-300:])
m = meas(f'{R}/work/voz2_pre.wav'); g = -14.0 - m['I']
for it in range(3):
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{R}/work/voz2_pre.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:level=0:attack=4:release=60', '-c:a', 'pcm_s24le', f'{R}/work/voz2.wav'])
    m2 = meas(f'{R}/work/voz2.wav'); print('voz', it, 'ganho %.2f' % g, m2)
    if abs(m2['I'] + 14.0) < 0.15: break
    g += -14.0 - m2['I']
print('duracao da voz %.3f s (video %.3f s)' % (len(pcm(f'{R}/work/voz2.wav')) / 48000, DUR))

# 2) som dos B-rolls, no mesmo mapeamento de tempo da imagem
I = TL.INS; K_CHUTA = TL.fo(836) - I['queda'][0]; k0 = K_CHUTA - 15
stems = [  # nome, arquivo, início na fonte, duração na saída, tempo, instante na saída, alvo M máx, filtro extra
    ('arrasto', 'b_c695', 0.1, 76 / FPS, 1.0, I['arrasto'][0] / FPS, -32.0, 'acompressor=threshold=-44dB:ratio=4:attack=10:release=200:makeup=1,'),
    ('tijolo1', 'b_ee33', 0.796 - (18 / FPS) * (17 / 18) * 30 / 24, 45 / FPS, (17 / 18) * 30 / 24, I['tijolo1'][0] / FPS, -34.0, ''),
    ('queda', 'b_1058', 6 / 24, (74 - k0) / FPS, 1.25, (I['queda'][0] + k0) / FPS, -34.0, ''),
    ('acumula', 'b_ee33', 3.467 - (16 / FPS) * (52 / 48) * 30 / 24, 72 / FPS, (52 / 48) * 30 / 24, I['acumula'][0] / FPS, -34.0, ''),
]
ST = []
for name, src, ss, od, tempo, at, target, pre in stems:
    out = f'{R}/work/st2_{name}.wav'; dur = od * tempo
    af = f"atrim={ss:.4f}:{ss + dur:.4f},asetpts=N/SR/TB,aresample=48000,highpass=f=120,{pre}" + (f"atempo={tempo:.5f}," if abs(tempo - 1) > 1e-3 else '') + f"afade=t=in:st=0:d=0.04,afade=t=out:st={od - 0.10:.3f}:d=0.10,aformat=channel_layouts=stereo"
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{R}/src/{src}.mp4', '-af', af, '-c:a', 'pcm_s24le', out])
    mm = meas(out); gain = target - mm['Mmax']
    x = pcm(out); k = int(0.003 * 48000); env = np.convolve(np.abs(x), np.ones(k) / k, mode='same'); pkt = float(np.argmax(env)) / 48000
    print('%-8s em %.3f s, %.2f s, tempo %.3f, ganho %.1f dB, pico final %.1f dBFS; maior batida em %.3f s da saida (quadro %.1f do trecho)' % (name, at, od, tempo, gain, mm['peak'] + gain, at + pkt, pkt * FPS))
    ST.append((out, at, gain))

# 3) efeitos da biblioteca (memoria/sfx), baixos e sem grave
words = json.load(open(f'{R}/work/words_fix.json'))
def wf(txt, nth=0):
    c = [w for w in words if w['t'].lower().strip('.,') == txt][nth]; return (int(round(TL.tout(c['s']) * FPS)) - 1) / FPS
HP = 'aresample=48000,aformat=channel_layouts=stereo,highpass=f=160'
def sfx_info(f, extra=''):
    x = pcm(f'{S}/{f}', HP + extra); return float(20 * np.log10(np.abs(x).max() + 1e-9)), float(np.argmax(np.abs(x))) / 48000
ev = TL.EV
SFX = [  # arquivo, instante do evento, pico alvo dBFS, filtro extra, posição do pico (None = medir)
    ('Whoosh_Swipe9.mp3', I['arrasto'][0] / FPS, -17.0, '', 0.16), ('Whoosh_Fino6.mp3', I['tijolo1'][0] / FPS, -18.0, '', 0.73),
    ('Whoosh_Swipe9.mp3', I['queda'][0] / FPS, -17.0, '', 0.16), ('Whoosh_Fino6.mp3', I['acumula'][0] / FPS, -18.0, '', 0.73),
    ('Whoosh_Swipe9.mp3', I['muro'][0] / FPS, -17.0, '', 0.16),
    ('Riser_Whoosh_Perfeito.mp3', I['muro'][0] / FPS, -21.0, ',atrim=0:3.5,afade=t=out:st=2.95:d=0.5', 2.9),
    ('HUD_Pop-Up2.mp3', ev['layer'] / FPS, -18.0, '', 0.095), ('HUD_Pop-Up2.mp3', wf('e', 2), -18.0, '', 0.095),
    ('HUD_Pop-Up2.mp3', wf('vira'), -18.0, '', 0.095), ('HUD_Pop-Up2.mp3', wf('não', 3), -18.0, '', 0.095),
    ('Futurista_Click4.mp3', wf('hoje'), -22.0, '', None), ('Futurista_Click4.mp3', wf('borderline'), -22.0, '', None), ('Futurista_Click4.mp3', wf('limites'), -22.0, '', None),
]
print('E FAZ em %.3f, VIRA em %.3f, NAO LEVA em %.3f, hoje %.3f, borderline %.3f, limites %.3f' % (wf('e', 2), wf('vira'), wf('não', 3), wf('hoje'), wf('borderline'), wf('limites')))
MUS_TARGET = -27.0
def build(mus_gain, master, out, only=None):
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', f'{R}/work/voz2.wav', '-i', f'{R}/work/musica_bed2.wav']; parts = []
    parts.append('[0:a]asplit=2[vz][sc]')
    parts.append(f"[1:a]equalizer=f=2500:t=q:w=1.2:g=-3,volume={mus_gain:.2f}dB[mu0];[mu0][sc]sidechaincompress=threshold=0.05:ratio=2.5:attack=15:release=350:makeup=1[mu]")
    n = 2; rest = []
    for p, at, g in ST:
        cmd += ['-i', p]; parts.append(f"[{n}:a]volume={g:.2f}dB,adelay={int(round(at * 1000))}:all=1[s{n}]"); rest.append(f'[s{n}]'); n += 1
    for f, at, tgt, extra, pkpos in SFX:
        pk, pp = sfx_info(f, extra); pkpos = pp if pkpos is None else pkpos
        cmd += ['-i', f'{S}/{f}']; d = max(0, at - pkpos)
        parts.append(f"[{n}:a]{HP}{extra},volume={tgt - pk:.2f}dB,adelay={int(round(d * 1000))}:all=1[s{n}]"); rest.append(f'[s{n}]'); n += 1
    if only == 'musica':
        fc = ';'.join(parts) + f";[vz]anullsink;[mu]atrim=0:{DUR:.4f}[m]" + ''.join(f";{l}anullsink" for l in rest)
    elif only == 'efeitos':
        fc = ';'.join(parts) + ';[vz]anullsink;[mu]anullsink;' + ''.join(rest) + f"amix=inputs={len(rest)}:normalize=0:duration=longest,atrim=0:{DUR:.4f}[m]"
    else:
        labels = ['[vz]', '[mu]'] + rest
        fc = ';'.join(parts) + ';' + ''.join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,volume={master:.2f}dB,alimiter=limit=0.87:level=0:attack=4:release=60,atrim=0:{DUR:.4f},apad=whole_dur={DUR:.4f},afade=t=out:st={DUR - 0.25:.4f}:d=0.25[m]"
    r = run(cmd + ['-filter_complex', fc, '-map', '[m]', '-ar', '48000', '-c:a', 'pcm_s24le', out])
    if r.stderr.strip(): print(r.stderr[-600:])
g = 0.0
for it in range(3):
    build(g, 0, f'{R}/work/mus_duck2.wav', only='musica'); m = meas(f'{R}/work/mus_duck2.wav'); print('musica com ducking', it, 'ganho %.2f' % g, m)
    if abs(m['I'] - MUS_TARGET) < 0.2: break
    g += MUS_TARGET - m['I']
build(g, 0, f'{R}/work/sfx_only2.wav', only='efeitos'); print('efeitos e B-rolls sem voz', meas(f'{R}/work/sfx_only2.wav'))
master = 0.0
for it in range(4):
    build(g, master, f'{R}/work/mix3.wav'); m = meas(f'{R}/work/mix3.wav'); print('mix', it, 'master %.2f' % master, m)
    if abs(m['I'] + 14.0) < 0.12: break
    master += -14.0 - m['I']
print('duracao do mix %.3f s' % (len(pcm(f'{R}/work/mix3.wav')) / 48000))
