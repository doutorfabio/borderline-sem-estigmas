import subprocess, numpy as np, math, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT, FONT = sys.argv[1], sys.argv[2], sys.argv[3]
W,H,FPS = 1080,1920,24
N = int(13.0*FPS)
INK = (140,24,20)
bub = [(445,600),(662,600),(876,597),(465,779),(668,778),(878,779),(670,960)]
T0, STEP, DUR = 8.84, 0.2786, 0.22
random.seed(7)
rots = [random.uniform(-4,4) for _ in bub]
font = ImageFont.truetype(FONT, 50)
rng = np.random.default_rng(3)
def stamp_img(i):
    txt = f"DIA {i+1}"
    bb = font.getbbox(txt); w,h = bb[2]-bb[0], bb[3]-bb[1]
    im = Image.new('L',(w+40,h+40),0); d=ImageDraw.Draw(im)
    d.text((20-bb[0],20-bb[1]),txt,font=font,fill=255)
    a = np.asarray(im).astype(float)/255
    nz = Image.fromarray((rng.uniform(0,255,a.shape)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))
    noise = 0.80+0.20*np.asarray(nz).astype(float)/255*1.0  # tinta irregular, suave
    a = a*noise
    return Image.fromarray((a*255).astype(np.uint8)).rotate(rots[i],resample=Image.BICUBIC,expand=True)
stamps = [stamp_img(i) for i in range(len(bub))]
def ease_out(x): return 1-(1-x)**3
dec = subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
pill = (340,1396,964,1481)
for f in range(N):
    raw = dec.stdout.read(W*H*3)
    if len(raw)<W*H*3: break
    t = f/FPS
    fr = Image.frombytes('RGB',(W,H),raw)
    # carimbos
    for i,(cx,cy) in enumerate(bub):
        ts = T0+i*STEP
        if t < ts: continue
        p = min(1,(t-ts)/DUR)
        s = 1.35-0.35*ease_out(p)
        op = min(1,p*3)
        st = stamps[i]
        if s!=1: st = st.resize((max(1,int(st.width*s)),max(1,int(st.height*s))),Image.BICUBIC)
        mask = st.point(lambda v: int(v*op*0.92))
        col = Image.new('RGB',st.size,INK)
        fr.paste(col,(int(cx-st.width/2),int(cy-st.height/2)),mask)
    # pulso do botão
    ov = Image.new('L',(W,H),0); d = ImageDraw.Draw(ov); draw=False
    for tp in (11.69,):
        if tp <= t < tp+0.7:
            p=(t-tp)/0.7; e=14*ease_out(p); a=int(200*(1-p))
            x0,y0,x1,y1=pill
            d.rounded_rectangle((x0-e,y0-e,x1+e,y1+e),radius=(y1-y0)/2+e,outline=a,width=5); draw=True
    if draw:
        fr.paste(Image.new('RGB',(W,H),(245,232,212)),(0,0),ov.filter(ImageFilter.GaussianBlur(1)))
    # aproximação lenta 1.00 -> 1.035
    z = 1+0.035*(0.5-0.5*math.cos(math.pi*min(1,t/13.0)))
    if z>1.0005:
        cw,ch = W/z,H/z; x0=(W-cw)/2; y0=(H-ch)*0.42
        fr = fr.resize((W,H),Image.BICUBIC,box=(x0,y0,x0+cw,y0+ch))
    # fade final 0,1 s
    if t > 13.0-0.1:
        k = max(0,(13.0-t)/0.1); fr = Image.eval(fr, lambda v: int(v*k))
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.wait()
print('done')
