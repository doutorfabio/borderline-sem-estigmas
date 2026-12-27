from PIL import Image, ImageFilter, ImageDraw
import sys
U='/root/.claude/uploads/d152c3b5-6ad7-5132-803c-10fe6741878e/'
# limpa os papeis com texto da arte dele, recompondo o fundo creme
def clean(src,out,poly,sample):
    im=Image.open(U+src).convert('RGB').resize((1728,2304),Image.LANCZOS)
    tx=Image.open('a1.png').convert('L').resize((1728,2304)).crop((0,0,1728,820))
    tx=tx.resize((1728,1230))
    m=sum(tx.getdata())/ (tx.width*tx.height)
    c=im.crop(sample).resize((1,1),Image.BOX).getpixel((0,0))
    f=Image.merge('RGB',[tx.point(lambda v,k=k:max(0,min(255,int(k+(v-m)*.8)))) for k in c])
    mask=Image.new('L',im.size,0); ImageDraw.Draw(mask).polygon([(x*2,y*2) for x,y in poly],fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(2))
    full=Image.new('RGB',im.size); full.paste(f,(0,0)); im.paste(full,(0,0),mask); im.save(out)
    print(out,c)
clean('1d5eab3a-image.jpg','b3.png',[(0,0),(864,0),(864,494),(0,494)],(0,1010,400,1130))
clean('51fbfef7-image.jpg','b2.png',[(0,0),(864,0),(864,536),(690,536),(668,540),(640,553),(0,553)],(0,1130,1000,1240))
