# Mixa a narração com os efeitos da biblioteca memoria/sfx. Voz na frente; efeito com pico abaixo da média da voz.
import json, re, subprocess, sys
SFXDIR = '/workspace/borderline-sem-estigmas/memoria/sfx/'
plan = json.load(open('../build/plan.json'))
END = plan['END']

def run(args):
    return subprocess.run(['ffmpeg', '-hide_banner', '-y'] + args, capture_output=True, text=True)

def peak_db(path, af):
    out = run(['-i', path, '-af', af + ',volumedetect', '-f', 'null', '-']).stderr
    m = re.search(r'max_volume: (-?[\d.]+) dB', out); return float(m.group(1))

# 1) voz: passa-altas, compressão leve e nível
r = run(['-i', 'narr_edit.wav', '-af', 'highpass=f=75,acompressor=threshold=-26dB:ratio=3:attack=6:release=90:makeup=5,loudnorm=I=-15:TP=-2:LRA=8,aresample=48000', '-ac', '2', 'voice.wav'])
assert r.returncode == 0, r.stderr[-400:]

# 2) efeitos
inputs = ['-i', 'voice.wav']; filt = []; labels = ['[v0]']
filt.append(f'[0:a]apad=whole_dur={END:.3f}[v0]')
log = []
for i, s in enumerate(plan['SFX']):
    path = SFXDIR + s['file']
    pre = []
    if 'ss' in s or 'dur' in s:
        a = s.get('ss', 0); pre.append(f"atrim=start={a}:end={a + s.get('dur', 9)}"); pre.append('asetpts=PTS-STARTPTS')
    pre.append(f"highpass=f={s.get('hp', 120)}")
    chain = ','.join(pre)
    pk = peak_db(path, chain)
    gain = s['peak'] - pk
    fade = s.get('dur')
    extra = f",afade=t=out:st={max(0, fade - 0.25):.2f}:d=0.25" if fade else ''
    inputs += ['-i', path]
    filt.append(f"[{i + 1}:a]{chain},volume={gain:.2f}dB{extra},aresample=48000,aformat=channel_layouts=stereo,adelay={int(round(s['t'] * 1000))}:all=1[s{i}]")
    labels.append(f'[s{i}]'); log.append((round(s['t'], 2), s['file'].split('/')[-1], s['peak'], round(gain, 1)))
filt.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=longest,atrim=end={END:.3f}[m]')
r = run(inputs + ['-filter_complex', ';'.join(filt), '-map', '[m]', '-ar', '48000', 'mix_pre.wav'])
assert r.returncode == 0, r.stderr[-600:]

# 3) nível final: -14 LUFS, pico até -1 dBTP
def lufs(path):
    out = run(['-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', out)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', out)[-1]); return I, tp
I, tp = lufs('mix_pre.wav'); g = -14.0 - I
r = run(['-i', 'mix_pre.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled', '-ar', '48000', 'mix.wav'])
assert r.returncode == 0, r.stderr[-400:]
I2, tp2 = lufs('mix.wav'); Iv, tpv = lufs('voice.wav')
print('voz', Iv, tpv, '| pré', I, tp, '| ganho', round(g, 2), '| final', I2, tp2)
for l in log: print(l)
