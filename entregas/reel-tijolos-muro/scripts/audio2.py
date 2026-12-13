import subprocess, re
R='/tmp/claude-0/s/761547875741/scratchpad/reel'; S='/workspace/borderline-sem-estigmas/memoria/sfx/editorpro'
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)
def meas(path, af=''):
    o = run(['ffmpeg','-hide_banner','-nostats','-i',path,'-af',af+'ebur128=peak=true','-f','null','-']).stderr
    M = [float(x) for x in re.findall(r' M:\s*(-?[\d.]+)', o)]
    return dict(I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), peak=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1]), LRA=float(re.findall(r'LRA:\s+(-?[\d.]+) LU', o)[-1]), Mmax=max(M))
def peak(path, af='anull'):
    o = run(['ffmpeg','-hide_banner','-nostats','-i',path,'-af',af+',volumedetect','-f','null','-']).stderr
    return float(re.findall(r'max_volume: (-?[\d.]+) dB', o)[-1])
DUR = 1370/30
stems = [('arrasto', 277/30, -32.0), ('tijolo1', 468/30, -34.0), ('queda', (790+27)/30, -34.0), ('acumula', 966/30, -34.0)]
HP = 'aresample=48000,aformat=channel_layouts=stereo,highpass=f=160'
sfx = [  # arquivo, instante do evento, posição do pico no arquivo, pico alvo dBFS, filtro extra
 ('Whoosh_Swipe9.mp3', 277/30, 0.16, -17.0, ''), ('Whoosh_Fino6.mp3', 468/30, 0.73, -18.0, ''),
 ('Whoosh_Swipe9.mp3', 790/30, 0.16, -17.0, ''), ('Whoosh_Fino6.mp3', 966/30, 0.73, -18.0, ''),
 ('Whoosh_Swipe9.mp3', 1050/30, 0.16, -17.0, ''),
 ('HUD_Pop-Up2.mp3', 125/30, 0.095, -18.0, ''), ('HUD_Pop-Up2.mp3', 570/30, 0.095, -18.0, ''), ('HUD_Pop-Up2.mp3', 877/30, 0.095, -18.0, ''),
 ('Riser_Whoosh_Perfeito.mp3', 1050/30, 2.9, -21.0, ',atrim=0:3.5,afade=t=out:st=2.95:d=0.5'),
]
MUS_TARGET = -27.0
def build(mus_gain, master, out, only=None):
    cmd = ['ffmpeg','-v','error','-y','-i',f'{R}/work/voz.wav','-i',f'{R}/work/musica_bed.wav']; parts=[]; labels=[]
    parts.append('[0:a]asplit=2[vz][sc]')
    parts.append(f"[1:a]equalizer=f=2500:t=q:w=1.2:g=-3,volume={mus_gain:.2f}dB[mu0];[mu0][sc]sidechaincompress=threshold=0.05:ratio=2.5:attack=15:release=350:makeup=1[mu]")
    n = 2; rest=[]
    for name, at, target in stems:
        p = f'{R}/work/st_{name}.wav'; g = target - meas(p)['Mmax']
        cmd += ['-i', p]; parts.append(f"[{n}:a]volume={g:.2f}dB,adelay={int(round(at*1000))}:all=1[s{n}]"); rest.append(f'[s{n}]'); n += 1
    for f, at, pkpos, tgt, extra in sfx:
        pk = peak(f'{S}/{f}', HP + extra)
        cmd += ['-i', f'{S}/{f}']; d = max(0, at - pkpos)
        parts.append(f"[{n}:a]{HP}{extra},volume={tgt-pk:.2f}dB,adelay={int(round(d*1000))}:all=1[s{n}]"); rest.append(f'[s{n}]'); n += 1
    if only == 'musica':
        parts.append('[vz]anullsink'); fc = ';'.join(parts) + f";[mu]atrim=0:{DUR:.4f}[m]"
        for l in rest: fc += f";{l}anullsink"
    elif only == 'efeitos':
        fc = ';'.join(parts) + ';[vz]anullsink;[mu]anullsink;' + ''.join(rest) + f"amix=inputs={len(rest)}:normalize=0:duration=longest,atrim=0:{DUR:.4f}[m]"
    else:
        labels = ['[vz]','[mu]'] + rest
        fc = ';'.join(parts) + ';' + ''.join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,volume={master:.2f}dB,alimiter=limit=0.87:level=0:attack=4:release=60,atrim=0:{DUR:.4f},afade=t=out:st={DUR-0.08:.4f}:d=0.08[m]"
    r = run(cmd + ['-filter_complex', fc, '-map', '[m]', '-ar', '48000', '-c:a', 'pcm_s24le', out])
    if r.stderr.strip(): print(r.stderr[-600:])
g = 0.0
for it in range(3):
    build(g, 0, f'{R}/work/mus_duck.wav', only='musica'); m = meas(f'{R}/work/mus_duck.wav'); print('musica com ducking', it, 'ganho %.2f' % g, m)
    if abs(m['I'] - MUS_TARGET) < 0.2: break
    g += MUS_TARGET - m['I']
build(g, 0, f'{R}/work/sfx_only.wav', only='efeitos'); print('efeitos e B-rolls sem voz', meas(f'{R}/work/sfx_only.wav'))
master = 0.0
for it in range(3):
    build(g, master, f'{R}/work/mix2.wav'); m = meas(f'{R}/work/mix2.wav'); print('mix', it, 'master %.2f' % master, m)
    if abs(m['I'] + 14.0) < 0.15: break
    master += -14.0 - m['I']
