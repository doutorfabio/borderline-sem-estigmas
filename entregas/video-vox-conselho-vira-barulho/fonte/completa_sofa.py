# python3 completa_sofa.py foto.png recorte.png x y : une a máscara do modelo (recorte colado em x,y) à cor do sofá
import sys,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
im=Image.open(sys.argv[1]).convert('RGB'); a=np.asarray(im,np.float32); r=Image.open(sys.argv[2]); x,y=map(int,sys.argv[3:5])
old=np.zeros((*a.shape[:2],4),np.float32); q=np.asarray(r,np.float32); old[y:y+q.shape[0],x:x+q.shape[1]]=q
lum=a.mean(2); sat=a.max(2)-a.min(2); k=(lum<100)|((sat>45)&(lum<190))
k=nd.binary_opening(k,iterations=2); l,n=nd.label(k); t=nd.sum(k,l,range(1,n+1)); k=np.isin(l,[i+1 for i,v in enumerate(t) if v>4000]); k=nd.binary_closing(k,iterations=4)
s=np.asarray(Image.fromarray((nd.binary_erosion(k)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)),np.float32)
m=np.maximum(old[...,3],s); c=np.where((old[...,3]>=s)[...,None],old[...,:3],a)
o=Image.fromarray(np.dstack([c,m]).round().astype(np.uint8),'RGBA'); b=Image.fromarray(((m>8)*255).astype(np.uint8)).getbbox(); o.crop(b).save(sys.argv[2]); print(b)
# limpa o chão do estúdio que ficou embaixo do sofá (cinza sem cor), protegendo os sapatos
z=np.asarray(Image.open(sys.argv[2])).copy(); f=z[...,:3].astype(np.float32); Y,X=np.mgrid[:z.shape[0],:z.shape[1]]
sp=(Y>1290)&(((X>1178)&(X<1338))|((X>1428)&(X<1588)))
g=(Y>1225)&(f.max(2)-f.min(2)<26)&(f.mean(2)>48)&~sp; g=nd.binary_dilation(nd.binary_opening(g,iterations=1),iterations=3)&(Y>1225)&~sp&(f.max(2)-f.min(2)<45)
sa=f.max(2)-f.min(2); hem=(Y<1312)&(((X>1178)&(X<1372))|((X>1425)&(X<1600)))
g|=nd.binary_opening((Y>1272)&(sa<48)&~sp&~hem,iterations=1)|((Y>1272)&sp&(Y<1352)&(f.mean(2)>66)&(sa<28))
al=z[...,3]; al[g]=0; o0=np.zeros_like(al); o0[:min(q.shape[0],al.shape[0]),:q.shape[1]]=q[:al.shape[0],:,3]
pe=(Y>1262)&(X>1100)&(X<1640); z[...,:3][pe]=np.where(o0[pe][:,None]>0,z[...,:3][pe],0); al[pe]=o0[pe]
l,n=nd.label(al>40); t=nd.sum(al>40,l,range(1,n+1)); al[~np.isin(l,[i+1 for i,v in enumerate(t) if v>3000])]=0
Image.fromarray(z,'RGBA').save(sys.argv[2])
