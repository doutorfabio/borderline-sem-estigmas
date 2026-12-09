import subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BG, OUT, ANTON, INTER = sys.argv[1:5]
W,H,FPS,DUR = 1080,1920,24,3.0
INK=(140,24,20); CREAM=(239,228,208)
bg0 = Image.open(BG).convert('RGB')
fA = ImageFont.truetype(ANTON,118); fS = ImageFont.truetype(INTER,46); fB = ImageFont.truetype(ANTON,58)
def eo(x): x=max(0,min(1,x)); return 1-(1-x)**3
lines = [("PROTOCOLO 7 DIAS",fA,INK,0.15),("Quem tem borderline não precisa",fS,INK,0.35),("assistir nem concordar.",fS,INK,0.45),("Garantia de 7 dias.",fS,INK,0.60)]
bx0,bx1,by0,by1 = 110,970,720,1130
enc = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-c:v','libx264','-crf','16','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
N=int(DUR*FPS)
for f in range(N):
    t=f/FPS
    z=1+0.02*(t/DUR); cw,ch=W/z,H/z
    fr=bg0.resize((W,H),Image.BICUBIC,box=((W-cw)/2,(H-ch)*0.42,(W-cw)/2+cw,(H-ch)*0.42+ch))
    d=eo(t/0.35)
    fr=Image.blend(fr, fr.filter(ImageFilter.GaussianBlur(14)), 0.9*d)
    fr=Image.eval(fr, lambda v,k=1-0.6*d: int(v*k))
    # quadro creme desce
    p=eo((t-0.05)/0.4); off=int((1-p)*-140)
    if p>0:
        sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle((bx0+8,by0+off+14,bx1+8,by1+off+14),12,fill=int(110*p))
        fr.paste((0,0,0),(0,0),sh.filter(ImageFilter.GaussianBlur(14)))
        bd=Image.new('L',(W,H),0); ImageDraw.Draw(bd).rounded_rectangle((bx0,by0+off,bx1,by1+off),10,fill=int(255*min(1,p*2)))
        fr.paste(CREAM,(0,0),bd)
        dr=ImageDraw.Draw(fr)
        y=by0+off+60
        for i,(txt,fn,col,ts) in enumerate(lines):
            q=eo((t-ts)/0.3)
            bb=fn.getbbox(txt); w=bb[2]-bb[0]; h=bb[3]-bb[1]
            if q>0:
                layer=Image.new('L',(W,H),0); ImageDraw.Draw(layer).text(((W-w)/2-bb[0], y+int((1-q)*24)-bb[1]),txt,font=fn,fill=int(255*q))
                fr.paste(col,(0,0),layer)
            y+= h + (44 if i==0 else (18 if i==1 else 34))
    # botão
    q=eo((t-0.50)/0.25)
    if q>0:
        txt="Toque em Saiba mais"; bb=fB.getbbox(txt); w=bb[2]-bb[0]; h=bb[3]-bb[1]
        s=0.9+0.1*q + (0.03*math.sin(math.pi*min(1,max(0,(t-1.62)/0.3))) )
        pw,ph=(w+110)*s,(h+56)*s; cx,cy=W/2,1255
        m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle((cx-pw/2,cy-ph/2,cx+pw/2,cy+ph/2),ph/2,fill=int(255*q))
        fr.paste(INK,(0,0),m)
        tl=Image.new('L',(W,H),0); ImageDraw.Draw(tl).text((cx-w/2-bb[0],cy-h/2-bb[1]),txt,font=fB,fill=int(255*q))
        fr.paste(CREAM,(0,0),tl)
    if t>DUR-0.1: k=max(0,(DUR-t)/0.1); fr=Image.eval(fr,lambda v:int(v*k))
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); print('ok')
