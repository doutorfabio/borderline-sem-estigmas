import numpy as np, wave, parselmouth, sys
from PIL import Image, ImageDraw
R='/tmp/claude-0/s/786006584486/scratchpad/work/'
def load(f):
    w=wave.open(f,'rb'); sr=w.getframerate(); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)/32768.0, sr
def run(k,a,b,marks):
    x,sr=load(R+f'end_{k}.wav'); seg=x[int(a*sr):int(b*sr)]
    snd=parselmouth.Sound(seg,sampling_frequency=sr)
    fm=snd.to_formant_burg(time_step=0.01,max_number_of_formants=5,maximum_formant=5000,window_length=0.025)
    it=snd.to_intensity(time_step=0.01); pt=snd.to_pitch(time_step=0.01)
    print(k)
    rows=[]
    for t in np.arange(0.02,b-a-0.02,0.01):
        f1=fm.get_value_at_time(1,t); f2=fm.get_value_at_time(2,t); f3=fm.get_value_at_time(3,t); i=it.get_value(t); p=pt.get_value_at_time(t)
        rows.append((t,f1,f2,f3,i,p))
        print(f"  {a+t:.2f} F1 {f1:5.0f} F2 {f2:5.0f} F3 {f3:5.0f} int {i:4.0f} f0 {0 if np.isnan(p) else p:4.0f}")
    # espectrograma 0-4 kHz
    n=400; hop=16; win=np.hanning(n); fr=[np.abs(np.fft.rfft(seg[i:i+n]*win,1024)) for i in range(0,len(seg)-n,hop)]
    S=20*np.log10(np.array(fr).T+1e-6); S=S[:int(4000/(sr/1024))+1]; S=np.clip((S-S.max()+65)/65,0,1)[::-1]
    im=Image.fromarray((255-S*255).astype(np.uint8)).resize((S.shape[1]*2,512)).convert('RGB'); d=ImageDraw.Draw(im)
    W=im.size[0]; dur=b-a
    for t,f1,f2,f3,i,p in rows:
        if i is not None and i>50:
            for f,c in ((f1,(255,0,0)),(f2,(0,90,255))):
                if not np.isnan(f) and f<4000:
                    xx=t/dur*W; yy=512-f/4000*512; d.ellipse([xx-3,yy-3,xx+3,yy+3],fill=c)
    for t,lab in marks:
        xx=(t-a)/dur*W; d.line([xx,0,xx,512],fill=(0,160,0)); d.text((xx+3,4),lab,fill=(0,120,0))
    for hz in (1000,2000,3000):
        yy=512-hz/4000*512; d.line([0,yy,W,yy],fill=(200,200,200)); d.text((2,yy+1),str(hz),fill=(120,120,120))
    d.text((4,496),f'{k} {a:.2f}-{b:.2f}s',fill=(0,0,0))
    im.save(R+f'spec_{k}.png'); return im
ia=run('A',5.25,6.25,[(5.30,'levando'),(5.84,'a'),(5.90,'culpa')])
ib=run('B',5.60,6.56,[(5.64,'levando'),(6.10,'a'),(6.18,'culpa')])
W=max(ia.size[0],ib.size[0]); im=Image.new('RGB',(W,1034),'white'); im.paste(ia,(0,0)); im.paste(ib,(0,522)); im.save(R+'spec_AB.png')
