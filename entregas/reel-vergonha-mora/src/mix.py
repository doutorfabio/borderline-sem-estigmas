# Mixagem: voz dele (duas partes unidas) + música do Suno + efeitos (biblioteca memoria/sfx e os gerados por ele em 07/12), total em -14 LUFS.
# uso: python3 mix.py <voz_joined.wav> <saida.wav>
import os, subprocess, sys, wave
import numpy as np

SR = 48000
SFX = '/workspace/borderline-sem-estigmas/memoria/sfx/'
LOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio') + '/'
voz, out = sys.argv[1], sys.argv[2]

def dec(path, af):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', af, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2).astype(np.float64)

def lufs(x):
    w = wave.open('/tmp/_m.wav', 'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
    i = np.clip(x, -1, 1 - 1e-7); b = (i * 8388607).astype('<i4')
    w.writeframes(b.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()); w.close()
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', '/tmp/_m.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    tail = r[r.rfind('Summary'):]
    I = float(tail.split('I:')[1].split('LUFS')[0]); P = float(tail.split('Peak:')[1].split('dBFS')[0])
    return I, P

# voz: passa-alta, compressão antes do ganho, leve presença
v = dec(voz, 'highpass=f=70,acompressor=threshold=-30dB:ratio=3:attack=4:release=90:makeup=1,equalizer=f=3500:t=q:w=1:g=1.5')
I, _ = lufs(v)
v *= 10 ** ((-14.2 - I) / 20)

# efeitos: (instante do evento, arquivo, início e fim do trecho, instante do pico dentro do arquivo, pico alvo em dBFS)
E = [
    (6.02,  'editorpro/Futurista_Click7.mp3', 0.00, 0.60, 0.06, -15),   # CONTRADITÓRIOS
    (8.40,  'editorpro/Whoosh_Swipe9.mp3',    0.00, 0.63, 0.16, -16),   # entra o b-roll da porta
    (9.27,  'loc:foley-004.mp3',              2.33, 3.30, 2.81, -13, 150),   # a porta do quarto fecha (quadro 278)
    (15.94, 'editorpro/Futurista_Click4.mp3', 0.00, 0.70, 0.32, -15),   # NADA
    (21.30, 'editorpro/Futurista_Click7.mp3', 0.00, 0.60, 0.06, -16),   # AJUDA
    (26.64, 'editorpro/HUD_Pop-Up2.mp3',      0.00, 0.70, 0.09, -14),   # PARAR
    (27.13, 'editorpro/Whoosh_Swipe9.mp3',    0.00, 0.63, 0.16, -14),   # entra a tela 1
    (27.78, 'gerados/Carimbo_tipografico_papel.mp3', 0.25, 0.52, 0.30, -12),  # SABER
    (28.60, 'gerados/Carimbo_tipografico_papel.mp3', 1.46, 1.72, 1.51, -13),  # CONSEGUIR
    (28.87, 'loc:foley-006.mp3',              22.45, 22.95, 22.60, -19, 2000),  # risco: a marca do espaço abre
    (30.60, 'gerados/Carimbo_tipografico_papel.mp3', 4.82, 5.10, 4.87, -10),  # VERGONHA
    (31.90, 'loc:foley-006.mp3',              18.80, 19.50, 19.17, -14, 200),   # chave: entra o b-roll da chegada
    (33.00, 'loc:foley-006.mp3',              7.73, 8.55, 8.165, -15, 200),     # a porta de casa fecha (quadro 990)
    (37.98, 'editorpro/Futurista_Click7.mp3', 0.00, 0.60, 0.06, -16),   # SOFREM
    (39.93, 'editorpro/Whoosh_Swipe9.mp3',    0.00, 0.63, 0.16, -17),   # entra o b-roll da mesa
    (40.75, 'gerados/Batida_na_mesa_e_copos.mp3', 5.50, 6.45, 6.055, -18, 1500),  # talheres na mesa de jantar
    (41.92, 'editorpro/Futurista_Click4.mp3', 0.00, 0.70, 0.32, -16),   # DÉCADAS
    (44.60, 'editorpro/Whoosh_Fino6.mp3',     0.30, 1.30, 0.73, -14),   # entra a tela 2
    (45.88, 'gerados/Carimbo_tipografico_papel.mp3', 2.63, 2.90, 2.68, -12),  # CATASTRÓFICA
    (47.51, 'loc:foley-004.mp3',              8.18, 9.75, 8.965, -17, 2000),  # elástico: a palavra estica (46,72 a 48,29)
    (48.30, 'editorpro/Riser_Whoosh_Perfeito.mp3',   1.30, 3.30, 2.78, -16),  # a palavra cresce
    (48.34, 'loc:foley-004.mp3',              10.66, 10.84, 10.72, -16, 2000),  # estalo: a palavra assenta
    (54.68, 'editorpro/Futurista_Click7.mp3', 0.00, 0.60, 0.06, -16),   # CLARA
    (58.04, 'editorpro/HUD_Pop-Up2.mp3',      0.00, 0.70, 0.09, -14),   # RECONHECEU
]
fx = np.zeros_like(v)
cache = {}
for te, f, a, b, pk, tgt, *rest in E:
    hp = rest[0] if rest else 150
    key = (f, hp)
    if key not in cache: cache[key] = dec((LOC + f[4:]) if f.startswith('loc:') else SFX + f, f'highpass=f={hp}')
    s = cache[key][int(a * SR):int(b * SR)].copy()
    n = len(s); fi = min(int(0.02 * SR), n // 4); fo = min(int((0.4 if 'Riser' in f else 0.08) * SR), n // 2)
    if 'Riser' in f: fi = int(0.4 * SR)
    s[:fi] *= np.linspace(0, 1, fi)[:, None]; s[-fo:] *= np.linspace(1, 0, fo)[:, None]
    s *= 10 ** (tgt / 20) / np.abs(s).max()
    st = int((te - (pk - a)) * SR)
    if st < 0: s = s[-st:]; st = 0
    e = min(len(fx), st + len(s)); fx[st:e] += s[:e - st]
    print(f'{te:6.2f} {f.split("/")[-1].replace("loc:", ""):34s} pico {tgt} dBFS, passa-alta {hp} Hz')
print('efeitos sozinhos: pico', round(20 * np.log10(np.abs(fx).max()), 1), 'dBFS')

mu = dec(LOC + 'musica-suno.mp3', 'highpass=f=45,equalizer=f=2500:t=q:w=1:g=-3')
Im, _ = lufs(mu)
mu *= 10 ** ((-23.7 - Im) / 20)
mus = np.zeros_like(v); k = min(len(mu), len(v)); mus[:k] = mu[:k]
fi = int(0.25 * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
print('música', round(lufs(mus)[0], 1), 'LUFS; voz', round(lufs(v)[0], 1), 'LUFS')

def limit(x):
    w = wave.open('/tmp/_l.wav', 'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
    b = (np.clip(x, -1, 1 - 1e-7) * 8388607).astype('<i4'); w.writeframes(b.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()); w.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_l.wav', '-af', 'alimiter=limit=-1.6dB:level=0:attack=3:release=60', '-c:a', 'pcm_s24le', out], check=True)
    return dec(out, 'anull')

g = 1.0
for _ in range(4):
    m = limit((v + fx + mus) * g)
    I, P = lufs(m)
    print('total', I, 'LUFS, pico real', P, 'dBFS, ganho', round(20 * np.log10(g), 2))
    if abs(I + 14.0) < 0.15: break
    g *= 10 ** ((-14.0 - I) / 20)
Iv, Pv = lufs(v * g)
print('voz antes do limitador', Iv, 'LUFS')
