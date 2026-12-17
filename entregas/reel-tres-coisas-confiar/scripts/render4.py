import subprocess, numpy as np, sys
from PIL import Image
D='/tmp/claude-0/s/412388033064/scratchpad/v/'
W,H,FPS=1080,1920,30
N=1943
# b-roll: (arquivo, t_in, t_out, quadro inicial no clipe)
BR=[('broll1.mp4',11.015,16.221,0),('broll2.mp4',28.575,31.433,30),('broll3.mp4',50.318,53.567,20)]
# zoom do vídeo dele: (t0,t1,z0,z1)
ZM=[(0.0,4.867,1.00,1.04),(8.033,10.867,1.00,1.05),(16.221,20.0,1.00,1.04),(20.0,21.033,1.10,1.10),(24.7,28.575,1.00,1.06),(31.433,35.933,1.10,1.10),(35.933,38.167,1.08,1.08),(40.20,41.233,1.08,1.08),(41.233,43.4,1.10,1.12),(47.533,50.667,1.10,1.10),(53.567,61.6,1.00,1.08),(61.6,64.8,1.00,1.05)]
FLASH=[11.015,16.221]
import glob
GANCHO=Image.open('/tmp/claude-0/s/412388033064/scratchpad/v/gancho.png').convert('RGBA')
MOT=[(32.379,sorted(glob.glob('/tmp/claude-0/s/412388033064/scratchpad/motion/f1/f*.png'))),(46.597,sorted(glob.glob('/tmp/claude-0/s/412388033064/scratchpad/motion/f2/f*.png'))),(58.762,sorted(glob.glob('/tmp/claude-0/s/412388033064/scratchpad/motion/f3/f*.png')))]
CY=0.40  # foco vertical do zoom (rosto)
def load(f):
    raw=subprocess.run(['ffmpeg','-v','error','-i',D+f,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
brf=[load(b[0]) for b in BR]
AI=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/tmp/claude-0/s/412388033064/scratchpad/hf/carta1080.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,H,W,3)
def zoom(img,z):
    if z<=1.0005: return img
    cw,ch=W/z,H/z; x0=(W-cw)/2; y0=min(max(H*CY-ch*CY,0),H-ch)
    return img.resize((W,H),Image.BICUBIC,box=(x0,y0,x0+cw,y0+ch))
def zf(t):
    for a,b,z0,z1 in ZM:
        if a<=t<b: return z0+(z1-z0)*(t-a)/(b-a)
    return 1.0
dec=subprocess.Popen(['ffmpeg','-v','error','-i',D+'base1080.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
mode=sys.argv[1] if len(sys.argv)>1 else 'full'
want={int(round(float(x)*FPS)) for x in sys.argv[2:]}
if mode=='full':
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',D+'video_v7.mp4'],stdin=subprocess.PIPE)
i=0
while True:
    raw=dec.stdout.read(W*H*3)
    if not raw: break
    t=i/FPS
    if 1200<=i<1207: i+=1; continue
    if mode=='stills' and i not in want: i+=1; continue
    src=None
    for k,(f,a,b,s0) in enumerate(BR):
        if a<=t<b:
            span=min(len(brf[k])-1-s0,int(round((b-a)*FPS))); j=s0+int((t-a)/(b-a)*span)
            img=Image.fromarray(brf[k][j]); img=zoom(img,1.0+0.04*(t-a)/(b-a)); src=img; break
    if src is None:
        if 84<=i<146:
            a=AI[min(i,len(AI)-1)].astype(np.float32)
            if i<86:
                w=(i-83)/3; a=a*w+np.frombuffer(raw,np.uint8).reshape(H,W,3).astype(np.float32)*(1-w)
            raw=np.clip(a,0,255).astype(np.uint8).tobytes()
        src=zoom(Image.frombuffer('RGB',(W,H),raw,'raw','RGB',0,1),zf(t))
    for t0,fr in MOT:
        k=int(round((t-t0)*FPS))
        if 0<=k<len(fr):
            src=src.convert('RGBA'); src.alpha_composite(Image.open(fr[k]).convert('RGBA')); src=src.convert('RGB')
    if t<4.867:
        al=min(1,max(0,(4.58-t)/0.18))
        g=GANCHO if al>=1 else Image.fromarray((np.asarray(GANCHO).astype(np.float32)*[1,1,1,al]).astype(np.uint8),'RGBA')
        src=src.convert('RGBA'); src.alpha_composite(g); src=src.convert('RGB')
    arr=np.asarray(src).astype(np.float32)
    for ft in FLASH:
        d=round((t-ft)*FPS)
        if 0<=d<3: a=[0.75,0.4,0.12][d]; arr=arr*(1-a)+255*a
    last=N-1-i
    if last<3: arr=arr*(last/3)
    out=np.clip(arr,0,255).astype(np.uint8)
    if mode=='full': enc.stdin.write(out.tobytes())
    else: Image.fromarray(out).save(D+f'still_{t:05.2f}.jpg',quality=90)
    i+=1
if mode=='full': enc.stdin.close(); enc.wait()
print('quadros',i)
