import cv2, json, subprocess, numpy as np, sys
src=sys.argv[1]; out=sys.argv[2]
W,H=540,960
p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
d=cv2.FaceDetectorYN.create('/tmp/claude-0/s/786006584486/scratchpad/assets/yunet.onnx','',(W,H),0.55,0.3,5000)
res=[]; i=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    img=np.frombuffer(b,np.uint8).reshape(H,W,3)
    _,f=d.detect(img)
    boxes=[]
    if f is not None:
        for r in f:
            x,y,w,h=[float(v)*2 for v in r[:4]]
            boxes.append([round(x),round(y),round(w),round(h),round(float(r[14]),2)])
    res.append(boxes); i+=1
json.dump(res,open(out,'w'))
print('frames',len(res))
