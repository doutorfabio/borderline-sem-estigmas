import cv2,numpy as np
from render import *
c=cv2.VideoCapture('base.mp4');c.set(1,61);f=pic(c.read()[1],300).astype(np.float32)
# capa: menina com as maos nos ouvidos; tudo dentro do recorte 3:4 (y 240 a 1680)
g=np.clip(1-np.abs(np.arange(1920)-520)/420,0,1)[:,None,None]*.35; f*=1-g
def L(t,st,s,y):
    q=spr(t,st,s); paste(f,q,540-q[1]/2,y)
L('BORDERLINE','big',212,262); L('OU AUTISMO?','tarja',116,508)
cv2.imwrite('thumb.png',np.clip(f,0,255).astype('uint8'))
cv2.imwrite('thumb_s.jpg',cv2.resize(np.clip(f,0,255).astype('uint8'),(540,960)))
