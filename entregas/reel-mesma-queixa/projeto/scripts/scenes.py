import sys, cv2, numpy as np
from scenedetect import open_video, SceneManager
from scenedetect.detectors import ContentDetector, AdaptiveDetector
p=sys.argv[1]
for name,det in [("content27",ContentDetector(threshold=27,min_scene_len=3)),("content15",ContentDetector(threshold=15,min_scene_len=3)),("adaptive",AdaptiveDetector(adaptive_threshold=2.0,min_scene_len=3))]:
    v=open_video(p); sm=SceneManager(); sm.add_detector(det); sm.detect_scenes(v)
    print(name,[(s.get_frames(),round(s.get_seconds(),3),e.get_frames()) for s,e in sm.get_scene_list()])
# diff bruto quadro a quadro
cap=cv2.VideoCapture(p); prev=None; d=[]
while True:
    ok,f=cap.read()
    if not ok: break
    g=cv2.cvtColor(cv2.resize(f,(120,214)),cv2.COLOR_BGR2HSV).astype(np.float32)
    if prev is not None: d.append(float(np.abs(g-prev).mean()))
    prev=g
d=np.array(d); print("n",len(d)+1)
for i in np.argsort(d)[::-1][:25]: print(i+1, round((i+1)/24,3), round(d[i],1))
