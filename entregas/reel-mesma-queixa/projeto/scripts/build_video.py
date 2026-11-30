# Monta o vídeo limpo 1080x1920 30 fps: cenas interpoladas -> cor -> lanczos + unsharp -> congelamento final
import cv2, numpy as np, subprocess, glob, sys, json
W="/tmp/claude-0/-workspace-borderline-sem-estigmas/862dc1af-388f-517b-9cad-56c1c8a3efa8/scratchpad/work/"
src=cv2.VideoCapture(W+"../src/in.mp4")
N=[101,88,91,129,72]; FREEZE=75
# correção discreta só nas três visitas: (ganho de saturação, desvio a, desvio b, gama de luminância)
COR={1:(1.10,0.0,0.0,1.00), 2:(0.88,-1.0,-2.2,1.00), 3:(1.00,0.0,0.0,0.93)}
def corrige(f,k):
    if k not in COR: return f
    s,da,db,g=COR[k]
    lab=cv2.cvtColor(f.astype(np.float32)/255.0,cv2.COLOR_BGR2LAB)  # L 0..100, a/b +-127
    lab[...,1]=lab[...,1]*s+da; lab[...,2]=lab[...,2]*s+db
    if g!=1.0: lab[...,0]=100.0*np.power(np.clip(lab[...,0],0,100)/100.0,g)
    return np.clip(cv2.cvtColor(lab,cv2.COLOR_LAB2BGR)*255.0+0.5,0,255).astype(np.uint8)
cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","480x854","-r","30","-i","-",
     "-vf","scale=1080:-2:flags=lanczos+accurate_rnd+full_chroma_int,crop=1080:1920,unsharp=5:5:0.55:5:5:0.0,format=yuv420p",
     "-c:v","libx264","-crf","12","-preset","slow","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-movflags","+faststart",W+"out/video_limpo.mp4"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
tot=0; st={}
for k,n in enumerate(N,1):
    fs=sorted(glob.glob(W+"mci/s%d/*.png"%k)); assert len(fs)>=n,(k,len(fs))
    if k==1:
        ok,f0=src.read(); d=np.abs(cv2.imread(fs[0]).astype(int)-f0.astype(int)).mean(); print("dif 1o quadro interpolado x original: %.2f"%d)
    acc=[]
    for fpath in fs[:n]:
        f=corrige(cv2.imread(fpath),k); p.stdin.write(f.tobytes()); tot+=1
        if tot%6==0:
            lab=cv2.cvtColor(f.astype(np.float32)/255.0,cv2.COLOR_BGR2LAB); acc.append((lab[...,0].mean(),lab[...,1].mean(),lab[...,2].mean(),np.hypot(lab[...,1],lab[...,2]).mean()))
    st[k]=np.mean(acc,axis=0).round(1).tolist()
for _ in range(FREEZE): p.stdin.write(f.tobytes()); tot+=1
p.stdin.close(); p.wait(); print("quadros",tot,"dur %.3f"%(tot/30)); print("depois da cor (L,a,b,croma):",json.dumps(st))
