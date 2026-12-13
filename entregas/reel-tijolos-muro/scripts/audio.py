import subprocess, re, json
R='/tmp/claude-0/s/761547875741/scratchpad/reel'; S='/workspace/borderline-sem-estigmas/memoria/sfx/editorpro'
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)
def meas(path):
    o = run(['ffmpeg','-hide_banner','-nostats','-i',path,'-af','ebur128=peak=true','-f','null','-']).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]); pk = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
    lra = float(re.findall(r'LRA:\s+(-?[\d.]+) LU', o)[-1])
    M = [float(x) for x in re.findall(r' M:\s*(-?[\d.]+)', o)]
    return dict(I=I, peak=pk, LRA=lra, Mmax=max(M) if M else None)
CUT_A, CUT_B, END = 34.4, 34.4 + 10/30, 46.0
# 1) voz: corte, redução leve de ruído, compressor leve
fc = (f"[0:a]atrim=0:{CUT_A},asetpts=N/SR/TB,afade=t=out:st={CUT_A-0.008}:d=0.008[a1];"
      f"[0:a]atrim={CUT_B}:{END},asetpts=N/SR/TB,afade=t=in:st=0:d=0.008[a2];"
      "[a1][a2]concat=n=2:v=0:a=1,aresample=48000,highpass=f=75,afftdn=nr=7:nf=-50,"
      "acompressor=threshold=-26dB:ratio=3:attack=8:release=120:knee=6:makeup=1,aformat=channel_layouts=stereo[v]")
run(['ffmpeg','-v','error','-y','-i',f'{R}/src/fala.mp4','-filter_complex',fc,'-map','[v]','-c:a','pcm_s24le',f'{R}/work/voz_pre.wav'])
m = meas(f'{R}/work/voz_pre.wav'); print('voz pre', m)
g = -14.0 - m['I']
for it in range(3):
    run(['ffmpeg','-v','error','-y','-i',f'{R}/work/voz_pre.wav','-af',f'volume={g:.2f}dB,alimiter=limit=0.84:level=0:attack=4:release=60','-c:a','pcm_s24le',f'{R}/work/voz.wav'])
    m2 = meas(f'{R}/work/voz.wav'); print('voz', it, 'ganho %.2f'%g, m2)
    if abs(m2['I'] + 14.0) < 0.15: break
    g += (-14.0 - m2['I'])
# 2) áudio dos B-rolls
stems = [
 ('arrasto', 'b_c695', 0.1, 2.5, 1.0, 277/30, -32.0, 'acompressor=threshold=-44dB:ratio=4:attack=10:release=200:makeup=1,'),
 ('tijolo1', 'b_ee33', 0.0, 46*1.25/30, 1.25, 468/30, -34.0, ''),
 ('queda',   'b_1058', 6/24, (76-27)*1.25/30, 1.25, (790+27)/30, -34.0, ''),
 ('acumula', 'b_ee33', 58/24, 84*1.25/30, 1.25, 966/30, -34.0, ''),
]
ins = []
for name, src, ss, dur, tempo, at, target, pre in stems:
    out = f'{R}/work/st_{name}.wav'; od = dur / tempo
    af = f"atrim={ss}:{ss+dur},asetpts=N/SR/TB,aresample=48000,highpass=f=120,{pre}" + (f"atempo={tempo}," if tempo != 1 else '') + f"afade=t=in:st=0:d=0.04,afade=t=out:st={od-0.10:.3f}:d=0.10,aformat=channel_layouts=stereo"
    run(['ffmpeg','-v','error','-y','-i',f'{R}/src/{src}.mp4','-af',af,'-c:a','pcm_s24le',out])
    o = run(['ffmpeg','-hide_banner','-nostats','-i',out,'-af','ebur128=peak=true','-f','null','-']).stderr
    M = [float(x) for x in re.findall(r' M:\s*(-?[\d.]+)', o)]; pk = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
    gain = target - max(M)
    print(name, 'M max %.1f LUFS'%max(M), 'pico %.1f'%pk, '-> ganho %.1f dB, pico final %.1f dBFS'%(gain, pk+gain), 'em %.3f s'%at)
    ins.append((out, at, gain))
# 3) efeitos da biblioteca
sfx = [  # arquivo, instante do evento, posição do pico no arquivo, pico alvo dBFS, pico do arquivo
 ('Whoosh_Swipe9.mp3', 277/30, 0.16, -24.0, -1.8), ('Whoosh_Fino6.mp3', 468/30, 0.73, -25.0, -8.4),
 ('Whoosh_Swipe9.mp3', 790/30, 0.16, -24.0, -1.8), ('Whoosh_Swipe9.mp3', 966/30, 0.16, -25.0, -1.8),
 ('Whoosh_Fino6.mp3', 1050/30, 0.73, -25.0, -8.4),
 ('HUD_Pop-Up2.mp3', 125/30, 0.095, -26.0, -2.3), ('HUD_Pop-Up2.mp3', 570/30, 0.095, -26.0, -2.3), ('HUD_Pop-Up2.mp3', 877/30, 0.095, -26.0, -2.3),
]
cmd = ['ffmpeg','-v','error','-y','-i',f'{R}/work/voz.wav']; parts = []; labels = ['[0:a]']
n = 1
for out, at, gain in ins:
    cmd += ['-i', out]; parts.append(f"[{n}:a]volume={gain:.2f}dB,adelay={int(round(at*1000))}:all=1[s{n}]"); labels.append(f'[s{n}]'); n += 1
for f, at, pkpos, tgt, pk in sfx:
    cmd += ['-i', f'{S}/{f}']; d = max(0, at - pkpos)
    parts.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=160,volume={tgt-pk:.2f}dB,adelay={int(round(d*1000))}:all=1[s{n}]"); labels.append(f'[s{n}]'); n += 1
dur = 1370/30
parts.append(''.join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,alimiter=limit=0.87:level=0:attack=4:release=60,atrim=0:{dur:.4f},afade=t=out:st={dur-0.08:.4f}:d=0.08[m]")
r = run(cmd + ['-filter_complex', ';'.join(parts), '-map', '[m]', '-ar', '48000', '-c:a', 'pcm_s24le', f'{R}/work/mix.wav']); print(r.stderr[-400:])
print('mix', meas(f'{R}/work/mix.wav'))
# só os B-rolls e efeitos (sem voz), para medir a distância
r = run(cmd + ['-filter_complex', ';'.join(parts[:-1]) + ';' + ''.join(labels[1:]) + f"amix=inputs={len(labels)-1}:normalize=0:duration=longest[m]", '-map', '[m]', '-ar', '48000', '-c:a', 'pcm_s24le', f'{R}/work/bed.wav'])
print('bed (B-rolls + efeitos, sem voz)', meas(f'{R}/work/bed.wav'))
print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1',f'{R}/work/mix.wav'],capture_output=True,text=True).stdout)
