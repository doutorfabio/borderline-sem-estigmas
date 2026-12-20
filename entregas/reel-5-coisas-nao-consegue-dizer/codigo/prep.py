import cv2, json, numpy as np, os
S='/tmp/claude-0/s/795019369007/scratchpad/work'
os.makedirs(S+'/fr2',exist_ok=True)
CUT=set(range(1244,1252))            # 8 quadros da pausa antes do CTA (cabeça virando)
REPL={1075:1078,1076:1078,1077:1078,1149:1152,1150:1152,1151:1152}  # quadros soltos de outra tomada
def load(f): return cv2.imread(f'{S}/fr/{f:05d}.jpg')
C=(100,216)
def circ(r,feather=0):
    m=np.zeros((1280,720),np.uint8); cv2.circle(m,C,r,255,-1)
    if feather: m=cv2.GaussianBlur(m,(0,0),feather)
    return m
# estático no trecho 2? comparar 279 x 312 fora do selo
a=load(279).astype(np.float32); b=load(312).astype(np.float32)
print('diff 279x312 topo-esq', np.abs(a[100:360,0:300]-b[100:360,0:300]).mean())
runs={ (149,180):183, (280,311):279, (364,400):403 }
clean={k:load(v) for k,v in runs.items()}
def fix(f,im):
    for (a0,b0),src in runs.items():
        if a0<=f<=b0:
            cl=clean[(a0,b0)]
            m=circ(90,7).astype(np.float32)[...,None]/255
            return (im*(1-m)+cl*m).astype(np.uint8)
    return im
import sys
ONLY=set(range(149,181))|set(range(280,312))|set(range(364,401)) if len(sys.argv)>1 else None
src=[f for f in range(1321) if f not in CUT]
mp=[]
for i,f in enumerate(src):
    g=REPL.get(f,f)
    mp.append({'i':i,'src':f,'used':g})
    if ONLY is not None and g not in ONLY: continue
    im=fix(g,load(g))
    up=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    bl=cv2.GaussianBlur(up,(0,0),1.3)
    up=cv2.addWeighted(up,1.45,bl,-0.45,0)
    cv2.imwrite(f'{S}/fr2/{i:05d}.jpg',up,[cv2.IMWRITE_JPEG_QUALITY,94])
json.dump(mp,open(S+'/map.json','w'))
print('frames',len(src))
