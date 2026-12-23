import subprocess, numpy as np
from PIL import Image, ImageDraw
R='/tmp/claude-0/s/786006584486/scratchpad/work/'; sr=16000
J=[('A','A_higgs.mp4',29.55,30.0),('B','B_copy.mp4',29.5,30.0),('E1','E1.mp4',7.15,7.95),('E2','E2.mp4',6.3,7.1)]
ims=[]
for n,f,a,b in J:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',R+f,'-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,np.float32)
    s=np.append(x[int(a*sr):int(b*sr)],0); s=np.append(s[0],s[1:]-0.95*s[:-1]); w=112; h=16; win=np.hanning(w)
    S=np.array([np.abs(np.fft.rfft(s[i:i+w]*win,512)) for i in range(0,len(s)-w,h)]).T[:129]; S=20*np.log10(S+1e-6); S=np.clip((S-S.max()+55)/55,0,1)[::-1]
    im=Image.fromarray((255-255*S).astype(np.uint8)).resize((int((b-a)*900),420)).convert('RGB'); d=ImageDraw.Draw(im)
    for hz in (1000,2000,3000): d.line([0,420-hz/4000*420,im.width,420-hz/4000*420],fill=(200,120,120))
    for t in np.arange(0,b-a,0.1): d.line([t*900,410,t*900,420],fill=(255,0,0)); d.text((t*900+2,398),f"{a+t:.1f}",fill=(200,0,0))
    d.text((6,4),n,fill=(0,0,255)); ims.append(im)
W=max(ims[0].width+ims[1].width,ims[2].width+ims[3].width)+10; o=Image.new('RGB',(W,850),'white'); o.paste(ims[0],(0,0)); o.paste(ims[1],(ims[0].width+10,0)); o.paste(ims[2],(0,430)); o.paste(ims[3],(ims[2].width+10,430)); o.save(R+'spec_culpa.png'); print(o.size)
