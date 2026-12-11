import json, sys, subprocess, numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0,'.')
from slots import SLOTS, NOTES9
FPS=24; W,H=1440,2560
F="../fonts/"
def font(name,size): return ImageFont.truetype(F+name,int(size))
CUTS=[0,2.083,4.125,6.083,8.167,10.042,12.083,14.042,16.083,18.083,20.042,22.083,24.292,26.292,28.25,30.042,32.083,34.25,36.25,38.417,40.042,42.083,44.25,46.25,48.625,50.042,52.083,54,56,57.917,99]
# caption center y (fraction) per scene, max width px
CAPY={0:.11,1:.085,2:.70,3:.70,4:.47,5:.70,6:.56,7:.11,8:.12,9:.70,10:.57,11:.70,12:.12,13:.70,14:.12,15:.11,16:.64,17:.70,18:.22,19:.11,20:.61,21:.12,22:.56,23:.70,24:.41,25:.12,26:.12,27:.11,28:.12,29:.73}
CAPW={16:700}
def scene(t):
    for i in range(len(CUTS)-1):
        if CUTS[i]<=t<CUTS[i+1]: return i
    return 29
words=[]
for s in json.load(open("../words.json")):
    for w in s["words"]: words.append(dict(w=w["w"].strip(),s=w["s"],e=w["e"]))
HL={"forte","desconfia","pensar","cinco","big","five","doses","borderline","neuroticismo","alto","tempestade","amabilidade","baixa","conscienciosidade","custo","média","combinação","freio","sentença","diminui","melhorando","tratamento","traços"}
def clean(x): return x.strip(".,").lower()
# chunking: break at punctuation, max 3 words, highlight long words alone
blocks=[]; cur=[]
for i,w in enumerate(words):
    if w["s"]<2.1: continue   # first line = hook
    cur.append(w)
    end = w["w"][-1] in ".," or len(cur)>=3 or (i+1<len(words) and words[i+1]["s"]-w["e"]>0.5)
    if clean(w["w"])=="conscienciosidade": end=True
    if clean(w["w"])=="big": end=False
    if i+1<len(words) and clean(words[i+1]["w"])=="conscienciosidade": end=True
    if end: blocks.append(cur); cur=[]
if cur: blocks.append(cur)
for k,b in enumerate(blocks):
    nxt=blocks[k+1][0]["s"] if k+1<len(blocks) else 99
    b0=b[0]["s"]-0.04
    endt=min(nxt-0.04, b[-1]["e"]+0.55)
    for w in b: w["blk"]=(b0,endt)
# fix: "Big Five" merged
SH=10
BOX=[]
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
FN=font("Montserrat-ExtraBold.ttf",86); FH=font("Montserrat-Black.ttf",112)
def word_img(txt,hl,scale=1.0):
    txt=txt.upper()
    f=FH if hl else FN
    bb=f.getbbox(txt); tw,th=bb[2]-bb[0],bb[3]-bb[1]
    pad=34 if hl else 22
    im=Image.new("RGBA",(tw+2*pad+20,th+2*pad+20),(0,0,0,0)); d=ImageDraw.Draw(im)
    ox,oy=pad+10-bb[0],pad+10-bb[1]
    if hl:
        # red tape label
        box=Image.new("RGBA",im.size,(0,0,0,0)); bd=ImageDraw.Draw(box)
        bd.rectangle((10+pad-22,10+pad-20,10+pad+tw+22,10+pad+th+20),fill=(142,27,31,255))
        sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).rectangle((10+pad-22+4,10+pad-20+8,10+pad+tw+26,10+pad+th+28),fill=(0,0,0,110))
        sh=sh.filter(ImageFilter.GaussianBlur(8))
        im=Image.alpha_composite(sh,box); d=ImageDraw.Draw(im)
        d.text((ox,oy),txt,font=f,fill=(255,255,255,255))
        im=im.rotate(-2,resample=Image.BICUBIC,expand=True)
    else:
        sh=Image.new("RGBA",im.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
        sd.text((ox+3,oy+6),txt,font=f,fill=(20,14,12,190),stroke_width=6,stroke_fill=(20,14,12,190))
        sh=sh.filter(ImageFilter.GaussianBlur(7))
        d2=ImageDraw.Draw(sh)
        d2.text((ox,oy),txt,font=f,fill=(255,255,255,255),stroke_width=4,stroke_fill=(24,18,16,255))
        im=sh
    return im
WC={}
def wimg(txt,hl):
    k=(txt,hl)
    if k not in WC: WC[k]=word_img(txt,hl)
    return WC[k]
def layout_block(b,maxw):
    # returns list of (word, x_center_offset, line_index) lines broken by width
    imgs=[wimg(w["w"].strip(".,"),clean(w["w"]) in HL) for w in b]
    lines=[[]]; lw=0; gap=-14
    for w,im in zip(b,imgs):
        ww=im.size[0]
        if lines[-1] and lw+gap+ww>maxw: lines.append([]); lw=0
        lines[-1].append((w,im)); lw+= (gap if len(lines[-1])>1 else 0)+ww
    return lines
def draw_captions(base,t):
    sc=scene(t)
    act=[w for w in words if "blk" in w and w["blk"][0]<=t<w["blk"][1]]
    if not act: return
    b=[w for w in words if w.get("blk")==act[0]["blk"]]
    maxw=CAPW.get(sc,1060)
    lines=layout_block(b,maxw)
    widest=max(sum(im.size[0] for _,im in L)-14*(len(L)-1) for L in lines)
    fit=min(1.0,maxw/widest)
    if fit<1:
        lines=[[(w,im.resize((int(im.size[0]*fit),int(im.size[1]*fit)),Image.BICUBIC)) for w,im in L] for L in lines]
    cy=CAPY[sc]*H
    lh=[max(im.size[1] for _,im in L)-26 for L in lines]
    tot=sum(lh)
    y=cy-tot/2
    for L,h in zip(lines,lh):
        ws=[im.size[0] for _,im in L]; tw=sum(ws)-14*(len(L)-1)
        x=W*0.465-tw/2   # shifted left (right 12% reserved)
        for (w,im) in L:
            if t>=w["s"]-0.04:
                p=(t-(w["s"]-0.04))/0.16
                hl=clean(w["w"]) in HL
                s=back(p)*(1 if not hl else 1) if not hl else (1.25-0.25*ease(p))
                a=ease(p*1.4)
                if s<=0.01: s=0.01
                im2=im.resize((max(1,int(im.size[0]*s)),max(1,int(im.size[1]*s))),Image.BICUBIC) if abs(s-1)>0.01 else im
                if a<1:
                    al=np.array(im2); al[...,3]=(al[...,3]*a).astype(np.uint8); im2=Image.fromarray(al)
                cxw=x+im.size[0]/2; cyw=y+h/2
                px,py=int(cxw-im2.size[0]/2),int(cyw-im2.size[1]/2+ (1-ease(p))*30)
                base.alpha_composite(im2,(px,py))
                bb=im2.getchannel("A").point(lambda v:255 if v>60 else 0).getbbox()
                if bb: BOX.append((round(t,3),w["w"],px+bb[0],py+bb[1],px+bb[2],py+bb[3]))
            x+=im.size[0]-14
        y+=h
# hook
HOOK=["TUDO CHEGA","MAIS FORTE","EM VOCÊ."]
def hook_img():
    f=font("Montserrat-ExtraBold.ttf",104)
    im=Image.new("RGBA",(W,520),(0,0,0,0))
    sh=Image.new("RGBA",im.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
    y=30
    pos=[]
    for i,l in enumerate(HOOK):
        ff=f if i!=1 else font("Montserrat-Black.ttf",128)
        bb=ff.getbbox(l); tw=bb[2]-bb[0]; x=W*0.465-tw/2-bb[0]
        pos.append((x,y-bb[1],l,ff,i)); y+=bb[3]-bb[1]+30
    for x,y,l,ff,i in pos: sd.text((x+3,y+7),l,font=ff,fill=(20,14,12,200),stroke_width=6,stroke_fill=(20,14,12,200))
    sh=sh.filter(ImageFilter.GaussianBlur(8)); d=ImageDraw.Draw(sh)
    for x,y,l,ff,i in pos:
        if i==1:
            bb=ff.getbbox(l)
            d.rectangle((x+bb[0]-26,y+bb[1]-18,x+bb[2]+26,y+bb[3]+18),fill=(142,27,31,255))
            d.text((x,y),l,font=ff,fill=(255,255,255,255))
        else: d.text((x,y),l,font=ff,fill=(255,255,255,255),stroke_width=4,stroke_fill=(24,18,16,255))
    return sh
HOOKIM=hook_img()
# slot text layers in ref coords
INK=(35,30,28,255); RED=(142,27,31,255)
STY={"small":("Montserrat-ExtraBold.ttf",0.58,RED),"big":("Montserrat-Black.ttf",1.0,INK),"mid":("Montserrat-Black.ttf",0.8,INK),
     "bigred":("Montserrat-Black.ttf",1.15,RED),"midred":("Montserrat-Black.ttf",0.8,RED)}
def slot_layer(sl):
    x0,y0,x1,y1=sl["box"]; bw,bh=x1-x0,y1-y0
    base=400
    def measure(k):
        dims=[]
        for txt,st in sl["lines"]:
            fn,rel,col=STY[st]; f=font(fn,base*rel*k); bb=f.getbbox(txt); dims.append((bb,f,col,txt))
        return dims
    k=1.0
    for _ in range(60):
        d=measure(k)
        tw=max(bb[2]-bb[0] for bb,*_ in d); th=sum(bb[3]-bb[1] for bb,*_ in d)+ (len(d)-1)*base*k*0.16
        if tw<=bw*0.9 and th<=bh*0.88: break
        k*=0.95
    im=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(im)
    y=(y0+y1)/2-th/2
    for bb,f,col,txt in d:
        x=(x0+x1)/2-(bb[2]-bb[0])/2-bb[0]
        dr.text((x,y-bb[1]),txt,font=f,fill=col); y+=bb[3]-bb[1]+base*k*0.16
    if sl.get("rot"): im=im.rotate(sl["rot"],center=((x0+x1)/2,(y0+y1)/2),resample=Image.BICUBIC)
    a=np.array(im).astype(np.float32)/255.
    return a
def note_layers():
    out=[]
    f=font("Montserrat-ExtraBold.ttf",44)
    for (cx,cy),lab,ap in zip(NOTES9["notes"],NOTES9["labels"],NOTES9["appear"]):
        im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
        bb=f.getbbox(lab); tw,th=bb[2]-bb[0],bb[3]-bb[1]
        xr=cx-150; x=xr-tw; y=min(cy-th/2, 2030-th-14)
        d.rectangle((x-16,y-14,xr+16,y+th+14),fill=(242,234,220,245),outline=(142,27,31,255),width=3)
        d.text((x-bb[0],y-bb[1]),lab,font=f,fill=INK)
        d.line((xr+18,y+th/2,cx-120,cy),fill=(142,27,31,255),width=4)
        out.append((np.array(im).astype(np.float32)/255.,ap))
    return out
TR=json.load(open("tracks.json"))
LAYERS=[(sl,slot_layer(sl)) for sl in SLOTS]
NOTEL=note_layers()
def warp(a,A):
    return cv2.warpAffine(a,np.array(A,np.float32),(W,H),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
def comp(fr,a,alpha=1.0):
    al=a[...,3:4]*alpha
    fr[:]=fr*(1-al)+a[...,:3]*255*al
def stamp(t,ap):
    p=(t-ap)/0.22; return ease(p)
def process(i,fr):
    t=i/FPS
    fr=fr.astype(np.float32)
    for sl,a in LAYERS:
        if sl["win"][0]<=t<sl["win"][1] and t>=sl["appear"] and str(i) in TR[sl["id"]]:
            A=np.array(TR[sl["id"]][str(i)][0])
            p=stamp(t,sl["appear"])
            if p<1:
                x0,y0,x1,y1=sl["box"]; c=np.array([(x0+x1)/2,(y0+y1)/2]); s=1.12-0.12*p
                S=np.array([[s,0,c[0]*(1-s)],[0,s,c[1]*(1-s)],[0,0,1]]); A=np.vstack([A,[0,0,1]])@S; A=A[:2]
            comp(fr,warp(a,A),0.93*min(1,p*1.3))
    if NOTES9["win"][0]<=t<NOTES9["win"][1] and str(i) in TR["s9"]:
        A=TR["s9"][str(i)][0]
        for a,ap in NOTEL:
            if t>=ap: comp(fr,warp(a,A),min(1,(t-ap)/0.15))
    img=Image.fromarray(fr.clip(0,255).astype(np.uint8)).convert("RGBA")
    if t<CUTS[1]:
        img.alpha_composite(HOOKIM,(0,int(H*0.075)))
    draw_captions(img,t)
    out=np.array(img.convert("RGB"))
    if t>60.128-0.12:
        k=(60.128-t)/0.12; out=(out*max(0,k)).astype(np.uint8)
    return out
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="frames":
        for tt in sys.argv[2:]:
            i=round(float(tt)*FPS)
            raw=subprocess.run(["ffmpeg","-v","error","-ss",f"{i/FPS+0.001:.4f}","-i","../dl/video.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
            fr=np.frombuffer(raw,np.uint8).reshape(H,W,3)
            Image.fromarray(process(i,fr)).resize((360,640)).save(f"chk_{tt}.png")
    else:
        dec=subprocess.Popen(["ffmpeg","-v","error","-i","../dl/video.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
        enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","video_noaudio.mp4"],stdin=subprocess.PIPE)
        i=0
        while True:
            raw=dec.stdout.read(W*H*3)
            if len(raw)<W*H*3: break
            fr=np.frombuffer(raw,np.uint8).reshape(H,W,3)
            enc.stdin.write(process(i,fr).tobytes()); i+=1
            if i%100==0: print(i,flush=True)
        enc.stdin.close(); enc.wait(); print("done",i)
        bad=[b for b in BOX if b[2]<72 or b[4]>1267 or b[5]>2048 or b[3]<0]
        print("caption boxes",len(BOX),"violations",len(bad)); print(bad[:20])
