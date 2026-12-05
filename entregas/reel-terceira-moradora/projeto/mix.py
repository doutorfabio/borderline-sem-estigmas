import subprocess,re,sys
S='/workspace/borderline-sem-estigmas/memoria/sfx/'
# (tempo, arquivo, inicio no arquivo, duração, pico alvo dBFS, passa-alta)
EV=[(0.10,'gerados/Ficha_deslizando_e_carimbo.m4a',1.25,1.1,-13,120),
(3.05,'editorpro/HUD_Pop-Up2.mp3',0,0.7,-10,0),(4.15,'editorpro/Futurista_Click4.mp3',0,0.8,-11,0),
(6.47,'editorpro/HUD_Pop-Up2.mp3',0,0.7,-10,0),(12.49,'editorpro/HUD_Pop-Up2.mp3',0,0.7,-10,0),
(13.93,'gerados/Relogio_tique_seco.mp3',0.07,2.05,-15,300),(16.90,'editorpro/Futurista_Click7.mp3',0,0.8,-11,0),
(17.70,'editorpro/HUD_Pop-Up2.mp3',0,0.7,-10,0),(20.66,'editorpro/Whoosh_Swipe9.mp3',0,0.6,-13,0),
(23.45,'gerados/Carimbo_tipografico_papel.mp3',1.40,0.5,-7,150),(25.22,'editorpro/Whoosh_Fino6.mp3',0,1.0,-14,0),(25.85,'../../.claude/skills/media-use/audio/assets/sfx/key-press.mp3',0,0.4,-14,0),(25.97,'editorpro/UI_Interface6.mp3',0,1.4,-17,0),(27.45,'../../.claude/skills/media-use/audio/assets/sfx/key-press.mp3',0,0.4,-15,0)]
def peak(f,ss,d,hp):
    af=(f'highpass=f={hp},' if hp else '')+'volumedetect'
    o=subprocess.run(['ffmpeg','-ss',str(ss),'-t',str(d),'-i',S+f,'-af',af,'-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
VG=float(sys.argv[1]) if len(sys.argv)>1 else 4.0
SG=float(sys.argv[2]) if len(sys.argv)>2 else 0.0
ins=['-i','src.mov'];fc=f"[0:a]aresample=48000,volume=0:enable='gte(t,25.25)',highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,volume={VG}dB[v];";tags=''
for n,(t,f,ss,d,tg,hp) in enumerate(EV,1):
    g=tg-peak(f,ss,d,hp)+SG;ins+=['-ss',str(ss),'-t',str(d),'-i',S+f];ms=int(t*1000)
    fc+=f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,{'highpass=f=%d,'%hp if hp else ''}volume={g:.2f}dB,afade=t=in:d=0.01,afade=t=out:st={d-0.08:.2f}:d=0.08,adelay={ms}|{ms}[s{n}];";tags+=f'[s{n}]'
fc+=f"{tags}amix=inputs={len(EV)}:normalize=0[fx];[v]aformat=channel_layouts=stereo[vs];[vs][fx]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=false:attack=3:release=60,atrim=0:29.2667,afade=t=out:st=29.1:d=0.1667[o]"
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ar','48000','mix.wav'],check=True)
o=subprocess.run(['ffmpeg','-i','mix.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+([-\d.]+) LUFS',o)[-1],re.findall(r'Peak:\s+([-\d.]+) dBFS',o)[-1])
