from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920
M=lambda z:ImageFont.truetype('f/mont.ttf',z)
s=Image.new('RGBA',(W,H),(0,0,0,0));o=Image.new('RGBA',(W,H),(0,0,0,0));a,b=ImageDraw.Draw(s),ImageDraw.Draw(o)
y=225
for t,z,g in(('Borderline',142,30),('e intimidade',92,34),('A parte que ninguém conta',56,0)):
    f=M(z);x0,y0,x1,y1=f.getbbox(t,anchor='la');x=(W-(x1-x0))//2-x0
    a.text((x,y-y0+5),t,font=f,fill=(0,0,0,255),anchor='la');b.text((x,y-y0),t,font=f,fill=(255,255,255,255),anchor='la')
    print(t,x+x0,y,x+x1,y+y1-y0); y+=y1-y0+g
g=s.filter(ImageFilter.GaussianBlur(16));im=Image.alpha_composite(g,g);im=Image.alpha_composite(im,s.filter(ImageFilter.GaussianBlur(4)));Image.alpha_composite(im,o).save('titulo.png')
