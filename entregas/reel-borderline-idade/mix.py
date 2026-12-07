import subprocess
S="/workspace/borderline-sem-estigmas/memoria/sfx"
ev=[(0.00,'editorpro/HUD_Pop-Up2.mp3',0,0.7,-15),(5.80,'editorpro/Whoosh_Swipe9.mp3',0,0.6,-16),
(7.26,'editorpro/Futurista_Click7.mp3',0,0.8,-17),(13.20,'editorpro/Futurista_Click4.mp3',0,0.8,-15),
(16.06,'editorpro/Futurista_Click7.mp3',0,0.8,-17),(17.48,'editorpro/HUD_Pop-Up2.mp3',0,0.7,-16),
(21.70,'editorpro/Whoosh_Fino6.mp3',0,1.4,-16),(24.68,'editorpro/Futurista_Click4.mp3',0,0.8,-17),
(25.94,'editorpro/Futurista_Click4.mp3',0,0.8,-15),(26.62,'editorpro/Whoosh_Swipe9.mp3',0,0.6,-17),
(28.82,'editorpro/Futurista_Click7.mp3',0,0.8,-17),(32.24,'editorpro/Futurista_Click7.mp3',0,0.8,-17),
(33.54,'editorpro/HUD_Pop-Up2.mp3',0,0.7,-16),(35.15,'editorpro/Whoosh_Fino6.mp3',0,1.4,-16),
(38.30,'gerados/Carimbo_tipografico_papel.mp3',0.20,0.45,-12),(38.72,'editorpro/Whoosh_Swipe9.mp3',0,0.6,-17),
(44.88,'editorpro/Futurista_Click7.mp3',0,0.8,-17),(45.84,'editorpro/Futurista_Click7.mp3',0,0.8,-18),
(47.30,'editorpro/HUD_Pop-Up2.mp3',0,0.7,-15),(49.10,'gerados/Ding_suave_1500Hz.mp3',0.1,1.1,-20)]
def peak(f,a,d):
    o=subprocess.run(['ffmpeg','-ss',str(a),'-t',str(d),'-i',f'{S}/{f}','-af','highpass=f=150,volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float([l for l in o.splitlines() if 'max_volume' in l][0].split()[-2])
inp=['-i','in.mov']; fc=[]
fc.append("[0:a]atrim=0:50.2,asetpts=PTS-STARTPTS,highpass=f=70,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=2,equalizer=f=3500:t=q:w=1:g=2,volume=VG[v]")
for k,(t,f,a,d,tg) in enumerate(ev):
    p=peak(f,a,d); inp+=['-i',f'{S}/{f}']
    fc.append(f"[{k+1}:a]atrim={a}:{a+d},asetpts=PTS-STARTPTS,highpass=f=150,afade=t=out:st={d-0.12:.2f}:d=0.12,volume={tg-p:.2f}dB,aresample=44100,aformat=channel_layouts=stereo,adelay={int(t*1000)}|{int(t*1000)}[s{k}]")
sx=''.join(f'[s{k}]' for k in range(len(ev)))
fc.append(f"{sx}amix=inputs={len(ev)}:normalize=0[fx]")
fc.append("[v][fx]amix=inputs=2:normalize=0,afade=t=out:st=50.1:d=0.1,alimiter=limit=0.84:level=false,atrim=0:50.2[out]")
open('fc.txt','w').write(';\n'.join(fc)); open('inp.txt','w').write('\n'.join(inp))
