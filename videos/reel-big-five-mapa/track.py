import cv2, numpy as np, json, subprocess, sys
sys.path.insert(0,'.')
from slots import SLOTS, NOTES9
FPS=24; W,H=1440,2560; S=0.5
def frame(i):
    out=subprocess.run(["ffmpeg","-v","error","-ss",f"{i/FPS+0.001:.4f}","-i","../dl/video.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
    return np.frombuffer(out,np.uint8).reshape(H,W)
sift=cv2.SIFT_create(4000)
bf=cv2.BFMatcher()
res={}
for sl in SLOTS+[NOTES9]:
    r=round(sl["ref"]*FPS); ref=frame(r)
    x0,y0,x1,y1=sl["feat"]
    m=np.zeros((H,W),np.uint8); m[y0:y1,x0:x1]=255
    rs=cv2.resize(ref,None,fx=S,fy=S); ms=cv2.resize(m,None,fx=S,fy=S)
    kr,dr=sift.detectAndCompute(rs,ms)
    f0=int(np.floor(sl["win"][0]*FPS)); f1=int(np.ceil(sl["win"][1]*FPS))
    T={}; last=np.array([[1,0,0],[0,1,0]],float)
    for i in range(f0,f1+1):
        fr=cv2.resize(frame(i),None,fx=S,fy=S)
        # search mask: expanded feat box
        sm=np.zeros_like(fr); pad=150
        sm[max(0,int((y0-pad)*S)):int((y1+pad)*S), max(0,int((x0-pad)*S)):int((x1+pad)*S)]=255
        kf,df=sift.detectAndCompute(fr,sm)
        A=None; ninl=0
        if df is not None and len(kf)>8:
            mm=bf.knnMatch(dr,df,k=2)
            good=[a for a,b in (p for p in mm if len(p)==2) if a.distance<0.75*b.distance]
            if len(good)>=8:
                p1=np.float32([kr[g.queryIdx].pt for g in good])/S
                p2=np.float32([kf[g.trainIdx].pt for g in good])/S
                A,inl=cv2.estimateAffinePartial2D(p1,p2,method=cv2.RANSAC,ransacReprojThreshold=6)
                ninl=int(inl.sum()) if inl is not None else 0
        if A is None or ninl<8: A=last
        last=A; T[i]=(A.tolist(),ninl)
    res[sl["id"]]=T
    print(sl["id"],len(kr),[T[k][1] for k in sorted(T)][::3],flush=True)
json.dump(res,open("tracks.json","w"))
