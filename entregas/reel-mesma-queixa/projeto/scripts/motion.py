import sys, cv2, numpy as np
cap=cv2.VideoCapture(sys.argv[1]); fr=[]
while True:
    ok,f=cap.read()
    if not ok: break
    fr.append(f)
H,W=fr[0].shape[:2]; y0=int(H*0.74)
scenes=[(0,81),(81,151),(151,224)]
for a,b in scenes:
    base=cv2.cvtColor(fr[a][y0:],cv2.COLOR_BGR2GRAY).astype(np.float32)  # mesa vazia no 1o quadro
    print("cena",a,b)
    prev=None
    for i in range(a,b):
        g=cv2.cvtColor(fr[i][y0:],cv2.COLOR_BGR2GRAY).astype(np.float32)
        d_prev=0 if prev is None else float(np.abs(g-prev).mean())
        d_base=np.abs(g-base)
        mask=(d_base>18)
        area=mask.mean()*100
        ys,xs=np.nonzero(mask)
        cx=xs.mean()/W if len(xs)>50 else -1
        cy=(ys.mean()+y0)/H if len(xs)>50 else -1
        prev=g
        print("%3d %.3f mov=%.2f area=%.1f cx=%.2f cy=%.2f"%(i,i/24,d_prev,area,cx,cy))
