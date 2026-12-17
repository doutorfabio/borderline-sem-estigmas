from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='/tmp/claude-0/s/412388033064/scratchpad/fonts/Montserrat.ttf'
def font(s,w=800):
    f=ImageFont.truetype(F,s)
    try: f.set_variation_by_axes([w])
    except Exception as e: print(e)
    return f
def layer(lines,W=1080,H=1920,top=110,cx=502,maxw=860,gap=14,shadow=True):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    y=top; boxes=[]
    for txt,size,col,wgt in lines:
        s=size
        while True:
            f=font(s,wgt); bb=f.getbbox(txt)
            if bb[2]-bb[0]<=maxw: break
            s-=2
        w=bb[2]-bb[0]; x=cx-w//2
        boxes.append((txt,f,col,x-bb[0],y-bb[1],w,bb[3]-bb[1])); y+=bb[3]-bb[1]+gap
    if shadow:
        S=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(S)
        for txt,f,col,x,y,w,h in boxes: ds.text((x+4,y+6),txt,font=f,fill=(0,0,0,170))
        S=S.filter(ImageFilter.GaussianBlur(7)); L.alpha_composite(S)
    d=ImageDraw.Draw(L)
    for txt,f,col,x,y,w,h in boxes: d.text((x,y),txt,font=f,fill=col)
    return L,boxes
if __name__=='__main__':
    W=(250,248,242,255)
    L,b=layer([('3 COISAS QUE FAZEM O',64,W,800),('BORDERLINE',150,W,900),('CONFIAR DE NOVO',84,W,800)])
    L.save('/tmp/claude-0/s/412388033064/scratchpad/v/gancho.png')
    a=L.getchannel('A').point(lambda v:255 if v>200 else 0).getbbox(); print('caixa do texto',a)
