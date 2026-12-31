from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
f=Image.open('capaf.png').convert('RGB');W,H=f.size;S=340
im=Image.new('RGB',(W,H));top=f.crop((0,0,W,110))
y=S;flip=True
while y>0:
    t=ImageOps.flip(top) if flip else top; im.paste(t,(0,y-110)); y-=110; flip=not flip
im.paste(f,(0,S))
sh=Image.new('RGBA',(W,H),(0,0,0,0));ov=Image.new('RGBA',(W,H),(0,0,0,0));s,o=ImageDraw.Draw(sh),ImageDraw.Draw(ov)
A=lambda z:ImageFont.truetype('f/anton.ttf',z);M=lambda z:ImageFont.truetype('f/mont.ttf',z)
z=100
while A(z).getlength('BORDERLINE')<930:z+=2
def T(x,y,t,fo,c):
    s.text((x+3,y+6),t,font=fo,fill=(0,0,0,150),anchor='la');o.text((x,y),t,font=fo,fill=c,anchor='la');print(t,fo.getbbox(t,anchor='la'),y)
b=A(z).getbbox('BORDERLINE',anchor='la')
T(75-b[0],290-b[1],'BORDERLINE',A(z),(255,255,255,255))
y=290+b[3]-b[1]+44
T(75,y,'e intimidade',M(82),(255,255,255,255)); y+=122
for l in('A parte que','ninguém conta'):T(75,y,l,M(56),(255,255,255,255));y+=72
im=Image.alpha_composite(Image.alpha_composite(im.convert('RGBA'),sh.filter(ImageFilter.GaussianBlur(9))),ov).convert('RGB')
im.save('capa.png');g=im.crop((0,240,W,1680));p=Image.new('RGB',(1000,960),'white');p.paste(im.resize((540,960)),(0,0));p.paste(g.resize((216,288)),(600,100));p.save('capav.png')
