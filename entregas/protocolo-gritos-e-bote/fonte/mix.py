# Mixa narração + SFX da biblioteca e junta com o vídeo base e a camada de texto.
# uso: python3 mix.py cfg.json
import json, subprocess, re, sys, os
cfg = json.load(open(sys.argv[1]))
SFX = '/workspace/borderline-sem-estigmas/memoria/sfx/'
T = cfg['dur']; OFF = cfg.get('off', 0.25)

def run(a, **k):
    return subprocess.run(a, capture_output=True, text=True, **k)

def lufs(f):
    r = run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
    i = re.findall(r'I:\s+(-?[0-9.]+) LUFS', r)[-1]
    p = re.findall(r'Peak:\s+(-?[0-9.]+) dBFS', r)[-1]
    return float(i), float(p)

def peak(f, ss, d):
    r = run(['ffmpeg', '-hide_banner', '-ss', str(ss), '-t', str(d), '-i', f, '-af', 'highpass=f=150,volumedetect', '-f', 'null', '-']).stderr
    return float(re.search(r'max_volume: (-?[0-9.]+)', r).group(1))

# 1 voz: ganho linear até -14,6 LUFS, sem compressor
vin = cfg['voice']; vend = cfg['voice_end']  # fim útil da narração no arquivo
fo = cfg.get('voice_fade', 0.05)
run(['ffmpeg', '-v', 'error', '-y', '-i', vin, '-af', f'atrim=0:{vend},afade=t=out:st={vend-fo}:d={fo},aresample=48000', '-ac', '2', 'v0.wav'], check=True)
i0, p0 = lufs('v0.wav'); g = -14.6 - i0
d = int(OFF * 1000)
run(['ffmpeg', '-v', 'error', '-y', '-i', 'v0.wav', '-af', f'volume={g:.2f}dB,adelay={d}|{d},apad,atrim=0:{T}', 'voz.wav'], check=True)
print('voz: LUFS in %.1f pico %.1f ganho %.1f dB' % (i0, p0, g))

# 2 efeitos
args = []; fc = []
for n, (f, ss, dur, t, pk) in enumerate(cfg['sfx']):
    path = SFX + f; gdb = pk - peak(path, ss, dur); dl = int(max(0, t) * 1000)
    args += ['-i', path]
    fc.append(f"[{n}:a]atrim={ss}:{ss+dur},asetpts=PTS-STARTPTS,highpass=f=150,aformat=sample_rates=48000:channel_layouts=stereo,volume={gdb:.1f}dB,afade=t=out:st={max(0,dur-0.12)}:d=0.12,adelay={dl}|{dl}[s{n}]")
fc.append(''.join(f'[s{n}]' for n in range(len(cfg['sfx']))) + f"amix=inputs={len(cfg['sfx'])}:normalize=0,apad,atrim=0:{T}[x]")
run(['ffmpeg', '-v', 'error', '-y'] + args + ['-filter_complex', ';'.join(fc), '-map', '[x]', 'sfx.wav'], check=True)

# 3 mix com limitador sem ganho automático (level=0)
def mix(extra):
    run(['ffmpeg', '-v', 'error', '-y', '-i', 'voz.wav', '-i', 'sfx.wav', '-filter_complex',
         f"[0:a][1:a]amix=inputs=2:normalize=0,volume={extra:.2f}dB,alimiter=limit=0.79:level=0:attack=3:release=60,afade=t=out:st={T-0.12}:d=0.12[m]",
         '-map', '[m]', '-ar', '48000', 'mix.wav'], check=True)
    return lufs('mix.wav')
i1, p1 = mix(0.0)
if abs(i1 + 14.0) > 0.25:
    i1, p1 = mix(-14.0 - i1)
print('mix: %.1f LUFS, pico %.1f dBFS' % (i1, p1))

# 4 vídeo: base + camada de texto por número de quadro + fade final de 0,1 s
out = cfg['out']
run(['ffmpeg', '-v', 'error', '-y', '-i', cfg['base'], '-framerate', '30', '-i', cfg['ov'] + '/%05d.png', '-i', 'mix.wav', '-filter_complex',
     f"[0:v]setpts=N/30/TB,tpad=stop_mode=clone:stop_duration=0.3[b];[1:v]setpts=N/30/TB,format=rgba[o];[b][o]overlay=0:0:format=auto,fade=t=out:st={T-0.1}:d=0.1,format=yuv420p[v]",
     '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-t', str(T), '-movflags', '+faststart', out], check=True)
print('ok', out, os.path.getsize(out) // 1024, 'KB')
