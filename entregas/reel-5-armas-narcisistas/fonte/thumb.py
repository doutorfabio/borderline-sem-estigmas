import cv2,numpy as np,glob,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
rng=np.random.default_rng(3);W,H=1080,1920
src=cv2.imread(glob.glob('src/aa368*')[0]).astype(np.float32)
s=W/src.shape[1];A=cv2.resize(src,(W,round(src.shape[0]*s)),interpolation=cv2.INTER_AREA)
top=round(1222*s);art=A[top:];h=art.shape[0];Y=1065
# papel azul: graos e cor da propria arte
med=np.median(art[-60:].reshape(-1,3),0)
liv=(np.abs(art-med).max(2)<34).astype(np.uint8);liv=cv2.erode(liv,np.ones((7,7))).astype(np.float32)[...,None]
base=np.array([np.median(art[...,c][liv[...,0]>0]) for c in range(3)],np.float32)
lw=cv2.GaussianBlur(liv[...,0],(0,0),45)[...,None];lf=(cv2.GaussianBlur(art*liv,(0,0),45)+base*.03)/(lw+.03)
art=art+np.clip(base-lf,-22,22)
st=A[4:70];st=st-cv2.GaussianBlur(st,(0,0),12)
g=np.zeros((H,W,3),np.float32);w=np.zeros((H,W,1),np.float32);ph,pw=st.shape[0],300
wn=(np.sin(np.linspace(.02,np.pi-.02,ph))[:,None]*np.sin(np.linspace(.02,np.pi-.02,pw))[None])[...,None].astype(np.float32)
for y0 in range(-ph//2,H,ph//2):
    for x0 in range(-pw//2,W,pw//2):
        q=st[:,(o:=rng.integers(0,W-pw)):o+pw][::rng.choice([-1,1]),::rng.choice([-1,1])]
        ya,xa=max(0,y0),max(0,x0);yb,xb=min(H,y0+ph),min(W,x0+pw)
        g[ya:yb,xa:xb]+=(q*wn)[ya-y0:yb-y0,xa-x0:xb-x0];w[ya:yb,xa:xb]+=(wn**2)[ya-y0:yb-y0,xa-x0:xb-x0]
bg=base+g/np.sqrt(w+1e-3)
E1=bg.copy()
if 0: # limpa o que houver de desenho no quadro 1
    bad=cv2.dilate((np.abs(g).max(2)>26).astype(np.uint8),np.ones((9,9)));bad=cv2.GaussianBlur(bad.astype(np.float32),(0,0),4)[...,None]
    fl=bg[::-1];bg=bg*(1-np.clip(bad*2,0,1))+(base+np.roll(g,(700,0),(0,1)).clip(-8,8))*np.clip(bad*2,0,1)
yy=np.arange(h,dtype=np.float32);k=np.minimum(np.clip(yy/26,0,1),np.clip((h-1-yy)/26,0,1))[:,None]*np.ones((1,W));
low=cv2.GaussianBlur(art,(0,0),1)
bg[Y:Y+h]=bg[Y:Y+h]*(1-k[...,None])+art*k[...,None]
im=Image.fromarray(np.clip(bg,0,255).astype(np.uint8)[...,::-1]).convert('RGB')
FT=sys.argv[1];CR=(243,232,208);RED=(204,0,0)
def tinta(t,larg,cor):
    f=ImageFont.truetype(FT,400);b=f.getbbox(t);f=ImageFont.truetype(FT,int(400*larg/(b[2]-b[0])));b=f.getbbox(t)
    l=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8),0);ImageDraw.Draw(l).text((4-b[0],4-b[1]),t,font=f,fill=255)
    m=np.array(l,np.float32)/255;n=cv2.GaussianBlur(rng.normal(0,1,m.shape).astype(np.float32),(0,0),1.3);n/=n.std();m*=1-.4*np.clip(n-1.9,0,1)
    o=Image.new('RGBA',l.size,cor+(0,));o.putalpha(Image.fromarray((m*255).astype(np.uint8)));return o
def poe(o,x,y): im.paste(o,(int(x),int(y)),o)
x0=76;L=W-2*x0
a=tinta('5 ARMAS CONTRA',L,CR);b=tinta('NARCISISTAS',L-70,(255,255,255));c=tinta('BORDERLINE',L,CR)
y=290;poe(c,x0,y);print('borderline',y,y+c.height);y+=c.height+34
poe(a,x0,y);print('armas',y,y+a.height);y+=a.height+30
f=Image.new('RGBA',(L,b.height+56),RED+(255,));f.alpha_composite(b,((L-b.width)//2,28));f=f.rotate(1.6,expand=True,resample=Image.BICUBIC)
poe(f,x0-6,y);print('faixa',y,y+f.height,'pavao',Y)
im.save('thumb.png');t=im.resize((432,768),Image.LANCZOS);v=Image.new('RGB',(1000,768),'white');v.paste(t,(0,0));v.paste(im.crop((0,240,1080,1680)).resize((432,576),Image.LANCZOS),(445,0));v.paste(im.crop((0,240,1080,1680)).resize((108,144),Image.LANCZOS),(885,0));v.save('thchk.png')
