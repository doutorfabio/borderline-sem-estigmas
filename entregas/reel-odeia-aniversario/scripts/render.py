import cv2,numpy as np,sys,subprocess as sp,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from cap import OUT
from functools import lru_cache
cv2.setNumThreads(1)
def font(k,s):
    f=ImageFont.truetype('Anton.ttf' if k=='A' else 'Montserrat.ttf',s)
    if k!='A': f.set_variation_by_axes([800])
    return f
RED=(204,0,0)
@lru_cache(None)
def spr(t,st,s):
    a=st!='n'; f=font('A' if a else 'M',s); P=40
    w=int(f.getlength(t)); asc,desc=f.getmetrics()
    top=f.getbbox('É' if a else 'Ab')[1]; bot=f.getbbox('H' if a else 'p')[3]
    px,py=(26,18) if st=='tarja' else (0,0)
    W=w+2*px; H=bot-top+2*py
    im=Image.new('RGBA',(W+2*P,H+2*P),(0,0,0,0))
    sh=Image.new('L',im.size,0); d=ImageDraw.Draw(sh)
    if st=='tarja': d.rectangle([P,P+6,P+W,P+H+6],fill=120)
    else: d.text((P,P-top+4),t,font=f,fill=255)
    b=sh.filter(ImageFilter.GaussianBlur(12)); b2=sh.filter(ImageFilter.GaussianBlur(3))
    al=np.clip(np.array(b,float)*1.5+np.array(b2,float)*.8,0,235).astype('uint8')
    im.putalpha(Image.fromarray(al))
    if st=='tarja':
        l=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(l).rectangle([P,P,P+W,P+H],fill=RED+(255,)); im=Image.alpha_composite(im,l)
    l=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(l).text((P+px,P+py-top),t,font=f,fill=(255,255,255,255)); im=Image.alpha_composite(im,l)
    return np.array(im).astype(np.float32),W,H,P
def layout(o):
    R=[];rows=[]
    for st,ws in o['L']:
        big=st!='n'; s=o['sz'] if len(o['L'])==1 or not big else int(o['sz']*1.9)
        mx=830 if o['al']=='c' else (380 if o['x']<300 else 372)
        while True:
            if big: it=[(' '.join(w for w,_ in ws),ws[0][1])]; wd=[spr(it[0][0],st,s)[1]]; gap=0
            else: it=[(w,t) for w,t in ws]; wd=[spr(w,st,s)[1] for w,_ in it]; gap=int(s*.27)
            tot=sum(wd)+gap*(len(wd)-1)
            if tot<=mx: break
            s-=2
        rows.append((st,s,it,wd,gap,tot,spr(it[0][0],st,s)[2]))
    ns=[r[1] for r in rows if r[0]=='n']
    if len(ns)>1 and min(ns)!=max(ns):
        o=dict(o,sz=min(ns)); return layout(o)
    Ht=sum(r[6] for r in rows)+18*(len(rows)-1); y=o['y']-Ht/2
    for st,s,it,wd,gap,tot,h in rows:
        x=o['x']-tot/2 if o['al']=='c' else o['x']
        for (w,t),q in zip(it,wd): R.append((w,st,s,x,y,q,h,t)); x+=q+gap
        y+=h+18
    return R
LAY=[(o,layout(o)) for o in OUT]
TIT=dict(L=[('n',[('BORDERLINE',-1)]),('n',[('OU AUTISMO?',-1)])])
def paste(f,sp_,x,y,a=1,sc=1):
    im,W,H,P=sp_
    if sc!=1:
        h,w=im.shape[:2]; n=cv2.resize(im,(max(1,int(w*sc)),max(1,int(h*sc))),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR)
        x-=(n.shape[1]-w)/2; y-=(n.shape[0]-h)/2; im=n
    x=int(round(x-P));y=int(round(y-P)); h,w=im.shape[:2]
    x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,1080),min(y+h,1920)
    if x1<=x0 or y1<=y0:return
    s=im[y0-y:y1-y,x0-x:x1-x]; al=s[...,3:]*(a/255); r=f[y0:y1,x0:x1]; r[:]=r*(1-al)+s[...,2::-1]*al
E3=lambda u:1-(1-min(max(u,0),1))**3
def boxes(i):
    t=i/24+.02;r=[]
    if i<63:
        for w,y,s in(('BORDERLINE',240,166),('OU AUTISMO?',428,112)):
            q=spr(w,'big',s); r.append((w,'big',s,500-q[1]/2,y,q[1],q[2],-1,'up'))
    for o,R in LAY:
        if o['t0']<=t<o['t1']: r+=[(*z,o['en']) for z in R if z[7]<=t]
    return t,r
def draw(f,i):
    t,bs=boxes(i); f=f.astype(np.float32)
    for w,st,s,x,y,W,H,t0,en in bs:
        u=(t-t0)/.2; e=E3(u); S=spr(w,st,s)
        if t0<0: e=1;en='up'
        if en=='pop': paste(f,S,x,y,min(1,u*2.5+.3),1.14-.14*e)
        elif en=='left': paste(f,S,x-90*(1-e),y,e)
        elif en=='right': paste(f,S,min(x+50*(1-e),950-W),y,e)
        elif en=='rise': paste(f,S,x,y+110*(1-E3((t-t0)/.45)),e)
        else: paste(f,S,x,y+26*(1-e),e)
    return np.clip(f,0,255).astype('uint8')
mp=np.zeros((1920,1080),np.float32); mpx=np.tile(np.arange(1080,dtype=np.float32),(1920,1))
ys=np.arange(1920,dtype=np.float32); D=110; b=1410.
my=np.where(ys<b,ys+D,(b+D)+(ys-b)*(1919-b-D)/(1919-b)).astype(np.float32); mp[:]=my[:,None]
def pic(f,i):
    # zoom leve na pergunta final
    f=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    f=cv2.addWeighted(f,1.35,cv2.GaussianBlur(f,(0,0),1.6),-.35,0)
    if 225<=i<302: f=cv2.remap(f,mpx,mp,cv2.INTER_LINEAR)
    z,cx,cy=zoom(i)
    if z>1:
        M=np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]); f=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_CUBIC)
    if i>=1157: f=(f*((1163-i)/7)).astype('uint8')
    return f
def zoom(i):
    if 1051<=i: return 1.16+.05*(i-1051)/113,560,900
    if 764<=i<820: return 1.22,540,940
    return 1,0,0
if __name__=="__main__":
    a,b_,out,cl=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
    c=cv2.VideoCapture('base.mp4');c.set(1,a)
    enc=lambda p:sp.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -threads 1 -preset fast -crf 12 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {p}",shell=True,stdin=sp.PIPE)
    p=enc(out);q=enc(cl)
    for i in range(a,b_):
        ok,f=c.read(); f=pic(f,i); q.stdin.write(f.tobytes()); p.stdin.write(draw(f,i).tobytes())
    for z in(p,q): z.stdin.close();z.wait()
