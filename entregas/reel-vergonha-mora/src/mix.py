# Mixagem: voz dele (duas partes unidas) + efeitos da biblioteca memoria/sfx, total em -14 LUFS.
# uso: python3 mix.py <voz_joined.wav> <saida.wav>
import subprocess, sys, wave
import numpy as np

SR = 48000
SFX = '/workspace/borderline-sem-estigmas/memoria/sfx/'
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
    (6.02,  'editorpro/Futurista_Click7.mp3', 0.00, 0.60, 0.06, -17),   # CONTRADITÓRIOS
    (8.40,  'editorpro/Whoosh_Swipe9.mp3',    0.00, 0.63, 0.16, -15),   # entra o b-roll da porta
    (15.94, 'editorpro/Futurista_Click4.mp3', 0.00, 0.70, 0.32, -17),   # NADA
    (21.30, 'editorpro/Futurista_Click7.mp3', 0.00, 0.60, 0.06, -18),   # AJUDA
    (26.64, 'editorpro/HUD_Pop-Up2.mp3',      0.00, 0.70, 0.09, -16),   # PARAR
    (27.13, 'editorpro/Whoosh_Swipe9.mp3',    0.00, 0.63, 0.16, -15),   # entra a tela 1
    (27.78, 'gerados/Carimbo_tipografico_papel.mp3', 0.25, 0.52, 0.30, -14),  # SABER
    (28.60, 'gerados/Carimbo_tipografico_papel.mp3', 1.46, 1.72, 1.51, -15),  # CONSEGUIR
    (30.60, 'gerados/Carimbo_tipografico_papel.mp3', 4.82, 5.10, 4.87, -12),  # VERGONHA
    (31.50, 'editorpro/Whoosh_Fino6.mp3',     0.30, 1.30, 0.73, -16),   # entra o b-roll da chegada
    (37.98, 'editorpro/Futurista_Click7.mp3', 0.00, 0.60, 0.06, -18),   # SOFREM
    (39.93, 'editorpro/Whoosh_Swipe9.mp3',    0.00, 0.63, 0.16, -16),   # entra o b-roll da mesa
    (41.92, 'editorpro/Futurista_Click4.mp3', 0.00, 0.70, 0.32, -18),   # DÉCADAS
    (44.60, 'editorpro/Whoosh_Fino6.mp3',     0.30, 1.30, 0.73, -15),   # entra a tela 2
    (45.88, 'gerados/Carimbo_tipografico_papel.mp3', 2.63, 2.90, 2.68, -14),  # CATASTRÓFICA
    (48.30, 'editorpro/Riser_Whoosh_Perfeito.mp3',   1.30, 3.30, 2.78, -17),  # a palavra cresce
    (54.68, 'editorpro/Futurista_Click7.mp3', 0.00, 0.60, 0.06, -18),   # CLARA
    (58.04, 'editorpro/HUD_Pop-Up2.mp3',      0.00, 0.70, 0.09, -16),   # RECONHECEU
]
fx = np.zeros_like(v)
cache = {}
for te, f, a, b, pk, tgt in E:
    if f not in cache: cache[f] = dec(SFX + f, 'highpass=f=150')
    s = cache[f][int(a * SR):int(b * SR)].copy()
    n = len(s); fi = min(int(0.02 * SR), n // 4); fo = min(int((0.4 if 'Riser' in f else 0.08) * SR), n // 2)
    if 'Riser' in f: fi = int(0.4 * SR)
    s[:fi] *= np.linspace(0, 1, fi)[:, None]; s[-fo:] *= np.linspace(1, 0, fo)[:, None]
    s *= 10 ** (tgt / 20) / np.abs(s).max()
    st = int((te - (pk - a)) * SR)
    if st < 0: s = s[-st:]; st = 0
    e = min(len(fx), st + len(s)); fx[st:e] += s[:e - st]
    print(f'{te:6.2f} {f.split("/")[1]:34s} pico {tgt} dBFS')
print('efeitos sozinhos: pico', round(20 * np.log10(np.abs(fx).max()), 1), 'dBFS')

def limit(x):
    w = wave.open('/tmp/_l.wav', 'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
    b = (np.clip(x, -1, 1 - 1e-7) * 8388607).astype('<i4'); w.writeframes(b.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()); w.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_l.wav', '-af', 'alimiter=limit=-1.6dB:level=0:attack=3:release=60', '-c:a', 'pcm_s24le', out], check=True)
    return dec(out, 'anull')

g = 1.0
for _ in range(4):
    m = limit((v + fx) * g)
    I, P = lufs(m)
    print('total', I, 'LUFS, pico real', P, 'dBFS, ganho', round(20 * np.log10(g), 2))
    if abs(I + 14.0) < 0.15: break
    g *= 10 ** ((-14.0 - I) / 20)
Iv, Pv = lufs(v * g)
print('voz antes do limitador', Iv, 'LUFS')
