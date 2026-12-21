import sys, subprocess, numpy as np, cv2
sys.path.insert(0,'/tmp/claude-0/s/786006584486/scratchpad/scripts')
from PIL import Image, ImageDraw, ImageFilter
import overlay as O
R=O.R
subprocess.run(['ffmpeg','-v','error','-y','-ss','6.9','-i',R+'work/B_copy.mp4','-frames:v','1','-vf','scale=1080:1920:flags=lanczos,unsharp=5:5:0.6:5:5:0.0',R+'work/thumb_base.png'],check=True)
im=Image.open(R+'work/thumb_base.png').convert('RGBA'); W,H=im.size
g=np.zeros((H,W,4),np.uint8); a=np.clip((720-np.arange(H))/720,0,1)**1.3*150; g[...,3]=a[:,None].astype(np.uint8)
im=Image.alpha_composite(im,Image.fromarray(g,'RGBA'))
sp,org,(bw,bh)=O.sprite_hl('BORDERLINE',1,size=170); cx=W//2; top=276
im.alpha_composite(sp,(int(cx-bw/2-org[0]),int(top-org[1])))
f=O.font(O.MONT,80); txt='HÁ 800 ANOS'; l,t,r,b=f.getbbox(txt); w=r-l; y=top+bh+26
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).text((cx-w/2-l,y-t+3),txt,font=f,fill=255,stroke_width=4,stroke_fill=255)
lay=Image.new('RGBA',(W,H),(0,0,0,0)); lay.putalpha(sh.filter(ImageFilter.GaussianBlur(7)))
im=Image.alpha_composite(im,lay); ImageDraw.Draw(im).text((cx-w/2-l,y-t),txt,font=f,fill=(255,255,255,255))
im.convert('RGB').save(R+'out/capa.png')
print('texto y',top,'a',y+(b-t),'| faixa x',int(cx-bw/2),int(cx+bw/2))
d=cv2.FaceDetectorYN.create(R+'assets/yunet.onnx','',(W,H),0.6,0.3,5000)
_,fs=d.detect(cv2.imread(R+'work/thumb_base.png'))
ty1=y+(b-t)
for r_ in (fs if fs is not None else []):
    x,yy,w_,h_=[int(v) for v in r_[:4]]
    print('rosto',x,yy,w_,h_,round(float(r_[14]),2),'SOBREPOE' if (yy<ty1+10 and yy+h_>top-10 and x<cx+bw/2 and x+w_>cx-bw/2) else 'livre')
im.convert('RGB').resize((405,720)).save(R+'work/capa_prev.jpg',quality=90)
im.convert('RGB').crop((0,240,1080,1680)).resize((405,540)).save(R+'work/capa_prev34.jpg',quality=90)
