import cv2,json,sys
from concurrent.futures import ProcessPoolExecutor as P
def run(r):
    c=cv2.VideoCapture('base.mp4');c.set(1,r[0]);cv2.setNumThreads(1)
    d=cv2.FaceDetectorYN.create('yunet.onnx','',(540,960),0.55)
    o={}
    for i in range(*r):
        ok,f=c.read()
        if not ok:break
        _,q=d.detect(cv2.resize(f,(540,960)))
        o[i]=[[round(float(v)*2) for v in k[:4]] for k in (q if q is not None else [])]
    return o
if __name__=="__main__":
    with P(4) as p: o={k:v for m in p.map(run,[(i,min(i+97,1164)) for i in range(0,1164,97)]) for k,v in m.items()}
    json.dump(o,open('faces.json','w'))
    from segs import SEG
    for s in SEG:
        for i in (s[1],(s[1]+s[2])//2,s[2]-1): print(s[0],i,[ (x,y,x+w,y+h) for x,y,w,h in o[i] if w>60])
