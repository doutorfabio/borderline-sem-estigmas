import subprocess as sp,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
# nome, N quadros, fonte ini, fim, recorte ini (x,y,larg), recorte fim
J=[("n04a",83,336,372,(0,0,540),(14,0,505)),("n04b",59,372,386,(14,0,505),(0,0,405)),("n09",67,865,896,None,None)]
def go(j):
    n,N,a,b,c0,c1=j;k=N/(b-a)
    sp.run(["ffmpeg","-v","error","-y","-i","v.mp4","-an","-vf",f"trim=start_frame={a}:end_frame={b},setpts=(PTS-STARTPTS)*{k},tpad=stop_mode=clone:stop=4,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,trim=end_frame={N},setpts=N/24/TB","-r","24","-c:v","libx264","-crf","8","-preset","fast",f"seg/{n}_r.mp4"],check=True)
    c=cv2.VideoCapture(f"seg/{n}_r.mp4");p=sp.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 720x1280 -r 24 -i - -c:v libx264 -pix_fmt yuv420p -crf 10 -preset fast seg/{n}.mp4",shell=True,stdin=sp.PIPE);i=0
    while True:
        ok,f=c.read()
        if not ok:break
        if c0:
            u=i/(N-1);x,y,w=[p0+(p1-p0)*u for p0,p1 in zip(c0,c1)];z=720/w
            f=cv2.warpAffine(f,np.float32([[z,0,-x*z],[0,z,-y*z]]),(720,1280),flags=cv2.INTER_LANCZOS4)
        p.stdin.write(f.tobytes());i+=1
    p.stdin.close();p.wait();print(n,i)
with T(3) as t:list(t.map(go,J))
L=["s01","s02","s03a","s03b","n04a","n04b","s05","s06","s07","s08","n09","s10","s11a","s11b"]
open("l2.txt","w").write("".join(f"file 'seg/{s}.mp4'\n" for s in L))
sp.run("ffmpeg -v error -y -f concat -safe 0 -i l2.txt -vf setpts=N/24/TB -r 24 -c:v libx264 -crf 8 -preset fast base.mp4",shell=True,check=True)
