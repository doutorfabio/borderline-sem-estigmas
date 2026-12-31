import cv2,numpy as np
# quadro 9001: arma 1 so com o titulo (120), sem a linha de baixo (fundo do 112)
a=cv2.imread('out/0120.png').astype(float);b=cv2.imread('out/0112.png').astype(float)
y,x=np.mgrid[0:1920,0:1080]
top=np.where(x<560,762,783)
k=(np.clip((y-top)/4,0,1)*(1-np.clip((y-930)/6,0,1)))[...,None]
cv2.imwrite('out/9001.png',(a*(1-k)+b*k).astype(np.uint8))
i=cv2.imread('out/9001.png');cv2.imwrite('c1.png',np.hstack([cv2.imread('out/0120.png')[430:960,40:1000],i[430:960,40:1000]]))
