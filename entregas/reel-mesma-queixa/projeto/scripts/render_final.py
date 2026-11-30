# Compõe as camadas de texto sobre o vídeo limpo (cortes secos, sem transição) e junta o master de áudio
import json, subprocess
W="/tmp/claude-0/-workspace-borderline-sem-estigmas/862dc1af-388f-517b-9cad-56c1c8a3efa8/scratchpad/work/out/"
ev=json.load(open(W+"textos/eventos.json"))
cmd=["ffmpeg","-v","error","-y","-i",W+"video_limpo.mp4"]
for n,a,b,t,k in ev: cmd+=["-i",W+"textos/"+n+".png"]
cmd+=["-i",W+"master.wav"]
fc=[]; last="0:v"
for i,(n,a,b,t,k) in enumerate(ev,1):
    fa=round(a*30); fb=round(b*30)          # liga e desliga em quadro inteiro
    fc.append("[%s][%d:v]overlay=enable='between(n,%d,%d)'[v%d]"%(last,i,fa,fb-1,i)); last="v%d"%i
cmd+=["-filter_complex",";".join(fc),"-map","[%s]"%last,"-map","%d:a"%(len(ev)+1),
      "-c:v","libx264","-crf","18","-preset","slow","-profile:v","high","-pix_fmt","yuv420p","-r","30",
      "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",
      "-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart","-shortest",W+"reel-mesma-queixa.mp4"]
subprocess.run(cmd,check=True)
