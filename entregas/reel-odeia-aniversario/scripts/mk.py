import subprocess as sp
from concurrent.futures import ThreadPoolExecutor as T
from segs import *
def go(s):
    n,a,b,i,o=s;N=b-a
    fi=round(i*F); fo=fi+N if o is None else round(o*F)
    k=N/(fo-fi)
    vf=f"trim=start_frame={fi}:end_frame={fo},setpts=(PTS-STARTPTS)*{k}"
    if o is not None: vf+=f",tpad=stop_mode=clone:stop=4,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none"
    vf+=f",trim=end_frame={N},setpts=N/24/TB"
    sp.run(["ffmpeg","-v","error","-y","-i","v.mp4","-an","-vf",vf,"-r","24","-c:v","libx264","-crf","10","-preset","fast",f"seg/{n}.mp4"],check=True)
    c=sp.run(f"ffprobe -v error -count_frames -show_entries stream=nb_read_frames -of csv=p=0 seg/{n}.mp4",shell=True,capture_output=True,text=True).stdout.strip()
    return n,N,c,round(1/k,3)
with T(4) as t:
    for r in t.map(go,SEG): print(r)
open("l.txt","w").write("".join(f"file 'seg/{s[0]}.mp4'\n" for s in SEG))
sp.run("ffmpeg -v error -y -f concat -safe 0 -i l.txt -c copy base.mp4",shell=True,check=True)
